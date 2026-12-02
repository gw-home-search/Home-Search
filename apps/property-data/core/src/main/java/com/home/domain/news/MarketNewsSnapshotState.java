package com.home.domain.news;

public enum MarketNewsSnapshotState {
    BUILDING,
    PUBLISHED,
    REJECTED,
    SUPERSEDED,
    WITHDRAWN;

    public boolean canTransitionTo(MarketNewsSnapshotState target) {
        if (target == null || target == this || this == REJECTED || this == SUPERSEDED || this == WITHDRAWN) {
            return false;
        }
        return (this == BUILDING && (target == PUBLISHED || target == REJECTED))
                || (this == PUBLISHED && (target == SUPERSEDED || target == WITHDRAWN));
    }
}
