---
name: frontend-web
description: Guide Home Search apps/web Vite React, Kakao map, API adapter normalization, marker rendering, detail/trade drawer, and map-first UI implementation. Use for "frontend", "React", "Vite", "Kakao map", "marker", "adapter", "drawer", "map UI", "프론트", "지도", "마커", "어댑터", "상세 패널". Do not use for design direction (use home-search-design), contract impact decisions (use api-contract), or failing-command debugging (use systematic-debugging).
---

# Frontend Web Skill

Use for `apps/web` work. Follow root/app `AGENTS.md` and
`docs/AGENT_WORKFLOW.md`. Consult the affected API contract, map flow, and UI
migration guidance; reuse context already read in this task. Broader edits
follow the user's authorized scope.

## Implementation

- Keep the map workflow visible in the code. Prefer direct components and
  functions; extract shared code only when callers share meaning and behavior.
- Remove unused options, pass-through wrappers, and duplicate derived state.
  Do not add state or a configurable component API to satisfy a checklist.
- Keep API normalization inside adapters. Canonical fields and units belong to
  `docs/API_CONTRACT.md`; source aliases stay inside adapters.
- Preserve non-blocking map errors, retry behavior, accessible controls, and
  existing loading/empty/ready states. Optional features fail independently.
- Preserve selected `complexId` across same-parcel candidates and pagination;
  retain abort/sequence guards against stale responses.
- Resolve a required public contract change or unapproved capability before
  implementation. Do not add tracking, secrets, or unrelated external scripts.

## Verification

Inspect `package.json` and use existing commands. For final application changes,
run `cd apps/web && npm run lint`, `npm run test`, and `npm run build` once;
reuse passing results until related edits invalidate them. The build includes
the SEO renderer. Documentation/tooling-only changes use the relevant tooling
checks in `docs/AGENT_WORKFLOW.md`.

Test observable adapter, selection, async, and recovery behavior. Cleanup reuses
existing tests without new snapshot/string assertions or RED waiver files.
Use focused tests during iteration only when they resolve uncertainty. Meaningful
visual or interaction changes need browser verification; unchanged prop defaults
do not require a new screenshot artifact. `test:live-api` is optional and needs
a running backend. Report failed or unrun checks and review security impact.
