#!/usr/bin/env bash
set -Eeuo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
work="$(mktemp -d)"
cleanup() { find "${work}" -depth -delete 2>/dev/null || true; }
trap cleanup EXIT
mkdir -p "${work}/bin" "${work}/captured"

cat >"${work}/bin/psql" <<'SCRIPT'
#!/usr/bin/env bash
set -Eeuo pipefail
cat >/dev/null
cat "${MOCK_RTMS_JSON}"
SCRIPT
cat >"${work}/bin/aws" <<'SCRIPT'
#!/usr/bin/env bash
set -Eeuo pipefail
printf '%s\n' "$1 $2" >>"${MOCK_AWS_LOG}"
case "$1 $2" in
  's3 cp') cp "$3" "${MOCK_CAPTURE_DIR}/$(basename "$4")" ;;
  'ecs run-task')
    while [[ "$1" != --overrides ]]; do shift; done
    printf '%s\n' "$2" >"${MOCK_CAPTURE_DIR}/overrides.json"
    printf '%s\n' '{"tasks":[{"taskArn":"arn:aws:ecs:ap-northeast-2:123456789012:task/home-search-budget-production/test"}],"failures":[]}'
    ;;
  'ecs describe-tasks')
    printf '%s\n' '{"tasks":[{"lastStatus":"STOPPED","containers":[{"exitCode":0}]}],"failures":[]}'
    ;;
  *) exit 2 ;;
esac
SCRIPT
chmod 0555 "${work}/bin/psql" "${work}/bin/aws"

cat >"${work}/rtms.json" <<'JSON'
{"execution_count":2,"executions_terminal":true,"execution_dates_current":true,"failed_work_units":0,"unfinished_work_units":0,"raw_first_violations":0,"repeat_normalized_inserted_count":0,"unexplained_failed_matches":0,"nation_daily_fresh":true,"seoul_daily_fresh":true,"nation_rolling_fresh":true,"seoul_rolling_fresh":true,"seoul_rolling_item_count":20}
JSON
export PATH="${work}/bin:${PATH}"
export MOCK_AWS_LOG="${work}/aws.log"
export MOCK_RTMS_JSON="${work}/rtms.json"
export MOCK_CAPTURE_DIR="${work}/captured"
export HOME_BACKUP_PGHOST=127.0.0.1 HOME_BACKUP_PGPORT=15432 HOME_BACKUP_PGUSER=backup HOME_BACKUP_PGPASSWORD=secret
export HOME_RUNTIME_AUDIT_S3_URI=s3://home-search-budget-production-backup-123456789012/deployment-evidence/runtime-audit

id1=11111111-1111-4111-8111-111111111111
id2=22222222-2222-4222-8222-222222222222
sha="$(printf 'a%.0s' {1..40})"
run_task() {
  "${root}/infra/deploy/run-budget-ecs-task.sh" home-search-budget-production \
    "arn:aws:ecs:ap-northeast-2:123456789012:task-definition/home-search-budget-production-$1:1" budget-test "$2"
}
run_task property-flyway '["-target=42","validate"]' >/dev/null
jq -e '.containerOverrides == [{name:"property-flyway",command:["-target=42","validate"]}]' "${work}/captured/overrides.json" >/dev/null
for invalid in '["-target=41","validate"]' '["-target=42","migrate"]'; do
  : >"${MOCK_AWS_LOG}"
  if run_task property-flyway "${invalid}" >/dev/null 2>&1; then
    echo '상태: Fail - 승인되지 않은 Flyway override를 허용했습니다.' >&2
    exit 1
  fi
  [[ ! -s "${MOCK_AWS_LOG}" ]]
done

log_args="$(jq -cn --arg sha "${sha}" '["v1.0.24",$sha,"1770000000000"]')"
run_task runtime-log-audit "${log_args}" >/dev/null
jq -e --argjson args "${log_args}" '.containerOverrides == [{name:"runtime-log-audit",command:$args}]' "${work}/captured/overrides.json" >/dev/null

audit_args="$(jq -cn --arg sha "${sha}" --arg first "${id1}" --arg repeat "${id2}" '["v1.0.24",$sha,$first,$repeat]')"
run_task runtime-feature-audit "${audit_args}" >/dev/null
jq -e --argjson args "${audit_args}" '.containerOverrides == [{name:"runtime-feature-audit",command:$args}]' "${work}/captured/overrides.json" >/dev/null
for invalid in "$(jq -c '. + .[2:]' <<<"${audit_args}")" "$(jq -c '.[2] = "invalid-uuid"' <<<"${audit_args}")"; do
  : >"${MOCK_AWS_LOG}"
  if run_task runtime-feature-audit "${invalid}" >/dev/null 2>&1; then
    echo '상태: Fail - 잘못된 감사 인자를 ECS에 전달했습니다.' >&2
    exit 1
  fi
  [[ ! -s "${MOCK_AWS_LOG}" ]]
done
if run_task runtime-log-audit "$(jq -c '.[2] = "invalid-time"' <<<"${log_args}")" >/dev/null 2>&1; then
  echo '상태: Fail - 잘못된 로그 조회 시작 시각을 허용했습니다.' >&2
  exit 1
fi
[[ ! -s "${MOCK_AWS_LOG}" ]]

"${root}/infra/budget/run-runtime-feature-audit.sh" v1.0.24 "${sha}" "${id1}" "${id2}" >/dev/null
jq -e --arg sha "${sha}" '.status == "pass" and .release_tag == "v1.0.24" and .commit_sha == $sha
  and .checks.raw_first and .checks.duplicate_normalized_trades == 0' "${work}/captured/rtms-catchup.json" >/dev/null
[[ "$(cat "${MOCK_AWS_LOG}")" == 's3 cp' ]]

for field in raw_first_violations repeat_normalized_inserted_count; do
  jq --arg field "${field}" '.[$field] = 1' "${work}/rtms.json" >"${work}/failed.json"
  MOCK_RTMS_JSON="${work}/failed.json" "${root}/infra/budget/run-runtime-feature-audit.sh" v1.0.24 "${sha}" "${id1}" "${id2}" >/dev/null
  jq -e '.status == "fail"' "${work}/captured/rtms-catchup.json" >/dev/null
done

echo '상태: Pass - 감사 실행 인자와 RTMS raw-first·중복 실패 판정을 확인했습니다.'
