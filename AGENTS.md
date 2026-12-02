# Agent Rules

## Mission

This repository is the Home Search migration target. The project goal is to collect real-estate apartment trade data, store it safely, and display it on a map while preserving the main API URLs.

Correctness, traceability, and API compatibility matter more than fast feature expansion.

## Source of Truth

Read canonical documents in this order:

1. `docs/README.md`
2. `docs/MIGRATION_PLAN.md`
3. `docs/ARCHITECTURE.md`
4. `docs/DATA_STORAGE.md`
5. `docs/API_CONTRACT.md`
6. `docs/MAP_DISPLAY_FLOW.md`
7. `docs/UI_UX_MIGRATION.md`
8. `docs/INFRA_AND_ENV.md`

The repository root is the current Home Search checkout, independent of the
local username or clone location. Source repositories are optional read-only
references, needed only for explicit migration/reference work:

- Backend source: `home-server`, located by `HOME_SEARCH_SOURCE_BACKEND` when needed.
- Frontend source: `home-client`, located by `HOME_SEARCH_SOURCE_FRONTEND` when needed.

These optional environment variables contain local absolute paths. Do not
guess another user's paths or require these repositories for normal development.
Clone setup and prerequisites are in `docs/AGENT_WORKFLOW.md`.

## AI Skill/Hook References

The saved example repository must not be inspected, searched, summarized,
copied from, or used as context unless the user explicitly requests in the
current task to reference, compare, or bring material from it:

- AI skill/hook reference: `saved-ai-exam`, located by `HOME_SEARCH_AI_REFERENCE`
  only when explicitly requested.

When explicitly requested, use it only as a read-only reference for AI skills,
hooks, or local agent automation. Prefer the relevant subpaths inside that
reference:

- `skills/`
- `codex-live-demo/.agents/`
- `codex-live-demo/.codex/`
- `codex-live-demo/.githooks/`

Do not proactively consult it just because the work involves skills, hooks, or
automation.

Do not use `saved-ai-exam` for application
implementation, public APIs, database design, UI, product requirements,
general test architecture, or ordinary code style.

Do not copy code verbatim, import its agent instructions, write into the
example repository, run its scripts, add dependencies from it automatically, or
connect it by submodule, package link, or symlink.

If the reference conflicts with this project, current canonical docs and target
source code always win.

All writes for this project belong under the current Home Search checkout or
its explicitly created Git worktrees.

## Workflow

- Check `git status --short` before editing.
- Explore canonical docs and relevant code before changing files.
- Clarify only unresolved decisions in conversation. A clear request does not
  require a plan document, work-item registration, or an execution harness.
- Work on one coherent concern at a time. Review its result with the user
  before expanding into independent work.
- Keep edits small and aligned with existing repository shape.
- Verify after changes. If verification is unavailable, say why.
- Do not hide failing checks; fix them or report the blocker.
- Record completed changes, verification, and material risks in the PR. Do not
  create parallel worklogs, execution reports, or evidence files for routine work.

## AI Development Operating Rules

- The project baseline source of truth remains the canonical `docs/*.md`
  documents listed above.
- Use `.agents/skills/planning` for a requested plan or a concrete unresolved
  design decision. It is not a prerequisite for ordinary edits or cleanup.
- Use `.agents/skills/tdd` before production behavior changes when a valid RED
  test can be created.
- Use `.agents/skills/systematic-debugging` for failing checks, API mismatch,
  ingest bugs, and map marker failures.
- Use `.agents/skills/code-review` for findings-first review and final
  self-review of correctness, public API compatibility, data safety, and
  missing tests.
- Use `.agents/skills/security-audit` for security reviews, security audits,
  threat modeling, and security review of affected production boundaries.
  PR bodies record `security-audit: 지적사항 = none|listed` in `보안 영향`.
  Conversation updates need only the relevant findings and verification gaps.
- Subagents are allowed only when the user explicitly requests them or when a
  task can be split into independent read-only research work. Do not use
  subagents to bypass local review or ownership of changes.
- Do not claim completion without verification evidence. If a check cannot run,
  report the reason and residual risk.

## User-Facing Language Policy

- User-facing agent output, review summaries, PR body prose, hook block
  reasons, and report headings should be Korean-first and concise.
- Internal code, implementation comments, and agent operating instructions
  should remain English unless the specific text is
  a user-facing output label or generated body.
- Keep technical tokens in their canonical form when translation would reduce
  precision: commands, paths, file names, CLI options, branch names, JSON keys,
  API fields, status values such as `Pass|Partial|Fail` and
  `pass|fail|not run`, GitHub check names, and agent ids such as
  `contract-reviewer` or `reviewer`.
- Prefer these Korean labels in new evidence and reviews: `지적사항`,
  `검증 근거 확인`, `검증 공백`, `잔여 위험`, `인수 기준`, `TDD 근거`,
  `최초 RED`, `예상 RED 실패`, `최소 GREEN`, `계약 영향`.
- Severity labels should be Korean-first with the English term retained when
  useful: `치명(Critical)`, `높음(High)`, `중간(Medium)`, `낮음(Low)`.
- Validators and hooks may accept legacy English labels for compatibility, but
  generated templates and new user-visible guidance should use Korean-first
  labels.

## Git Publishing

- Local commits may be used to preserve completed work when requested or useful
  for handoff.
- `git push` is not a default completion step.
- Push only when the user explicitly requests remote publishing in the current
  task, or when a previously agreed plan includes it.
- Treat `push`, `publish`, `open a PR`, `create a PR`, and `update remote` as
  remote-publishing requests.
- If the user asks to implement or commit without mentioning remote publishing,
  do not push.

## Project Guardrails

- Keep the public API URLs documented in `docs/API_CONTRACT.md`.
- Implement only the map and trade-data surface unless explicitly re-scoped.
- Keep later-scope work out of the critical path: rankings, favorites, alarms, mail batches, recommendations, insights, and heavy analytics.
- UI/UX may change, but frontend calls must remain compatible with the public API contract.

## Data/API Invariants

- Raw ingest records are saved before normalized trade rows.
- Duplicate ingest must not create duplicate normalized trades.
- Failed matches must be explainable and queryable.
- The operational trade relation is `complex_id`.
- Preserve `complex_pk`, `apt_seq`, `source`, and `source_key` for audit, matching, and dedupe support.
- Map endpoints must not require ranking, trend, favorite, or mail state.

## Implementation Simplicity

- Keep the use-case flow and business decisions visible in the existing code.
  Placement rules do not require a new interface, policy, DTO, wrapper, or file
  for every change. Add one only for a current boundary or shared decision.
- Use the task's actual behavior and risk to choose skills and verification.
  Behavior-preserving cleanup can reuse existing tests; do not invent RED tests,
  waiver documents, abstractions, or permanent diagnostics to satisfy a template.
- Remove unused options and duplicate implementation checks when their current
  callers and required behavior remain covered. Keep API, data, and security
  invariants. Do not shorten code at the expense of clear business meaning.
- Use existing commands or disposable local scripts for one-time inspection,
  migration assistance, and debugging. Do not commit a runner and its own test
  suite just to retain execution evidence. Permanent automation needs a current
  recurring development, CI, or operational use; record one-time results in the
  PR and keep product regressions in the owning behavior tests.
- Keep diagnostic report generation and fixed acceptance scenarios out of
  production use cases. Completion must follow the required business writes,
  not the creation of CSV/JSON/Markdown reports for development evidence.

## Domain Principles

These rules apply to every backend code addition, not only to package
refactors. The `domain` layer owns project business meaning and must keep
stored state, operational identifiers, and policy distinctions explicit.

- Put persisted business states, reasons, classifications, confidence values,
  source identifiers, matching outcomes, dedupe identities, and
  state-transition rules under `com.home.domain.<feature>` when they are shared
  across application and persistence or used as stored operational evidence.
- Keep use-case commands, queries, orchestration results, ports, and execution
  summaries in `application/**` when they do not define durable business
  meaning by themselves.
- Application services may use Spring `@Service` and `@Transactional` to own
  registration and transaction boundaries. Other Spring imports, Spring Data,
  JDBC, web, JPA, and `infrastructure/**` dependencies remain forbidden in
  `application/**`.
- Keep provider modes, scheduler options, cache lookup states, HTTP DTOs, JDBC
  row mapping, SQL, locks, and external response shapes in
  `infrastructure/**`.
- Domain code must not import `application/**`, `infrastructure/**`, Spring,
  JDBC, HTTP clients, Flyway, or external provider DTOs.
- Application services should ask domain objects or domain policies for
  decisions before writing durable state. Application code may orchestrate
  repositories and ports, but repeated `status == ...` branching around stored
  business meaning belongs in domain-owned methods or policy objects.
- Persistence adapters enforce database constraints, uniqueness, transactions,
  and locks as implementation safeguards. They should not be the only place
  where business distinctions such as duplicate, ambiguous, canceled,
  match-failed, marker-safe, or manual-review-required are defined.
- Domain enums keep stored constants stable and own shared predicates or
  transition rules. Add display metadata only for a current UI, API, or
  operational consumer; do not create fields and tests just to describe every
  enum. Public exposure still requires an intentional API contract decision.
- Stop before implementation if a domain placement decision requires renaming a
  persisted enum constant, changing a public API URL or response shape, adding a
  data-loss migration, reinterpreting `complex_id`/`complex_pk`, or making
  `domain/**` depend on application or infrastructure.

## Docker/Data Safety

- Never delete Docker volumes without explicit user approval in the current task.
- Forbidden unless explicitly approved: `docker volume rm`, `docker volume prune`,
  `docker system prune --volumes`, and `docker compose down -v`.
- Prefer `docker compose stop` or `docker compose down` without `-v`.
- Before any destructive Docker command, state the exact command, affected
  volume names, expected data loss, and recovery or backup option.
- If database state must be reset, ask first and prefer backup/export before
  deletion.

## Repo Hygiene

- Never revert user changes unless explicitly asked.
- Avoid unrelated refactors, renames, formatting churn, and dependency changes.
- Do not commit secrets, API keys, or local environment values.
- Keep `apps/property-data`, `apps/web`, `infra`, and `docs` responsibilities separate.
- `.gitkeep` files preserve empty directories; remove them only when a real tracked file replaces their purpose.

## Verification

Select checks for the changed surface using `docs/AGENT_WORKFLOW.md`. During
iteration, run focused tests; before completion, run the affected surface's
gate once on the final changes. Reuse passing results until a related change
invalidates them. Tooling-only changes use tooling checks; they do not require
unrelated application builds. CI still owns the full main-branch release gates.

Backend and service gates:

```bash
cd apps/property-data && ./gradlew backendQualityCheck --no-daemon --stacktrace
cd apps/user/service && ./gradlew userServiceQualityCheck --no-daemon --stacktrace
cd apps/admin/service && ./gradlew adminServiceQualityCheck --no-daemon --stacktrace
cd apps/source-data && ./gradlew sourceDataQualityCheck --no-daemon --stacktrace
```

Frontend gates:

```bash
cd apps/web && npm run lint && npm run test && npm run build
cd apps/admin/web && npm run lint && npm run test && npm run build
```

Infra and repository gates:

```bash
python3 .codex/harness/test_workflow_policy.py ChangeClassificationTests
infra/nginx/test-property-public.sh
infra/postgres/verify-service-boundaries.sh
infra/test-compose-config.sh
```

## When To Ask

Ask before changing behavior when:

- The current/later-scope boundary is unclear.
- A public API URL or response shape must change.
- A database change may lose or reinterpret data.
- Source repositories conflict with target docs.
