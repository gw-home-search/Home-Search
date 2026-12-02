package com.home.domain.complex.buildingregister;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

class BuildingRegisterDomainMetadataTest {
    @Test
    @DisplayName("원시 페이지는 완료와 파싱 복구에 허용된 상태로만 전이한다")
    void rawPageStateMachineOnlyAllowsFinalizationAndParseRecovery() {
        assertThat(BuildingRegisterRawPageStatus.RECEIVED.isFinalized()).isFalse();
        assertThat(BuildingRegisterRawPageStatus.PARSED.isFinalized()).isTrue();
        assertThat(BuildingRegisterRawPageStatus.RECEIVED.canTransitionTo(BuildingRegisterRawPageStatus.PARSED))
                .isTrue();
        assertThat(BuildingRegisterRawPageStatus.RECEIVED.canTransitionTo(null)).isFalse();
        assertThat(BuildingRegisterRawPageStatus.PARSED.canTransitionTo(BuildingRegisterRawPageStatus.EMPTY))
                .isFalse();
        assertThat(BuildingRegisterRawPageStatus.PARSE_FAILED.canTransitionTo(BuildingRegisterRawPageStatus.PARSED))
                .isTrue();
        assertThat(BuildingRegisterRawPageStatus.PARSE_FAILED.canTransitionTo(BuildingRegisterRawPageStatus.EMPTY))
                .isTrue();
        assertThat(BuildingRegisterRawPageStatus.PARSE_FAILED.canTransitionTo(
                        BuildingRegisterRawPageStatus.PARSE_FAILED))
                .isTrue();
    }
}
