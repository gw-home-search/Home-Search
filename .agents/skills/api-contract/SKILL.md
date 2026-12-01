---
name: api-contract
description: Check Home Search public API URL, method, request/response field, unit, coordinate, error shape, and empty-result compatibility before backend/frontend changes land. Use for "API contract", "contract impact", "breaking change", "response shape", "marker fields", "compatibility check", "계약 영향", "계약 검토", "호환성", "공개 API", "응답 형태", "필드 변경". Do not use for security findings (use security-audit) or failing-command debugging (use systematic-debugging); route gate decisions on contract-adjacent diffs to contract-reviewer.
---

# API Contract Skill

Use when a change can affect an API producer or consumer: routes, HTTP/DTOs,
validation, adapters, units, errors, or JSON/SSE events. Internal cleanup needs
only the relevant compatibility review, not new contract artifacts.

## Source and Boundary

`docs/API_CONTRACT.md` owns property/user/admin contracts;
`docs/CHATBOT_API_CONTRACT.md` owns chatbot JSON/SSE contracts.
Use `docs/AGENT_WORKFLOW.md` for service ownership. Read the affected definitions
and compare both callers and producers. Reuse those definitions within the task
unless they change; do not copy field catalogs into skills or trust fixtures
alone.

Check affected URLs/methods, field names/types, units, coordinates, error status
and shape, and empty-result semantics. Preserve operational `complex_id` and
keep audit-only identifiers private. Public map reads stay independent of
ranking, favorites, mail, and authentication. Source aliases are adapter-only.
Resolve any required breaking contract change before implementation.

## Verification and Output

Use existing tests at the affected public seam, including JSON/SSE final parity
when chatbot output changes. Property HTTP/DTO tests use
`:api:apiContractTest`; web adapter tests use Vitest. Final gates follow
`docs/AGENT_WORKFLOW.md`; reuse results instead of rerunning them for this skill.
Do not add tests solely to mirror internal shape; retain or add public-seam
tests for a concrete compatibility gap.

Report `계약 영향: none|compatible|breaking`, concrete affected semantics, and
verification gaps. A no-impact review can be one sentence. A table is useful
only for several changed fields. Read-only contract review may be delegated
when available and authorized; local review follows the same checks.
