package com.home.domain.complex.buildingprofile;

public enum BuildingProfileTargetScope {
    VALIDATION_SAMPLE,
    NATIONWIDE_STAGING;

    public boolean isValidationSample() {
        return this == VALIDATION_SAMPLE;
    }
}
