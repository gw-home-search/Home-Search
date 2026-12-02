package com.home.infrastructure.external.odcloud.dto;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import tools.jackson.databind.ObjectMapper;

class OdcloudAptResponseTest {

    private final ObjectMapper objectMapper = new ObjectMapper();

    @ParameterizedTest
    @ValueSource(booleans = {false, true})
    @DisplayName("ODC apt 응답은 배열과 단일 객체의 단지명 및 숫자 문자열을 역직렬화한다")
    void deserializesComplexNames(boolean singleItem) throws Exception {
        OdcloudAptResponse response = objectMapper.readValue(
                """
			{
			  "data": %s
			    {
			      "PNU": "4115010400107270001",
			      "COMPLEX_PK": "APT-501",
			      "COMPLEX_NM1": "한국아파트",
			      "COMPLEX_NM2": "한국",
			      "COMPLEX_NM3": "한국아파트(단지)",
			      "UNIT_CNT": "796",
			      "EXTRA_FIELD": true
			    }
			  %s
			}
			""".formatted(singleItem ? "" : "[", singleItem ? "" : "]"), OdcloudAptResponse.class);

        OdcloudAptResponse.Item item = response.data().get(0);
        assertThat(response.data()).hasSize(1);
        assertThat(item.unitCnt()).isEqualTo(796);
        assertThat(item.complexNm1()).isEqualTo("한국아파트");
        assertThat(item.complexNm2()).isEqualTo("한국");
        assertThat(item.complexNm3()).isEqualTo("한국아파트(단지)");
    }
}
