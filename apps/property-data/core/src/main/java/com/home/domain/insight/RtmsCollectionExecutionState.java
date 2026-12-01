package com.home.domain.insight;

public enum RtmsCollectionExecutionState {
    PLANNED,
    RUNNING,
    COMPLETED,
    PARTIAL,
    FAILED;

    public boolean terminal() {
        return this == COMPLETED || this == PARTIAL || this == FAILED;
    }
}
