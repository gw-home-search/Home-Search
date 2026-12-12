# apps/web Agent Rules


## Scope

This directory owns the Home Search frontend: Vite React runtime, Kakao map display, API clients/adapters, search, region navigation, filters, detail drawer, trade list/chart, and frontend verification.

## Context

Read root `AGENTS.md` and this app's `CONTEXT.md`. Read `docs/API_CONTRACT.md`
for API changes and `docs/MAP_DISPLAY_FLOW.md` / `docs/UI_UX_MIGRATION.md`
for map interaction changes. A tooling or prose edit needs only its affected
references.

## Writable Scope

Allowed:

- `apps/web/**`

Do not edit outside `apps/web/**` unless the user explicitly approves it.

## Do Not Modify

- `apps/property-data/**`
- `docs/API_CONTRACT.md`
- Root `AGENTS.md`
- Root `README.md`
- Source backend repository
- Source frontend repository
- Secrets or local env values

## API Contract Guardrail

Call the public API routes exactly as documented.

Temporary source field variants such as `id`, `latitude`, and `longitude` belong in frontend adapters only. New target code should prefer canonical fields.

## Workflow

Follow root `AGENTS.md` and `docs/AGENT_WORKFLOW.md`. Use skills and specialist
reviews for the actual change; there is no mandatory agent sequence or separate
plan, RED-exception, or execution report.

- Check the public contract before changing clients, adapters, params, fixtures,
  or response interpretation.
- Use `.agents/skills/tdd` for behavior changes when a valid RED can be created.
  Cleanup reuses existing behavior tests without adding tests for file layout,
  CSS strings, or a temporary inspection script.
- Keep regression tests at observable boundaries: adapter normalization, marker
  fields/coordinates, loading/empty/error states, stale request handling, and
  detail/trade selection identity and the documented parcel/complex routes.
- Use `.agents/skills/systematic-debugging` for failing checks and
  `.agents/skills/code-review` for final review. Report material findings and
  verification gaps in conversation; durable change records belong in the PR.

## Verification Rule

Use the existing commands for the affected behavior. Before completion of
frontend code changes, run the frontend gate once:

- `npm run lint`
- `npm run test`
- `npm run build`

Use browser smoke verification when map UI behavior changes.

## Frontend/Backend Conflict Prevention

Frontend must not require backend contract changes for UI redesign.

If a backend response change appears necessary, stop and use the `api-contract` skill before implementation.
