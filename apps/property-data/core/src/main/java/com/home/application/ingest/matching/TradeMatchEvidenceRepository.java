package com.home.application.ingest.matching;

import java.util.Optional;

public interface TradeMatchEvidenceRepository {

    TradeMatchEvidenceRecord save(TradeMatchEvidenceCommand command);

    Optional<TradeMatchEvidenceRecord> findByRawIngestId(Long rawIngestId);
}
