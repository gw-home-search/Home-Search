package com.home.domain.news;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

class MarketNewsFailureKindTest {

    @Test
    @DisplayName("인증·provider 일일 한도·내부 호출 예산 실패만 남은 work unit을 중단한다")
    void identifiesFailuresThatStopRemainingWork() {
        assertThat(MarketNewsFailureKind.values())
                .filteredOn(MarketNewsFailureKind::stopsRemainingWork)
                .containsExactlyInAnyOrder(
                        MarketNewsFailureKind.AUTHENTICATION,
                        MarketNewsFailureKind.DAILY_QUOTA,
                        MarketNewsFailureKind.DAILY_CALL_BUDGET);
    }
}
