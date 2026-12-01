package com.home.domain.insight;

public enum MarketInsightBuildStatus {
    BUILDING,
    PUBLISHED,
    REJECTED,
    SUPERSEDED;

    public boolean canTransitionTo(MarketInsightBuildStatus target) {
        if (target == null || this == target || this == REJECTED || this == SUPERSEDED) {
            return false;
        }
        return (this == BUILDING && (target == PUBLISHED || target == REJECTED))
                || (this == PUBLISHED && target == SUPERSEDED);
    }
}
