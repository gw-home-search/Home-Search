# Architecture Baseline


## 현재 책임과 호출 흐름

| 경계 | 책임 | 코드에서 따라갈 경로 |
|---|---|---|
| `apps/property-data/api` | 공개 지도·검색·단지·거래 조회 | Controller → 기능별 application service → reader → JDBC/cache → 응답 DTO |
| `apps/property-data/batch` | RTMS 수집과 projection 발행 | Tasklet → workset → 월별 수집 → raw/정규화 저장 → 실행 결과 |
| `apps/source-data` | 좌표 원천 snapshot과 schema | 명시적 migration/import → staging·checkpoint → 검증 → publish |
| `apps/web` | 지도 탐색과 공개 조회 화면 | 사용자 이벤트 → feature hook → API adapter → 실제 표시 컴포넌트 |
| `apps/user/service` | OAuth·토큰·관심단지·사용자 구독 | app/worker → application → 소유 DB |
| `apps/admin` | 관리자 화면과 운영 명령 | Session/RBAC/CSRF → 계정·권한·감사는 소유 DB, property 운영은 내부 JWT → property-data |
| `apps/chat-bff` / `apps/ai` | 인증된 챗봇과 근거 기반 답변 | JWT·요청 제한 → engine → 허용된 도구·근거 검증 → JSON/SSE |
| `apps/ml` | 모델 추론 | prediction request → F37 predictor → prediction response |
| `libs` | 여러 실행 단위가 사용하는 명시적 계약·정책 | 실제 소비자가 있는 JWT/auth/ingest 규칙 |

수집의 핵심은 `RtmsMonthlyRefreshTasklet` → `RtmsRefreshWorksetPlanner` →
`RtmsMonthlyRefreshUseCase` → `OpenApiTradeIngestService` →
`TradeIngestItemProcessor`다. `RawReceiptService`는 별도 transaction으로 원본을
먼저 저장하고, `TradeIngestFinalizer`가 취소·중복·파싱·매칭 결과와 정규화 거래를
저장한다. Batch workset이 월별 실행 순서와 재시작을 소유한다.

지도 읽기는 `MapController` → `MapQueryUseCase` → marker repository다.
요청은 active projection generation만 읽고, projection 작성·발행은 별도 Batch가
담당한다. 단지 상세·거래·검색은 각자의 service와 reader로 바로 연결한다.

배포·데이터 소유권은 아래 경계를 따른다. 선택적 원본 저장소의 위치는
[AGENT_WORKFLOW.md](AGENT_WORKFLOW.md)에 있으며 일반 개발에 필요하지 않다.

Current Java platform baseline:

- All Java builds and local Java application containers use Java 21.
- property-data, user-service, admin-service, and source-data use Spring Boot
  4.1.0.
- Jackson data binding uses Jackson 3 (`tools.jackson`); Jackson annotations
  retain the supported `com.fasterxml.jackson.annotation` package.
- Property/user runtime artifacts remain Flyway-free. Admin/source migration
  operations own explicit Flyway execution.

## Implemented Property-data Shape

`apps/property-data`의 현재 모듈과 실행 경계:

```text
apps/property-data
├── core/
│   └── src/main/java/com/home
│       ├── application/
│       ├── domain/
│       └── infrastructure/
│           ├── external/
│           ├── persistence/
│           └── cache/
├── api/
│   └── src/main/java/com/home
│       ├── HomeSearchApiApplication.java
│       ├── infrastructure/web/
│       ├── infrastructure/scheduling/
│       └── global/
├── batch/
│   └── src/main/java/com/home/batch
│       ├── PropertyDataBatchApplication.java
│       ├── launch/
│       └── rtms/
├── db/
│   ├── flyway.conf
│   └── migration/api/
│       └── external SQL-only Flyway catalog
└── ops/
    ├── property-flyway.sh
    └── property-deployment-preflight.sh
```

Public read behavior is split by change reason. Application packages are
`search`, `regionnavigation`, `propertydetail`, and `tradehistory`; matching
JDBC adapters and web controllers use the same feature names. Nearby-place
lookup depends on the narrow `ComplexCenterReader` port instead of a combined
property-read facade. Public URL and JSON contracts remain unchanged.

Region and trade-history composite reads use read-only `REPEATABLE_READ`
transactions to keep each response on one database snapshot. Keep these
transactions short and account for their MVCC cost when changing queries.

`apps/property-data` is the property-data-service boundary. `core`, `api`, and `batch`
are internal module or execution-mode boundaries
inside that service and keep one `home_search` database ownership model.

The API and Batch applications are separate composition roots. API composes HTTP and
map-serving adapters, while Batch composes the daily RTMS job, tasklets, ingest use
cases, persistence adapters, and operational notification. Daily RTMS ingest is owned
only by the packaged Batch process; API does not register an RTMS scheduler even when
the removed legacy property is supplied.

`core` remains a physical Gradle module shared by those two composition roots. Further
domain/application/infrastructure module extraction requires a follow-up ADR and is not
part of the current runtime separation.

Spring Boot runtime ownership and framework annotation boundaries are separate
concerns. Domain code remains pure Java. Application services may use Spring
`@Service` and `@Transactional` so registration and transaction ownership are
visible at the use-case boundary, but application code must not depend on Spring
Data, JDBC, web APIs, JPA, or infrastructure implementations. Ordinary adapters
use component/repository registration. API and Batch remain explicit composition
roots for execution-mode imports, SecurityFilterChain, conditional cache,
executors, and external clients; configuration classes do not manually construct
every use case.

API와 Batch는 모든 profile에서 Flyway 자동 실행을 끈다. `home_search` schema
변경은 pinned official Flyway container가 외부 `db/migration/api` SQL catalog를
read-only mount해 수행한다. Flyway dependency와 migration SQL은 API/core/Batch
runtime artifact에 포함되지 않는다.

The build enforces the final architecture boundary: domain source cannot import
application, infrastructure, Spring, JDBC, JPA, or Flyway; application source
may import only Spring `@Service` and `@Transactional`; web source cannot import
persistence adapters directly; transactional application services and methods
cannot be `final`.

Migration version 8의 `complex.display_name`/generated `search_name`은 내부 검색
projection이다. 검색 matching과 ranking에는 사용할 수 있지만 기존 public
response의 `complexName`은 계속
`COALESCE(NULLIF(BTRIM(trade_name), ''), name)` 의미를 유지한다. Optional
Detail response는 기존 `name`/`tradeName`을 유지하면서 optional
`displayName`만 additive로 공개한다. Web title은 `displayName ?? name`을
사용하고 map marker source name과 기존 `complexName` 의미는 변경하지 않는다.

현재 `home_search`는 `public` domain table, `batch` Spring Batch metadata,
`public.flyway_schema_history` 하나를 유지한다. schema별 history 또는 Batch
metadata 물리 DB 분리는 실제 운영 격리 요구가 생길 때 후속 ADR로 검토한다.

## Coordinate Source Boundary

Home Search separates databases even when one PostgreSQL cluster hosts them:

- `home_search`: property-data API, Batch, and domain evidence.
- `home_search_admin`: admin accounts, RBAC, Session, and security audit.
- `home_search_coordinate_source`: coordinate snapshot/import state.
- `home_search_user`: OAuth identity and refresh-token state owned by
  user-service.

Every database has separate migrator and runtime/import/reader roles. API and
Batch processes keep `spring.flyway.enabled=false`; only explicit run-and-exit
migration artifacts own Flyway history.

## User And AI Service Boundaries

`apps/user/service/{core,app}` is an independent Gradle build and
deployment unit. It owns identity, refresh tokens, and favorite complexes in
`home_search_user.users`; property-data and
admin-service never read that database. Its RS256 user keys, issuer, and
audience are distinct from the admin internal JWT boundary. JPA entities,
Spring Data repositories, adapters, and the PostgreSQL identity lock live in
`core`; `app` owns Spring Boot, HTTP, OAuth, Security, cookies, and composition.
User Flyway runs only from the external Docker CLI against `db/migration/user`.

Reusable user-token claim verification lives in the pure Java
`libs/user-auth-contract` library on top of `security-jwt-core`. Consumer APIs
load allowlisted public keys locally and derive `userId` only from a fully
verified `sub`; they do not call user-service during token verification.

The nearby-place gateway is provider-neutral outside
`infrastructure/external/kakao`. Property-data owns the server-only Kakao key,
Redis quota/cache policy, and
`GET /api/v1/complex/{complexId}/nearby-places`; it does not persist place
results in PostgreSQL. Category cache entries expire within 24 hours and a
Seoul-day request budget fails closed when the Redis quota guard is unavailable.

`apps/ai` is an independent FastAPI deployment. Home Search facts enter only
through the `ai_read` read-only contract; dataset metadata, quality evidence,
POI/reference snapshots, legal corpus, chunks, and embeddings are ai-service-owned.
Feature code does not query property-data tables directly. AI does not call
ml-inference directly. Conversation state is
browser-owned IndexedDB data; the BFF and ai-service receive only a bounded recent
context per request and do not persist question or answer text.

```text
Browser -> user-service OAuth/JWT
Browser -> user-service authenticated favorites
Browser -> property-data public map/trade (unauthenticated)
Browser IndexedDB -> bounded conversationContext -> authenticated chatbot BFF
Browser -> authenticated chatbot BFF -> ai-service JSON/SSE
ai-service -> ai_read views (SELECT only)
ai-service -> home_search_ai reference/quality/RAG data
```

The optional ai-service supervisor graph decomposes one admitted question into
at most four allowlisted goals. The server, not the LLM, owns dependency edges,
wave limits, ordering, and duplicate-result invariants. Light goals run at most
two at a time; recommendation and comparison are isolated. Only an explicit
recommendation-to-comparison follow-up reference can create a dependency. The
graph is compiled without a checkpointer or store and keeps the legacy engine
as the default and rollback path.

## Budget production deployment view

논리 service/database ownership은 그대로 유지하면서 물리 runtime만 하나의
`t3a.large`와 PostgreSQL process에 배치할 수 있다. 이 예외 profile은
`BUDGET_PRODUCTION_ARCHITECTURE.md`가 정의한다. DB/role과 execution role은
service별로 분리하며 cross-database join/FK, public DB/cache/admin route는 계속
금지한다. 기존 HA Production topology와 state는 변경하지 않는다.

## Market Insight And Digest Expansion

Property-data keeps insight calculation and news integration inside its
existing service boundary:

```text
RTMS batch -> collection execution/work-unit evidence -> insight snapshot
NAVER API HUB -> property batch -> PostgreSQL news evidence/snapshot
                                      -> Redis current/last-good pointer
property public API -> web MapApp /insights rail mode
property public API -> user batch -> user inbox / SES
```

The `core` module owns `domain.insight`, `application.insight`, feature-local
JDBC snapshot adapters, the NAVER adapter, and news cache adapters. The `api`
module owns only public insight/news HTTP DTOs and controllers. The `batch`
module owns collection evidence lifecycle and insight/news job composition.
Existing map/search/detail/trade packages must not import insight packages.
The web composition root may coordinate the feature-local insight rail with
the existing detail selection and map focus ports; map marker repositories and
runtime hooks remain independent of insight storage and request state.

News collection uses the same run-and-exit Batch boundary but not the RTMS
daily chain. The repository defines `marketNewsGeneralJob`,
`marketNewsMajorComplexJob`, restartable `marketNewsMorningJob`,
`marketNewsMajorSelectionJob`, `marketNewsRetentionJob`,
`marketNewsQualitySampleJob`, and the operator-triggered
`marketNewsWithdrawalJob`. Terraform owns fail-closed EventBridge Scheduler
targets for three standalone general runs, the 06:30 general-to-major chain,
Monday selection, and retention. Collection schedules and the public API have
separate enable flags. The API runtime does not register any of these schedules.

The operational daily chain is:

```text
rtmsDailyRefreshJob
  -> complete DAILY/NATIONWIDE collection evidence
  -> daily insight step
  -> rolling 7-day insight step
  -> atomic nationwide + 17 SIDO publication
```

The rolling step uses only the latest execution whose `runDate` exactly
matches the batch date. It derives `periodStart=runDate-6 days` from structured
raw registration/cancellation dates and joins canonical trades by source
identity. Registration-based sections prefer `registration_date`; an
uncanceled trade without a usable registration date falls back to its
canonical `trade.deal_date`. Cancellation sections continue to require
`cancellation_date`, and canceled trades never enter the other five sections.
Those five sections only admit current contracts within one calendar month of
`runDate`. Exact-area record/rise/fall calculations require the immediately
previous contract date for the same `(complex_id, excl_area)` to be within six
calendar months of the current contract; record-high still compares against
the all-time maximum after that comparability gate passes.
The job does not schedule work in the API runtime and does
not make map/search/detail repositories depend on snapshot state.
A rejected daily insight result fails the batch step, so the rolling step never
runs after an incomplete daily publication. The calendar-week generation and read
pipeline has been retired; the public `/weekly` route reads rolling snapshots.
Historical `WEEKLY` snapshots and their V18 execution lineage remain intact.

User-service keeps subscription/inbox/delivery domain and persistence in
`core`, authenticated subscription/inbox HTTP in `app`, and delivery execution
in a separate `batch` composition root. The batch calls property-data over HTTP
and does not receive property database credentials, OAuth client secrets, or a
JWT private key.

The backend should connect to the coordinate source database through a dedicated
coordinate lookup component. It should not copy nationwide coordinate snapshots
into `home_search`, and it should not treat
`home_search.reference.parcel_coordinate_snapshot` as the operational coordinate
model.

RTMS master bootstrap should flow through:

```text
RTMS row -> PNU -> Coordinate Source DB lookup -> parcel -> complex -> trade
```

VWorld VM/WFS is reserved for same-PNU multi-complex marker disambiguation and
stores any confident complex-level result in `complex_display_coordinate`.

## Admin Control-plane Boundary

The admin product boundary is grouped by filesystem path while preserving two
independent applications:

```text
apps/admin
├── service
└── web
```

`service` and `web` keep separate build artifacts, containers, deployment
boundaries, and security responsibilities.

```text
Admin Web -> admin-service Session/RBAC -> short-lived signed internal token
          -> property-data /internal/v1/admin/**
```

Admin-service never reads `home_search` directly, and property-data never reads
`home_search_admin`. The browser does not call property-data directly. Domain
coordinate/metadata changes and their evidence remain one transaction owned by
property-data; the actor is derived from the authenticated principal rather
than accepted from a browser request body.

The legacy browser-facing property-data admin controllers are removed.
Public ingress returns `404` for `/internal/**`; only admin-service reaches the
internal property-data port on the service network.

## Search renderer boundary

`budget-production`의 `public-gateway` task에는 비필수(`essential=false`)
`seo-renderer` sidecar가 함께 실행된다. Nginx는 `/regions/**`, `/complexes/**`,
`/robots.txt`, `/sitemap.xml`, `/sitemaps/**`만 renderer로 전달하고, renderer는
private task network를 통해 property-data의 read-only `/internal/v1/seo/**`를
호출한다.

```text
Search engine / browser
        -> public-gateway Nginx
        -> seo-renderer (React SSR, page/sitemap cache)
        -> property-data internal SEO reader
        -> PostgreSQL
```

Renderer는 prediction, ranking, favorite, mail state에 의존하지 않는다. 장애 시
Nginx는 SEO URL을 SPA fallback으로 바꾸지 않고 `503 + noindex`로 반환한다.
Public JSON API와 `/internal/**` ingress 차단 경계는 유지된다.

## 현재 화면 구성

`apps/web/src/app/MapApp.tsx`가 feature hook과 화면 컴포넌트를 직접 조립한다.

- 지도: `useMapViewport` → `useMapMarkers` → `MapWorkspace`.
- 검색·지역: `useComplexSearch` / `useRegionExplorer` → 탐색 목록 → 단지 선택.
- 상세: `useComplexDetail` → `DetailSidebar`. 상세에서 확정한 `complexId`와
  전용면적으로 거래·추세를 조회한다.
- 인증·관심단지: `AuthProvider`와 favorite hook이 소유하며 공개 조회를 막지 않는다.
- 채팅: `ChatbotPanel` → 브라우저 IndexedDB 저장 → 인증 요청 → 응답 검증 → 표시.
- SEO: `seo-renderer/server.ts` → `seoDocument.tsx` → `renderSeoLandingMarkup`.

요청 취소·오래된 응답 배제는 각 feature hook, 응답 정규화는 API adapter,
표시는 실제 컴포넌트가 맡는다. 별도 상태나 정책 없이 값을 전달하기만 하는
중간 계층을 추가하지 않는다. 화면의 상세 동작은
[MAP_DISPLAY_FLOW.md](MAP_DISPLAY_FLOW.md)와 [UI_UX_MIGRATION.md](UI_UX_MIGRATION.md)를 따른다.

## 거래 식별자 경계

운영 조회 관계는 `trade.complex_id → complex.id`다. `complex_pk`, `apt_seq`,
`source`, `source_key`는 원천 추적·매칭·중복 방지 근거로 보존한다.
원천 식별자를 운영 관계로 다시 해석하지 않는다.
