package com.home.domain.complex.buildingprofile;

public enum BuildingProfileValueState {
    ABSENT,
    NULL,
    BLANK,
    ZERO,
    POSITIVE,
    VALID,
    INVALID;

    public boolean hasTypedValue() {
        return this == ZERO || this == POSITIVE || this == VALID;
    }
}
