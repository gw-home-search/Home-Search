package com.home.domain.complex.buildingprofile;

public enum BuildingProfilePublicationStatus {
    PREPARING,
    VALIDATED,
    PUBLISHED,
    SUPERSEDED,
    FAILED;

    public boolean canValidate() {
        return this == PREPARING;
    }

    public boolean canPublish() {
        return this == VALIDATED;
    }

    public boolean canSupersede() {
        return this == PUBLISHED;
    }

    public boolean isTerminalFailure() {
        return this == FAILED;
    }
}
