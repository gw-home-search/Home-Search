# Home Search

아파트 실거래 데이터를 수집하고 안전하게 정규화하여 지도에서 탐색할 수 있도록 제공하는 부동산 검색 프로젝트입니다.

## 핵심 흐름

```text
RTMS 수집 → 원본 저장 → 단지 매칭·중복 처리 → 정규화 거래 → 지도·검색·상세 조회
```

운영 거래는 `complex_id`로 연결합니다. 원천 식별자와 매칭 실패 근거는 재처리·감사를
위해 보존합니다. 공개 API 계약과 데이터 안전 규칙은 [정본 문서](docs/README.md)를 따릅니다.

## 기술 스택

| 영역 | 기술 |
| --- | --- |
| Backend | Java 21, Spring Boot 4.1, Gradle, JDBC, Flyway |
| Frontend | React 19, TypeScript, Vite, Vitest |
| Data | PostgreSQL, PostGIS, Redis |
| Infra | Docker Compose, Prometheus, Loki, Grafana |
| Quality | JUnit, Testcontainers, JaCoCo, REST Docs, OpenAPI |

## 저장소 구조

```text
home-search/
├── apps/
│   ├── property-data/
│   │   ├── core/  # domain, application, persistence, external clients
│   │   ├── api/   # Spring Boot HTTP API runtime
│   │   └── batch/ # Spring Batch run-and-exit runtime
│   ├── user/service/  # OAuth, JWT, favorite service
│   ├── admin/     # 관리자 service와 web
│   ├── source-data/   # coordinate-source migration operations
│   ├── ai/       # 근거 기반 챗봇
│   ├── chat-bff/ # 인증·요청 제한·챗봇 API
│   ├── ml/       # 선택적 모델 추론
│   └── web/       # React 지도 중심 UI
├── libs/          # 실제 서비스들이 공유하는 계약·정책
├── docs/          # 아키텍처, 데이터 저장, API 계약 문서
└── infra/         # 로컬 Docker, PostGIS, Redis, 모니터링
```

## 개발 시작

작업할 서비스의 도구만 준비합니다. Java 서비스는 JDK 21과 Gradle wrapper,
웹은 [.nvmrc](.nvmrc)의 Node.js 22, AI는 `uv`와
[.python-version](apps/ai/.python-version)의 Python 3.13을 기준으로 합니다.
DB 통합 테스트와 로컬 서비스 실행에는 Docker가 필요합니다.
상세 준비 조건과 서비스별 검증 명령은 [작업 기준](docs/AGENT_WORKFLOW.md)을 따릅니다.

웹 개발 서버는 저장소 루트에서 다음과 같이 실행합니다.

```bash
cd apps/web
npm ci
npm run dev
```

지도 SDK 키, API·DB 준비와 선택적 챗봇 실행은
[로컬 환경 안내](docs/INFRA_AND_ENV.md)를 따릅니다. 실제 키와 로컬 설정은 Git에 넣지 않습니다.

Codex 사용 시 clone한 폴더를 열고 프로젝트와 훅의 신뢰 설정을 확인합니다.
프로젝트 훅에는 Python 3.11 이상이 필요합니다. 계획 파일이나 작업 등록 없이
대화에서 범위를 정해 수정·검증하고, 완료 기록은 PR에 모읍니다.

## 작업과 검증

변경한 동작의 테스트로 확인하고, 완료 전에 해당 서비스의 검증을 한 번 실행합니다.
문서·도구만 바뀌면 관련 검사만 실행합니다. 검사 선택과 명령은
[검증 기준](docs/AGENT_WORKFLOW.md#검증-선택), 제품·계약·운영 문서는
[문서 진입점](docs/README.md)에서 확인합니다.
