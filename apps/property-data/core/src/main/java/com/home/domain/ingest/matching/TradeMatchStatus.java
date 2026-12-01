package com.home.domain.ingest.matching;

/**
 * raw 거래 row가 내부 단지와 매칭된 결과를 나타낸다. failed match evidence의 queryable 상태로 보존된다.
 */
public enum TradeMatchStatus {
    MATCHED,
    MATCHED_NAME_VARIANT,
    PNU_CONFLICT,
    NAME_CONFLICT,
    AMBIGUOUS,
    PNU_UNAVAILABLE,
    UNMATCHED;

    /**
     * normalized trade 생성이 가능한 매칭 성공 상태인지 판단한다.
     */
    public boolean isMatched() {
        return this == MATCHED || this == MATCHED_NAME_VARIANT;
    }

    /**
     * PNU는 맞지만 단지명 표기 차이를 허용한 매칭인지 판단한다.
     */
    public boolean isMatchedNameVariant() {
        return this == MATCHED_NAME_VARIANT;
    }
}
