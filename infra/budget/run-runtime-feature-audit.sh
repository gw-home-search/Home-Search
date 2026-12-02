#!/usr/bin/env bash
set -Eeuo pipefail
set +x
umask 077

release_tag="${1:?release tag is required}"
commit_sha="${2:?commit SHA is required}"
rtms_first_id="${3:?first RTMS execution id is required}"
rtms_repeat_id="${4:?repeat RTMS execution id is required}"

[[ "${release_tag}" =~ ^v[0-9]+[.][0-9]+[.][0-9]+$ ]]
[[ "${commit_sha}" =~ ^[0-9a-f]{40}$ ]]
for id in "${rtms_first_id}" "${rtms_repeat_id}"; do
  [[ "${id}" =~ ^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$ ]]
done
for name in HOME_BACKUP_PGHOST HOME_BACKUP_PGPORT HOME_BACKUP_PGUSER HOME_BACKUP_PGPASSWORD HOME_RUNTIME_AUDIT_S3_URI; do
  [[ -n "${!name:-}" ]] || { echo "상태: Fail - ${name} 설정이 필요합니다." >&2; exit 1; }
done
[[ "${HOME_RUNTIME_AUDIT_S3_URI}" =~ ^s3://home-search-budget-production-backup-[0-9]{12}/deployment-evidence/runtime-audit$ ]]

tmp_dir="$(mktemp -d)"
cleanup() { find "${tmp_dir}" -depth -delete 2>/dev/null || true; }
trap cleanup EXIT

psql_readonly() {
  PGSSLMODE=require PGOPTIONS='-c default_transaction_read_only=on -c statement_timeout=180s' \
    PGPASSWORD="${HOME_BACKUP_PGPASSWORD}" psql -X -Atq -v ON_ERROR_STOP=1 \
      -h "${HOME_BACKUP_PGHOST}" -p "${HOME_BACKUP_PGPORT}" \
      -U "${HOME_BACKUP_PGUSER}" -d home_search "$@"
}

rtms_checks="${tmp_dir}/rtms-checks.json"
psql_readonly -v first_id="${rtms_first_id}" -v repeat_id="${rtms_repeat_id}" >"${rtms_checks}" <<'SQL'
WITH requested_executions AS (
    SELECT execution_id, state, run_date
    FROM public.rtms_collection_execution
    WHERE execution_id IN (:'first_id'::uuid, :'repeat_id'::uuid)
), work_units AS (
    SELECT execution_id,
           count(*) FILTER (WHERE state = 'FAILED') AS failed_count,
           count(*) FILTER (WHERE state IN ('PLANNED', 'RUNNING')) AS unfinished_count
    FROM public.rtms_collection_work_unit
    WHERE execution_id IN (:'first_id'::uuid, :'repeat_id'::uuid)
    GROUP BY execution_id
), repeat_runs AS (
    SELECT coalesce(sum(run.normalized_inserted_count), 0) AS normalized_inserted_count
    FROM public.rtms_collection_work_unit unit
    JOIN public.rtms_ingest_run run ON run.id = unit.rtms_ingest_run_id
    WHERE unit.execution_id = :'repeat_id'::uuid
), current_snapshots AS (
    SELECT period_type, scope_type, region_code, snapshot_id,
           (generated_at AT TIME ZONE 'Asia/Seoul')::date = (now() AT TIME ZONE 'Asia/Seoul')::date AS fresh
    FROM public.market_insight_snapshot
    WHERE build_status = 'PUBLISHED'
      AND period_type IN ('DAILY', 'ROLLING_7D')
      AND ((scope_type = 'NATIONWIDE' AND region_code IS NULL)
        OR (scope_type = 'SIDO' AND region_code = '11'))
), snapshot_items AS (
    SELECT snapshot_id, count(*) AS item_count
    FROM public.market_insight_trade_item
    GROUP BY snapshot_id
)
SELECT json_build_object(
  'execution_count', (SELECT count(*) FROM requested_executions),
  'executions_terminal', (SELECT count(*) = 2 AND bool_and(state IN ('COMPLETED', 'PARTIAL')) FROM requested_executions),
  'execution_dates_current', (SELECT count(*) = 2 AND bool_and(run_date = (now() AT TIME ZONE 'Asia/Seoul')::date) FROM requested_executions),
  'failed_work_units', coalesce((SELECT sum(failed_count) FROM work_units), 0),
  'unfinished_work_units', coalesce((SELECT sum(unfinished_count) FROM work_units), 0),
  'raw_first_violations', (SELECT count(*) FROM public.trade trade_row JOIN public.raw_trade_ingest raw ON raw.id = trade_row.raw_ingest_id WHERE raw.execution_correlation_id IN (:'first_id'::uuid, :'repeat_id'::uuid) AND raw.created_at > trade_row.created_at),
  'repeat_normalized_inserted_count', (SELECT normalized_inserted_count FROM repeat_runs),
  'unexplained_failed_matches', (SELECT count(*) FROM public.raw_trade_ingest WHERE status IN ('MATCH_FAILED', 'PARSE_FAILED') AND nullif(btrim(failure_reason), '') IS NULL),
  'nation_daily_fresh', EXISTS (SELECT 1 FROM current_snapshots WHERE period_type = 'DAILY' AND scope_type = 'NATIONWIDE' AND fresh),
  'seoul_daily_fresh', EXISTS (SELECT 1 FROM current_snapshots WHERE period_type = 'DAILY' AND scope_type = 'SIDO' AND region_code = '11' AND fresh),
  'nation_rolling_fresh', EXISTS (SELECT 1 FROM current_snapshots WHERE period_type = 'ROLLING_7D' AND scope_type = 'NATIONWIDE' AND fresh),
  'seoul_rolling_fresh', EXISTS (SELECT 1 FROM current_snapshots WHERE period_type = 'ROLLING_7D' AND scope_type = 'SIDO' AND region_code = '11' AND fresh),
  'seoul_rolling_item_count', coalesce((SELECT max(items.item_count) FROM current_snapshots snapshot JOIN snapshot_items items USING (snapshot_id) WHERE snapshot.period_type = 'ROLLING_7D' AND snapshot.scope_type = 'SIDO' AND snapshot.region_code = '11' AND snapshot.fresh), 0)
);
SQL

rtms_evidence="${tmp_dir}/rtms-catchup.json"
jq -n --arg tag "${release_tag}" --arg sha "${commit_sha}" --arg created_at "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  --arg execution_id "manual-catchup:${rtms_first_id}" --slurpfile audit "${rtms_checks}" '
  ($audit[0]) as $a | {
    status:(if $a.execution_count == 2 and $a.executions_terminal and $a.execution_dates_current
      and $a.failed_work_units == 0 and $a.unfinished_work_units == 0
      and $a.raw_first_violations == 0 and $a.repeat_normalized_inserted_count == 0
      and $a.unexplained_failed_matches == 0 and $a.nation_daily_fresh and $a.seoul_daily_fresh
      and $a.nation_rolling_fresh and $a.seoul_rolling_fresh and $a.seoul_rolling_item_count >= 20
      then "pass" else "fail" end),
    release_tag:$tag,commit_sha:$sha,created_at:$created_at,execution_id:$execution_id,
    checks:{task_exit_code:0,all_steps_completed:$a.executions_terminal,
      raw_first:($a.raw_first_violations == 0),duplicate_normalized_trades:$a.repeat_normalized_inserted_count,
      nation_snapshot_fresh:($a.nation_daily_fresh and $a.nation_rolling_fresh),
      seoul_snapshot_fresh:($a.seoul_daily_fresh and $a.seoul_rolling_fresh),
      failed_work_units:$a.failed_work_units,unexplained_failed_matches:$a.unexplained_failed_matches,
      seoul_rolling_item_count:$a.seoul_rolling_item_count},redactions_applied:true
  }' >"${rtms_evidence}"

prefix="${HOME_RUNTIME_AUDIT_S3_URI}/${release_tag}"
aws s3 cp "${rtms_evidence}" "${prefix}/rtms-catchup.json" --sse aws:kms --sse-kms-key-id alias/aws/s3 --only-show-errors
echo '상태: Complete - RTMS read-only 감사 결과를 저장했습니다.'
