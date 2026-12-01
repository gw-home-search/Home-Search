package com.home.domain.complex.buildingregister;

import java.math.BigDecimal;

public enum BuildingRatioField {
    BUILDING_COVERAGE_RATIO,
    FLOOR_AREA_RATIO;

    BigDecimal directRatio(BuildingRegisterRecord record) {
        return this == BUILDING_COVERAGE_RATIO ? record.bcRat() : record.vlRat();
    }

    BigDecimal numerator(BuildingRegisterRecord record) {
        return this == BUILDING_COVERAGE_RATIO ? record.archArea() : record.vlRatEstmTotArea();
    }
}
