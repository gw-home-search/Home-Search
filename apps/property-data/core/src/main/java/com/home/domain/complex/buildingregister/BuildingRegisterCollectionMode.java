package com.home.domain.complex.buildingregister;

public enum BuildingRegisterCollectionMode {
    MISSING,
    RETRY;

    public String storedValue() {
        return name().toLowerCase(java.util.Locale.ROOT);
    }
}
