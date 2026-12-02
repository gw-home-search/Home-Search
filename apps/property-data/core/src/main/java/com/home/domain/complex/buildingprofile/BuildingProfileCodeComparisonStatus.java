package com.home.domain.complex.buildingprofile;

public enum BuildingProfileCodeComparisonStatus {
    CODE_TRANSITION_EQUIVALENT,
    OLD_ONLY_SUCCESS,
    NEW_ONLY_SUCCESS,
    BOTH_DIFFERENT,
    BOTH_EMPTY,
    NOT_COMPARABLE_PROVIDER_FAILURE;
}
