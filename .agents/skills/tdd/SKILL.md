---
name: tdd
description: Guide observable Home Search behavior changes and bug fixes through a valid failing assertion, minimal fix, and regression verification. Use when TDD or regression-test design is needed. Refactoring, dead-code removal, and documentation reuse existing tests without RED or waiver artifacts. Use systematic-debugging for failure diagnosis.
---

# TDD

Use for observable behavior changes and reproduced bugs when a deterministic
failing test can be created. A backend/frontend path alone does not establish
behavior change. Refactors, unused-code removal, and documentation reuse
existing behavior tests; they need no new RED test or waiver document.

Follow `docs/AGENT_WORKFLOW.md` for the affected service and verification task.

## Loop

1. Identify the behavior and a public seam used by its consumers.
2. Run a test that fails for that behavior. Missing tests, dependency failures,
   unavailable DBs, and assertions that a class exists are not behavior REDs.
3. Make the smallest production change, rerun the test, and simplify the code
   while keeping the behavior protected.

Keep the failure, relevant assertion, command, and passing result in the
ordinary work summary. Do not require a separate evidence file or repeated
RED/GREEN forms. If a behavior cannot be reproduced locally, state that concrete
limitation and use the available verification without inventing evidence.

## Choose The Seam

- HTTP/adapters: URL, fields, types, units, empty/error responses.
- Ingest: raw durability, matching, normalization, dedupe, failure evidence.
- Persistence/Flyway: constraints, transactions, partitions, migration behavior.
- UI: user actions, rendered states, cancellation, stale response handling.

Use `:core:persistenceTest` for JDBC/PostGIS/Flyway; plain `test` omits these
classes. API contracts and REST Docs use `:api:apiContractTest` and
`:api:restDocsTest`. Use existing scripts for other services.
Add a regression test for a real gap, not to replace deleted test counts or
inflate coverage. Do not add ports or wrappers solely to make mocking easier.
Ask `tdd-guide` only when the test seam or failure validity needs further help.
