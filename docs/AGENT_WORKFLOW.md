# 에이전트 작업 기준

제품·API·데이터의 기준은 기존 정본 문서다. 기본 작업은 대화에서 한 가지 문제를
확인하고, 관련 코드를 수정하고, 검증 결과를 함께 점검하는 흐름이다.

## 평소 작업

- 현재 요청의 범위가 명확하면 바로 점검·수정한다. 계획 문서, 작업 ID 등록,
  반복 재계획, 자동 구현·통합 도구를 먼저 실행할 필요가 없다.
- 한 번에 하나의 연결된 문제를 다룬다. 결과를 확인하기 전에 독립적인 정리나
  기능 작업으로 범위를 넓히지 않는다. 결정이 필요한 부분만 대화로 확인한다.
- 수정 중에는 관련 테스트로 확인하고, 완료 전에 해당 영역의 검증을 실행한다.
  실패와 미실행 항목을 숨기지 않는다.
- 미해결 결정·후속 작업은 이슈에, 완료 변경·실제 검증·영향·남은 위험은 PR에 모은다.
  관련 이슈가 있으면 PR에서 연결한다. 명확한 요청에 이슈 등록을 선행 조건으로 두지 않는다.
  PR 검사는 민감 파일·생성물 반입을 차단하며, 본문의
  정확한 제목이나 문구 형식을 판정하지 않는다. 별도 worklog, 실행 JSON,
  Markdown 보고서, 스킬 사용표는 만들지 않는다.
- 오래 유지할 제품·운영 결정만 정본 문서에 반영한다. 일회성 점검 결과를 문서로 쌓지 않는다.
- 일회성 확인은 기존 명령이나 임시 스크립트로 수행하고 정리한다. 실행 기록을 남기려고
  전용 CLI·테스트·CI 단계를 만들지 않는다. 상시 도구는 현재 반복 사용처가 있을 때만
  유지하고, 발견한 제품 버그는 해당 기능의 기존 테스트에서 재현한다.
- push와 PR 발행은 사용자가 요청한 경우에 실행한다. 일반 Git/`gh` 명령이나
  연결된 GitHub 도구를 사용하며, 자동 계획·구현을 거칠 필요가 없다.

## Clone 후 설정

Git과 Python 3.11 이상을 준비하고 clone한 폴더를 Codex 프로젝트로 연다.
`AGENTS.md`, `.agents/skills/`, `.codex/`는 저장소에서 직접 사용한다.
터미널에서 Codex를 사용할 때만 CLI 설치·로그인이 필요하다. GitHub 발행은
`gh` 또는 연결된 GitHub 도구의 인증과 저장소 권한을 준비한다.

프로젝트 신뢰와 훅 활성화는 Codex에서 확인한다. CLI에서는 `/hooks`로
새 훅을 검토한다. 개인 설정이나 조직 정책은 덮어쓰지 않는다.
지원 환경은 macOS/Linux의 POSIX shell과 Windows의 WSL이다.

| 작업 | 준비 |
| --- | --- |
| Java 서비스 | JDK 21, 저장소의 Gradle wrapper, DB 통합 검증용 Docker |
| public/admin web | `.nvmrc`의 Node.js 22, 해당 앱에서 `npm ci` |
| AI | `uv`, `apps/ai/.python-version`의 Python 3.13; `apps/ai`에서 `uv sync --frozen --group test` |
| 로컬 서비스 | Docker Compose와 `INFRA_AND_ENV.md`의 환경·DB 준비 절차 |

CI도 같은 버전 파일을 읽는다. nvm을 사용하면 저장소 루트에서 `nvm install && nvm use`로
Node를 선택한다. 다른 관리자나 직접 설치를 사용해도 `node --version`을 같은 기준에 맞춘다.

`.env`, 인증, provider 키, DB 데이터, 모델 파일은 Git에 포함하지 않는다.
로컬 Terraform 변수(`*.tfvars`, `*.tfvars.json`), state와 plan도 Git에서 제외한다.
공유할 입력 형식은 실제 값 없이 `*.example`로 관리한다.
외부 참조 저장소는 필요할 때만 `HOME_SEARCH_SOURCE_BACKEND`, `HOME_SEARCH_SOURCE_FRONTEND`,
`HOME_SEARCH_AI_REFERENCE`로 지정한다. 마지막 참조는 현재 작업에서 사용자가
명시적으로 요청한 경우에만 읽을 수 있으며, 참조 저장소는 읽기 전용이다.

## 서비스와 승인 범위

| 소유 경로 | 우선 확인할 문서 | 범위 |
| --- | --- | --- |
| `apps/property-data` | `ARCHITECTURE.md`, `DATA_STORAGE.md`, `API_CONTRACT.md` | 지도/거래, raw-first ingest, 승인된 insight/news |
| `apps/web` | `API_CONTRACT.md`, `MAP_DISPLAY_FLOW.md`, `UI_UX_MIGRATION.md` | 지도와 승인된 계정·관심 단지·뉴스·챗봇 UI |
| `apps/user/service` | `USER_SERVICE_PLAN.md`, `API_CONTRACT.md` | OAuth, JWT, 관심 단지, 승인된 구독/인박스 |
| `apps/admin/service`, `apps/admin/web` | `ARCHITECTURE.md`, `API_CONTRACT.md` | Session/RBAC와 내부 JWT 관리 경계 |
| `apps/source-data` | `COORDINATE_SOURCE_STRATEGY.md`, `DATA_STORAGE.md` | 독립 좌표 원천 데이터 |
| `apps/ai`, `apps/chat-bff` | `AI_SERVICE_PLAN.md`, `CHATBOT_API_CONTRACT.md` | 승인된 capability, JSON/SSE, 근거 검증 |
| `apps/ml` | `INFRA_AND_ENV.md` | 독립 모델 runtime 및 이미지 검증 |
| `infra` | `INFRA_AND_ENV.md`, 해당 배포/DR runbook | 환경별 검증, 승인된 운영 범위 |

승인된 기능도 공개 지도/거래 조회의 필수 의존성이 되어서는 안 된다. 기존
로그인·관심 단지·챗봇을 고치는 것은 새 기능 범위를 승인하는 것과 다르다.
서비스 데이터 소유권, 공개 계약 또는 데이터 해석을 바꾸면 기존 중단 조건을
적용한다. 이미 주어진 사용자 승인 범위는 다시 묻지 않는다.

## 검증 선택

검증 명령은 아래 서비스 기준과 각 앱의 Gradle task·npm script를 따른다.
CI 변경 분류기인 `.codex/harness/verification_policy.py`는 경로와 공유 의존성을
보고 실행할 서비스만 선택한다. 별도 명령·문서 목록을 생성하거나 검증을 실행하지 않는다.
PR 본문의 통과 문구가 실제 검증을 대신하지 않는다.
일반 infra 수정은 infra 검사로 확인하고, Postgres 초기화·Compose·좌표 schema처럼
백엔드 테스트가 사용하는 입력만 백엔드 검증에 연결한다. 이미지 검증과 main push의
전체 서비스 검증은 유지한다.

```bash
python3 .codex/harness/verification_policy.py apps/web/src/example.tsx
# CI와 같은 서비스별 true/false 플래그 조회; 경로 생략 시 stdin 사용
python3 .codex/harness/verification_policy.py libs/security-jwt-core/src/example.java
```

구현 중에는 변경 동작을 확인하는 좁은 테스트를 실행하고, 완료 전에 변경 영역의
gate를 한 번 통과시킨다. 관련 변경이 없다면 통과한 검사를 반복 실행하지 않는다.
자동화 도구만 바뀌면 도구 검사를 사용한다. CI workflow·분류 정책의 로컬 검증은
분류 회귀·action pinning·release eligibility 검사로 한정한다.
함께 변경한 앱의 검증은 계속 필요하며, CI에서는 정책 변경과 main push에 대한
전체 검증을 유지한다.

정리의 성과는 삭제한 줄 수보다 업무 흐름이 잘 읽히고 같은 규칙을 고칠 때
수정할 위치가 줄었는지로 판단한다. 한 상태에서 계산할 수 있는 값을 별도로
저장하지 않고, 실제로 같은 규칙만 모은다. 서로 다른 실패 의미와 트랜잭션·외부
시스템 경계는 명확하게 남긴다.

커버리지는 중요한 미검증 동작을 찾는 지표다. 클래스 존재, 단순 생성 후
`isNotNull`, 끝난 이관의 파일명·소스 문자열을 확인하는 테스트는 상시 gate에
남기지 않는다. 단순 설정 검사는 해당 서비스/infra의 기존 필수 검사로 합친다.
업무 분기, 인증·권한, 데이터 정합성, API 계약 검증은 유지한다.
실행 위임만 하는 bootstrap 클래스는 보고서와 gate에서 같은 목록으로 제외하되,
도메인·설정 클래스나 DTO를 이름만으로 새로 일괄 제외하지 않는다.
Java record 자동 생성 메서드는 JaCoCo의 기본 필터를 사용한다.
기존 커버리지 하한은 유지하고, 삭제한 테스트를 보충하려는 단순 호출 테스트는
추가하지 않는다.

property-data 커버리지 검사도 Gradle의 변경 감지를 따른다. 외부 SQL/설정 파일은
테스트 입력에 등록하여 변경 시 다시 실행한다. 테스트 코드·입력·산출물이 그대로면
기존 실행 결과를 재사용하며, 환경 문제 재현에 필요한 경우에만 `--rerun-tasks`를
명시한다. 같은 worktree의 공유 included-build 출력을 갱신하는 서비스 gate에
`--rerun-tasks`를 적용할 때는 순차 실행한다.

Gradle 10 전환 시에는 기존 Asciidoctor/Grolifant deprecation의 호환성을
확인한다. 과거 검증 수치를 현재 버전의 통과 근거로 사용하지 않는다.

DB 저장소 동작 테스트는 기존 `JdbcPostgresTestSupport`로 스키마를 한 번 준비하고
각 테스트의 데이터를 초기화한다. 테스트마다 전체 migration을 다시 수행하지
않는다. 버전 업그레이드·초기 데이터·스키마 변경 자체를 확인하는 테스트만
`JdbcMigrationTestSupport`를 사용한다. 일회성 이관 확인이나 workflow 문구 복제
검사는 남기지 않으며, 배포 도구의 실제 입력 거부·실패 처리와 실행 시 보호 조건은
기존 필수 검사에서 검증한다.

서비스별 완료 검증은 해당 앱 디렉터리에서 실행한다.

| 앱 | 완료 검증 |
| --- | --- |
| `apps/property-data` | `./gradlew backendQualityCheck` |
| `apps/user/service` | `./gradlew userServiceQualityCheck` |
| `apps/admin/service` | `./gradlew adminServiceQualityCheck` |
| `apps/source-data` | `./gradlew sourceDataQualityCheck` |
| `apps/chat-bff` | `./gradlew chatBffQualityCheck` |
| `apps/web`, `apps/admin/web` | `npm run lint && npm run test && npm run build` |
| `apps/ai` | `uv run pytest` |
| `apps/ml` | `python3 -m unittest discover -s tests -v` |

property-data의 좁은 검증은 앱 디렉터리에서 실행한다.

| 대상 | task |
| --- | --- |
| 일반 core 로직 | `:core:test` |
| JDBC/Flyway/PostGIS | `:core:persistenceTest` |
| 일반 API 로직 | `:api:test` |
| HTTP/DTO 계약 | `:api:apiContractTest` |
| REST Docs | `:api:restDocsTest`, `:api:apiDocsCheck` |
| 완료 검증 | `backendQualityCheck` |

Persistence 테스트는 `core/src/test/java`에 있으며 별도 source set이 아니다.
`core/build.gradle`의 package/class include를 따른다. 테스트 미발견, skip,
DB 연결 실패는 동작 RED가 아니다. 실제 테스트 이름·assertion·명령·결과를 남긴다.

위 명령은 로컬 기본 검사다. ML 이미지, live 연동, 성능, 배포·복구 검증은
해당 CI와 runbook을 추가 확인한다. Terraform은 해당 root의 backend 없는 init,
validate/test를 요구하며 apply는 포함하지 않는다. Compose 검사로 Terraform을
검증하지 않는다. 미실행 검증은 `not run`과 사유를 남긴다.

Infra는 변경 경계에 맞춰 `infra/test-compose-config.sh`,
`infra/postgres/verify-service-boundaries.sh`, `infra/nginx/test-property-public.sh`를
선택한다. 나머지 배포·복구 도구는 CI의 해당 검사와 소유 runbook을 따른다.

## 작업 깊이와 역할

- 작은 작업은 필요한 결정과 검증만 대화에서 확인한다. 별도 계획 양식은 없다.
- 배포 순서나 소비자 호환 기간에 실제 의존성이 있으면 작업을 나누고
  rollback/forward-fix 경계를 정한다. 폴더·서비스 수만으로 단계를 늘리지 않는다.
- 문서, 동작을 유지하는 리팩터링, 미사용 코드 삭제에는 기존 검증을 재사용한다.
  별도 RED, 면제 문서, 단계별 증빙 파일을 만들지 않는다. 동작 변경·버그 수정은
  실제 assertion이 실패하는 유효한 RED를 만들 수 있을 때 TDD를 적용한다.
- 업무 흐름은 기존 함수와 타입에서 먼저 드러낸다. 계층 규칙 때문에 인터페이스,
  policy, DTO, wrapper를 추가하지 않는다. 실제 소비자가 없는 enum 설명과
  사용되지 않는 옵션은 만들지 않고, 같은 의미의 반복만 합친다.
- `backend-api`는 property-data 전용이고 `frontend-web`은 public web 전용이다.
  다른 서비스에 이름만 보고 그대로 적용하지 않는다.
- 전문 에이전트는 현재 사용 권한과 도구가 허용할 때만 사용한다. 사용할 수 없으면
  현재 코드와 변경 diff를 직접 검토한다. 역할별 호출이나 인수인계 기록을 의무화하지 않는다.

## 훅과 리뷰

자동 훅은 정해진 위험 동작을 검사하는 PreToolUse만 사용한다. 도구 실행 결과와
검증 실패는 원래 도구 출력에서 확인하며, 종료 시 추가 프로세스를 실행하지 않는다.
훅은 전체 권한 경계나 보안 격리 장치를 대체하지 않는다.
일반 파일 수정에 정형 승인 문구를 요구하거나 대화 기록을 읽지 않는다.
브랜치·폴더 이름이나 현재 실행 위치로 backend/frontend 작업 권한을 추정하지 않는다.
위험 명령, 민감 파일 접근, 외부 참조·생성물 쓰기 차단은 유지한다. 실제 원격 발행,
공개 계약 변경, 데이터 손실 작업의 사용자 승인 기준은 `AGENTS.md`를 따른다.

테스트 이름과 문서 용어는 한국어 우선 작성 원칙에 따라 리뷰한다. 별도 문구 검사나
소스·CSS 문자열 복제 테스트를 추가하지 않는다. 테스트는 동작과 오류 처리를 검증한다.
도구의 self-test는 해당 도구를 바꿨을 때 실행한다.
push·PR 준비 과정에서 같은 self-test 전체를 다시 실행하지 않는다.

리뷰는 새 회귀/기존 문제, 확인된 지적사항/미확인 의심을 구분한다. PR의
`보안 영향`에 실제 검토 범위와 `security-audit: 지적사항 = none|listed`를 기록한다.
대화 응답은 결과와 필요한 지적사항만 간결하게 전달한다. 보안 검토는 서비스별 위협 모델을 따른다.

## 도구 변경 검증

변경한 도구의 기존 검사만 실행한다. 스킬·지침 문구만 고쳤다면 참조 경로와 정책의
일관성을 확인하며, 아래 검사를 일괄 실행하지 않는다.

| 변경 대상 | 검증 |
| --- | --- |
| CI 변경 분류 | `python3 .codex/harness/test_workflow_policy.py` |
| 훅 명령·payload·경로 처리 | `python3 .codex/harness/test_clone_setup.py`와 `python3 .codex/hooks/pre_tool_use_policy.py --self-test` |
| PR 파일 경로 보호 | `python3 .codex/harness/pr_lint.py --self-test` |

clone 검사는 공백·한글·shell 특수문자 경로와 linked worktree에서 실제 훅의 실행,
읽기 전용 참조 보호, 위험 명령 거부를 확인한다.
