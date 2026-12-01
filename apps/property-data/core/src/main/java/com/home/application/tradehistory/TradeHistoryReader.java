package com.home.application.tradehistory;

import com.home.application.read.TradeAreasResult;
import com.home.application.read.TradeListResult;
import com.home.application.read.TradeTrendPoint;
import java.math.BigDecimal;
import java.util.List;
import java.util.Optional;

public interface TradeHistoryReader {

    Optional<TradeListResult> findTradeList(Long parcelId, Long complexId, int page, int size);

    Optional<TradeListResult> findComplexTradeList(Long complexId, BigDecimal exclArea, int page, int size);

    Optional<TradeAreasResult> findTradeAreas(Long complexId);

    Optional<List<TradeTrendPoint>> findTradeTrend(Long parcelId, Long complexId);

    Optional<List<TradeTrendPoint>> findComplexTradeTrend(Long complexId, BigDecimal exclArea);
}
