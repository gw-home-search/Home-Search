from __future__ import annotations

import json
from dataclasses import replace
from datetime import UTC, date, datetime
from hashlib import sha256
from pathlib import Path
from uuid import UUID

import psycopg
import pytest

from ai_service.datasets import DatasetLifecycleService, DatasetSourceContract
from ai_service.datasets.postgres import PostgresDatasetRepository
from ai_service.datasets.models import ParsedDataset
from ai_service.datasets.raw_store import StoredRawObject
from ai_service.datasets.validation import RawPayloadError


pytestmark = pytest.mark.postgres

COLLECTED_AT = datetime(2026, 7, 16, 7, 30, tzinfo=UTC)
SOURCE_DATE = date(2026, 7, 15)
FIXTURE_DIR = Path(__file__).parents[1] / "fixtures" / "dataset_lifecycle"


def source_contract(
    *,
    expected_min_rows: int = 1,
    expected_max_rows: int = 10,
    freshness_days: int = 3650,
    maximum_rejected_ratio: float = 0.0,
) -> DatasetSourceContract:
    return DatasetSourceContract(
        source_id="fixture.rail-station",
        provider="Home Search fixture",
        landing_url="https://example.invalid/datasets/rail",
        acquisition_url="https://example.invalid/datasets/rail.json",
        license_terms="Fixture-only; repository test use",
        attribution_requirements="Home Search fixture",
        license_reviewed_on=date(2026, 7, 16),
        refresh_frequency="fixed-fixture",
        freshness_days=freshness_days,
        file_format="json",
        encoding="utf-8",
        schema_version="fixture-v1",
        coordinate_system="EPSG:4326",
        unique_key_fields=("station_id",),
        required_fields=("station_id", "name", "latitude", "longitude"),
        expected_min_rows=expected_min_rows,
        expected_max_rows=expected_max_rows,
        maximum_row_change_ratio=0.50,
        maximum_rejected_ratio=maximum_rejected_ratio,
        contains_personal_data=False,
        owner="ai-platform",
    )


def payload(rows: list[dict[str, object]]) -> bytes:
    return json.dumps({"rows": rows}, ensure_ascii=False, sort_keys=True).encode()


def valid_rows(version: int = 1) -> list[dict[str, object]]:
    return [
        {
            "station_id": f"station-{version}",
            "name": f"Fixture Station {version}",
            "latitude": 37.5665,
            "longitude": 126.9780,
        }
    ]


class JsonFixtureAdapter:
    def parse(self, raw_bytes, contract, *, source_date):
        try:
            document = json.loads(raw_bytes.decode(contract.encoding))
        except (UnicodeDecodeError, LookupError, json.JSONDecodeError) as exception:
            raise RawPayloadError("invalid fixture JSON") from exception
        return ParsedDataset(rows=document["rows"])


class VerifiedRawStore:
    def __init__(self):
        self.objects = {}

    def put_verified(self, *, source_id, checksum, content, content_type):
        self.objects[checksum] = content
        return StoredRawObject(
            storage_backend="S3",
            object_key=f"raw/v1/{source_id}/{checksum[:2]}/{checksum}.zip",
            object_version_id="version-1",
            content_type=content_type,
            byte_length=len(content),
            checksum=checksum,
        )


def service(repository: PostgresDatasetRepository, *, raw_store=None) -> DatasetLifecycleService:
    return DatasetLifecycleService(
        repository, raw_store=raw_store or VerifiedRawStore(), clock=lambda: COLLECTED_AT
    )


def test_lazy_adapter_failure_is_recorded_without_partial_staging(
    dataset_repository: PostgresDatasetRepository,
    postgres_dsn: str,
) -> None:
    class LazyAdapter:
        def parse(self, _raw, _contract, *, source_date):
            def rows():
                yield valid_rows()[0]
                raise RawPayloadError("later page failed", "PROVIDER_PAGE_INVALID")

            return ParsedDataset(rows=rows())

    result = service(dataset_repository).ingest_validate_publish(
        source_contract(), b"lazy-provider-bundle", source_date=SOURCE_DATE,
        adapter=LazyAdapter(),
    )

    assert result.status == "Fail"
    assert result.issue_codes == ("PROVIDER_PAGE_INVALID",)
    with psycopg.connect(postgres_dsn) as connection:
        assert connection.execute(
            "SELECT count(*) FROM dataset_staging_row WHERE acquisition_id = %s",
            (result.acquisition_id,),
        ).fetchone()[0] == 0


def test_checksum_reingest_is_idempotent_and_does_not_duplicate_publication(
    dataset_repository: PostgresDatasetRepository,
) -> None:
    lifecycle = service(dataset_repository)
    raw = (FIXTURE_DIR / "valid.json").read_bytes()

    first = lifecycle.ingest_validate_publish(
        source_contract(), raw, source_date=SOURCE_DATE, adapter=JsonFixtureAdapter()
    )
    second = lifecycle.ingest_validate_publish(
        source_contract(), raw, source_date=SOURCE_DATE, adapter=JsonFixtureAdapter()
    )

    assert first.status == "Pass"
    assert second.status == "Pass"
    assert second.idempotent is True
    assert second.acquisition_id == first.acquisition_id
    assert second.publication_id == first.publication_id
    assert dataset_repository.table_counts() == {
        "raw_objects": 1,
        "acquisitions": 1,
        "publications": 1,
    }


def test_checksum_reingest_resumes_a_validated_publication_after_interruption(
    dataset_repository: PostgresDatasetRepository,
) -> None:
    class InterruptBeforePublish:
        def __init__(self, delegate: PostgresDatasetRepository) -> None:
            self._delegate = delegate

        def __getattr__(self, name: str):
            return getattr(self._delegate, name)

        def publish(self, _acquisition_id: UUID, _published_at: datetime) -> UUID:
            raise KeyboardInterrupt

    raw = (FIXTURE_DIR / "valid.json").read_bytes()
    with pytest.raises(KeyboardInterrupt):
        service(InterruptBeforePublish(dataset_repository)).ingest_validate_publish(  # type: ignore[arg-type]
            source_contract(), raw, source_date=SOURCE_DATE,
            adapter=JsonFixtureAdapter(),
        )

    recovered = service(dataset_repository).ingest_validate_publish(
        source_contract(), raw, source_date=SOURCE_DATE,
        adapter=JsonFixtureAdapter(),
    )

    assert recovered.status == "Pass"
    assert recovered.idempotent is True
    assert dataset_repository.table_counts() == {
        "raw_objects": 1,
        "acquisitions": 1,
        "publications": 1,
    }


@pytest.mark.parametrize("legacy_inline", [False, True])
def test_checksum_reingest_resumes_validation_after_a_transient_database_failure(
    dataset_repository: PostgresDatasetRepository,
    postgres_dsn: str,
    legacy_inline: bool,
) -> None:
    class UnavailableSnapshot:
        def __getattr__(self, name: str):
            return getattr(dataset_repository, name)

        def active_snapshot_state(self, _source_id: str):
            raise psycopg.OperationalError("temporary database failure")

    raw = (FIXTURE_DIR / "valid.json").read_bytes()
    if legacy_inline:
        with psycopg.connect(postgres_dsn) as connection:
            connection.execute(
                """
                INSERT INTO dataset_raw_object(
                    checksum, content, byte_length, collected_at, storage_backend
                ) VALUES (%s, %s, %s, %s, 'INLINE_DB')
                """,
                (sha256(raw).hexdigest(), raw, len(raw), COLLECTED_AT),
            )
    with pytest.raises(psycopg.OperationalError):
        service(UnavailableSnapshot()).ingest_validate_publish(  # type: ignore[arg-type]
            source_contract(), raw, source_date=SOURCE_DATE,
            adapter=JsonFixtureAdapter(),
        )

    with pytest.raises(ValueError, match="source contract changed"):
        service(dataset_repository).ingest_validate_publish(
            source_contract(expected_min_rows=2), raw, source_date=SOURCE_DATE,
            adapter=JsonFixtureAdapter(),
        )
    assert dataset_repository.table_counts() == {
        "raw_objects": 1,
        "acquisitions": 1,
        "publications": 0,
    }

    recovered = service(dataset_repository).ingest_validate_publish(
        source_contract(), raw, source_date=SOURCE_DATE,
        adapter=JsonFixtureAdapter(),
    )
    repeated = service(dataset_repository).ingest_validate_publish(
        source_contract(), raw, source_date=SOURCE_DATE,
        adapter=JsonFixtureAdapter(),
    )

    assert recovered.status == "Pass"
    assert recovered.idempotent is True
    assert repeated.publication_id == recovered.publication_id
    if legacy_inline:
        with psycopg.connect(postgres_dsn) as connection:
            stored = connection.execute(
                "SELECT storage_backend, content FROM dataset_raw_object WHERE checksum = %s",
                (sha256(raw).hexdigest(),),
            ).fetchone()
        assert stored[0] == "INLINE_DB"
        assert bytes(stored[1]) == raw
    assert dataset_repository.table_counts() == {
        "raw_objects": 1,
        "acquisitions": 1,
        "publications": 1,
    }


def test_same_raw_can_be_reprocessed_under_a_new_normalization_contract(
    dataset_repository: PostgresDatasetRepository,
) -> None:
    class RejectingAdapter:
        def parse(self, _raw, _contract, *, source_date):
            raise RawPayloadError("fixture schema mismatch", "SOURCE_SCHEMA_MISMATCH")

    lifecycle = service(dataset_repository)
    raw = payload(valid_rows())
    failed = lifecycle.ingest_validate_publish(
        source_contract(), raw, source_date=SOURCE_DATE, adapter=RejectingAdapter()
    )
    recovered = lifecycle.ingest_validate_publish(
        replace(source_contract(), schema_version="fixture-v2"),
        raw,
        source_date=SOURCE_DATE,
        adapter=JsonFixtureAdapter(),
    )

    assert failed.status == "Fail"
    assert recovered.status == "Pass"
    assert recovered.acquisition_id != failed.acquisition_id
    assert dataset_repository.table_counts() == {
        "raw_objects": 1,
        "acquisitions": 2,
        "publications": 1,
    }


def test_stored_raw_acquisition_dedupe_is_scoped_to_normalization_schema(
    dataset_repository: PostgresDatasetRepository,
) -> None:
    first_contract = source_contract()
    first_contract_id = dataset_repository.register_source_contract(
        first_contract, COLLECTED_AT
    )
    stored = StoredRawObject(
        storage_backend="S3",
        object_key="raw/fixture.zip",
        object_version_id="v1",
        content_type="application/zip",
        byte_length=1,
        checksum="a" * 64,
    )
    first = dataset_repository.acquire_stored_raw(
        first_contract, first_contract_id, stored, SOURCE_DATE, None, COLLECTED_AT
    )
    quality_contract = source_contract(expected_min_rows=2)
    quality_contract_id = dataset_repository.register_source_contract(
        quality_contract, COLLECTED_AT
    )
    quality_only = dataset_repository.acquire_stored_raw(
        quality_contract,
        quality_contract_id,
        stored,
        SOURCE_DATE,
        None,
        COLLECTED_AT,
    )
    schema_contract = replace(first_contract, schema_version="fixture-v2")
    schema_contract_id = dataset_repository.register_source_contract(
        schema_contract, COLLECTED_AT
    )
    new_schema = dataset_repository.acquire_stored_raw(
        schema_contract,
        schema_contract_id,
        stored,
        SOURCE_DATE,
        None,
        COLLECTED_AT,
    )

    assert first.created is True
    assert quality_only == replace(first, created=False)
    assert new_schema.created is True
    assert new_schema.acquisition_id != first.acquisition_id


def test_semantically_equal_raw_creates_no_second_publication(
    dataset_repository: PostgresDatasetRepository,
) -> None:
    lifecycle = service(dataset_repository)
    first_raw = b'{"rows":[{"station_id":"station-1","name":"Fixture Station","latitude":37.5665,"longitude":126.978}]}'
    reordered_raw = b'{ "rows": [ { "longitude": 126.978, "latitude": 37.5665, "name": "Fixture Station", "station_id": "station-1" } ] }'

    first = lifecycle.ingest_validate_publish(
        source_contract(), first_raw, source_date=SOURCE_DATE,
        adapter=JsonFixtureAdapter(),
    )
    unchanged = lifecycle.ingest_validate_publish(
        source_contract(), reordered_raw, source_date=SOURCE_DATE,
        adapter=JsonFixtureAdapter(),
    )

    assert first.status == "Pass"
    assert unchanged.status == "NoChange"
    assert unchanged.normalized_checksum == first.normalized_checksum
    assert unchanged.publication_id is None
    assert dataset_repository.table_counts() == {
        "raw_objects": 2,
        "acquisitions": 2,
        "publications": 1,
    }


@pytest.mark.parametrize(
    ("rows", "reason_code"),
    [
        (
            [{"station_id": "missing-name", "latitude": 37.5, "longitude": 127.0}],
            "REQUIRED_FIELD_MISSING",
        ),
        (
            [
                {
                    "station_id": "bad-coordinate",
                    "name": "Bad Coordinate",
                    "latitude": 137.5,
                    "longitude": 127.0,
                }
            ],
            "INVALID_COORDINATE",
        ),
        (
            [
                {
                    "station_id": "duplicate",
                    "name": "First",
                    "latitude": 37.5,
                    "longitude": 127.0,
                },
                {
                    "station_id": "duplicate",
                    "name": "Second",
                    "latitude": 37.6,
                    "longitude": 127.1,
                },
            ],
            "DUPLICATE_UNIQUE_KEY",
        ),
    ],
)
def test_blocking_row_quality_errors_are_queryable_and_never_become_active(
    dataset_repository: PostgresDatasetRepository,
    rows: list[dict[str, object]],
    reason_code: str,
) -> None:
    result = service(dataset_repository).ingest_validate_publish(
        source_contract(), payload(rows), source_date=SOURCE_DATE,
        adapter=JsonFixtureAdapter(),
    )

    assert result.status == "Fail"
    assert result.publication_id is None
    assert dataset_repository.active_snapshot("fixture.rail-station") is None
    rejected = dataset_repository.rejected_rows(result.acquisition_id)
    assert reason_code in {row.reason_code for row in rejected}


def test_rejected_rows_below_threshold_are_quarantined_and_excluded_from_snapshot(
    dataset_repository: PostgresDatasetRepository,
) -> None:
    rows = [
        *valid_rows(1),
        *valid_rows(2),
        {
            "station_id": "invalid-coordinate",
            "name": "Invalid Coordinate",
            "latitude": 137.5,
            "longitude": 127.0,
        },
    ]

    result = service(dataset_repository).ingest_validate_publish(
        source_contract(expected_min_rows=3, maximum_rejected_ratio=0.34),
        payload(rows),
        source_date=SOURCE_DATE,
        adapter=JsonFixtureAdapter(),
    )

    assert result.status == "Pass"
    assert result.rejected_row_count == 1
    assert dataset_repository.rejected_rows(result.acquisition_id)[0].reason_code == (
        "INVALID_COORDINATE"
    )
    active = dataset_repository.active_snapshot("fixture.rail-station")
    assert active is not None
    assert {row["station_id"] for row in active.rows} == {"station-1", "station-2"}


def test_abnormal_row_count_blocks_publication_with_acquisition_issue(
    dataset_repository: PostgresDatasetRepository,
) -> None:
    result = service(dataset_repository).ingest_validate_publish(
        source_contract(expected_min_rows=2), payload(valid_rows()), source_date=SOURCE_DATE,
        adapter=JsonFixtureAdapter(),
    )

    assert result.status == "Fail"
    assert "ROW_COUNT_OUT_OF_RANGE" in result.issue_codes
    assert dataset_repository.active_snapshot("fixture.rail-station") is None


def test_same_raw_reuses_acquisition_when_only_the_source_contract_changes(
    dataset_repository: PostgresDatasetRepository,
) -> None:
    lifecycle = service(dataset_repository)
    raw = (FIXTURE_DIR / "valid.json").read_bytes()
    first = lifecycle.ingest_validate_publish(
        source_contract(), raw, source_date=SOURCE_DATE, adapter=JsonFixtureAdapter()
    )

    revalidated = lifecycle.ingest_validate_publish(
        source_contract(expected_min_rows=2), raw, source_date=SOURCE_DATE,
        adapter=JsonFixtureAdapter(),
    )

    assert first.status == "Pass"
    assert revalidated.status == "Pass"
    assert revalidated.idempotent is True
    assert revalidated.acquisition_id == first.acquisition_id
    assert dataset_repository.table_counts() == {
        "raw_objects": 1,
        "acquisitions": 1,
        "publications": 1,
    }


def test_stale_source_date_blocks_publication(
    dataset_repository: PostgresDatasetRepository,
) -> None:
    result = service(dataset_repository).ingest_validate_publish(
        source_contract(freshness_days=1),
        payload(valid_rows()),
        source_date=date(2026, 7, 14),
        adapter=JsonFixtureAdapter(),
    )

    assert result.status == "Fail"
    assert "DATASET_STALE" in result.issue_codes
    assert dataset_repository.active_snapshot("fixture.rail-station") is None


def test_observed_at_snapshot_preserves_temporal_basis_without_claiming_source_date(
    dataset_repository: PostgresDatasetRepository,
) -> None:
    observed_at = datetime(2026, 7, 16, 7, 30, tzinfo=UTC)
    observed_contract = replace(
        source_contract(),
        source_id="fixture.observed-source",
        temporal_basis="OBSERVED_AT",
    )

    result = service(dataset_repository).ingest_validate_publish(
        observed_contract,
        payload(valid_rows()),
        source_date=None,
        observed_at=observed_at,
        adapter=JsonFixtureAdapter(),
    )

    assert result.status == "Pass"
    assert result.temporal_basis == "OBSERVED_AT"
    assert result.source_date is None
    assert result.observed_at == observed_at
    assert result.dataset_version is not None
    assert result.dataset_version.startswith("20260716-")


def test_same_observed_rows_on_same_day_create_no_second_publication(
    dataset_repository: PostgresDatasetRepository,
    postgres_dsn: str,
) -> None:
    observed_contract = replace(
        source_contract(),
        source_id="fixture.observed-no-change",
        temporal_basis="OBSERVED_AT",
        schema_version="fixture-observed-v2",
    )
    lifecycle = service(dataset_repository)

    first = lifecycle.ingest_validate_publish(
        observed_contract,
        payload(valid_rows()),
        source_date=None,
        observed_at=datetime(2026, 7, 16, 1, tzinfo=UTC),
        adapter=JsonFixtureAdapter(),
    )
    unchanged = lifecycle.ingest_validate_publish(
        observed_contract,
        b'{ "rows": [{"longitude":126.978,"latitude":37.5665,"name":"Fixture Station 1","station_id":"station-1"}] }',
        source_date=None,
        observed_at=datetime(2026, 7, 16, 23, tzinfo=UTC),
        adapter=JsonFixtureAdapter(),
    )

    assert first.status == "Pass"
    assert unchanged.status == "NoChange"
    assert dataset_repository.publication_count(observed_contract.source_id) == 1

    with psycopg.connect(postgres_dsn) as connection:
        staging_count = connection.execute(
            "SELECT count(*) FROM dataset_staging_row WHERE acquisition_id = %s",
            (unchanged.acquisition_id,),
        ).fetchone()[0]
    assert staging_count == 0


def test_same_observed_rows_ignore_exact_row_observation_time(
    dataset_repository: PostgresDatasetRepository,
) -> None:
    class ObservationAdapter:
        def parse(self, raw, _contract, *, source_date):
            assert source_date is None
            return ParsedDataset(
                rows=[
                    {
                        **valid_rows()[0],
                        "observed_at": raw.decode("ascii"),
                    }
                ]
            )

    observed_contract = replace(
        source_contract(),
        source_id="fixture.observed-row-no-change",
        temporal_basis="OBSERVED_AT",
        schema_version="fixture-observed-row-v1",
    )
    lifecycle = service(dataset_repository)

    first = lifecycle.ingest_validate_publish(
        observed_contract,
        b"2026-07-16T01:00:00+00:00",
        source_date=None,
        observed_at=datetime(2026, 7, 16, 1, tzinfo=UTC),
        adapter=ObservationAdapter(),
    )
    unchanged = lifecycle.ingest_validate_publish(
        observed_contract,
        b"2026-07-16T23:00:00+00:00",
        source_date=None,
        observed_at=datetime(2026, 7, 16, 23, tzinfo=UTC),
        adapter=ObservationAdapter(),
    )

    assert first.status == "Pass"
    assert unchanged.status == "NoChange"
    assert dataset_repository.publication_count(observed_contract.source_id) == 1


def test_invalid_payload_is_preserved_before_parse_failure(
    dataset_repository: PostgresDatasetRepository,
) -> None:
    raw_store = VerifiedRawStore()
    result = service(dataset_repository, raw_store=raw_store).ingest_validate_publish(
        source_contract(), b"not-json", source_date=SOURCE_DATE,
        adapter=JsonFixtureAdapter(),
    )

    assert result.status == "Fail"
    assert "RAW_PARSE_FAILED" in result.issue_codes
    assert raw_store.objects[result.checksum] == b"not-json"


def test_first_page_failure_records_refresh_evidence_without_acquisition(
    dataset_repository: PostgresDatasetRepository,
    postgres_dsn: str,
) -> None:
    refresh_run_id = dataset_repository.start_refresh_run(
        source_id="fixture.rail-station",
        provider="Home Search fixture",
        profile="source:fixture.rail-station",
        trigger_type="MANUAL",
        started_at=COLLECTED_AT,
    )

    dataset_repository.finish_refresh_run(
        refresh_run_id=refresh_run_id,
        source_id="fixture.rail-station",
        acquisition_id=None,
        status="FAIL",
        reason_codes=("API_TRANSPORT_FAILED",),
        finished_at=COLLECTED_AT,
    )

    with psycopg.connect(postgres_dsn) as connection:
        evidence = connection.execute(
            """
            SELECT run.profile, run.trigger_type, run.status AS run_status,
                   item.acquisition_id, item.status AS item_status, item.reason_codes
            FROM dataset_refresh_run run
            JOIN dataset_refresh_run_item item USING (refresh_run_id)
            WHERE run.refresh_run_id = %s
            """,
            (refresh_run_id,),
        ).fetchone()

    assert evidence == (
        "source:fixture.rail-station",
        "MANUAL",
        "FAIL",
        None,
        "FAIL",
        ["API_TRANSPORT_FAILED"],
    )


def test_refresh_evidence_rejects_invalid_state_before_database() -> None:
    repository = PostgresDatasetRepository("postgresql://unused")

    with pytest.raises(ValueError, match="trigger type"):
        repository.start_refresh_run(
            source_id="fixture.source",
            provider="Fixture",
            profile="source:fixture.source",
            trigger_type="UNKNOWN",
            started_at=COLLECTED_AT,
        )
    with pytest.raises(ValueError, match="must not be blank"):
        repository.start_refresh_run(
            source_id=" ",
            provider="Fixture",
            profile="source:fixture.source",
            trigger_type="MANUAL",
            started_at=COLLECTED_AT,
        )
    with pytest.raises(ValueError, match="item status"):
        repository.finish_refresh_run(
            refresh_run_id=UUID(int=20),
            source_id="fixture.source",
            acquisition_id=None,
            status="RUNNING",
            reason_codes=(),
            finished_at=COLLECTED_AT,
        )


def test_runtime_role_can_read_only_the_typed_reference_view(
    dataset_repository: PostgresDatasetRepository,
    postgres_dsn: str,
) -> None:
    del dataset_repository
    with psycopg.connect(postgres_dsn) as connection:
        connection.execute("SET ROLE home_search_ai_runtime")
        assert connection.execute(
            "SELECT count(*) FROM reference_read.school_location_fact"
        ).fetchone()[0] == 0

    with psycopg.connect(postgres_dsn) as connection:
        connection.execute("SET ROLE home_search_ai_runtime")
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            connection.execute("SELECT count(*) FROM dataset_raw_object")


def test_importer_role_cannot_mutate_immutable_raw_objects(
    dataset_repository: PostgresDatasetRepository,
    postgres_dsn: str,
) -> None:
    del dataset_repository
    with psycopg.connect(postgres_dsn) as connection:
        connection.execute("SET ROLE home_search_ai_importer")
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            connection.execute("UPDATE dataset_raw_object SET byte_length = byte_length")


def test_publication_failure_keeps_previous_active_snapshot(
    dataset_repository: PostgresDatasetRepository,
    postgres_dsn: str,
) -> None:
    lifecycle = service(dataset_repository)
    first = lifecycle.ingest_validate_publish(
        source_contract(), payload(valid_rows(1)), source_date=SOURCE_DATE,
        adapter=JsonFixtureAdapter(),
    )
    with psycopg.connect(postgres_dsn) as connection:
        connection.execute(
            """
            CREATE OR REPLACE FUNCTION fixture_block_active_pointer() RETURNS trigger AS $$
            BEGIN
              RAISE EXCEPTION 'fixture publication failure';
            END;
            $$ LANGUAGE plpgsql
            """
        )
        connection.execute(
            """
            CREATE TRIGGER fixture_block_active_pointer
            BEFORE UPDATE ON dataset_active_snapshot
            FOR EACH ROW EXECUTE FUNCTION fixture_block_active_pointer()
            """
        )

    failed = lifecycle.ingest_validate_publish(
        source_contract(), payload(valid_rows(2)), source_date=SOURCE_DATE,
        adapter=JsonFixtureAdapter(),
    )

    active = dataset_repository.active_snapshot("fixture.rail-station")
    assert first.status == "Pass"
    assert failed.status == "Fail"
    assert "PUBLICATION_FAILED" in failed.issue_codes
    assert active is not None
    assert active.publication_id == first.publication_id
    assert dataset_repository.publication_count("fixture.rail-station") == 1


def test_active_pointer_can_roll_back_to_previous_publication(
    dataset_repository: PostgresDatasetRepository,
) -> None:
    lifecycle = service(dataset_repository)
    first = lifecycle.ingest_validate_publish(
        source_contract(), payload(valid_rows(1)), source_date=SOURCE_DATE,
        adapter=JsonFixtureAdapter(),
    )
    second = lifecycle.ingest_validate_publish(
        source_contract(), payload(valid_rows(2)), source_date=SOURCE_DATE,
        adapter=JsonFixtureAdapter(),
    )

    lifecycle.rollback("fixture.rail-station", first.publication_id)

    active = dataset_repository.active_snapshot("fixture.rail-station")
    assert second.status == "Pass"
    assert active is not None
    assert active.publication_id == first.publication_id
    assert active.rows[0]["station_id"] == "station-1"
    assert dataset_repository.activation_actions("fixture.rail-station") == (
        "PUBLISH",
        "PUBLISH",
        "ROLLBACK",
    )
