package com.home.domain.insight;

public enum RtmsCollectionScopeType {
    NATIONWIDE,
    TARGETED;

    public boolean qualifiesForNationwideInsight() {
        return this == NATIONWIDE;
    }
}
