package com.home.domain.ingest.run;

public enum RtmsMonthlyRefreshRunStatus {
    COMPLETED("COMPLETED", false),
    PARTIAL("PARTIAL", true),
    FAILED("FAILED", true);

    private final String storedValue;
    private final boolean failure;

    RtmsMonthlyRefreshRunStatus(String storedValue, boolean failure) {
        this.storedValue = storedValue;
        this.failure = failure;
    }

    public String storedValue() {
        return storedValue;
    }

    public static RtmsMonthlyRefreshRunStatus afterFailure(boolean hasCompletedWork) {
        return hasCompletedWork ? PARTIAL : FAILED;
    }

    public String failureReason(String failureReason) {
        return failure ? failureReason : null;
    }
}
