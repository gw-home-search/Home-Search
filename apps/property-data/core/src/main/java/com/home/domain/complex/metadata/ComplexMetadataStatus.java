package com.home.domain.complex.metadata;

/**
 * 단지 메타데이터 보강 상태를 나타낸다. 저장 값은 enum 상수명이며, 보강 결과 집계와 재시도 정책의 기준으로 사용한다.
 */
public enum ComplexMetadataStatus {
    PENDING,
    RESOLVED,
    PARTIAL,
    AMBIGUOUS,
    UNAVAILABLE,
    FAILED;

    /**
     * 보강 메타데이터 payload가 필수인 상태인지 판단한다.
     */
    public boolean requiresMetadataPayload() {
        return isResolvedLike();
    }

    /**
     * 핵심 필드가 모두 채워져야 하는 완료 상태인지 판단한다.
     */
    public boolean requiresCompleteCriticalFields() {
        return isResolved();
    }

    /**
     * 완료 또는 부분 완료처럼 메타데이터를 보유하는 상태인지 판단한다.
     */
    public boolean isResolvedLike() {
        return isResolved() || isPartial();
    }

    /**
     * 완료 상태인지 판단한다.
     */
    public boolean isResolved() {
        return this == RESOLVED;
    }

    /**
     * 부분 완료 상태인지 판단한다.
     */
    public boolean isPartial() {
        return this == PARTIAL;
    }

    /**
     * 모호 상태인지 판단한다.
     */
    public boolean isAmbiguous() {
        return this == AMBIGUOUS;
    }

    /**
     * 원천 불가 상태인지 판단한다.
     */
    public boolean isUnavailable() {
        return this == UNAVAILABLE;
    }

    /**
     * 실패 상태인지 판단한다.
     */
    public boolean isFailed() {
        return this == FAILED;
    }
}
