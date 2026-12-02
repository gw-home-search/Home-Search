package com.home.application.ingest.normalization;

import com.home.application.ingest.matching.ComplexMatchResult;
import com.home.application.ingest.raw.RawTradeIngestRecord;
import com.home.domain.ingest.source.IngestSource;
import com.home.domain.ingest.source.IngestSourceKey;
import com.home.ingestcore.rtms.OpenApiTradeItem;
import com.home.ingestcore.rtms.ParsedRtmsTrade;
import com.home.ingestcore.rtms.TradeExclAreaNormalizer;
import java.time.LocalDate;

/**
 * complex_id를 운영 relation으로 사용하고 source metadata를 audit/dedupe 용도로 보존하는 normalized trade insert command입니다.
 */
public record NormalizedTradeCommand(
        Long rawIngestId,
        Long complexId,
        LocalDate dealDate,
        Long dealAmount,
        Integer floor,
        Double exclArea,
        String aptDong,
        String source,
        String sourceKey,
        String complexPk,
        String aptSeq) {

    public NormalizedTradeCommand {
        if (rawIngestId == null) {
            throw new IllegalArgumentException("rawIngestId is required");
        }
        if (complexId == null) {
            throw new IllegalArgumentException("complexId is required");
        }
        if (dealDate == null) {
            throw new IllegalArgumentException("dealDate is required");
        }
        if (dealAmount == null || dealAmount <= 0) {
            throw new IllegalArgumentException("dealAmount must be positive");
        }
        source = IngestSource.of(source).value();
        sourceKey = IngestSourceKey.of(sourceKey).value();
        if (!hasText(complexPk)) {
            throw new IllegalArgumentException("complexPk is required");
        }
        complexPk = complexPk.trim();
        aptSeq = trimToNull(aptSeq);
        aptDong = trimToNull(aptDong);
    }

    public static NormalizedTradeCommand from(
            RawTradeIngestRecord raw, OpenApiTradeItem item, ParsedRtmsTrade parsedTrade, ComplexMatchResult match) {
        return new NormalizedTradeCommand(
                raw.id(),
                match.complexId(),
                parsedTrade.dealDate(),
                parsedTrade.dealAmount(),
                parsedTrade.floor(),
                TradeExclAreaNormalizer.normalizeToDouble(item.exclArea()),
                item.aptDong(),
                raw.source(),
                raw.sourceKey(),
                match.complexPk(),
                item.aptSeq());
    }

    private static boolean hasText(String value) {
        return value != null && !value.isBlank();
    }

    private static String trimToNull(String value) {
        return hasText(value) ? value.trim() : null;
    }
}
