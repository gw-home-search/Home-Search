package com.home.infrastructure.persistence.map;

import com.home.application.map.ComplexMarkerQuery;
import java.math.BigDecimal;
import org.springframework.jdbc.core.simple.JdbcClient;

final class ComplexMarkerJdbcParameters {

    private ComplexMarkerJdbcParameters() {}

    private static final BigDecimal TRADE_AMOUNT_UNITS_PER_EOK = BigDecimal.valueOf(10_000L);
    private static final BigDecimal SQUARE_METERS_PER_PYEONG = new BigDecimal("3.305785");

    static JdbcClient.StatementSpec bindProjection(JdbcClient.StatementSpec statement, ComplexMarkerQuery query) {
        return statement
                .param("swLat", query.swLat())
                .param("swLng", query.swLng())
                .param("neLat", query.neLat())
                .param("neLng", query.neLng())
                .param("priceMin", eokToTradeAmount(query.priceEokMin()))
                .param("priceMax", eokToTradeAmount(query.priceEokMax()))
                .param("areaMin", pyeongToSquareMeters(query.pyeongMin()))
                .param("areaMax", pyeongToSquareMeters(query.pyeongMax()))
                .param("unitMin", query.unitMin())
                .param("unitMax", query.unitMax())
                .param("ageMin", query.ageMin())
                .param("ageMax", query.ageMax())
                .param("bcRatMin", query.bcRatMin())
                .param("bcRatMax", query.bcRatMax())
                .param("vlRatMin", query.vlRatMin())
                .param("vlRatMax", query.vlRatMax());
    }

    private static BigDecimal eokToTradeAmount(Double eok) {
        return eok == null ? null : BigDecimal.valueOf(eok).multiply(TRADE_AMOUNT_UNITS_PER_EOK);
    }

    private static BigDecimal pyeongToSquareMeters(Integer pyeong) {
        return pyeong == null ? null : BigDecimal.valueOf(pyeong).multiply(SQUARE_METERS_PER_PYEONG);
    }
}
