from __future__ import annotations

from datetime import date
from decimal import Decimal

from .academy_locations import AcademyLocation, AcademyLocationSearchResult, RegistryExactMatch
from .academy_registry import AcademyRegistrySummary
from .childcare_centers import ChildcareCenter, ChildcareSearchResult
from .models import (
    ComplexRecord, EvidenceFact, FactClaim, MonthlyTrendRecord, QueryPlan,
    SchoolRecord, SchoolSearchResult, SchoolSnapshot, TradeRecord,
)
from .public_identifiers import public_identifier_token
from .rail_stations import RailStation, RailStationSearchResult
from .reference_facilities import FacilityFact, FacilitySearchResult


def _complex_fact(record: ComplexRecord) -> EvidenceFact:
    claims = [
        FactClaim(str(record.complex_id), "COMPLEX_ID"),
        FactClaim(record.display_name, "TEXT"),
    ]
    for value in (record.region_code, record.region_name, record.address):
        if value:
            claims.append(FactClaim(value, "TEXT"))
    payload: dict[str, object] = {
        "complexId": record.complex_id,
        "displayName": record.display_name,
        "regionCode": record.region_code,
        "regionName": record.region_name,
        "address": record.address,
        "markerSafe": record.marker_safe,
    }
    if record.parcel_id is not None:
        claims.append(FactClaim(str(record.parcel_id), "PARCEL_ID"))
        payload["parcelId"] = record.parcel_id
    if record.unit_count is not None:
        claims.append(FactClaim(str(record.unit_count), "HOUSEHOLD_COUNT"))
        payload["unitCount"] = record.unit_count
    if record.use_date is not None:
        claims.append(FactClaim(record.use_date.isoformat(), "DATE"))
        payload["useDate"] = record.use_date.isoformat()
    claims.append(FactClaim(str(record.marker_safe).lower(), "BOOLEAN"))
    if record.marker_safe and record.latitude is not None and record.longitude is not None:
        claims.extend(
            [
                FactClaim(_number(record.latitude), "DEGREES_LATITUDE"),
                FactClaim(_number(record.longitude), "DEGREES_LONGITUDE"),
            ]
        )
        payload["latitude"] = record.latitude
        payload["longitude"] = record.longitude
    return EvidenceFact(
        fact_id=f"property-complex-{record.complex_id}",
        claims=tuple(claims),
        data_as_of=record.data_updated_at.date(),
        payload=payload,
        source_name="Home Search 단지 정보",
    )


def _trade_fact(record: TradeRecord, data_as_of: date) -> EvidenceFact:
    claims = (
        FactClaim(record.deal_date.isoformat(), "DATE"),
        FactClaim(str(record.deal_amount_ten_thousand_krw), "10_000_KRW"),
        FactClaim(
            _korean_krw_display(record.deal_amount_ten_thousand_krw),
            "KOREAN_KRW_DISPLAY",
        ),
        FactClaim(_number(record.exclusive_area_square_meters), "SQUARE_METERS"),
        *(() if record.floor is None else (FactClaim(str(record.floor), "FLOOR"),)),
    )
    return EvidenceFact(
        fact_id=f"property-trade-{record.trade_id}",
        claims=claims,
        data_as_of=data_as_of,
        payload={
            "tradeId": record.trade_id,
            "complexId": record.complex_id,
            "dealDate": record.deal_date.isoformat(),
            "dealAmountTenThousandKrw": record.deal_amount_ten_thousand_krw,
            "exclusiveAreaSquareMeters": record.exclusive_area_square_meters,
            "floor": record.floor,
        },
    )


def _trend_fact(record: MonthlyTrendRecord, data_as_of: date) -> EvidenceFact:
    return EvidenceFact(
        fact_id=f"property-trend-{record.complex_id}-{record.month:%Y-%m}",
        claims=(
            FactClaim(record.month.strftime("%Y-%m"), "MONTH"),
            FactClaim(str(record.average_amount_ten_thousand_krw), "10_000_KRW"),
            FactClaim(
                _korean_krw_display(record.average_amount_ten_thousand_krw),
                "KOREAN_KRW_AVERAGE_DISPLAY",
            ),
            FactClaim(str(record.trade_count), "COUNT"),
            FactClaim(str(record.minimum_amount_ten_thousand_krw), "10_000_KRW_MIN"),
            FactClaim(
                _korean_krw_display(record.minimum_amount_ten_thousand_krw),
                "KOREAN_KRW_MIN_DISPLAY",
            ),
            FactClaim(str(record.maximum_amount_ten_thousand_krw), "10_000_KRW_MAX"),
            FactClaim(
                _korean_krw_display(record.maximum_amount_ten_thousand_krw),
                "KOREAN_KRW_MAX_DISPLAY",
            ),
        ),
        data_as_of=data_as_of,
        payload={
            "complexId": record.complex_id,
            "month": record.month.strftime("%Y-%m"),
            "averageAmountTenThousandKrw": record.average_amount_ten_thousand_krw,
            "tradeCount": record.trade_count,
            "minimumAmountTenThousandKrw": record.minimum_amount_ten_thousand_krw,
            "maximumAmountTenThousandKrw": record.maximum_amount_ten_thousand_krw,
        },
    )


def _school_fact(record: SchoolRecord, snapshot: SchoolSnapshot) -> EvidenceFact:
    level_display = {
        "ELEMENTARY": "초등학교",
        "MIDDLE": "중학교",
        "HIGH": "고등학교",
    }[record.school_level]
    address = record.road_address or record.lot_address
    claims = [
        FactClaim(record.school_id, "SCHOOL_ID"),
        FactClaim(record.school_name, "TEXT"),
        FactClaim(record.school_level, "SCHOOL_LEVEL"),
        FactClaim(level_display, "SCHOOL_LEVEL_DISPLAY"),
        FactClaim(record.operating_status, "OPERATING_STATUS"),
        FactClaim(str(record.distance_meters), "METERS"),
    ]
    if address:
        claims.append(FactClaim(address, "TEXT"))
    return EvidenceFact(
        fact_id=f"school-location-{record.school_id}",
        claims=tuple(claims),
        data_as_of=snapshot.source_date,
        payload={
            "schoolId": record.school_id,
            "schoolName": record.school_name,
            "schoolLevel": record.school_level,
            "operatingStatus": record.operating_status,
            "distanceMeters": record.distance_meters,
            "address": address,
            "datasetVersion": snapshot.dataset_version,
            "dataAsOf": snapshot.source_date.isoformat(),
        },
        source_id="edu.school-location",
        source_name="전국초중등학교위치표준데이터",
        source_url="https://www.data.go.kr/data/15021148/standard.do",
        evidence_grade="A",
        dataset_version_value=snapshot.dataset_version,
    )


def _school_scope_fact(
    plan: QueryPlan,
    complex_record: ComplexRecord,
    result: SchoolSearchResult,
    snapshot: SchoolSnapshot,
) -> EvidenceFact:
    school_levels = ",".join(plan.school_levels)
    return EvidenceFact(
        fact_id=f"school-location-scope-{complex_record.complex_id}-{plan.radius_meters}",
        claims=(
            FactClaim(str(complex_record.complex_id), "COMPLEX_ID"),
            FactClaim(str(plan.radius_meters), "RADIUS_METERS"),
            FactClaim(school_levels, "SCHOOL_LEVELS"),
            FactClaim(str(result.matched_count), "COUNT"),
            FactClaim(str(result.returned_count), "RETURNED_COUNT"),
            FactClaim(str(result.has_more).lower(), "BOOLEAN"),
        ),
        data_as_of=snapshot.source_date,
        payload={
            "complexId": complex_record.complex_id,
            "radiusMeters": plan.radius_meters,
            "schoolLevels": list(plan.school_levels),
            "matchedCount": result.matched_count,
            "returnedCount": result.returned_count,
            "hasMore": result.has_more,
        },
        source_id="edu.school-location",
        source_name="전국초중등학교위치표준데이터",
        source_url="https://www.data.go.kr/data/15021148/standard.do",
        evidence_grade="A",
        dataset_version_value=snapshot.dataset_version,
    )


def _academy_registry_fact(summary: AcademyRegistrySummary) -> EvidenceFact:
    observed_date = summary.observed_at.date()
    return EvidenceFact(
        fact_id=(
            f"academy-registry-{summary.education_office_code}-"
            f"{summary.district_name}"
        ),
        claims=(
            FactClaim(summary.education_office_code, "EDUCATION_OFFICE_CODE"),
            FactClaim(summary.education_office_name, "EDUCATION_OFFICE"),
            FactClaim(summary.district_name, "DISTRICT"),
            FactClaim(str(summary.total_count), "COUNT"),
            FactClaim(str(summary.open_count), "OPEN_COUNT"),
            FactClaim(observed_date.isoformat(), "DATE"),
        ),
        data_as_of=observed_date,
        payload={
            "educationOfficeCode": summary.education_office_code,
            "educationOfficeName": summary.education_office_name,
            "districtName": summary.district_name,
            "registeredCount": summary.total_count,
            "openCount": summary.open_count,
            "observedDate": observed_date.isoformat(),
            "datasetVersion": summary.dataset_version,
        },
        source_id="edu.academy-registry",
        source_name="전국학원및교습소표준데이터",
        source_url="https://www.data.go.kr/data/15096277/standard.do",
        evidence_grade="A",
        dataset_version_value=summary.dataset_version,
    )


def _academy_location_fact(location: AcademyLocation) -> EvidenceFact:
    claims = [
        FactClaim(location.store_id, "FACILITY_ID"),
        FactClaim(location.name, "TEXT"),
        FactClaim(location.small_category_code, "FACILITY_SUBTYPE"),
        FactClaim(location.status, "OPERATING_STATUS"),
        FactClaim(str(location.distance_meters), "METERS"),
        FactClaim(location.observed_at.date().isoformat(), "DATE"),
    ]
    if location.address:
        claims.append(FactClaim(location.address, "TEXT"))
    return EvidenceFact(
        fact_id=f"sbiz-academy-location-{location.store_id}",
        claims=tuple(claims),
        data_as_of=location.observed_at.date(),
        payload={
            "facilityId": location.store_id,
            "facilityName": location.name,
            "smallCategoryCode": location.small_category_code,
            "operatingStatus": location.status,
            "distanceMeters": location.distance_meters,
            "address": location.address,
            "observedDate": location.observed_at.date().isoformat(),
            "registryMatch": (
                "EXACT" if location.registry_match is not None else "UNMATCHED"
            ),
            "datasetVersion": location.dataset_version,
        },
        source_id="place.sbiz-academy",
        source_name="상가(상권)정보 API 교육업종",
        source_url="https://www.data.go.kr/data/15012005/openapi.do",
        evidence_grade="B",
        dataset_version_value=location.dataset_version,
    )


def _academy_exact_match_fact(
    location: AcademyLocation, match: RegistryExactMatch
) -> EvidenceFact:
    return EvidenceFact(
        fact_id=(
            "academy-registry-exact-"
            f"{public_identifier_token(match.registry_fact_id)}"
        ),
        claims=(
            FactClaim(match.registry_fact_id, "REGISTRY_FACT_ID"),
            FactClaim(match.academy_name, "TEXT"),
            FactClaim(match.status, "REGISTRY_STATUS"),
            FactClaim("EXACT", "MATCH_TYPE"),
        ),
        data_as_of=match.observed_at.date(),
        payload={
            "facilityId": location.store_id,
            "registryFactId": match.registry_fact_id,
            "academyName": match.academy_name,
            "registryStatus": match.status,
            "matchType": "EXACT",
            "datasetVersion": match.dataset_version,
        },
        source_id="edu.academy-registry",
        source_name="전국학원및교습소표준데이터",
        source_url="https://www.data.go.kr/data/15096277/standard.do",
        evidence_grade="A",
        dataset_version_value=match.dataset_version,
    )


def _academy_lookup_scope_fact(
    plan: QueryPlan,
    complex_record: ComplexRecord,
    result: AcademyLocationSearchResult,
) -> EvidenceFact:
    return EvidenceFact(
        fact_id=f"sbiz-academy-scope-{complex_record.complex_id}-{plan.radius_meters}",
        claims=(
            FactClaim(str(plan.radius_meters), "RADIUS_METERS"),
            FactClaim(str(result.matched_count), "COUNT"),
            FactClaim(str(result.returned_count), "RETURNED_COUNT"),
            FactClaim(str(result.has_more).lower(), "BOOLEAN"),
            FactClaim(str(result.verified_zero).lower(), "VERIFIED_ZERO"),
            FactClaim(_number(result.coordinate_coverage), "COVERAGE_RATIO"),
        ),
        data_as_of=result.observed_at.date(),
        payload={
            "complexId": complex_record.complex_id,
            "radiusMeters": plan.radius_meters,
            "matchedCount": result.matched_count,
            "returnedCount": result.returned_count,
            "hasMore": result.has_more,
            "verifiedZero": result.verified_zero,
            "coordinateCoverage": result.coordinate_coverage,
        },
        source_id="place.sbiz-academy",
        source_name="상가(상권)정보 API 교육업종",
        source_url="https://www.data.go.kr/data/15012005/openapi.do",
        evidence_grade="B",
        dataset_version_value=result.dataset_version,
    )


def _retail_fact(record: FacilityFact) -> EvidenceFact:
    data_as_of = (
        record.data_as_of.date()
        if hasattr(record.data_as_of, "date") and not isinstance(record.data_as_of, date)
        else record.data_as_of
    )
    claims = [
        FactClaim(record.fact_id, "FACILITY_ID"),
        FactClaim(record.name, "TEXT"),
        FactClaim(record.category, "FACILITY_CATEGORY"),
        FactClaim(record.status, "OPERATING_STATUS"),
        FactClaim(str(record.distance_meters), "METERS"),
    ]
    if record.subcategory:
        claims.append(FactClaim(record.subcategory, "FACILITY_SUBTYPE"))
    if record.address:
        claims.append(FactClaim(record.address, "TEXT"))
    return EvidenceFact(
        fact_id=f"reference-retail-{record.fact_id}",
        claims=tuple(claims),
        data_as_of=data_as_of,  # type: ignore[arg-type]
        payload={
            "factId": record.fact_id,
            "facilityId": record.fact_id,
            "facilityName": record.name,
            "category": record.category,
            "subcategory": record.subcategory,
            "operatingStatus": record.status,
            "distanceMeters": record.distance_meters,
            "address": record.address,
            "datasetVersion": record.dataset_version,
            "dataAsOf": data_as_of.isoformat(),
        },
        source_id="retail.large-store",
        source_name="전국대규모및준대규모점포표준데이터",
        source_url="https://www.data.go.kr/data/15045013/fileData.do",
        evidence_grade="A",
        dataset_version_value=record.dataset_version,
    )


def _retail_scope_fact(
    plan: QueryPlan,
    complex_record: ComplexRecord,
    result: FacilitySearchResult,
) -> EvidenceFact:
    assert plan.radius_meters is not None
    data_as_of = (
        result.data_as_of.date()
        if hasattr(result.data_as_of, "date") and not isinstance(result.data_as_of, date)
        else result.data_as_of
    )
    subtypes = ",".join(plan.facility_subtypes)
    claims = [
        FactClaim(str(complex_record.complex_id), "COMPLEX_ID"),
        FactClaim(str(plan.radius_meters), "RADIUS_METERS"),
        FactClaim(subtypes or "ALL", "FACILITY_SUBTYPES"),
        FactClaim(str(result.matched_count), "COUNT"),
        FactClaim(str(result.returned_count), "RETURNED_COUNT"),
        FactClaim(str(result.has_more).lower(), "BOOLEAN"),
        FactClaim(str(result.verified_zero).lower(), "VERIFIED_ZERO"),
    ]
    if result.coordinate_coverage is not None:
        claims.append(FactClaim(_number(result.coordinate_coverage), "COORDINATE_COVERAGE"))
    return EvidenceFact(
        fact_id=f"reference-retail-scope-{complex_record.complex_id}-{plan.radius_meters}",
        claims=tuple(claims),
        data_as_of=data_as_of,  # type: ignore[arg-type]
        payload={
            "complexId": complex_record.complex_id,
            "radiusMeters": plan.radius_meters,
            "requestedSubtypes": list(plan.facility_subtypes),
            "matchedCount": result.matched_count,
            "returnedCount": result.returned_count,
            "hasMore": result.has_more,
            "verifiedZero": result.verified_zero,
            "coordinateCoverage": result.coordinate_coverage,
        },
        source_id="retail.large-store",
        source_name="전국대규모및준대규모점포표준데이터",
        source_url="https://www.data.go.kr/data/15045013/fileData.do",
        evidence_grade="A",
        dataset_version_value=result.dataset_version,
    )


def _rail_station_fact(
    station: RailStation, result: RailStationSearchResult
) -> EvidenceFact:
    lines = ",".join(station.lines)
    return EvidenceFact(
        fact_id=f"rail-station-{public_identifier_token(station.occurrence_ids[0])}",
        claims=(
            FactClaim(station.station_name, "TEXT"),
            FactClaim(lines, "RAIL_LINES"),
            *(FactClaim(line, "RAIL_LINE") for line in station.lines),
            FactClaim(str(station.distance_meters), "METERS"),
            FactClaim(str(len(station.occurrence_ids)), "OCCURRENCE_COUNT"),
            FactClaim(result.source_date.isoformat(), "DATE"),
        ),
        data_as_of=result.source_date,
        payload={
            "stationName": station.station_name,
            "lines": list(station.lines),
            "occurrenceIds": list(station.occurrence_ids),
            "distanceMeters": station.distance_meters,
            "observedDate": result.source_date.isoformat(),
            "datasetVersion": result.dataset_version,
        },
        source_id="transport.rail-station",
        source_name="전국도시철도역사정보표준데이터",
        source_url="https://www.data.go.kr/data/15013205/standard.do",
        evidence_grade="A",
        dataset_version_value=result.dataset_version,
    )


def _rail_scope_fact(
    plan: QueryPlan,
    complex_record: ComplexRecord,
    result: RailStationSearchResult,
) -> EvidenceFact:
    assert plan.radius_meters is not None
    return EvidenceFact(
        fact_id=f"rail-scope-{complex_record.complex_id}-{plan.radius_meters}",
        claims=(
            FactClaim(str(plan.radius_meters), "RADIUS_METERS"),
            FactClaim(str(len(result.stations)), "COUNT"),
            FactClaim(str(result.occurrence_count), "OCCURRENCE_COUNT"),
            FactClaim(_number(result.coordinate_coverage), "COORDINATE_COVERAGE"),
        ),
        data_as_of=result.source_date,
        payload={
            "complexId": complex_record.complex_id,
            "radiusMeters": plan.radius_meters,
            "stationCount": len(result.stations),
            "occurrenceCount": result.occurrence_count,
            "coordinateCoverage": result.coordinate_coverage,
        },
        source_id="transport.rail-station",
        source_name="전국도시철도역사정보표준데이터",
        source_url="https://www.data.go.kr/data/15013205/standard.do",
        evidence_grade="A",
        dataset_version_value=result.dataset_version,
    )


def _childcare_fact(center: ChildcareCenter) -> EvidenceFact:
    return EvidenceFact(
        fact_id=f"childcare-center-{center.center_id}",
        claims=(
            FactClaim(center.center_id, "FACILITY_ID"),
            FactClaim(center.center_name, "TEXT"),
            FactClaim(center.center_type, "CHILDCARE_TYPE"),
            FactClaim(str(center.capacity), "CAPACITY_PERSONS"),
            FactClaim(str(center.distance_meters), "METERS"),
            FactClaim(center.reference_date.isoformat(), "DATE"),
        ),
        data_as_of=center.reference_date,
        payload={
            "centerId": center.center_id,
            "centerName": center.center_name,
            "centerType": center.center_type,
            "capacity": center.capacity,
            "distanceMeters": center.distance_meters,
            "referenceDate": center.reference_date.isoformat(),
            "datasetVersion": center.dataset_version,
        },
        source_id="childcare.center",
        source_name="어린이집별 기본정보 조회",
        source_url="https://www.data.go.kr/data/15013108/standard.do",
        evidence_grade="A",
        dataset_version_value=center.dataset_version,
    )


def _childcare_scope_fact(
    plan: QueryPlan,
    complex_record: ComplexRecord,
    result: ChildcareSearchResult,
) -> EvidenceFact:
    assert plan.radius_meters is not None
    assert result.coordinate_coverage is not None
    return EvidenceFact(
        fact_id=f"childcare-scope-{complex_record.complex_id}-{plan.radius_meters}",
        claims=(
            FactClaim(str(plan.radius_meters), "RADIUS_METERS"),
            FactClaim(str(result.matched_count), "COUNT"),
            FactClaim(str(result.returned_count), "RETURNED_COUNT"),
            FactClaim(str(result.has_more).lower(), "BOOLEAN"),
            FactClaim(str(result.verified_zero).lower(), "VERIFIED_ZERO"),
            FactClaim(_number(result.coordinate_coverage), "COORDINATE_COVERAGE"),
        ),
        data_as_of=result.observed_at.date(),
        payload={
            "complexId": complex_record.complex_id,
            "radiusMeters": plan.radius_meters,
            "matchedCount": result.matched_count,
            "returnedCount": result.returned_count,
            "hasMore": result.has_more,
            "verifiedZero": result.verified_zero,
            "coordinateCoverage": result.coordinate_coverage,
            "observedAt": result.observed_at.isoformat(),
        },
        source_id="childcare.center",
        source_name="어린이집별 기본정보 조회",
        source_url="https://www.data.go.kr/data/15013108/standard.do",
        evidence_grade="A",
        dataset_version_value=result.dataset_version,
    )


def _number(value: int | float) -> str:
    return format(Decimal(str(value)).normalize(), "f")


def _korean_krw_display(amount_ten_thousand_krw: int) -> str:
    eok, man_won = divmod(amount_ten_thousand_krw, 10_000)
    if eok and man_won:
        return f"{eok:,}억 {man_won:,}만원"
    if eok:
        return f"{eok:,}억원"
    return f"{man_won:,}만원"
