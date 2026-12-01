package com.home.domain.complex.buildingprofile;

public enum BuildingProfileQualityTier {
    PROMOTE_CANDIDATE(true),
    RETAIN_PROFILE(true),
    RAW_ONLY(false),
    REJECT_FOR_PROJECTION(true);

    private final boolean retainsTypedValue;

    BuildingProfileQualityTier(boolean retainsTypedValue) {
        this.retainsTypedValue = retainsTypedValue;
    }

    public boolean retainsTypedValue() {
        return retainsTypedValue;
    }
}
