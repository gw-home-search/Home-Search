package com.home.domain.complex.buildingregister;

public enum BuildingRegisterRawPageStatus {
    RECEIVED,
    PARSED,
    EMPTY,
    PROVIDER_FAILED,
    PARSE_FAILED,
    OVERSIZED;

    public boolean isFinalized() {
        return this != RECEIVED;
    }

    public boolean canTransitionTo(BuildingRegisterRawPageStatus next) {
        if (next == null || next == RECEIVED) {
            return false;
        }
        if (this == RECEIVED) {
            return true;
        }
        return this == PARSE_FAILED && (next == PARSED || next == EMPTY || next == PARSE_FAILED);
    }
}
