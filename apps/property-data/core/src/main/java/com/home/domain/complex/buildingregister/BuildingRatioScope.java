package com.home.domain.complex.buildingregister;

public enum BuildingRatioScope {
    UNIQUE_ROOT,
    STANDALONE_TITLE,
    SHARED_RECAP;

    public boolean projectable() {
        return this != SHARED_RECAP;
    }
}
