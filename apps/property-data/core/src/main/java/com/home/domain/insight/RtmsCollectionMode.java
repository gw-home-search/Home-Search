package com.home.domain.insight;

public enum RtmsCollectionMode {
    DAILY,
    BACKFILL,
    REPLAY,
    MAINTENANCE;

    public boolean qualifiesForDailyInsight() {
        return this == DAILY;
    }
}
