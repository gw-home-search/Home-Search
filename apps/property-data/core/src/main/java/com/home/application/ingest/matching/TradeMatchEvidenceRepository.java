package com.home.application.ingest.matching;

public interface TradeMatchEvidenceRepository {

    void save(TradeMatchEvidenceCommand command);
}
