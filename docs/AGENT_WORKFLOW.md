# 에이전트 작업 기준

제품·API·데이터의 기준은 기존 정본 문서다. 이 문서는 스킬, 하네스, 검증의
연결을 설명한다. 현재 기능의 유지보수와 새로운 범위 확장을 구분한다.

## Clone 후 최초 설정

지원 환경은 macOS와 Linux의 POSIX shell이다. Windows에서는 WSL 안에 clone하고
WSL의 Python·Git·Codex CLI로 실행한다. Windows native shell은 검증하지 않았다.

1. Git, Python 3.11 이상, Codex를 설치하고 로그인한다. 앱에서 대화만 할 때는
   Codex CLI가 필수가 아니지만 자동 작업 도구의 `run`은 CLI를 사용한다.
2. clone한 폴더를 Codex 프로젝트로 열고 프로젝트 신뢰 설정을 확인한다.
   `AGENTS.md`, `.agents/skills/`, `.codex/agents/`, `.codex/config.toml`,
   `.codex/hooks.json`, `.codex/harness/`는 저장소와 함께 배포한다.
   개인 홈 디렉터리에 복사하거나 symlink를 만들 필요가 없다.
3. 저장소 루트에서 다음 점검을 실행한다.

   ```bash
   python3 .codex/harness/home doctor
   # CLI 자동 작업을 사용할 경우
   python3 .codex/harness/home doctor --cli
   # GitHub 발행 도구도 사용할 경우 (이 명령은 발행하지 않는다)
   python3 .codex/harness/home doctor --publish
   ```

4. 훅을 검토하고 신뢰한다. CLI에서는 `/hooks`로 새 훅을 확인한다. 프로젝트
   설정이 로드되어도 신뢰하지 않은 훅은 실행되지 않는다. 훅 정의가 변경되면
   다시 검토한다. `doctor`는 로그인하거나 신뢰 설정을 대신 변경하지 않는다.

`doctor`의 `Pass`는 로컬 파일·설정 구문·명령 존재 확인 결과다. Codex 계정 로그인,
실제 훅 활성화, 서비스 연결이나 앱 테스트 통과를 의미하지 않는다. Codex CLI는
`codex login`, GitHub 발행은 `gh auth login`과 Git 작성자 설정을 별도로 준비한다.
기존 개인 설정이나 조직 정책은 덮어쓰지 않는다.

공식 안내: [스킬 검색](https://developers.openai.com/codex/skills/),
[훅 검색과 신뢰](https://developers.openai.com/codex/hooks/).

### 앱 작업에 필요한 도구

| 작업 | 준비 |
| --- | --- |
| Java 서비스 | JDK 21, 저장소의 Gradle wrapper, DB 통합 검증용 Docker |
| public/admin web | Node.js 22, 해당 앱에서 `npm ci` |
| AI | `uv`, `apps/ai`에서 `uv sync --frozen --group test` |
| 로컬 서비스 실행 | Docker Compose와 `INFRA_AND_ENV.md`의 환경·DB 준비 절차 |
| GitHub PR | `gh`, 로그인, Git 작성자 정보와 origin 권한 |

`.env`, 개인 인증, provider 키, DB 데이터, 모델 파일은 Git에 포함하지 않는다.
앱 실행 준비는 해당 서비스의 example과 runbook을 따른다. clone setup은 DB를
초기화하거나 외부 provider를 호출하지 않는다. 외부 참조 저장소도 필요할 때만
`HOME_SEARCH_SOURCE_BACKEND`, `HOME_SEARCH_SOURCE_FRONTEND`,
`HOME_SEARCH_AI_REFERENCE`로 실제 경로를 지정한다. 마지막 참조는 현재 작업에서
사용자가 명시적으로 요청한 경우에만 읽을 수 있다. 이름을 바꾼 참조 checkout도
해당 변수를 설정하면 훅의 쓰기 차단 대상이 된다.

### 평소 사용

Codex에 목표와 인수 기준을 자연어로 요청하면 프로젝트 규칙에 따라 필요한
스킬을 사용한다. 명시적으로 선택할 때는 CLI의 `/skills` 또는 `$planning` 등
스킬 이름을 사용한다. 자동 작업 도구는 저장소 루트에서 시작한다.

```bash
python3 .codex/harness/home next
python3 .codex/harness/home plan <work-id>
python3 .codex/harness/home dry <work-id>
python3 .codex/harness/home run <work-id>
```

`<work-id>`는 `.codex/harness/worklog.toml`에 등록된 작업 ID다. `next`와 `plan`은
조회이고 `dry`는 실행 미리보기다. `run`은 작업용 checkout 생성, 구현·검증,
로컬 commit과 통합을 수행하므로 변경 사항을 먼저 정리한다. 자동 대상은 기존
`backend/frontend/both`와 승인된 preset 범위다. 일반 대화 작업은 등록 없이 가능하다.
push와 PR 생성은 명시적으로 요청한 경우에만 `--push` 또는 `--pr`로 실행한다.

작업 경로는 실행한 도구 파일이 속한 checkout을 기준으로 계산한다. 자동 작업의
기본 checkout은 그 안의 `.worktrees/`에 만들고, 보고서는 해당 checkout의
`.codex/harness/reports/`에 쓴다. linked worktree도 독립된 기준 경로를 사용한다.
훅은 실행 위치의 Git root를 찾아 하위 디렉터리에서도 같은 checkout을 사용한다.

다른 컴퓨터에서 받을 수 있도록 변경된 설정과 새 모듈·테스트·문서를 함께 commit하여
원격 저장소에 반영해야 한다. 로컬 변경이나 추적되지 않은 파일은 원격 clone에 포함되지 않는다.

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

실행 가능한 공통 목록은 `.codex/harness/verification_policy.py`가 관리한다.
PR lint·하네스 실행·CI 변경 분류가 서비스 소유 경로와 의존 관계를 공유한다.
CI 전용 shell 분류기는 두지 않는다.

```bash
python3 .codex/harness/verification_policy.py apps/web/src/example.tsx
python3 .codex/harness/verification_policy.py apps/ai/ai_service/example.py
python3 .codex/harness/verification_policy.py libs/security-jwt-core/src/example.java
# CI와 같은 서비스별 true/false 플래그 조회
python3 .codex/harness/verification_policy.py --github-output apps/web/src/example.tsx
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
명시한다.

DB 저장소 동작 테스트는 기존 `JdbcPostgresTestSupport`로 스키마를 한 번 준비하고
각 테스트의 데이터를 초기화한다. 테스트마다 전체 migration을 다시 수행하지
않는다. 버전 업그레이드·초기 데이터·스키마 변경 자체를 확인하는 테스트만
`JdbcMigrationTestSupport`를 사용한다. 일회성 이관 확인이나 workflow 문구 복제
검사는 남기지 않으며, 배포 도구의 실제 입력 거부·실패 처리와 실행 시 보호 조건은
기존 필수 검사에서 검증한다.

이 조회는 명령을 실행하지 않는다. 사용자·관리자·source-data·BFF는 각 서비스의
quality gate, web 두 앱은 lint/test/build, AI는 `uv run pytest`를 요구한다.
AI 검증 환경은 CI와 같이 `uv sync --frozen --group test`로 준비한다.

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

공통 목록은 로컬 기본 검사다. ML 이미지, live 연동, 성능, 배포·복구 검증은
해당 CI와 runbook을 추가 확인한다. Terraform은 해당 root의 backend 없는 init,
validate/test를 요구하며 apply는 포함하지 않는다. Compose 검사로 Terraform을
검증하지 않는다. 미실행 검증은 `not run`과 사유를 남긴다.

## 작업 깊이와 역할

- 작은 작업: 목표, 영향 범위, 인수 기준, 필요한 검증만 적는다.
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
  같은 체크리스트로 로컬 검토하고 독립 리뷰 미실행을 기록한다.
- 기존 worktree 자동 실행 대상은 `backend/frontend/both`다. 다른 서비스는
  명시적으로 허용된 preset 범위 또는 직접 작업에서 공통 검증을 사용한다.
  검증 목록 지원과 새 병렬 worker 지원을 혼동하지 않는다.

## 훅과 리뷰

자동 훅은 정해진 위험 동작을 검사하는 PreToolUse만 사용한다. 도구 실행 결과와
검증 실패는 원래 도구 출력에서 확인하며, 종료 시 추가 프로세스를 실행하지 않는다.
훅은 전체 권한 경계나 보안 격리 장치를 대체하지 않는다.

테스트 이름과 문서 용어는 한국어 우선 작성 원칙에 따라 리뷰한다. 별도 문구 검사나
소스·CSS 문자열 복제 테스트를 추가하지 않는다. 테스트는 동작과 오류 처리를 검증한다.
자동화 자체의 self-test는 관련 파일이 변경됐을 때 검증 목록에서 선택한다.
push·PR 준비 과정에서 같은 self-test 전체를 다시 실행하지 않는다.

리뷰는 새 회귀/기존 문제, 확인된 지적사항/미확인 의심을 구분한다. production
변경의 완료·PR에는 `보안 영향`과 `security-audit: 지적사항 = none|listed`를
실제 검토 범위와 함께 기록한다. 보안 검토는 서비스별 위협 모델을 따른다.

## 스킬과 정책 변경 검증

```bash
python3 .codex/harness/test_workflow_policy.py
python3 .codex/harness/test_clone_setup.py
python3 .codex/harness/skill_routing.py --self-test
python3 .codex/harness/pr_lint.py --self-test
```

회귀 테스트는 서비스별 검사 선택, 문서 계획 라우팅, 실제 npm script,
필수 문서 경로와 훅 출력을 검증한다. 실제 모델의 모든 작업 성공률을 보장하지는 않는다.
clone 검증은 공백·한글·shell 특수문자가 포함된 경로와 linked worktree에서
경로 계산, 훅 실행, 읽기 전용 참조 보호, 최초 점검과 dry-run을 확인한다.
