package com.home.application.ingest.matching;

import com.home.application.ingest.raw.RawTradeIngestRecord;
import com.home.application.ingest.raw.RawTradeIngestRepository;
import com.home.domain.ingest.raw.RawTradeIngestStatus;
import java.util.Objects;
import org.springframework.stereotype.Service;

@Service
public class TradeMatchRematchService {

    private final RawTradeIngestRepository rawTradeIngestRepository;
    private final TradeMatchRematchFinalizer finalizer;

    public TradeMatchRematchService(
            RawTradeIngestRepository rawTradeIngestRepository, TradeMatchRematchFinalizer finalizer) {
        this.rawTradeIngestRepository = Objects.requireNonNull(rawTradeIngestRepository);
        this.finalizer = Objects.requireNonNull(finalizer);
    }

    public TradeMatchRematchResult rematchHeld(int limit) {
        if (limit <= 0) {
            return TradeMatchRematchResult.empty();
        }
        TradeMatchRematchResult result = TradeMatchRematchResult.empty();
        for (RawTradeIngestRecord raw :
                rawTradeIngestRepository.findByStatus(RawTradeIngestStatus.MATCH_FAILED, limit)) {
            result = finalizer.rematch(raw, result);
        }
        return result;
    }
}
