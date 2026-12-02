package com.home.application.ingest.rtms;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.isNull;
import static org.mockito.Mockito.doNothing;
import static org.mockito.Mockito.eq;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.verifyNoInteractions;
import static org.mockito.Mockito.when;

import com.home.application.ingest.run.RtmsIngestRunRecord;
import com.home.application.ingest.run.RtmsIngestRunRepository;
import com.home.application.ingest.trade.IngestResult;
import com.home.application.ingest.trade.OpenApiTradeIngestBatch;
import com.home.application.ingest.trade.OpenApiTradeIngestService;
import com.home.application.ingest.trade.TradeIngestItemOutcome;
import com.home.application.ingest.trade.TradeIngestItemProcessor;
import com.home.application.ingest.trade.TradeIngestMetrics;
import com.home.domain.ingest.run.RtmsMonthlyRefreshRunStatus;
import com.home.infrastructure.external.rtms.RtmsApartmentTradeClient;
import com.home.ingestcore.rtms.OpenApiTradeItem;
import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

class RtmsMonthlyRefreshUseCaseTest {

    @Test
    @DisplayName("monthly refresh는 같은 법정동/월을 page 1부터 재수집하고 duplicate/new insert summary를 남긴다")
    void monthlyRefreshStartsFromPageOneAndRecordsDuplicateAndNewInsertSummary() {
        RtmsApartmentTradeClient client = mock(RtmsApartmentTradeClient.class);
        OpenApiTradeIngestService ingestService = mock(OpenApiTradeIngestService.class);
        RecordingRtmsIngestRunRepository runRepository = new RecordingRtmsIngestRunRepository();
        RtmsMonthlyRefreshUseCase runner = runner(client, ingestService, runRepository);
        RtmsApartmentTradeRequest pageOne = new RtmsApartmentTradeRequest("11680", "202512", 1);
        RtmsApartmentTradeRequest pageTwo = new RtmsApartmentTradeRequest("11680", "202512", 2);

        when(client.fetchPage(pageOne))
                .thenReturn(new RtmsApartmentTradePage(batch(1), 1, 1, 1))
                .thenReturn(new RtmsApartmentTradePage(batch(1), 1, 1, 2));
        when(client.fetchPage(pageTwo)).thenReturn(new RtmsApartmentTradePage(batch(2), 2, 1, 2));
        when(ingestService.ingest(any(OpenApiTradeIngestBatch.class), isNull()))
                .thenReturn(new IngestResult(1, 1, 1, 0, 0, 0))
                .thenReturn(new IngestResult(1, 1, 0, 1, 0, 0))
                .thenReturn(new IngestResult(1, 1, 1, 0, 0, 0));

        RtmsMonthlyRefreshRunSummary firstRun = runner.refresh("11680", "202512");
        RtmsMonthlyRefreshRunSummary secondRun = runner.refresh("11680", "202512");

        assertThat(firstRun)
                .isEqualTo(RtmsMonthlyRefreshRunSummary.of(
                        "11680",
                        "202512",
                        1,
                        new IngestResult(1, 1, 1, 0, 0, 0),
                        RtmsMonthlyRefreshRunStatus.COMPLETED,
                        null,
                        null));
        assertThat(secondRun)
                .isEqualTo(RtmsMonthlyRefreshRunSummary.of(
                        "11680",
                        "202512",
                        2,
                        new IngestResult(2, 2, 1, 1, 0, 0),
                        RtmsMonthlyRefreshRunStatus.COMPLETED,
                        null,
                        null));
        assertThat(runRepository.saved()).hasSize(2);
        assertThat(runRepository.saved().get(1)).satisfies(record -> {
            assertThat(record.lawdCd()).isEqualTo("11680");
            assertThat(record.dealYmd()).isEqualTo("202512");
            assertThat(record.status()).isEqualTo("COMPLETED");
            assertThat(record.pageCount()).isEqualTo(2);
            assertThat(record.normalizedInserted()).isEqualTo(1);
            assertThat(record.duplicateSkipped()).isEqualTo(1);
            assertThat(record.failureReason()).isNull();
        });
        verify(client, times(2)).fetchPage(pageOne);
        verify(client).fetchPage(pageTwo);
    }

    @Test
    @DisplayName("첫 페이지 재시도 소진은 비밀값을 가린 FAILED run으로 저장한다")
    void recordsFailedRunWhenFirstPageRetriesAreExhausted() {
        RtmsApartmentTradeClient client = mock(RtmsApartmentTradeClient.class);
        OpenApiTradeIngestService ingestService = mock(OpenApiTradeIngestService.class);
        RecordingRtmsIngestRunRepository runRepository = new RecordingRtmsIngestRunRepository();
        RtmsMonthlyRefreshUseCase runner = runner(client, ingestService, runRepository);
        RtmsApartmentTradeRequest request = new RtmsApartmentTradeRequest("11680", "202501", 1);
        when(client.fetchPage(request)).thenThrow(new IllegalStateException("fetch failed serviceKey=sample-value"));

        RtmsMonthlyRefreshRunSummary summary = runner.refresh("11680", "202501");

        assertThat(summary.status()).isEqualTo(RtmsMonthlyRefreshRunStatus.FAILED);
        assertThat(summary.pageCount()).isZero();
        assertThat(summary.failureReason())
                .contains("IllegalStateException", "serviceKey=[REDACTED]")
                .doesNotContain("sample-value");
        assertThat(runRepository.saved()).singleElement().satisfies(record -> {
            assertThat(record.status()).isEqualTo("FAILED");
            assertThat(record.dealYmd()).isEqualTo("202501");
            assertThat(record.pageCount()).isZero();
            assertThat(record.failureReason()).isEqualTo(summary.failureReason());
        });
        verify(client, times(3)).fetchPage(request);
        verifyNoInteractions(ingestService);
    }

    @Test
    @DisplayName("monthly refresh runner는 일시적 fetch 실패를 retry하고 성공한 run으로 저장한다")
    void monthlyRefreshRunnerRetriesTransientFetchFailure() {
        RtmsApartmentTradeClient client = mock(RtmsApartmentTradeClient.class);
        OpenApiTradeIngestService ingestService = mock(OpenApiTradeIngestService.class);
        RecordingRtmsIngestRunRepository runRepository = new RecordingRtmsIngestRunRepository();
        RtmsMonthlyRefreshUseCase runner = runner(client, ingestService, runRepository);
        RtmsApartmentTradeRequest request = new RtmsApartmentTradeRequest("11680", "202501", 1);
        when(client.fetchPage(request))
                .thenThrow(new IllegalStateException("temporary 503"))
                .thenReturn(RtmsApartmentTradePage.single(batch("202501", 1)));
        when(ingestService.ingest(any(OpenApiTradeIngestBatch.class), isNull()))
                .thenReturn(new IngestResult(1, 1, 1, 0, 0, 0));

        RtmsMonthlyRefreshRunSummary summary = runner.refresh("11680", "202501");

        assertThat(summary.status()).isEqualTo(RtmsMonthlyRefreshRunStatus.COMPLETED);
        assertThat(summary.failureReason()).isNull();
        assertThat(runRepository.saved())
                .singleElement()
                .satisfies(record -> assertThat(record.status()).isEqualTo("COMPLETED"));
        verify(client, times(2)).fetchPage(request);
    }

    @Test
    @DisplayName("monthly refresh runner는 일부 page ingest 후 fetch 실패를 PARTIAL run으로 저장한다")
    void monthlyRefreshRunnerRecordsPartialRunAfterSomePagesWereIngested() {
        RtmsApartmentTradeClient client = mock(RtmsApartmentTradeClient.class);
        OpenApiTradeIngestService ingestService = mock(OpenApiTradeIngestService.class);
        RecordingRtmsIngestRunRepository runRepository = new RecordingRtmsIngestRunRepository();
        RtmsMonthlyRefreshUseCase runner = runner(client, ingestService, runRepository);
        RtmsApartmentTradeRequest pageOne = new RtmsApartmentTradeRequest("11680", "202501", 1);
        RtmsApartmentTradeRequest pageTwo = new RtmsApartmentTradeRequest("11680", "202501", 2);
        when(client.fetchPage(pageOne)).thenReturn(new RtmsApartmentTradePage(batch("202501", 1), 1, 1, 2));
        when(client.fetchPage(pageTwo)).thenThrow(new IllegalStateException("temporary 503 serviceKey=sample-value"));
        when(ingestService.ingest(any(OpenApiTradeIngestBatch.class), isNull()))
                .thenReturn(new IngestResult(1, 1, 1, 0, 0, 0));

        RtmsMonthlyRefreshRunSummary summary = runner.refresh("11680", "202501");

        assertThat(summary.status()).isEqualTo(RtmsMonthlyRefreshRunStatus.PARTIAL);
        assertThat(summary.pageCount()).isEqualTo(1);
        assertThat(summary.normalizedInserted()).isEqualTo(1);
        assertThat(summary.failureReason()).contains("IllegalStateException").contains("serviceKey=[REDACTED]");
        assertThat(runRepository.saved()).singleElement().satisfies(record -> {
            assertThat(record.status()).isEqualTo("PARTIAL");
            assertThat(record.pageCount()).isEqualTo(1);
            assertThat(record.normalizedInserted()).isEqualTo(1);
            assertThat(record.failureReason()).contains("serviceKey=[REDACTED]");
        });
        verify(client).fetchPage(pageOne);
        verify(client, times(3)).fetchPage(pageTwo);
    }

    @Test
    @DisplayName("집계 기록 실패도 이전 페이지와 현재 페이지의 commit 결과 및 원래 실패 원인을 보존한다")
    void preservesAllCommittedCountsWhenMetricsFailsOnALaterPage() {
        var client = mock(RtmsApartmentTradeClient.class);
        var processor = mock(TradeIngestItemProcessor.class);
        var metrics = mock(TradeIngestMetrics.class);
        var runRepository = new RecordingRtmsIngestRunRepository();
        var runner = runner(client, new OpenApiTradeIngestService(processor, metrics), runRepository);
        var items = List.of(mock(OpenApiTradeItem.class));
        var first = new OpenApiTradeIngestBatch("RTMS", "11680", "202512", 1, items);
        var second = new OpenApiTradeIngestBatch("RTMS", "11680", "202512", 2, items);
        when(client.fetchPage(new RtmsApartmentTradeRequest("11680", "202512", 1)))
                .thenReturn(new RtmsApartmentTradePage(first, 1, 1, 2));
        when(client.fetchPage(new RtmsApartmentTradeRequest("11680", "202512", 2)))
                .thenReturn(RtmsApartmentTradePage.single(second));
        when(processor.process(any(), any(), isNull())).thenReturn(TradeIngestItemOutcome.normalized());
        doNothing()
                .doThrow(new IllegalStateException(
                        "metrics failed serviceKey=sample-value&service_key=another-value " + "x".repeat(600)))
                .when(metrics)
                .record(eq("RTMS"), any());

        var summary = runner.refresh("11680", "202512");

        assertThat(summary.status()).isEqualTo(RtmsMonthlyRefreshRunStatus.PARTIAL);
        assertThat(summary.pageCount()).isEqualTo(1);
        assertThat(summary.read()).isEqualTo(2);
        assertThat(summary.rawSaved()).isEqualTo(2);
        assertThat(summary.normalizedInserted()).isEqualTo(2);
        assertThat(summary.failureReason())
                .startsWith("IllegalStateException: metrics failed")
                .contains("serviceKey=[REDACTED]", "service_key=[REDACTED]")
                .doesNotContain("sample-value", "another-value")
                .hasSize(500);
        verify(metrics, times(2)).record(eq("RTMS"), any());
        assertThat(runRepository.saved()).singleElement().satisfies(record -> {
            assertThat(record.normalizedInserted()).isEqualTo(2);
            assertThat(record.failureReason()).isEqualTo(summary.failureReason());
        });
    }

    @Test
    @DisplayName("monthly refresh는 mandatory ingest service가 없으면 생성에 실패한다")
    void monthlyRefreshFailsBeforeLiveFetchWhenIngestServiceIsUnavailable() {
        RtmsApartmentTradeClient client = mock(RtmsApartmentTradeClient.class);
        assertThatThrownBy(() -> runner(client, null, record -> record)).isInstanceOf(NullPointerException.class);
        verifyNoInteractions(client);
    }

    private OpenApiTradeIngestBatch batch(int pageNo) {
        return new OpenApiTradeIngestBatch("RTMS", "11680", "202512", pageNo, List.of());
    }

    private OpenApiTradeIngestBatch batch(String dealYmd, int pageNo) {
        return new OpenApiTradeIngestBatch("RTMS", "11680", dealYmd, pageNo, List.of());
    }

    private RtmsMonthlyRefreshUseCase runner(RtmsApartmentTradeClient client, OpenApiTradeIngestService ingestService) {
        return runner(client, ingestService, record -> record);
    }

    private RtmsMonthlyRefreshUseCase runner(
            RtmsApartmentTradeClient client,
            OpenApiTradeIngestService ingestService,
            RtmsIngestRunRepository ingestRunRepository) {
        return new RtmsMonthlyRefreshUseCase(
                client,
                ingestService,
                ingestRunRepository,
                new RtmsMonthlyRefreshExecution(
                        Clock.fixed(Instant.parse("2026-05-29T00:00:00Z"), ZoneOffset.UTC),
                        new RtmsMonthlyRefreshRetryPolicy(3, 0)));
    }

    private static final class RecordingRtmsIngestRunRepository
            implements com.home.application.ingest.run.RtmsIngestRunRepository {

        private final List<RtmsIngestRunRecord> saved = new ArrayList<>();

        @Override
        public RtmsIngestRunRecord save(RtmsIngestRunRecord record) {
            saved.add(record);
            return record;
        }

        private List<RtmsIngestRunRecord> saved() {
            return saved;
        }
    }
}
