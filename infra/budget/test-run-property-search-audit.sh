#!/usr/bin/env bash
set -Eeuo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
script="${root}/infra/budget/run-property-search-audit.sh"
tmp_dir="$(mktemp -d)"
cleanup() { find "${tmp_dir}" -depth -delete 2>/dev/null || true; }
trap cleanup EXIT
mkdir "${tmp_dir}/bin" "${tmp_dir}/s3"

data='{"complex":{"rows":10,"identity_checksum":"a"},"complex_name_alias":{"rows":20,"identity_checksum":"b"},"parcel":{"rows":30,"identity_checksum":"c"},"trade":{"rows":40,"identity_checksum":"d"}}'
cat >"${tmp_dir}/bin/psql" <<'SH'
#!/usr/bin/env bash
cat "${FAKE_PSQL_JSON}"
SH
cat >"${tmp_dir}/bin/aws" <<'SH'
#!/usr/bin/env bash
[[ "$1 $2" == 's3 cp' ]]
source_path="$3"; destination="$4"
if [[ "${source_path}" == s3://* ]]; then
  cp "${FAKE_S3_ROOT}/before.json" "${destination}"
else
  cp "${source_path}" "${FAKE_S3_ROOT}/${AUDIT_PHASE}.json"
fi
SH
chmod +x "${tmp_dir}/bin/psql" "${tmp_dir}/bin/aws"

export PATH="${tmp_dir}/bin:${PATH}" FAKE_S3_ROOT="${tmp_dir}/s3"
export HOME_BACKUP_PGHOST=database HOME_BACKUP_PGPORT=5432 HOME_BACKUP_PGUSER=backup HOME_BACKUP_PGPASSWORD=password
export HOME_BACKUP_S3_URI=s3://home-search-budget-production-backup-123456789012/logical
run_audit() {
  FAKE_PSQL_JSON="$2" AUDIT_PHASE="$1" bash "${script}" "$1" "$3"
}

versions_after="$(seq 1 42 | grep -v '^3$' | jq -Rsc 'split("\n")[:-1] | map(tonumber)')"
jq -n --argjson versions "${versions_after}" --argjson data "${data}" \
  '{status:"pass",history:[$versions[] | {version:.,type:"SQL",success:true}],data:$data}' >"${tmp_dir}/after-input.json"
for previous_version in 39 40 41; do
  jq --argjson previous "${previous_version}" '.history |= map(select(.version <= $previous))' \
    "${tmp_dir}/after-input.json" >"${tmp_dir}/before-input.json"
  run_audit before "${tmp_dir}/before-input.json" v1.0.11 >/dev/null
  run_audit after "${tmp_dir}/after-input.json" v1.0.11 >/dev/null
  jq -e --argjson previous "${previous_version}" '.previous_version == $previous and .target_version == 42' "${tmp_dir}/s3/after.json" >/dev/null
done

rm "${tmp_dir}/s3/before.json" "${tmp_dir}/s3/after.json"
run_audit before "${tmp_dir}/after-input.json" v1.0.12 >/dev/null
run_audit after "${tmp_dir}/after-input.json" v1.0.12 >/dev/null
jq -e '.previous_version == 42 and .target_version == 42' "${tmp_dir}/s3/after.json" >/dev/null

for invalid in 'del(.history[0])' '.history |= reverse' 'del(.history[-1])' '.data.trade.rows = 41'; do
  jq "${invalid}" "${tmp_dir}/after-input.json" >"${tmp_dir}/invalid-input.json"
  if run_audit after "${tmp_dir}/invalid-input.json" v1.0.12 >/dev/null 2>&1; then
    echo '상태: Fail - 불완전한 history 또는 data identity 변경을 허용했습니다.' >&2
    exit 1
  fi
done
echo '상태: Pass - V39/V40/V41→V42 및 V42 재실행 history와 data identity audit를 확인했습니다.'
