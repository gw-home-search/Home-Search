package com.home.domain.complex.buildingprofile;

public enum BuildingProfileAssignmentStatus {
    RESOLVED(true, true),
    SHARED_SCOPE(true, false),
    INCOMPLETE_HIERARCHY(true, false),
    SOURCE_CONFLICT(true, false),
    AMBIGUOUS_GENERATION(true, false),
    ORPHAN(true, false),
    SOURCE_MISSING(false, false);

    private final boolean retainsEvidence;
    private final boolean projectable;

    BuildingProfileAssignmentStatus(boolean retainsEvidence, boolean projectable) {
        this.retainsEvidence = retainsEvidence;
        this.projectable = projectable;
    }

    public boolean retainsEvidence() {
        return retainsEvidence;
    }

    public boolean projectable() {
        return projectable;
    }
}
