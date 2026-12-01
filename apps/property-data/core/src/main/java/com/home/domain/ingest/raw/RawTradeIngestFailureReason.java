package com.home.domain.ingest.raw;

/**
 * raw ingest row에 저장하는 durable failure reason 값을 관리한다. 저장 문자열은 운영 증거와 테스트 계약이므로 값 변경 없이 유지한다.
 */
public enum RawTradeIngestFailureReason {
    SOURCE_KEY_DUPLICATE("duplicate source/source_key"),
    FALLBACK_IDENTITY_DUPLICATE("duplicate fallback identity"),
    CANCELED_SOURCE_KEY("canceled source/source_key"),
    REMATCH_SOURCE_KEY_DUPLICATE("rematch duplicate source/source_key"),
    REMATCH_FALLBACK_IDENTITY_DUPLICATE("rematch duplicate fallback identity");

    private final String value;

    RawTradeIngestFailureReason(String value) {
        this.value = value;
    }

    /**
     * raw ingest failure_reason에 저장할 안정적인 문자열 값을 반환한다.
     */
    public String value() {
        return value;
    }
}
