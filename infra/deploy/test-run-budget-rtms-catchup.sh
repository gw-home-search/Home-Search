#!/usr/bin/env bash
set -Eeuo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
script="${root}/infra/deploy/run-budget-rtms-catchup.sh"
bash -n "${script}"
if bash "${script}" home-search-budget-production \
  arn:aws:ecs:ap-northeast-2:123456789012:task-definition/home-search-budget-production-rtms-daily-refresh:1 \
  test-started-by 00000000-0000-0000-0000-00000000000z 00000000-0000-0000-0000-000000000002 >/dev/null 2>&1; then
  echo '상태: Fail - canonical UUID가 아닌 RTMS request ID를 허용했습니다.' >&2
  exit 1
fi
echo '상태: Pass - RTMS catch-up이 유효하지 않은 request ID를 거부합니다.'
