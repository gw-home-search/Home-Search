package com.home.domain.complex.relation;

/**
 * 같은 필지 또는 근접 단지 사이의 운영 관계 유형을 나타낸다. 이 값은 좌표 예외 처리의 분기 기준으로도 사용된다.
 */
public enum ComplexRelationType {
    SINGLE,
    CONCURRENT,
    REDEVELOPED,
    MASTER_UPDATE,
    UNRELATED,
    UNKNOWN;

    /**
     * 단지별 표시 좌표 예외 해결 큐에 올려야 하는 관계인지 판단한다.
     */
    public boolean requiresCoordinateExceptionResolution() {
        return this == CONCURRENT || this == UNKNOWN;
    }
}
