package com.home.domain.insight;

public enum RtmsCollectionWorkUnitState {
    PLANNED,
    RUNNING,
    COMPLETED,
    PARTIAL,
    FAILED;

    public boolean terminal() {
        return this == COMPLETED || this == PARTIAL || this == FAILED;
    }

    public boolean successful() {
        return this == COMPLETED;
    }
}
