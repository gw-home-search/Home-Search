#!/usr/bin/env bash
set -Eeuo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

"${root}/infra/deploy/test-read-budget-production-phase.sh"
"${root}/infra/deploy/test-select-budget-production-foundation-pins.sh"
"${root}/infra/deploy/test-recover-budget-production-tainted-ssm.sh"
"${root}/infra/deploy/test-import-budget-production-retained-ssm.sh"
"${root}/infra/deploy/test-reconcile-budget-production-budget-notifications.sh"
"${root}/infra/bootstrap/test-normalize-budget-generated-values.sh"
"${root}/infra/deploy/test-run-budget-generated-value-normalization.sh"
"${root}/infra/deploy/test-wait-budget-platform-services-healthy.sh"
bash "${root}/infra/deploy/test-verify-budget-production-rollout-plan.sh"
bash "${root}/infra/deploy/test-run-ai-canary.sh"
bash "${root}/infra/deploy/test-build-budget-production-incremental-ready-evidence.sh"
bash "${root}/infra/budget/test-run-property-search-audit.sh"
bash "${root}/infra/budget/test-run-runtime-feature-audit.sh"
bash "${root}/infra/budget/test-run-runtime-log-audit.sh"
echo '상태: Pass - budget 배포 도구의 입력 검증, 허용 범위, 실패 처리를 확인했습니다.'
