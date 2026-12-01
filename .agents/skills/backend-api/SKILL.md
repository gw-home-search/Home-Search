---
name: backend-api
description: Guide Home Search apps/property-data Spring Boot, Flyway, JdbcClient persistence, RTMS ingest, PostGIS map query, and public API implementation with backendQualityCheck verification. Use for "backend", "Spring", "Flyway", "ingest", "migration", "repository", "controller", "batch", "백엔드", "인제스트", "마이그레이션", "배치". Do not use for contract impact decisions (use api-contract), security findings (use security-audit), or failing-command debugging (use systematic-debugging).
---

# Backend API Skill

Use for `apps/property-data` work. Follow root/app `AGENTS.md` and the service
ownership and verification selection in `docs/AGENT_WORKFLOW.md`. Read the
relevant architecture, storage, API, or infrastructure document for the changed
boundary; reuse context already read in this task. Other services use their own
rules. Broader edits follow the user's authorized scope.

## Implementation

- Make the use-case flow and business decisions visible in existing code.
  Placement rules do not require a new interface, policy, DTO, wrapper, or file.
- Keep durable business meaning and shared transition rules in domain;
  orchestration and transaction boundaries in application; SQL, HTTP, locks,
  and external shapes in infrastructure. Follow root Domain Principles.
- Keep stored enum constants stable. Add display metadata only for a current
  UI/API/operational consumer. Do not create metadata-only tests.
- Preserve public contracts, raw-first durability, dedupe, queryable failed
  matches, and operational `complex_id`. Keep audit identifiers intact.
- Keep public map reads independent of optional service capabilities.
- Flyway runs through the explicit external operation. Applied migrations in
  `db/migration/api` are immutable; use forward fixes. Do not reinterpret data
  or introduce a breaking API change without resolving that decision first.

## Verification

Choose tests for the changed behavior, not each new method or class:

- Application decisions and external response parsing: `:core:test`.
- JDBC/Flyway/PostGIS constraints and queries: `:core:persistenceTest`.
  Tests live in `core/src/test/java`, selected by `core/build.gradle`.
- HTTP/DTO contract: `:api:apiContractTest`; ordinary API: `:api:test`;
  REST Docs: `:api:restDocsTest`.
- Batch orchestration: `:batch:test`.

Use focused checks when needed during iteration. Run
`cd apps/property-data && ./gradlew backendQualityCheck` once on the final
application changes, then reuse the result until a related edit invalidates it.
`test` alone skips persistence integration tests. Documentation/tooling-only
changes use the checks selected by `.codex/harness/verification_policy.py`.

For changed ingest transactions, verify failed finalization rolls back evidence
and normalized writes while the committed raw `RECEIVED` receipt survives.
Cleanup reuses meaningful existing tests; do not invent RED tests, waiver files,
or extra coverage assertions for deleted declarations. Report failed or unrun
checks with their reason. Review security impact before completion.
