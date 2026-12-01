from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime

import pytest

from ai_service.property_chat.models import ComplexRecord
from ai_service.property_chat.models import FocusComplexAction
from ai_service.property_chat.fact_builders import _complex_fact
from ai_service.property_chat.engine import (
    GroundingValidationError,
    _focus_complex_actions,
    _validate_focus_action,
)
from ai_service.property_chat.answer_document import _bounded_actions


def complex_record(complex_id: int) -> ComplexRecord:
    return ComplexRecord(
        complex_id=complex_id,
        display_name=f"후보 {complex_id}",
        region_code="11440",
        region_name="마포구",
        address=f"서울 마포구 후보 {complex_id}",
        latitude=37.55,
        longitude=126.95,
        marker_safe=True,
        data_updated_at=datetime(2026, 7, 31, tzinfo=UTC),
        parcel_id=8015,
    )


def test_focus_complex_action_requires_marker_safe_fact_identity_and_korea_bounds() -> None:
    fact = _complex_fact(complex_record(7756))
    action = FocusComplexAction(
        label="후보 7756 지도에서 보기",
        parcel_id=8015,
        complex_id=7756,
        latitude=37.55,
        longitude=126.95,
        auto_run=True,
        fact_ids=(fact.fact_id,),
    )

    _validate_focus_action(action, fact)
    assert action.to_public_dict("request-1") == {
        "type": "focusComplex", "version": 1,
        "actionId": "action-request-1-focus-complex-7756",
        "label": "후보 7756 지도에서 보기", "parcelId": 8015,
        "complexId": 7756, "center": {"lat": 37.55, "lng": 126.95},
        "level": 4, "openDetail": True, "autoRun": True,
        "factIds": ["property-complex-7756"],
    }
    with pytest.raises(ValueError, match="invalid"):
        FocusComplexAction(
            label="잘못된 좌표", parcel_id=8015, complex_id=7756,
            latitude=32.9, longitude=126.95, auto_run=False,
            fact_ids=(fact.fact_id,),
        )
    with pytest.raises(GroundingValidationError):
        _validate_focus_action(
            FocusComplexAction(
                label="불일치", parcel_id=8015, complex_id=7753,
                latitude=37.55, longitude=126.95, auto_run=False,
                fact_ids=(fact.fact_id,),
            ),
            fact,
        )


def test_marker_unsafe_exact_complex_does_not_create_focus_action() -> None:
    primary = replace(complex_record(7756), marker_safe=False)

    actions = _focus_complex_actions(primary)

    assert actions == ()


def test_action_bounds_keep_six_focus_four_nearby_and_one_auto_run() -> None:
    focus = [{
        "type": "focusComplex", "version": 1,
        "actionId": f"focus-{index}", "label": "지도에서 보기",
        "parcelId": 8000 + index, "complexId": 7000 + index,
        "center": {"lat": 37.5, "lng": 127.0}, "level": 4,
        "openDetail": True, "autoRun": index in {0, 1},
        "factIds": [f"property-complex-{7000 + index}"],
    } for index in range(8)]
    nearby = [{
        "type": "showNearbyCategory", "version": 1,
        "actionId": f"nearby-{index}", "label": "병원 보기",
        "category": "HOSPITAL", "center": {"lat": 37.5, "lng": 127.0},
        "level": 4, "factIds": ["property-complex-7000"],
    } for index in range(6)]

    bounded = _bounded_actions((*focus, *nearby))

    assert len(bounded) == 10
    assert sum(item["type"] == "focusComplex" for item in bounded) == 6
    assert sum(item["type"] == "showNearbyCategory" for item in bounded) == 4
    assert sum(item.get("autoRun") is True for item in bounded) == 1
