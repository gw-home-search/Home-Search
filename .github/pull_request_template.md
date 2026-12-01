<!-- PR 제목 예: [Feat] 지도 마커 조회 개선 -->

## 요약

상태: Pass|Partial|Fail
이번 PR은 <변경 목적을 한 문장으로 요약합니다>.

## 작업 범위

- backend:
- frontend:
- harness:
- docs/infra:

## 검증

검증:
<!-- 동작 변경·버그 수정에 사용한 RED/GREEN 근거가 있으면 여기에 적습니다. 단순 정리는 별도 RED 문서나 면제 사유가 필요하지 않습니다. -->
- `git diff --check` = not run (사유)

<!-- .codex/harness/verification_policy.py와 해당 CI/runbook에서 변경 범위의 검사만 선택하여 `명령` = pass|fail|not run (근거/사유)로 기록합니다. -->

<!-- property-data 변경 시 실제 통과를 확인한 뒤 Coverage: >=90%, Docs/OpenAPI: generated + verified를 기록합니다. -->

## 계약 영향

영향 없음

<!-- 또는: 영향 있음: <요약> -->

contract-reviewer:

## 보안 영향

보안 영향: 없음

<!-- 또는: 보안 영향: 있음: <요약> -->

security-audit: 지적사항 = none|listed

## 주요 위험

주요 위험: 없음
reviewer:

## 검증 공백

검증 공백: 없음|<미실행 항목과 사유>

## 잔여 위험

잔여 위험: 없음|<운영에서 추적할 위험>

## 다음 행동

다음 행동: GitHub draft PR에서 pr-lint와 기존 CI check를 확인합니다.

## 체크리스트

- [ ] main merge 자동화 없음
- [ ] main push 없음
- [ ] integration branch만 push
- [ ] draft PR
- [ ] public API URL/response 영향 확인
- [ ] DB migration 실행 내역 확인
- [ ] Open API 호출 내역 확인
- [ ] secrets 저장 없음
