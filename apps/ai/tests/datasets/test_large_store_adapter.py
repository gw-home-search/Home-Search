from __future__ import annotations

import csv
import io
import json
import zipfile
from dataclasses import replace
from datetime import UTC, date, datetime
from pathlib import Path

from pyproj import Transformer
import pytest

from ai_service.datasets.bundle import (
    BundleArtifact,
    FileBundleArtifact,
    build_deterministic_bundle,
    build_deterministic_bundle_file,
)
from ai_service.datasets import large_store
from ai_service.datasets.large_store import LargeStoreAdapter
from ai_service.datasets.models import DatasetSourceContract
from ai_service.datasets.validation import RawPayloadError, validate_rows
from ai_service.datasets.postgres import PostgresDatasetRepository
from ai_service.datasets.service import DatasetLifecycleService
from tests.datasets.test_dataset_lifecycle import VerifiedRawStore
from ai_service.property_chat.reference_facilities import PostgresPointFacilityRepository
import psycopg


SOURCE_DATE = date(2026, 7, 18)


def _contract() -> DatasetSourceContract:
    return DatasetSourceContract(
        source_id="retail.large-store",
        provider="행정안전부",
        landing_url="https://www.data.go.kr/data/15114138/standard.do",
        acquisition_url="https://file.localdata.go.kr/file/large_scale_retail_stores/info",
        license_terms="offline fixture only",
        attribution_requirements="행정안전부",
        license_reviewed_on=date(2026, 7, 19),
        refresh_frequency="monthly",
        freshness_days=40,
        file_format="CSV",
        encoding="utf-8",
        schema_version="large-store-v1",
        coordinate_system="EPSG:5174",
        unique_key_fields=("facility_id",),
        required_fields=(
            "facility_id", "name", "category", "subcategory", "status",
            "original_crs", "reference_date", "fact_kind",
        ),
        expected_min_rows=1,
        expected_max_rows=10,
        maximum_row_change_ratio=0.1,
        maximum_rejected_ratio=0.0,
        contains_personal_data=False,
        owner="apps/ai",
    )


def _bundle(*rows: dict[str, str]) -> bytes:
    output = io.StringIO(newline="")
    fieldnames = [
        "관리번호", "개방자치단체코드", "영업상태명", "사업장명", "소재지전체주소",
        "도로명전체주소", "업태구분명", "좌표정보(X)", "좌표정보(Y)",
        "데이터갱신일자",
    ]
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)
    return build_deterministic_bundle(
        source_id="retail.large-store",
        endpoint_path="/file/large_scale_retail_stores/info",
        artifacts=(
            BundleArtifact("large-store", "csv", "text/csv", output.getvalue().encode()),
        ),
        temporal_value=SOURCE_DATE,
    )


def _row(**overrides: str) -> dict[str, str]:
    x, y = Transformer.from_crs("EPSG:4326", "EPSG:5174", always_xy=True).transform(
        126.978, 37.5665
    )
    row = {
        "관리번호": "store-1",
        "개방자치단체코드": "3010000",
        "영업상태명": "영업/정상",
        "사업장명": "서울 대형마트",
        "소재지전체주소": "서울특별시 중구",
        "도로명전체주소": "서울특별시 중구 세종대로 1",
        "업태구분명": "대형마트",
        "좌표정보(X)": str(x),
        "좌표정보(Y)": str(y),
        "데이터갱신일자": SOURCE_DATE.isoformat(),
    }
    row.update(overrides)
    return row


def test_epsg_5174_coordinates_are_preserved_and_transformed_to_wgs84() -> None:
    parsed = LargeStoreAdapter().parse(_bundle(_row()), _contract(), source_date=SOURCE_DATE)

    point = parsed.rows[0]
    assert point["fact_kind"] == "POINT"
    assert point["original_crs"] == "EPSG:5174"
    assert abs(float(point["latitude"]) - 37.5665) < 0.00001
    assert abs(float(point["longitude"]) - 126.978) < 0.00001
    assert point["subcategory"] == "LARGE_MART"
    assert point["status"] == "OPEN"


@pytest.mark.parametrize("from_file", [False, True], ids=["bytes", "stored-raw-file"])
def test_api_pages_map_to_existing_projection_without_telephone(
    tmp_path: Path, from_file: bool,
) -> None:
    observed_at = datetime(2026, 7, 20, 5, tzinfo=UTC)
    legacy = _row()
    provider_row = {
        "MNG_NO": legacy["관리번호"],
        "OPN_ATMY_GRP_CD": legacy["개방자치단체코드"],
        "SALS_STTS_NM": legacy["영업상태명"],
        "BPLC_NM": legacy["사업장명"],
        "LOTNO_ADDR": legacy["소재지전체주소"],
        "ROAD_NM_ADDR": legacy["도로명전체주소"],
        "BZSTAT_SE_NM": legacy["업태구분명"],
        "CRD_INFO_X": legacy["좌표정보(X)"],
        "CRD_INFO_Y": legacy["좌표정보(Y)"],
        "DAT_UPDT_PNT": "20260718000000",
        "TELNO": "02-0000-0000",
    }
    content = json.dumps(
        {
            "response": {
                "header": {"resultCode": "00", "resultMsg": "NORMAL SERVICE."},
                "body": {
                    "dataType": "JSON", "numOfRows": 100, "pageNo": 1,
                    "totalCount": 1, "items": {"item": [provider_row]},
                },
            }
        }
    ).encode()
    bundle = build_deterministic_bundle(
        source_id="retail.large-store",
        endpoint_path="/1741000/large_scale_retail_stores/info",
        artifacts=(BundleArtifact("page-000001", "json", "application/json", content),),
        temporal_value=observed_at,
    )
    contract = replace(
        _contract(), temporal_basis="OBSERVED_AT", file_format="JSON",
        schema_version="large-store-v2",
        acquisition_url="https://apis.data.go.kr/1741000/large_scale_retail_stores/info",
    )

    adapter = LargeStoreAdapter()
    if from_file:
        raw_path = tmp_path / "raw.zip"
        raw_path.write_bytes(bundle)
        parsed = adapter.parse_file(raw_path, contract, source_date=None)
    else:
        parsed = adapter.parse(bundle, contract, source_date=None)
    rows = list(parsed.rows)

    row = rows[0].row_data
    assert row["facility_id"] == "store-1"
    assert row["reference_date"] == "2026-07-20"
    assert "TELNO" not in row
    assert "telephone" not in row


def test_observed_cp949_file_maps_the_current_official_columns() -> None:
    observed_at = datetime(2026, 7, 20, 13, tzinfo=UTC)
    x, y = Transformer.from_crs(
        "EPSG:4326", "EPSG:5174", always_xy=True
    ).transform(126.978, 37.5665)
    output = io.StringIO(newline="")
    fieldnames = [
        "개방자치단체코드", "관리번호", "영업상태명", "사업장명",
        "업태구분명", "도로명주소", "지번주소", "좌표정보(X)",
        "좌표정보(Y)", "최종수정시점", "전화번호",
    ]
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerow(
        {
            "개방자치단체코드": "3010000",
            "관리번호": "store-current-file",
            "영업상태명": "영업/정상",
            "사업장명": "서울 대형마트",
            "업태구분명": "대형마트",
            "도로명주소": "서울특별시 중구 세종대로 1",
            "지번주소": "서울특별시 중구",
            "좌표정보(X)": str(x),
            "좌표정보(Y)": str(y),
            "최종수정시점": "20260718120000",
            "전화번호": "02-secret",
        }
    )
    bundle = build_deterministic_bundle(
        source_id="retail.large-store",
        endpoint_path="/file/download/large_scale_retail_stores/info",
        artifacts=(
            BundleArtifact(
                "large-store", "csv", "text/csv",
                output.getvalue().encode("cp949"),
            ),
        ),
        temporal_value=observed_at,
    )
    contract = replace(
        _contract(), temporal_basis="OBSERVED_AT", file_format="CSV",
        encoding="cp949", schema_version="large-store-v3",
        acquisition_url=(
            "https://file.localdata.go.kr/file/download/"
            "large_scale_retail_stores/info"
        ),
    )

    rows = list(LargeStoreAdapter().parse(bundle, contract, source_date=None).rows)

    assert rows[0]["facility_id"] == "store-current-file"
    assert rows[0]["road_address"] == "서울특별시 중구 세종대로 1"
    assert rows[0]["lot_address"] == "서울특별시 중구"
    assert rows[0]["reference_date"] == "2026-07-20"
    assert "전화번호" not in rows[0]


@pytest.mark.parametrize(
    ("media_type", "content", "encoding", "reason"),
    [
        ("text/plain", b"not-csv", "cp949", "BUNDLE_MANIFEST_INVALID"),
        ("text/csv", b"\xff", "ascii", "CSV_ENCODING_INVALID"),
    ],
)
def test_observed_bytes_adapter_rejects_media_type_and_encoding_drift(
    media_type: str,
    content: bytes,
    encoding: str,
    reason: str,
) -> None:
    bundle = build_deterministic_bundle(
        source_id="retail.large-store",
        endpoint_path="/file/download/large_scale_retail_stores/info",
        artifacts=(BundleArtifact("large-store", "csv", media_type, content),),
        temporal_value=datetime(2026, 7, 20, 13, tzinfo=UTC),
    )
    contract = replace(
        _contract(), temporal_basis="OBSERVED_AT", file_format="CSV",
        encoding=encoding, schema_version="large-store-v3",
    )

    with pytest.raises(RawPayloadError) as error:
        LargeStoreAdapter().parse(bundle, contract, source_date=None)

    assert error.value.reason_code == reason


def test_observed_cp949_file_adapter_streams_the_current_official_columns(
    tmp_path: Path,
) -> None:
    observed_at = datetime(2026, 7, 20, 13, tzinfo=UTC)
    x, y = Transformer.from_crs(
        "EPSG:4326", "EPSG:5174", always_xy=True
    ).transform(126.978, 37.5665)
    output = io.StringIO(newline="")
    fieldnames = [
        "개방자치단체코드", "관리번호", "영업상태명", "사업장명",
        "업태구분명", "도로명주소", "지번주소", "좌표정보(X)",
        "좌표정보(Y)", "최종수정시점",
    ]
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerow(
        {
            "개방자치단체코드": "3010000",
            "관리번호": "store-current-file-stream",
            "영업상태명": "영업/정상",
            "사업장명": "서울 대형마트",
            "업태구분명": "대형마트",
            "도로명주소": "서울특별시 중구 세종대로 1",
            "지번주소": "서울특별시 중구",
            "좌표정보(X)": str(x),
            "좌표정보(Y)": str(y),
            "최종수정시점": "20260718120000",
        }
    )
    provider_path = tmp_path / "provider-current.csv"
    provider_path.write_bytes(output.getvalue().encode("cp949"))
    provider_path.chmod(0o600)
    bundle_path = tmp_path / "observed-current.zip"
    bundle_path.touch(mode=0o600)
    build_deterministic_bundle_file(
        source_id="retail.large-store",
        endpoint_path="/file/download/large_scale_retail_stores/info",
        artifacts=(
            FileBundleArtifact(
                "large-store", "csv", "text/csv", provider_path
            ),
        ),
        temporal_value=observed_at,
        target=bundle_path,
    )
    contract = replace(
        _contract(), temporal_basis="OBSERVED_AT", file_format="CSV",
        encoding="cp949", schema_version="large-store-v3",
    )

    rows = LargeStoreAdapter().parse_file(
        bundle_path, contract, source_date=None
    ).rows

    assert rows[0]["facility_id"] == "store-current-file-stream"
    assert rows[0]["reference_date"] == "2026-07-20"


@pytest.mark.parametrize(
    ("media_type", "content", "encoding", "reason"),
    [
        ("text/plain", b"not-csv", "cp949", "BUNDLE_MANIFEST_INVALID"),
        ("text/csv", b"\xff", "ascii", "CSV_ENCODING_INVALID"),
    ],
)
def test_observed_file_adapter_rejects_media_type_and_encoding_drift(
    tmp_path: Path,
    media_type: str,
    content: bytes,
    encoding: str,
    reason: str,
) -> None:
    provider_path = tmp_path / f"provider-{reason}.csv"
    provider_path.write_bytes(content)
    provider_path.chmod(0o600)
    bundle_path = tmp_path / f"bundle-{reason}.zip"
    bundle_path.touch(mode=0o600)
    build_deterministic_bundle_file(
        source_id="retail.large-store",
        endpoint_path="/file/download/large_scale_retail_stores/info",
        artifacts=(
            FileBundleArtifact("large-store", "csv", media_type, provider_path),
        ),
        temporal_value=datetime(2026, 7, 20, 13, tzinfo=UTC),
        target=bundle_path,
    )
    contract = replace(
        _contract(), temporal_basis="OBSERVED_AT", file_format="CSV",
        encoding=encoding, schema_version="large-store-v3",
    )

    with pytest.raises(RawPayloadError) as error:
        LargeStoreAdapter().parse_file(
            bundle_path, contract, source_date=None
        )

    assert error.value.reason_code == reason


@pytest.mark.parametrize(
    ("status", "subtype", "expected_status", "expected_subtype"),
    [
        ("취소/말소/만료/정지/중지", "전문점", "CLOSED", "SPECIALTY_STORE"),
        ("영업/정상", "시장", "OPEN", "MARKET"),
        ("영업/정상", "구분없음", "OPEN", "UNCLASSIFIED"),
        ("영업/정상", "", "OPEN", "UNCLASSIFIED"),
    ],
)
def test_current_official_status_and_subtypes_are_explicitly_classified(
    status: str, subtype: str, expected_status: str, expected_subtype: str
) -> None:
    normalized, reasons = large_store._normalize(
        _row(영업상태명=status, 업태구분명=subtype), SOURCE_DATE
    )

    assert normalized["status"] == expected_status
    assert normalized["subcategory"] == expected_subtype
    assert reasons == []


def test_large_store_file_adapter_streams_bundle_artifact(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    with zipfile.ZipFile(io.BytesIO(_bundle(_row()))) as archive:
        csv_content = archive.read("artifacts/0001.csv")
    provider_path = tmp_path / "provider.csv"
    provider_path.write_bytes(csv_content)
    provider_path.chmod(0o600)
    bundle_path = tmp_path / "bundle.zip"
    bundle_path.touch(mode=0o600)
    build_deterministic_bundle_file(
        source_id="retail.large-store",
        endpoint_path="/file/large_scale_retail_stores/info",
        artifacts=(
            FileBundleArtifact("large-store", "csv", "text/csv", provider_path),
        ),
        temporal_value=SOURCE_DATE,
        target=bundle_path,
    )
    original_read = zipfile.ZipFile.read

    def reject_outer_artifact_read(archive, name, *args, **kwargs):
        if Path(archive.filename) == bundle_path and str(name).startswith("artifacts/"):
            raise AssertionError("prepared artifact must be streamed")
        return original_read(archive, name, *args, **kwargs)

    monkeypatch.setattr(Path, "read_bytes", lambda _path: (_ for _ in ()).throw(
        AssertionError("prepared bundle must not be materialized")
    ))
    monkeypatch.setattr(zipfile.ZipFile, "read", reject_outer_artifact_read)

    parsed = LargeStoreAdapter().parse_file(
        bundle_path, _contract(), source_date=SOURCE_DATE
    )

    assert parsed.rows[0]["facility_id"] == "store-1"


def test_large_store_file_adapter_fails_closed_on_contract_metadata_and_encoding(
    tmp_path: Path,
) -> None:
    adapter = LargeStoreAdapter()
    with pytest.raises(RawPayloadError) as error:
        adapter.parse_file(tmp_path / "missing.zip", _contract(), source_date=None)
    assert error.value.reason_code == "SOURCE_CONTRACT_MISMATCH"

    with zipfile.ZipFile(io.BytesIO(_bundle(_row()))) as archive:
        csv_content = archive.read("artifacts/0001.csv")
    provider_path = tmp_path / "provider.csv"
    provider_path.write_bytes(csv_content)
    provider_path.chmod(0o600)

    wrong_media_bundle = tmp_path / "wrong-media.zip"
    wrong_media_bundle.touch(mode=0o600)
    build_deterministic_bundle_file(
        source_id="retail.large-store",
        endpoint_path="/file/large_scale_retail_stores/info",
        artifacts=(
            FileBundleArtifact("large-store", "csv", "text/plain", provider_path),
        ),
        temporal_value=SOURCE_DATE,
        target=wrong_media_bundle,
    )
    with pytest.raises(RawPayloadError) as error:
        adapter.parse_file(wrong_media_bundle, _contract(), source_date=SOURCE_DATE)
    assert error.value.reason_code == "BUNDLE_MANIFEST_INVALID"

    invalid_encoding_bundle = tmp_path / "invalid-encoding.zip"
    invalid_encoding_bundle.touch(mode=0o600)
    build_deterministic_bundle_file(
        source_id="retail.large-store",
        endpoint_path="/file/large_scale_retail_stores/info",
        artifacts=(
            FileBundleArtifact("large-store", "csv", "text/csv", provider_path),
        ),
        temporal_value=SOURCE_DATE,
        target=invalid_encoding_bundle,
    )
    with pytest.raises(RawPayloadError) as error:
        adapter.parse_file(
            invalid_encoding_bundle,
            replace(_contract(), encoding="ascii"),
            source_date=SOURCE_DATE,
        )
    assert error.value.reason_code == "CSV_ENCODING_INVALID"


def test_unknown_provider_status_blocks_publication_instead_of_defaulting_open() -> None:
    parsed = LargeStoreAdapter().parse(
        _bundle(_row(영업상태명="새로운상태")), _contract(), source_date=SOURCE_DATE
    )
    outcome = validate_rows(
        _contract(),
        parsed.rows,
        None,
        source_date=SOURCE_DATE,
        collected_at=datetime(2026, 7, 19, tzinfo=UTC),
        adapter_issues=parsed.issues,
        adapter_rejections=parsed.row_rejections,
    )

    assert outcome.has_blocking_issues is True
    assert "PROVIDER_STATUS_UNKNOWN" in outcome.staged_rows[0].rejection_codes
    assert parsed.rows[0]["status"] == "UNKNOWN"


def test_missing_coordinate_is_valid_non_spatial_registry_fact() -> None:
    parsed = LargeStoreAdapter().parse(
        _bundle(_row(**{"좌표정보(X)": "", "좌표정보(Y)": ""})),
        _contract(),
        source_date=SOURCE_DATE,
    )
    outcome = validate_rows(
        _contract(),
        parsed.rows,
        None,
        source_date=SOURCE_DATE,
        collected_at=datetime(2026, 7, 19, tzinfo=UTC),
        adapter_issues=parsed.issues,
        adapter_rejections=parsed.row_rejections,
    )

    assert outcome.has_blocking_issues is False
    assert outcome.rejected_row_count == 0
    assert parsed.rows[0]["fact_kind"] == "REGISTRY"


def test_publication_routes_spatial_and_non_spatial_rows_to_typed_projections(
    dataset_repository: PostgresDatasetRepository,
    postgres_dsn: str,
) -> None:
    lifecycle = DatasetLifecycleService(
        dataset_repository,
        clock=lambda: datetime(2026, 7, 19, tzinfo=UTC),
        raw_store=VerifiedRawStore(),
    )
    raw = _bundle(
        _row(),
        _row(
            **{
                "관리번호": "store-2",
                "사업장명": "좌표 없는 백화점",
                "업태구분명": "백화점",
                "좌표정보(X)": "",
                "좌표정보(Y)": "",
            }
        ),
    )

    result = lifecycle.ingest_validate_publish(
        _contract(), raw, source_date=SOURCE_DATE, adapter=LargeStoreAdapter()
    )

    assert result.status == "Pass"
    with psycopg.connect(postgres_dsn) as connection:
        point = connection.execute(
            "SELECT name, status, subcategory FROM reference_read.facility_point_fact"
        ).fetchone()
        registry = connection.execute(
            "SELECT name, status FROM reference_read.registry_fact"
        ).fetchone()
        coverage = connection.execute(
            """
            SELECT total_count, spatial_count, non_spatial_count
            FROM reference_read.source_coverage WHERE region_code = '3010000'
            """
        ).fetchone()
    assert point == ("서울 대형마트", "OPEN", "LARGE_MART")
    assert registry == ("좌표 없는 백화점", "OPEN")
    assert coverage == (2, 1, 1)

    with psycopg.connect(postgres_dsn) as connection:
        connection.execute(
            """
            INSERT INTO reference_projection.facility_point(
                publication_id, source_id, fact_id, category, subcategory,
                name, status, region_code, position, original_crs,
                row_reference_date
            ) VALUES (
                %s, 'retail.large-store', 'store-boundary', 'RETAIL', 'LARGE_MART',
                '정확히 1km 점포', 'OPEN', '3010000',
                ST_Project(
                    ST_SetSRID(ST_MakePoint(126.978, 37.5665), 4326)::geography,
                    1000, 0
                ),
                'EPSG:4326', %s
            ), (
                %s, 'retail.large-store', 'store-other-region', 'RETAIL', 'LARGE_MART',
                '다른 지역 점포', 'OPEN', '3020000',
                ST_SetSRID(ST_MakePoint(129.0, 35.0), 4326)::geography,
                'EPSG:4326', %s
            )
            """,
            (result.publication_id, SOURCE_DATE, result.publication_id, SOURCE_DATE),
        )
        connection.execute(
            """
            INSERT INTO reference_projection.source_coverage(
                publication_id, source_id, region_code, total_count, spatial_count,
                non_spatial_count, open_count, stale_row_count, unknown_region_count
            ) VALUES (%s, 'retail.large-store', '3020000', 1, 1, 0, 1, 0, 0)
            """,
            (result.publication_id,),
        )

    facility_repository = PostgresPointFacilityRepository(
        postgres_dsn,
        expected_database="test",
        expected_username="test",
    )
    try:
        boundary = facility_repository.nearby(
            source_id="retail.large-store",
            category="RETAIL",
            latitude=37.5665,
            longitude=126.978,
            radius_meters=1000,
            limit=5,
            region_code="3010000",
        )
        uncertain_zero = facility_repository.nearby(
            source_id="retail.large-store",
            category="RETAIL",
            latitude=37.0,
            longitude=127.0,
            radius_meters=100,
            limit=5,
            region_code="3010000",
        )
        mapped_region_zero = facility_repository.nearby(
            source_id="retail.large-store",
            category="RETAIL",
            latitude=37.0,
            longitude=127.0,
            radius_meters=100,
            limit=5,
            region_code="3020000",
        )
    finally:
        facility_repository.close()

    assert any(fact.fact_id == "store-boundary" for fact in boundary.facilities), boundary
    assert uncertain_zero.verified_zero is False
    assert uncertain_zero.coordinate_coverage == pytest.approx(2 / 3)
    assert mapped_region_zero.verified_zero is False
    assert mapped_region_zero.coordinate_coverage == pytest.approx(2 / 3)

    with psycopg.connect(postgres_dsn) as connection:
        connection.execute("SET ROLE home_search_ai_runtime")
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            connection.execute("SELECT count(*) FROM reference_projection.facility_point")


def test_exact_retail_coordinate_enrichment_is_additive_and_updates_coverage(
    dataset_repository: PostgresDatasetRepository,
    postgres_dsn: str,
) -> None:
    lifecycle = DatasetLifecycleService(
        dataset_repository,
        clock=lambda: datetime(2026, 7, 19, tzinfo=UTC),
        raw_store=VerifiedRawStore(),
    )
    result = lifecycle.ingest_validate_publish(
        _contract(),
        _bundle(
            _row(),
            _row(
                **{
                    "관리번호": "store-2",
                    "사업장명": "좌표 보완 백화점",
                    "업태구분명": "백화점",
                    "좌표정보(X)": "",
                    "좌표정보(Y)": "",
                }
            ),
        ),
        source_date=SOURCE_DATE,
        adapter=LargeStoreAdapter(),
    )

    with psycopg.connect(postgres_dsn) as connection:
        connection.execute(
            """
            INSERT INTO reference_projection.retail_coordinate_enrichment(
                publication_id, fact_id, pnu, position,
                coordinate_snapshot_version, resolution_method, resolved_at
            ) VALUES (
                %s, 'store-2', '1111010100100010000',
                ST_SetSRID(ST_MakePoint(126.98, 37.57), 4326)::geography,
                'coordinate-2026-07', 'EXACT_LOT_PNU', %s
            )
            """,
            (result.publication_id, datetime(2026, 7, 21, tzinfo=UTC)),
        )
        facts = connection.execute(
            """
            SELECT fact_id, latitude, longitude
            FROM reference_read.facility_point_fact
            WHERE source_id = 'retail.large-store'
            ORDER BY fact_id
            """
        ).fetchall()
        coverage = connection.execute(
            """
            SELECT total_count, spatial_count, non_spatial_count
            FROM reference_read.source_coverage
            WHERE source_id = 'retail.large-store' AND region_code = '3010000'
            """
        ).fetchone()

    assert [row[0] for row in facts] == ["store-1", "store-2"]
    assert facts[1][1:] == pytest.approx((37.57, 126.98))
    assert coverage == (2, 2, 0)
