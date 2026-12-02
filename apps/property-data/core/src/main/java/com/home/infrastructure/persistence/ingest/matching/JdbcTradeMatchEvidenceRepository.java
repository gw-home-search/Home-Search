package com.home.infrastructure.persistence.ingest.matching;

import com.home.application.ingest.matching.TradeMatchEvidenceCommand;
import com.home.application.ingest.matching.TradeMatchEvidenceRepository;
import java.util.List;
import java.util.Objects;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Repository;
import tools.jackson.core.JacksonException;
import tools.jackson.databind.ObjectMapper;

@Repository
public class JdbcTradeMatchEvidenceRepository implements TradeMatchEvidenceRepository {

    private final JdbcClient jdbcClient;
    private final ObjectMapper objectMapper;

    public JdbcTradeMatchEvidenceRepository(JdbcClient jdbcClient) {
        this(jdbcClient, new ObjectMapper());
    }

    @Autowired
    public JdbcTradeMatchEvidenceRepository(JdbcClient jdbcClient, ObjectMapper objectMapper) {
        this.jdbcClient = Objects.requireNonNull(jdbcClient);
        this.objectMapper = Objects.requireNonNull(objectMapper);
    }

    @Override
    public void save(TradeMatchEvidenceCommand command) {
        Objects.requireNonNull(command, "command is required");
        jdbcClient
                .sql("""
			INSERT INTO trade_match_evidence (
			    raw_ingest_id,
			    source,
			    raw_jibun,
			    normalized_jibun,
			    sgg_cd,
			    umd_cd,
			    land_code,
			    bonbun,
			    bubun,
			    derived_pnu,
			    pnu_unavailable_reason,
			    apt_seq,
			    apt_name,
			    match_status,
			    match_path,
			    matched_complex_id,
			    matched_complex_pk,
			    candidate_count,
			    candidate_complex_ids,
			    failure_reason
			)
			VALUES (
			    :rawIngestId,
			    :source,
			    :rawJibun,
			    :normalizedJibun,
			    :sggCd,
			    :umdCd,
			    :landCode,
			    :bonbun,
			    :bubun,
			    :derivedPnu,
			    :pnuUnavailableReason,
			    :aptSeq,
			    :aptName,
			    :matchStatus,
			    :matchPath,
			    :matchedComplexId,
			    :matchedComplexPk,
			    :candidateCount,
			    CAST(:candidateComplexIds AS jsonb),
			    :failureReason
			)
			ON CONFLICT (raw_ingest_id) DO UPDATE
			SET source = EXCLUDED.source,
			    raw_jibun = EXCLUDED.raw_jibun,
			    normalized_jibun = EXCLUDED.normalized_jibun,
			    sgg_cd = EXCLUDED.sgg_cd,
			    umd_cd = EXCLUDED.umd_cd,
			    land_code = EXCLUDED.land_code,
			    bonbun = EXCLUDED.bonbun,
			    bubun = EXCLUDED.bubun,
			    derived_pnu = EXCLUDED.derived_pnu,
			    pnu_unavailable_reason = EXCLUDED.pnu_unavailable_reason,
			    apt_seq = EXCLUDED.apt_seq,
			    apt_name = EXCLUDED.apt_name,
			    match_status = EXCLUDED.match_status,
			    match_path = EXCLUDED.match_path,
			    matched_complex_id = EXCLUDED.matched_complex_id,
			    matched_complex_pk = EXCLUDED.matched_complex_pk,
			    candidate_count = EXCLUDED.candidate_count,
			    candidate_complex_ids = EXCLUDED.candidate_complex_ids,
			    failure_reason = EXCLUDED.failure_reason
			""")
                .param("rawIngestId", command.rawIngestId())
                .param("source", command.source())
                .param("rawJibun", command.rawJibun())
                .param("normalizedJibun", command.normalizedJibun())
                .param("sggCd", command.sggCd())
                .param("umdCd", command.umdCd())
                .param("landCode", command.landCode())
                .param("bonbun", command.bonbun())
                .param("bubun", command.bubun())
                .param("derivedPnu", command.derivedPnu())
                .param("pnuUnavailableReason", command.pnuUnavailableReason())
                .param("aptSeq", command.aptSeq())
                .param("aptName", command.aptName())
                .param("matchStatus", command.matchStatus().name())
                .param("matchPath", command.matchPath())
                .param("matchedComplexId", command.matchedComplexId())
                .param("matchedComplexPk", command.matchedComplexPk())
                .param("candidateCount", command.candidateCount())
                .param("candidateComplexIds", candidateJson(command.candidateComplexIds()))
                .param("failureReason", command.failureReason())
                .update();
    }

    private String candidateJson(List<Long> candidateComplexIds) {
        try {
            return objectMapper.writeValueAsString(candidateComplexIds);
        } catch (JacksonException exception) {
            throw new IllegalStateException("Failed to serialize trade match candidate ids", exception);
        }
    }
}
