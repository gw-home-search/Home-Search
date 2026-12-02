---
name: systematic-debugging
description: Diagnose Home Search lint/test/build/hook/CI/runtime/API failures with reproducible feedback loops, hypotheses, root-cause fixes, and regression evidence. Use for "lint failure", "test failure", "build failure", "hook block", "npm failure", "Gradle failure", "CI failure", "API mismatch", "검증 실패", "테스트 실패", "빌드 실패", "hook 차단", "복구". Do not use for initial feature planning or final review; route plans to planning and completed diffs to code-review/reviewer.
---

# Systematic Debugging

Use for an observed test, build, hook, CI, runtime, API, ingest, or map failure.
Follow `docs/AGENT_WORKFLOW.md`; do not expand this into a planning ceremony.

1. Reproduce with the smallest relevant command/input and inspect the actual
   failure. Separate environment problems and missing evidence from code bugs.
2. Trace the cause and apply the smallest fix. Add instrumentation only when
   needed to distinguish causes; remove temporary diagnostics after use.
3. Rerun the failing check and affected verification. Retain a regression test
   when it protects a real behavior that existing tests miss.

Use bounded queries and redact credentials/provider data. Do not run nationwide
scans to diagnose a single PNU. Keep hypotheses tied to observable evidence;
if attempts stop adding evidence, reconsider the cause instead of accumulating
fallback code. Ask the user only for an actual missing decision or access.

## Repository Details

- `./gradlew test` omits JDBC/Flyway/PostGIS tests. Use `:core:persistenceTest`.
  API contracts and REST Docs also have separate tasks.
- For startup wiring failures, use actual boot/health evidence; extra mock
  tests cannot establish that Spring composition works.
- Check existing npm scripts before adding commands.
- Read the actual hook and payload for a policy denial. Do not bypass it by
  changing unrelated policy.
- Trace map bounds → fetch → adapter → marker, or ingest raw → source key →
  match evidence → normalized row, depending on the failure.
- Compare API mismatches against the owning contract before changing behavior.

Use `tdd-guide`, `contract-reviewer`, or planning only when that specific
uncertainty requires it. Report the cause, change, and verification in concise
Korean; no fixed number of attempts or separate waiver document is required.
