package com.home.domain.coordinate;

/**
 * 동일 필지 다중 단지의 표시 좌표 예외 처리 상태를 나타낸다. 저장 값은 enum 상수명이며 지도 API 응답 필드로 노출하지 않는다.
 */
public enum ComplexCoordinateCaseStatus {
    PENDING,
    RESOLVED,
    AMBIGUOUS,
    UNAVAILABLE,
    FAILED,
    SKIPPED;

    /**
     * 처리 대기 상태인지 판단한다.
     */
    public boolean isPending() {
        return this == PENDING;
    }

    /**
     * 좌표 예외가 해결된 상태인지 판단한다.
     */
    public boolean isResolved() {
        return this == RESOLVED;
    }

    /**
     * 후보가 모호해 자동 확정할 수 없는 상태인지 판단한다.
     */
    public boolean isAmbiguous() {
        return this == AMBIGUOUS;
    }

    /**
     * 필요한 원천 데이터가 없어 해결할 수 없는 상태인지 판단한다.
     */
    public boolean isUnavailable() {
        return this == UNAVAILABLE;
    }

    /**
     * 처리 실패 상태인지 판단한다.
     */
    public boolean isFailed() {
        return this == FAILED;
    }

    /**
     * 예외 처리를 건너뛴 상태인지 판단한다.
     */
    public boolean isSkipped() {
        return this == SKIPPED;
    }

    /**
     * 다중 단지 필지에서 낮은 신뢰도의 필지 좌표 fallback을 써야 하는 미해결 상태인지 판단한다.
     */
    public boolean usesUnresolvedFallbackConfidence() {
        return isAmbiguous() || isUnavailable() || isFailed();
    }
}
