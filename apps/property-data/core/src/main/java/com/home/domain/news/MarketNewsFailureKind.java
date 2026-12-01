package com.home.domain.news;

public enum MarketNewsFailureKind {
    AUTHENTICATION,
    DAILY_QUOTA,
    TRANSIENT,
    INVALID_RESPONSE,
    DAILY_CALL_BUDGET,
    RAW_POSITION_CONFLICT,
    CUTOFF_NOT_REACHED,
    INTERNAL,
    CACHE_PUBLICATION;

    public boolean stopsRemainingWork() {
        return this == AUTHENTICATION || this == DAILY_QUOTA || this == DAILY_CALL_BUDGET;
    }
}
