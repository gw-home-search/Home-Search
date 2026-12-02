package com.home.infrastructure.persistence.ingest;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.util.UUID;
import org.flywaydb.core.api.MigrationVersion;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.dao.DataIntegrityViolationException;

class JdbcBuildingProfileProjectionMigrationTest extends JdbcMigrationTestSupport {
    @Test
    @DisplayName("projection의 과거 해시와 최소 권한을 보존하며 해시 없이 완료할 수 있다")
    void preservesHistoryAndPrivilegesWithoutRequiringComplexSnapshot() {
        flyway(null).clean();
        flyway(MigrationVersion.fromVersion("41")).migrate();
        UUID lineage = UUID.randomUUID();
        jdbcClient.sql("""
                    INSERT INTO building_register_collection_campaign
                      (collection_id,mode,strategy,to_complex_id,status,purpose,target_scope,
                       selection_seed,sample_size,completed_at)
                    VALUES (:id,'profile','COMPARE_RECAP_TITLE',1,'COMPLETED','PROFILE_DISCOVERY',
                            'VALIDATION_SAMPLE','seed',1,now())
                    """).param("id", lineage).update();
        jdbcClient.sql("""
                    INSERT INTO building_register_profile_parse_run
                      (parse_run_id,source_collection_id,parser_version,status,completed_at)
                    VALUES (:id,:id,'PROFILE_V2','COMPLETED',now())
                    """).param("id", lineage).update();
        jdbcClient.sql("""
                    INSERT INTO building_register_profile_analysis_run
                      (analysis_run_id,collection_id,parse_run_id,rules_version,status,completed_at)
                    VALUES (:id,:id,:id,'PROFILE_RULES_V1','COMPLETED',now())
                    """).param("id", lineage).update();
        jdbcClient.sql("""
                    INSERT INTO building_register_profile_projection_run
                      (projection_run_id,analysis_run_id,collection_id,parse_run_id,projection_version,
                       minimum_readiness,status,complex_snapshot_sha256,completed_at)
                    VALUES (:id,:id,:id,:id,'LEGACY',0.5,'COMPLETED',repeat('a',64),now())
                    """).param("id", lineage).update();

        flyway(null).migrate();

        assertThat(jdbcClient.sql("""
                    SELECT complex_snapshot_sha256 FROM building_register_profile_projection_run
                    WHERE projection_run_id=:id
                    """).param("id", lineage).query(String.class).single())
                .isEqualTo("a".repeat(64));
        jdbcClient.sql("""
                    INSERT INTO building_register_profile_projection_run
                      (projection_run_id,analysis_run_id,collection_id,parse_run_id,projection_version,
                       minimum_readiness,status,completed_at)
                    VALUES (gen_random_uuid(),:id,:id,:id,'CURRENT',0.5,'COMPLETED',now())
                    """).param("id", lineage).update();
        assertThatThrownBy(() -> jdbcClient.sql("""
                    UPDATE building_register_profile_projection_run SET completed_at=NULL
                    WHERE projection_version='CURRENT'
                    """).update()).isInstanceOf(DataIntegrityViolationException.class);
        assertThatThrownBy(() -> jdbcClient.sql("""
                    UPDATE building_register_profile_projection_run SET failure_reason='failed'
                    WHERE projection_version='CURRENT'
                    """).update()).isInstanceOf(DataIntegrityViolationException.class);

        assertThat(hasPrivilege("complex_building_register_profile", "SELECT,INSERT,UPDATE"))
                .isTrue();
        assertThat(hasPrivilege("complex_building_register_profile", "DELETE")).isFalse();
        assertThat(hasPrivilege("building_register_profile_archive_manifest", "SELECT"))
                .isFalse();
        assertThat(hasPrivilege("building_register_profile_archive_manifest", "INSERT,UPDATE,DELETE"))
                .isFalse();
    }

    private boolean hasPrivilege(String table, String privileges) {
        return jdbcClient
                .sql("""
                    SELECT has_table_privilege(
                      'home_search_property_runtime',CAST(:table AS text),CAST(:privileges AS text))
                    """)
                .param("table", "public." + table)
                .param("privileges", privileges)
                .query(Boolean.class)
                .single();
    }
}
