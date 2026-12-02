package com.home.application.ingest.run;

import com.home.application.ingest.trade.IngestResult;
import com.home.domain.ingest.run.ExecutionCorrelationId;
import java.time.Instant;

public record RtmsIngestRunRecord(
        Long id,
        String lawdCd,
        String dealYmd,
        String status,
        int pageCount,
        long read,
        long rawSaved,
        long normalizedInserted,
        long duplicateSkipped,
        long canceledSkipped,
        long matchFailed,
        long parseFailed,
        String failureReason,
        Instant startedAt,
        Instant completedAt,
        Instant createdAt,
        ExecutionCorrelationId executionCorrelationId) {

    public static RtmsIngestRunRecord of(
            String lawdCd,
            String dealYmd,
            int pageCount,
            IngestResult result,
            String status,
            String failureReason,
            Instant startedAt,
            Instant completedAt,
            ExecutionCorrelationId executionCorrelationId) {
        return new RtmsIngestRunRecord(
                null,
                lawdCd,
                dealYmd,
                status,
                pageCount,
                result.read(),
                result.rawSaved(),
                result.normalizedInserted(),
                result.duplicateSkipped(),
                result.canceledSkipped(),
                result.matchFailed(),
                result.parseFailed(),
                failureReason,
                startedAt,
                completedAt,
                null,
                executionCorrelationId);
    }
}
