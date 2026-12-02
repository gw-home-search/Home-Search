package com.home.domain.ingest.raw;

/**
 * 원천 거래 row의 수집 및 정규화 처리 상태를 나타낸다. raw 저장 이후의 감사와 재처리 대상을 구분하는 내부 상태다.
 */
public enum RawTradeIngestStatus {
    RECEIVED,
    NORMALIZED,
    DUPLICATE,
    CANCELED,
    MATCH_FAILED,
    PARSE_FAILED,
    SKIPPED_INVALID;

    /**
     * 추가 정규화 작업이 끝난 상태인지 판단한다.
     */
    public boolean isTerminal() {
        return this != RECEIVED;
    }
}
