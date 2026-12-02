package com.home.domain.coordinate;

/**
 * 외부 단지 식별 검증 결과를 나타낸다. 표시 좌표 확정 전에 단지 정체성이 안전한지 판단하는 내부 상태다.
 */
public enum ComplexCoordinateIdentityVerificationStatus {
    CONFIRMED,
    AMBIGUOUS,
    UNAVAILABLE,
    FAILED;

    /**
     * 차단된 검증 결과를 좌표 예외 상태로 변환한다.
     */
    public ComplexCoordinateCaseStatus toBlockedCaseStatus() {
        return switch (this) {
            case AMBIGUOUS -> ComplexCoordinateCaseStatus.AMBIGUOUS;
            case UNAVAILABLE -> ComplexCoordinateCaseStatus.UNAVAILABLE;
            case FAILED -> ComplexCoordinateCaseStatus.FAILED;
            case CONFIRMED -> throw new IllegalStateException("confirmed identity must not be blocked");
        };
    }
}
