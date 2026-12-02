from __future__ import annotations

from dataclasses import replace

import pytest

from ai_service.datasets import reference_refresh
from ai_service.datasets.reference_refresh import run
from ai_service.datasets.models import IngestReport
from tests.datasets.test_school_location_ingest import _result


def test_pending_source_fails_configuration_before_collector(monkeypatch, capsys) -> None:
    class Catalog:
        source_ids = ("retail.large-store",)

        def approved(self, _source_id):
            raise reference_refresh.LicenseNotApprovedError("license pending")

    monkeypatch.setattr(reference_refresh, "load_reference_source_catalog", lambda _path: Catalog())
    called = False

    def refresh(_environment):
        nonlocal called
        called = True
        raise AssertionError

    exit_code = run(
        ["--source", "retail.large-store"], {},
        refreshers={"retail.large-store": refresh},
    )

    output = capsys.readouterr().out
    assert exit_code == 2
    assert called is False
    assert "sourceId: retail.large-store" in output
    assert "reasonCodes: CONFIGURATION_INVALID" in output


def test_school_source_uses_wrapper_and_prints_bounded_report(capsys) -> None:
    exit_code = run(
        ["--source", "edu.school-location"],
        {},
        refreshers={"edu.school-location": lambda _environment: IngestReport(
            result=_result(), page_count=17, raw_row_count=17
        )},
    )

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "상태: Pass" in output
    assert "temporalBasis: SOURCE_DATE" in output
    assert "dataAsOf: 2026-03-20" in output
    assert "nonSpatialRowCount: \n" in output
    assert "coordinateCoverage: \n" in output
    assert "coordinateCoverage: 1.0" not in output


def test_priority_family_continues_after_each_unready_source(capsys) -> None:
    exit_code = run(
        ["--family", "priority"],
        {},
        refreshers={"edu.school-location": lambda _environment: IngestReport(
            result=_result(), page_count=17, raw_row_count=17
        )},
    )

    output = capsys.readouterr().out
    assert exit_code == 2
    assert [line for line in output.splitlines() if line.startswith("sourceId:")] == [
        "sourceId: edu.school-location",
        "sourceId: edu.academy-registry",
        "sourceId: place.sbiz-academy",
        "sourceId: retail.large-store",
        "sourceId: transport.rail-station",
    ]


@pytest.mark.parametrize(
    ("source_id", "source_environment"),
    [
        ("edu.school-location", {"HOME_AI_DATA_GO_KR_SERVICE_KEY": "data-key"}),
        ("edu.academy-registry", {"HOME_AI_NEIS_SERVICE_KEY": "neis-key"}),
        ("place.sbiz-academy", {"HOME_AI_DATA_GO_KR_SERVICE_KEY": "data-key"}),
        ("retail.large-store", {}),
        ("transport.rail-station", {}),
        ("childcare.center", {
            "HOME_AI_CHILDCARE_SERVICE_KEY": "childcare-key",
            "HOME_AI_CHILDCARE_REGION_CODES": "11680,11710",
        }),
    ],
)
def test_refresher_receives_only_its_environment(source_id, source_environment, monkeypatch) -> None:
    class Catalog:
        source_ids = (source_id,)

        def approved(self, _source_id):
            return object()

    monkeypatch.setattr(reference_refresh, "load_reference_source_catalog", lambda _path: Catalog())
    received = {}

    def refresh(environment):
        received.update(environment)
        return IngestReport(result=replace(_result(), source_id=source_id), page_count=17, raw_row_count=17)

    exit_code = run(
        ["--source", source_id],
        {
            "HOME_AI_DATA_GO_KR_SERVICE_KEY": "data-key",
            "HOME_AI_NEIS_SERVICE_KEY": "neis-key",
            "HOME_AI_CHILDCARE_SERVICE_KEY": "childcare-key",
            "HOME_AI_CHILDCARE_REGION_CODES": "11680,11710",
            "UNRELATED_SECRET": "must-not-leak",
            "HOME_AI_IMPORTER_DSN": "dsn",
        },
        refreshers={source_id: refresh},
    )

    assert exit_code == 0
    assert received == {"HOME_AI_IMPORTER_DSN": "dsn", **source_environment}


def test_monthly_profile_keeps_unimplemented_catalog_sources_and_continues(monkeypatch, capsys) -> None:
    class Catalog:
        source_ids = ("not-implemented", "edu.school-location")

        def approved(self, _source_id):
            return object()

    monkeypatch.setattr(reference_refresh, "load_reference_source_catalog", lambda _path: Catalog())
    exit_code = run(
        ["--profile", "monthly"], {},
        refreshers={"edu.school-location": lambda _environment: IngestReport(_result(), 1, 17)},
    )

    assert exit_code == 2
    output = capsys.readouterr().out
    assert [line for line in output.splitlines() if line.startswith("sourceId:")] == [
        "sourceId: not-implemented", "sourceId: edu.school-location",
    ]
    assert "reasonCodes: CONFIGURATION_INVALID" in output
    assert "상태: Pass" in output


def test_approved_neis_source_uses_static_override_and_only_neis_secret(monkeypatch, capsys) -> None:
    class Catalog:
        source_ids = ("edu.academy-registry",)

        def approved(self, source_id):
            assert source_id == "edu.academy-registry"
            return object()

    monkeypatch.setattr(reference_refresh, "load_reference_source_catalog", lambda _path: Catalog())
    received = {}

    def refresh(environment):
        received.update(environment)
        return IngestReport(
            result=replace(
                _result(), source_id="edu.academy-registry", source_date=None,
                observed_at=_result().collected_at, temporal_basis="OBSERVED_AT",
            ),
            page_count=17, raw_row_count=17,
        )

    exit_code = run(
        ["--source", "edu.academy-registry"],
        {
            "HOME_AI_NEIS_SERVICE_KEY": "neis-key",
            "HOME_AI_DATA_GO_KR_SERVICE_KEY": "must-not-leak",
            "HOME_AI_IMPORTER_DSN": "dsn",
        },
        refreshers={"edu.academy-registry": refresh},
    )

    assert exit_code == 0
    assert received == {
        "HOME_AI_NEIS_SERVICE_KEY": "neis-key", "HOME_AI_IMPORTER_DSN": "dsn"
    }
    assert "sourceId: edu.academy-registry" in capsys.readouterr().out


def test_approved_source_runtime_failure_is_safe_and_non_configuration(monkeypatch, capsys) -> None:
    class Catalog:
        source_ids = ("retail.large-store",)

        def approved(self, _source_id):
            return object()

    monkeypatch.setattr(reference_refresh, "load_reference_source_catalog", lambda _path: Catalog())
    exit_code = run(
        ["--source", "retail.large-store"], {},
        refreshers={
            "retail.large-store": lambda _environment: (_ for _ in ()).throw(
                RuntimeError("provider secret body")
            )
        },
    )
    assert exit_code == 1
    output = capsys.readouterr().out
    assert "reasonCodes: REFRESH_FAILED" in output
    assert "provider secret body" not in output
