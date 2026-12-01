package com.home.domain.prediction;

public enum PredictionStatus {
    READY,
    PENDING,
    FAILED,
    UNAVAILABLE;

    public boolean terminal() {
        return this == READY || this == FAILED || this == UNAVAILABLE;
    }
}
