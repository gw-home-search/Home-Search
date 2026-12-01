package com.home.infrastructure.persistence.map;

import com.home.application.map.ComplexMarkerQuery;
import java.math.BigDecimal;
import org.springframework.jdbc.core.simple.JdbcClient;

record ComplexMarkerJdbcParameters(
        Double swLat,
        Double swLng,
        Double neLat,
        Double neLng,
        Long unitMin,
        Long unitMax,
        BigDecimal priceMin,
        BigDecimal priceMax,
        BigDecimal areaMin,
        BigDecimal areaMax,
        Integer ageMin,
        Integer ageMax,
        BigDecimal bcRatMin,
        BigDecimal bcRatMax,
        BigDecimal vlRatMin,
        BigDecimal vlRatMax) {

    private static final BigDecimal TRADE_AMOUNT_UNITS_PER_EOK = BigDecimal.valueOf(10_000L);
    private static final BigDecimal SQUARE_METERS_PER_PYEONG = new BigDecimal("3.305785");

    static ComplexMarkerJdbcParameters from(ComplexMarkerQuery query) {
        return new ComplexMarkerJdbcParameters(
                query.swLat(),
                query.swLng(),
                query.neLat(),
                query.neLng(),
                query.unitMin(),
                query.unitMax(),
                eokToTradeAmount(query.priceEokMin()),
                eokToTradeAmount(query.priceEokMax()),
                pyeongToSquareMeters(query.pyeongMin()),
                pyeongToSquareMeters(query.pyeongMax()),
                query.ageMin(),
                query.ageMax(),
                query.bcRatMin(),
                query.bcRatMax(),
                query.vlRatMin(),
                query.vlRatMax());
    }

    JdbcClient.StatementSpec bindProjection(JdbcClient.StatementSpec statement) {
        return statement
                .param("swLat", swLat)
                .param("swLng", swLng)
                .param("neLat", neLat)
                .param("neLng", neLng)
                .param("priceMin", priceMin)
                .param("priceMax", priceMax)
                .param("areaMin", areaMin)
                .param("areaMax", areaMax)
                .param("unitMin", unitMin)
                .param("unitMax", unitMax)
                .param("ageMin", ageMin)
                .param("ageMax", ageMax)
                .param("bcRatMin", bcRatMin)
                .param("bcRatMax", bcRatMax)
                .param("vlRatMin", vlRatMin)
                .param("vlRatMax", vlRatMax);
    }

    private static BigDecimal eokToTradeAmount(Double eok) {
        return eok == null ? null : BigDecimal.valueOf(eok).multiply(TRADE_AMOUNT_UNITS_PER_EOK);
    }

    private static BigDecimal pyeongToSquareMeters(Integer pyeong) {
        return pyeong == null ? null : BigDecimal.valueOf(pyeong).multiply(SQUARE_METERS_PER_PYEONG);
    }
}
