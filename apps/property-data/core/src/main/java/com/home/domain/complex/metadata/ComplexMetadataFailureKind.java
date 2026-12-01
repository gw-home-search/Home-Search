package com.home.domain.complex.metadata;

/**
 * 단지 메타데이터 보강 실패의 원인 분류를 나타낸다. 재시도 정책은 이 enum의 의미 메서드를 기준으로 판단한다.
 */
public enum ComplexMetadataFailureKind {
    TRANSIENT,
    PERMANENT,
    SOURCE_MISSING,
    INPUT_INSUFFICIENT,
    AMBIGUOUS;

    /**
     * 원천 후보 부재로 인한 실패인지 판단한다.
     */
    public boolean isSourceMissing() {
        return this == SOURCE_MISSING;
    }

    /**
     * 일시 실패라 재시도 backoff를 적용할 수 있는지 판단한다.
     */
    public boolean isTransient() {
        return this == TRANSIENT;
    }
}
