package com.home.domain.complex.buildingprofile;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.Arrays;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

class BuildingProfilePublicationDomainTest {

    @Test
    @DisplayName("발행 상태는 기존 저장 상수명을 유지한다")
    void exposesStableStoredMeanings() {
        assertThat(BuildingProfilePublicationStatus.values())
                .extracting(Enum::name)
                .containsExactly("PREPARING", "VALIDATED", "PUBLISHED", "SUPERSEDED", "FAILED");
    }

    @Test
    @DisplayName("publication은 검증 완료 상태에서만 발행할 수 있다")
    void ownsPublicationTransitions() {
        assertThat(BuildingProfilePublicationStatus.PREPARING.canValidate()).isTrue();
        assertThat(BuildingProfilePublicationStatus.VALIDATED.canPublish()).isTrue();
        assertThat(BuildingProfilePublicationStatus.PUBLISHED.canSupersede()).isTrue();
        assertThat(BuildingProfilePublicationStatus.FAILED.isTerminalFailure()).isTrue();
        assertThat(Arrays.stream(BuildingProfilePublicationStatus.values())
                        .filter(BuildingProfilePublicationStatus::canPublish))
                .containsExactly(BuildingProfilePublicationStatus.VALIDATED);
    }
}
