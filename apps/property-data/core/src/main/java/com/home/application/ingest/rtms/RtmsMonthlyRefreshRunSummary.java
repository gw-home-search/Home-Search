package com.home.application.ingest.rtms;

import com.home.application.ingest.trade.IngestResult;
import com.home.domain.ingest.run.RtmsMonthlyRefreshRunStatus;

public record RtmsMonthlyRefreshRunSummary(
        String lawdCd,
        String dealYmd,
        long read,
        long rawSaved,
        long normalizedInserted,
        long duplicateSkipped,
        long canceledSkipped,
        long matchFailed,
        long parseFailed,
        int pageCount,
        RtmsMonthlyRefreshRunStatus status,
        String failureReason,
        Long runId) {

    public static RtmsMonthlyRefreshRunSummary of(
            String lawdCd,
            String dealYmd,
            int pageCount,
            IngestResult result,
            RtmsMonthlyRefreshRunStatus status,
            String failureReason,
            Long runId) {
        return new RtmsMonthlyRefreshRunSummary(
                lawdCd,
                dealYmd,
                result.read(),
                result.rawSaved(),
                result.normalizedInserted(),
                result.duplicateSkipped(),
                result.canceledSkipped(),
                result.matchFailed(),
                result.parseFailed(),
                pageCount,
                status,
                status.failureReason(failureReason),
                runId);
    }
}
