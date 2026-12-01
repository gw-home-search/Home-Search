# Home Search Migration Docs


## Checkout Paths

- Source backend: optional `home-server` checkout (`HOME_SEARCH_SOURCE_BACKEND`).
- Source frontend: optional `home-client` checkout (`HOME_SEARCH_SOURCE_FRONTEND`).
- Migration target: the current Home Search Git checkout.

These names are the anchors for migration documents. Absolute developer paths
in earlier migration documents record the original migration environment; they
are not installation prerequisites. Resolve target paths against the current
checkout and source paths through the optional references above. See
[AGENT_WORKFLOW.md](AGENT_WORKFLOW.md) for fresh-clone setup.

## Project Goal

Home Search migrates only the product surface needed to collect real-estate apartment
trade data, store it safely, and display it on a map.

Included:

- Region, parcel, complex, and trade domain data.
- RTMS apartment trade collection through the existing public data client.
- Raw source preservation for reprocessing and audit.
- Normalized trade storage for map and detail APIs.
- Duplicate-safe ingest.
- Failed match tracking.
- Map bounds based region and complex marker APIs.
- Search, region navigation, complex detail, and trade list APIs.
- Frontend map UX using the existing API contract.

Excluded from the property-data map/trade scope:

- Ranking APIs and screens.
- Trade trend tables and calculations.
- Top price or top volume 30-day aggregate tables.
- Favorite and trade alarm workflows.
- Mail target generation and mail sending batch.
- Recommendation features and analytical APIs outside the approved market
  insight snapshot contract. Authenticated chatbot features are owned by
  the later expansion milestone in
  `AI_SERVICE_PLAN.md`.
- Query-heavy analytical optimizations unrelated to map display.

The additive market insight/news/digest expansion is separately approved by
[ADR 0002](adr/0002-market-insight-news-and-digest-boundary.md). It remains
isolated from the property-data map/search/detail/trade critical path and is
disabled by default until its per-feature rollout gates pass.

## Target Repository Shape

```text
home-search/
├── docs/
├── apps/
│   ├── admin/
│   │   ├── service/
│   │   └── web/
│   ├── user/
│   │   └── service/
│   ├── ai/                    # evidence-grounded chatbot core
│   ├── chat-bff/              # authenticated chatbot boundary
│   ├── ml/
│   ├── property-data/
│   ├── source-data/
│   └── web/
├── libs/
│   ├── rtms-ingest-core/
│   ├── security-jwt-core/
│   └── user-auth-contract/
└── infra/
```

- `docs/`: migration decisions and implementation guide.
- `apps/property-data/`: property-data-service boundary for API runtime, RTMS ingest,
  domain, and persistence.
- `apps/admin/`: admin product boundary. `service/` and `web/` remain independently
  built and deployed applications.
- `apps/user/service/`: OAuth identity, user JWT, and refresh-token ownership
  boundary with its own build, container, and database.
- `apps/ai/`: evidence-grounded FastAPI chatbot service. Slice 1에서는 외부
  provider 없이 fail-closed skeleton만 활성화한다.
- `apps/chat-bff/`: JWT를 다시 검증하고 AI timeout/error를 JSON/SSE 계약으로
  변환하는 Spring WebFlux 경계다.
- `apps/ml/`: optional prediction runtime. Model artifacts are supplied at
  runtime and are not stored in the image or repository.
- `apps/source-data/`: coordinate-source migration and verification boundary,
  separate from the operational property database.
- `apps/web/`: public map frontend.
- `libs/`: shared ingest and security contracts used by independently built
  services.
- `infra/`: Postgres/PostGIS, Docker Compose, monitoring, and env docs.

`apps/ai/`와 `apps/chat-bff/`의 Slice 1 skeleton, AI dataset lifecycle, property
`ai_read` 경계, grounded answer kernel, Slice 5의 Redis subject rate limit과
browser-only IndexedDB 대화/UI, OpenAI Responses adapter와 부동산 골든 질문
검증 CLI까지 구현되었다. 운영 `ai_read` 전체 골든과 승인된 live 대표 질문,
signed JWT JSON/SSE 검증을 통과한 `complex_identity`, `recent_trade_lookup`,
`price_trend`가 활성화되어 있다.
public gateway는 기본 stack에 포함되지 않고 preflight를 통과한 opt-in
chatbot overlay에서만 연결된다. 두 서비스는
`AI_SERVICE_PLAN.md`를 따르며 property-data map/trade critical path에는 들어가지 않는다.

## Reading Order

1. [MIGRATION_PLAN.md](MIGRATION_PLAN.md)
2. [ARCHITECTURE.md](ARCHITECTURE.md)
3. [DATA_STORAGE.md](DATA_STORAGE.md)
4. [COORDINATE_SOURCE_STRATEGY.md](COORDINATE_SOURCE_STRATEGY.md)
5. [DATA_MODEL_ERD.md](DATA_MODEL_ERD.md)
6. [API_CONTRACT.md](API_CONTRACT.md)
7. [MAP_DISPLAY_FLOW.md](MAP_DISPLAY_FLOW.md)
8. [UI_UX_MIGRATION.md](UI_UX_MIGRATION.md)
9. [INFRA_AND_ENV.md](INFRA_AND_ENV.md)
10. [STAGING_RUNBOOK.md](STAGING_RUNBOOK.md)
11. [VERIFICATION_EVIDENCE.md](VERIFICATION_EVIDENCE.md)
12. [JAVA_SPRING_BOOT_MODERNIZATION.md](JAVA_SPRING_BOOT_MODERNIZATION.md)
13. [RESTRUCTURING_PLAN.md](RESTRUCTURING_PLAN.md)
14. [USER_SERVICE_PLAN.md](USER_SERVICE_PLAN.md)
15. [AI_SERVICE_PLAN.md](AI_SERVICE_PLAN.md)
16. [CHATBOT_CAPABILITY_REGISTRY.md](CHATBOT_CAPABILITY_REGISTRY.md)
17. [CHATBOT_DATA_SOURCES.md](CHATBOT_DATA_SOURCES.md)
18. [CHATBOT_API_CONTRACT.md](CHATBOT_API_CONTRACT.md)
19. [ADR 0001](adr/0001-evidence-grounded-chatbot-and-browser-memory.md)
20. [ADR 0002](adr/0002-market-insight-news-and-digest-boundary.md)
21. [ADR 0003](adr/0003-rolling-seven-day-market-insight.md)
22. [ADR 0004](adr/0004-rolling-registration-date-fallback.md)
23. [ADR 0005](adr/0005-recent-comparable-trade-rankings.md)
24. [ADR 0006](adr/0006-market-news-evidence-publication-and-quality.md)
25. [OPERATING_PLATFORM_PLAN.md](OPERATING_PLATFORM_PLAN.md)
26. [KAFKA_EVENT_ARCHITECTURE.md](KAFKA_EVENT_ARCHITECTURE.md)
27. [TERRAFORM_ENVIRONMENT_DESIGN.md](TERRAFORM_ENVIRONMENT_DESIGN.md)
28. [CD_AND_RELEASE_RUNBOOK.md](CD_AND_RELEASE_RUNBOOK.md)
29. [DATA_MIGRATION_AND_DR_RUNBOOK.md](DATA_MIGRATION_AND_DR_RUNBOOK.md)
30. [ADR 0007](adr/0007-kafka-first-asynchronous-state-and-http-exceptions.md)
31. [ADR 0008](adr/0008-production-database-ownership-and-ai-read-retirement.md)
32. [ADR 0009](adr/0009-immutable-digest-promotion-and-terraform-environment-isolation.md)
33. [BUDGET_PRODUCTION_ARCHITECTURE.md](BUDGET_PRODUCTION_ARCHITECTURE.md)
34. [BUDGET_PRODUCTION_RUNBOOK.md](BUDGET_PRODUCTION_RUNBOOK.md)
35. [BUDGET_PRODUCTION_THREAT_MODEL.md](BUDGET_PRODUCTION_THREAT_MODEL.md)
36. [Budget Production 비용 보고서](reports/BUDGET_PRODUCTION_COST.md)
37. [ADR 0011](adr/0011-budget-production-single-node-profile.md)

## Non-Negotiable Decisions

Agent workflow, service-to-check routing, and approved-scope lookup are documented
in [AGENT_WORKFLOW.md](AGENT_WORKFLOW.md). This operational guide does not replace
the product/API/data authorities listed above.

- Main API URLs stay stable.
- Backend behavior outside the map and trade-data surface is not migrated
  until later-scope.
- Data safety is more important than aggregate features.
- The `complex_id` versus `complex_pk` mismatch in the source backend must be
  resolved explicitly during backend migration.
- Coordinate source storage is separate from the operational `home_search`
  database. The coordinate source database is read by PNU; nationwide coordinate
  snapshots are not copied into the operational database.
- UI/UX may change, but frontend calls must remain compatible with the public API
  contract.
- Expansion order is user-service, chatbot parity, image/ECR CI, then AWS
  deployment preparation. These services do not change the property-data
  database or its public map/trade surface.
