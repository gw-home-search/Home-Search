# Migration Scope

Home Search collects apartment trade data, preserves the source, normalizes it
into operational tables, and displays it on a map. The migration baseline is
implemented; ordinary work starts from the current target code and contracts.
Completed changes and their verification belong in pull requests.

The repository root is the current checkout. Optional read-only source checkouts
are configured through `HOME_SEARCH_SOURCE_BACKEND` and
`HOME_SEARCH_SOURCE_FRONTEND` only for explicit reference work; see
[AGENT_WORKFLOW.md](AGENT_WORKFLOW.md) for setup.

## Core boundaries

- `apps/property-data` owns the operational `home_search` database. Its `core`,
  `api`, and `batch` modules are one service, not separate map/trade databases.
- Packaged Batch owns RTMS daily refresh and bounded backfill. API runtime does
  not schedule RTMS ingest or run Flyway.
- `apps/web` owns map exploration, search, region navigation, complex detail,
  and trade display. UI changes preserve [API_CONTRACT.md](API_CONTRACT.md).
- Coordinate source snapshots stay in their own database. Property-data uses a
  read-only coordinate lookup rather than copying nationwide snapshots.
- Public map/search/detail/trade reads remain independent of authentication,
  favorites, insight/news publication, mail, chatbot, and heavy analytics state.

Current module responsibilities and call paths are in
[ARCHITECTURE.md](ARCHITECTURE.md); storage ownership and matching are in
[DATA_STORAGE.md](DATA_STORAGE.md). Map behavior follows
[MAP_DISPLAY_FLOW.md](MAP_DISPLAY_FLOW.md) and
[UI_UX_MIGRATION.md](UI_UX_MIGRATION.md).

## Data and compatibility

- Save raw ingest records before normalized writes. Preserve failed and
  ambiguous matches with their reasons for inspection and reprocessing.
- Duplicate input must not create duplicate normalized trades. Matching,
  cancellation, evidence, and normalized writes retain their transaction
  boundaries and recovery behavior.
- `complex_id` is the operational trade relation. Preserve `complex_pk`,
  `apt_seq`, `source`, and `source_key` for audit, matching, and dedupe.
- Keep public URLs, fields, units, coordinates, empty results, and errors
  compatible with the owning API contract.
- Applied migrations are immutable. Use an explicit Flyway operation and
  forward fixes. Schema expansion, bounded backfill, and constraint validation
  remain distinct steps when existing data requires them.

Migration commands and environment boundaries are defined in
[INFRA_AND_ENV.md](INFRA_AND_ENV.md). Data deletion, reinterpretation, public
contract changes, or conflicting source behavior require a resolved decision
before implementation.

## Approved extensions

These boundaries already have their own scope and contracts; they are not a
fixed sequence to repeat before ordinary changes.

| Surface | Scope authority |
| --- | --- |
| User identity, tokens, and user-owned features | [USER_SERVICE_PLAN.md](USER_SERVICE_PLAN.md) |
| Grounded chatbot, BFF, and browser-owned conversation state | [AI_SERVICE_PLAN.md](AI_SERVICE_PLAN.md), [CHATBOT_API_CONTRACT.md](CHATBOT_API_CONTRACT.md) |
| Insight, news, and opt-in delivery | [ADR 0002](adr/0002-market-insight-news-and-digest-boundary.md) and the public API contract |
| Admin operations | [ARCHITECTURE.md](ARCHITECTURE.md#admin-control-plane-boundary) |
| Deployment and release | [CD_AND_RELEASE_RUNBOOK.md](CD_AND_RELEASE_RUNBOOK.md), [BUDGET_PRODUCTION_RUNBOOK.md](BUDGET_PRODUCTION_RUNBOOK.md) |

Expansion does not add its state to the map/trade critical path. New capabilities
outside these approved boundaries need an explicit scope decision.

## Verification

Use the affected surface's existing checks in
[AGENT_WORKFLOW.md](AGENT_WORKFLOW.md#검증-선택). Preserve observable coverage of
map selection/detail access, raw-first storage, dedupe, failed-match recovery,
and API compatibility. Record actual results and remaining risks in the PR;
completed migration reports and fixed acceptance scripts are not prerequisites
for subsequent work.
