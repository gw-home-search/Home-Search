package com.home.domain.map;

public enum MapMarkerGenerationStatus {
    BUILDING,
    VALIDATED,
    ACTIVE,
    RETIRED,
    FAILED;

    public boolean canActivate() {
        return this == VALIDATED || this == RETIRED;
    }

    public boolean canFail() {
        return this == BUILDING || this == VALIDATED;
    }

    public String storedValue() {
        return name();
    }
}
