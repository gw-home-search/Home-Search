package com.home.domain.news;

public enum MarketNewsExecutionState {
    PLANNED,
    RUNNING,
    COMPLETED,
    PARTIAL,
    FAILED;

    public boolean canTransitionTo(MarketNewsExecutionState target) {
        if (target == null || target == this || this == COMPLETED || this == PARTIAL || this == FAILED) {
            return false;
        }
        return (this == PLANNED && target == RUNNING)
                || (this == RUNNING && (target == COMPLETED || target == PARTIAL || target == FAILED));
    }
}
