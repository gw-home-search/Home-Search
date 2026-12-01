package com.home.domain.news;

public enum MarketNewsWorkUnitState {
    PLANNED,
    RUNNING,
    COMPLETED,
    TRUNCATED,
    FAILED,
    SKIPPED_BUDGET;

    public boolean isSuccessful() {
        return this == COMPLETED;
    }

    public boolean canTransitionTo(MarketNewsWorkUnitState target) {
        if (target == null || target == this || this.ordinal() >= COMPLETED.ordinal()) {
            return false;
        }
        return (this == PLANNED && (target == RUNNING || target == SKIPPED_BUDGET))
                || (this == RUNNING
                        && (target == COMPLETED
                                || target == TRUNCATED
                                || target == FAILED
                                || target == SKIPPED_BUDGET));
    }
}
