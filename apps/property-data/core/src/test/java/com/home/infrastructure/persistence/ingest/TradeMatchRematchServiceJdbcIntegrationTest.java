package com.home.infrastructure.persistence.ingest;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import com.home.application.coordinate.lookup.ParcelCoordinate;
import com.home.application.ingest.matching.ComplexMasterBootstrapper;
import com.home.application.ingest.matching.TradeMatchRematchFinalizer;
import com.home.application.ingest.matching.TradeMatchRematchService;
import com.home.domain.ingest.matching.TradeMatchStatus;
import com.home.domain.ingest.raw.RawTradeIngestStatus;
import com.home.infrastructure.persistence.ingest.matching.JdbcComplexMasterBootstrapper;
import com.home.infrastructure.persistence.ingest.matching.JdbcComplexMatcher;
import com.home.infrastructure.persistence.ingest.matching.JdbcTradeMatchEvidenceRepository;
import com.home.infrastructure.persistence.ingest.normalization.JdbcNormalizedTradeRepository;
import com.home.infrastructure.persistence.ingest.raw.JdbcRawTradeIngestRepository;
import com.home.infrastructure.persistence.ingest.raw.RtmsRawTradeItemParser;
import java.math.BigDecimal;
import java.util.Optional;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.aop.framework.ProxyFactory;
import org.springframework.jdbc.datasource.DataSourceTransactionManager;
import org.springframework.transaction.TransactionManager;
import org.springframework.transaction.annotation.AnnotationTransactionAttributeSource;
import org.springframework.transaction.interceptor.TransactionInterceptor;
import tools.jackson.databind.ObjectMapper;

class TradeMatchRematchServiceJdbcIntegrationTest extends JdbcPostgresTestSupport {

    @Test
    @DisplayName("재매칭 terminal write 실패는 해당 항목만 rollback하고 앞서 완료한 항목은 보존한다")
    void rollsBackOnlyTheFailedRematchAndRetriesWithoutDuplicates() {
        seedComplex();
        jdbcClient.sql("""
                INSERT INTO raw_trade_ingest
                    (id, source, source_key, lawd_cd, deal_ymd, page_no, payload, payload_hash,
                     status, failure_reason, processed_at)
                SELECT id, 'RTMS', 'held-' || id, '11680', '202512', 1,
                    jsonb_build_object('aptNm', 'Sample Apartment', 'aptSeq', 'APT-501',
                        'dealAmount', amount, 'dealDay', 15, 'dealMonth', 12, 'dealYear', 2025,
                        'excluUseAr', 84.93, 'floor', 12, 'jibun', '140-1', 'sggCd', '11680', 'umdCd', '10300'),
                    'hash-' || id, 'MATCH_FAILED', 'old unmatched evidence', '2025-12-01'::timestamptz
                FROM (VALUES (93001, '125,000'), (93002, '126,000')) AS held(id, amount)
                """).update();
        var rawRepository = new JdbcRawTradeIngestRepository(jdbcClient);
        var service = new TradeMatchRematchService(
                rawRepository,
                transactionalProxy(new TradeMatchRematchFinalizer(
                        rawRepository,
                        new JdbcNormalizedTradeRepository(jdbcClient, transactionTemplate),
                        new JdbcComplexMatcher(jdbcClient),
                        ComplexMasterBootstrapper.noop(),
                        new JdbcTradeMatchEvidenceRepository(jdbcClient),
                        new RtmsRawTradeItemParser(new ObjectMapper()))));
        jdbcClient.sql("""
                CREATE FUNCTION fail_second_rematch() RETURNS trigger LANGUAGE plpgsql AS $function$
                BEGIN
                    IF NEW.id = 93002 AND NEW.status <> 'MATCH_FAILED' THEN
                        RAISE EXCEPTION 'injected rematch terminal failure';
                    END IF;
                    RETURN NEW;
                END;
                $function$
                """).update();
        jdbcClient.sql("""
                CREATE TRIGGER fail_second_rematch BEFORE UPDATE ON raw_trade_ingest
                FOR EACH ROW EXECUTE FUNCTION fail_second_rematch()
                """).update();
        try {
            assertThatThrownBy(() -> service.rematchHeld(2)).hasMessageContaining("injected rematch terminal failure");
            assertThat(tradeCount()).isEqualTo(1);
            assertThat(jdbcClient
                            .sql("SELECT count(*) FROM trade_match_evidence")
                            .query(Long.class)
                            .single())
                    .isEqualTo(1);
            assertThat(rawRepository.findByStatus(RawTradeIngestStatus.MATCH_FAILED))
                    .singleElement()
                    .satisfies(raw -> {
                        assertThat(raw.id()).isEqualTo(93002L);
                        assertThat(raw.failureReason()).isEqualTo("old unmatched evidence");
                    });
        } finally {
            jdbcClient
                    .sql("DROP TRIGGER fail_second_rematch ON raw_trade_ingest")
                    .update();
            jdbcClient.sql("DROP FUNCTION fail_second_rematch()").update();
        }
        var recovered = service.rematchHeld(2);
        assertThat(recovered.normalized()).isEqualTo(1);
        assertThat(recovered.duplicate()).isZero();
        assertThat(tradeCount()).isEqualTo(2);
        assertThat(service.rematchHeld(2).processed()).isZero();
    }

    @Test
    @DisplayName("계속 실패하는 앞 raw가 다음 재매칭 후보를 막지 않는다")
    void advancesPastRepeatedlyUnmatchedRows() {
        seedComplex();
        jdbcClient.sql("""
                INSERT INTO raw_trade_ingest
                    (id, source, source_key, lawd_cd, deal_ymd, page_no, payload, payload_hash,
                     status, failure_reason, processed_at)
                SELECT id, 'RTMS', 'held-' || id, '11680', '202512', 1,
                    jsonb_build_object('aptNm', 'Sample Apartment', 'aptSeq', 'APT-501',
                        'dealAmount', '125,000', 'dealDay', 15, 'dealMonth', 12, 'dealYear', 2025,
                        'excluUseAr', 84.93, 'floor', 12, 'jibun', jibun, 'sggCd', '11680', 'umdCd', '10300'),
                    'hash-' || id, 'MATCH_FAILED', 'old unmatched evidence', '2025-12-01'::timestamptz
                FROM (VALUES (93001, '999-1'), (93002, '140-1')) AS held(id, jibun)
                """).update();
        var rawRepository = new JdbcRawTradeIngestRepository(jdbcClient);
        var service = new TradeMatchRematchService(
                rawRepository,
                transactionalProxy(new TradeMatchRematchFinalizer(
                        rawRepository,
                        new JdbcNormalizedTradeRepository(jdbcClient, transactionTemplate),
                        new JdbcComplexMatcher(jdbcClient),
                        ComplexMasterBootstrapper.noop(),
                        new JdbcTradeMatchEvidenceRepository(jdbcClient),
                        new RtmsRawTradeItemParser(new ObjectMapper()))));

        assertThat(service.rematchHeld(1).stillFailed()).isEqualTo(1);
        assertThat(service.rematchHeld(1).normalized()).isEqualTo(1);
        assertThat(rawRepository.findByStatus(RawTradeIngestStatus.MATCH_FAILED))
                .singleElement()
                .satisfies(raw -> assertThat(raw.id()).isEqualTo(93001L));
        assertThat(tradeCount()).isEqualTo(1);
    }

    @Test
    @DisplayName("MATCH_FAILED raw는 complex coverage 보강 후 외부 RTMS 재호출 없이 rematch되어 normalized trade가 된다")
    void rematchesHeldRawAfterComplexCoverageImprovesWithoutExternalFetch() {
        seedComplex();
        jdbcClient.sql("""
			INSERT INTO raw_trade_ingest (
			    id,
			    source,
			    source_key,
			    lawd_cd,
			    deal_ymd,
			    page_no,
			    payload,
			    payload_hash,
			    status,
			    failure_reason,
			    processed_at
			)
			VALUES (
			    93001,
			    'RTMS',
			    'held-source-key',
			    '11680',
			    '202512',
			    1,
			    '{"aptDong":"101","aptNm":"Sample Apartment","aptSeq":"APT-501","dealAmount":"125,000","dealDay":15,"dealMonth":12,"dealYear":2025,"excluUseAr":84.93,"floor":12,"jibun":"140-1","sggCd":"11680","umdCd":"10300"}',
			    'hash-held-source-key',
			    'MATCH_FAILED',
			    'old unmatched evidence',
			    now()
			)
			""").update();
        JdbcRawTradeIngestRepository rawRepository = new JdbcRawTradeIngestRepository(jdbcClient);
        JdbcTradeMatchEvidenceRepository evidenceRepository = new JdbcTradeMatchEvidenceRepository(jdbcClient);
        TradeMatchRematchService service = new TradeMatchRematchService(
                rawRepository,
                transactionalProxy(new TradeMatchRematchFinalizer(
                        rawRepository,
                        new JdbcNormalizedTradeRepository(jdbcClient, transactionTemplate),
                        new JdbcComplexMatcher(jdbcClient),
                        ComplexMasterBootstrapper.noop(),
                        evidenceRepository,
                        new RtmsRawTradeItemParser(new ObjectMapper()))));

        var result = service.rematchHeld(10);

        assertThat(result.processed()).isEqualTo(1);
        assertThat(result.normalized()).isEqualTo(1);
        assertThat(tradeCount()).isEqualTo(1);
        assertThat(rawRepository.findByStatus(RawTradeIngestStatus.NORMALIZED))
                .singleElement()
                .satisfies(raw -> assertThat(raw.id()).isEqualTo(93001L));
        var evidence = jdbcClient
                .sql(
                        "SELECT match_status, matched_complex_id FROM trade_match_evidence WHERE raw_ingest_id = :rawIngestId")
                .param("rawIngestId", 93001L)
                .query()
                .singleRow();
        assertThat(evidence)
                .containsEntry("match_status", TradeMatchStatus.MATCHED.name())
                .containsEntry("matched_complex_id", 501L);
    }

    @Test
    @DisplayName("MATCH_FAILED raw는 coordinate coverage 보강 후 rematch 중 complex를 bootstrap하고 normalized trade가 된다")
    void bootstrapsComplexDuringRematchAfterCoordinateCoverageImproves() {
        jdbcClient.sql("""
			INSERT INTO raw_trade_ingest (
			    id,
			    source,
			    source_key,
			    lawd_cd,
			    deal_ymd,
			    page_no,
			    payload,
			    payload_hash,
			    status,
			    failure_reason,
			    processed_at
			)
			VALUES (
			    93002,
			    'RTMS',
			    'held-source-key-bootstrap',
			    '11680',
			    '202512',
			    1,
			    '{"aptDong":"101","aptNm":"Sample Apartment","aptSeq":"APT-501","dealAmount":"125,000","dealDay":15,"dealMonth":12,"dealYear":2025,"excluUseAr":84.93,"floor":12,"jibun":"140-1","sggCd":"11680","umdCd":"10300"}',
			    'hash-held-source-key-bootstrap',
			    'MATCH_FAILED',
			    'old coordinate unavailable evidence',
			    now()
			)
			""").update();
        JdbcRawTradeIngestRepository rawRepository = new JdbcRawTradeIngestRepository(jdbcClient);
        JdbcTradeMatchEvidenceRepository evidenceRepository = new JdbcTradeMatchEvidenceRepository(jdbcClient);
        TradeMatchRematchService service = new TradeMatchRematchService(
                rawRepository,
                transactionalProxy(new TradeMatchRematchFinalizer(
                        rawRepository,
                        new JdbcNormalizedTradeRepository(jdbcClient, transactionTemplate),
                        new JdbcComplexMatcher(jdbcClient),
                        new JdbcComplexMasterBootstrapper(
                                jdbcClient,
                                pnu -> "1168010300101400001".equals(pnu)
                                        ? Optional.of(new ParcelCoordinate(
                                                new BigDecimal("37.5123000"), new BigDecimal("127.0456000")))
                                        : Optional.empty()),
                        evidenceRepository,
                        new RtmsRawTradeItemParser(new ObjectMapper()))));

        var result = service.rematchHeld(10);

        assertThat(result.processed()).isEqualTo(1);
        assertThat(result.normalized()).isEqualTo(1);
        assertThat(tradeCount()).isEqualTo(1);
        assertThat(complexCount()).isEqualTo(1);
        assertThat(rawRepository.findByStatus(RawTradeIngestStatus.NORMALIZED))
                .singleElement()
                .satisfies(raw -> assertThat(raw.id()).isEqualTo(93002L));
        var evidence = jdbcClient
                .sql(
                        "SELECT match_status, matched_complex_pk FROM trade_match_evidence WHERE raw_ingest_id = :rawIngestId")
                .param("rawIngestId", 93002L)
                .query()
                .singleRow();
        assertThat(evidence)
                .containsEntry("match_status", TradeMatchStatus.MATCHED.name())
                .containsEntry("matched_complex_pk", "RTMS:APT-501");
    }

    @SuppressWarnings("unchecked")
    private <T> T transactionalProxy(T target) {
        var proxy = new ProxyFactory(target);
        proxy.setProxyTargetClass(true);
        proxy.addAdvice(new TransactionInterceptor(
                (TransactionManager) new DataSourceTransactionManager(dataSource),
                new AnnotationTransactionAttributeSource()));
        return (T) proxy.getProxy();
    }

    private long complexCount() {
        return jdbcClient.sql("SELECT count(*) FROM complex").query(Long.class).single();
    }
}
