package com.home.infrastructure.external.odcloud.dto;

import com.fasterxml.jackson.annotation.JsonFormat;
import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

@JsonIgnoreProperties(ignoreUnknown = true)
public record OdcloudAptResponse(
        @JsonFormat(with = JsonFormat.Feature.ACCEPT_SINGLE_VALUE_AS_ARRAY)
        List<Item> data) {
    @JsonIgnoreProperties(ignoreUnknown = true)
    public record Item(
            @JsonProperty("ADRES") String address,
            @JsonProperty("COMPLEX_PK") String complexPk,
            @JsonProperty("COMPLEX_NM1") String complexNm1,
            @JsonProperty("COMPLEX_NM2") String complexNm2,
            @JsonProperty("COMPLEX_NM3") String complexNm3,
            @JsonProperty("DONG_CNT") Integer dongCnt,
            @JsonProperty("PNU") String pnu,
            @JsonProperty("UNIT_CNT") Integer unitCnt,
            @JsonProperty("USEAPR_DT") String useaprDt) {}
}
