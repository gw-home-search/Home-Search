---
name: vertical-slice-implementation
description: Sequence an approved Home Search plan into thin, independently verifiable web/api slices with explicit ownership, blocking edges, and parallelism before implementation starts. Use for "slice", "vertical slice", "slice order", "increment breakdown", "parallel work split", "슬라이스", "슬라이스 순서", "증분 분할", "병렬 분배". Do not use to choose direction or compare options (use planning), to run RED/GREEN loops (use tdd), or to review completed diffs (use code-review).
---

# Vertical Slice Implementation

Use only when an approved change has meaningful dependency, rollout, or
ownership ordering. A change across multiple folders does not automatically
need slicing. Small refactors can be implemented and verified as one batch.
Follow `AGENTS.md` and `docs/AGENT_WORKFLOW.md`.

For each necessary slice, name its owner, observable outcome or current
consumer, blocking dependency, and existing verification command. A short list
is enough; do not create a second plan or mandatory per-slice document.

- Finish a usable path rather than leaving several partial ones.
- Preserve producer/consumer compatibility and data ownership. For schema
  transitions, order expand, consumer switch, and cleanup; applied migrations
  may require forward-fix instead of rollback.
- Separate breaking API/data changes from behavior-preserving moves unless the
  user has explicitly authorized the combined scope.
- Use TDD for changed behavior when a valid RED is feasible. Pure cleanup reuses
  existing tests without a RED waiver artifact.
- Parallel work requires independent ownership and the current permission to
  delegate. Do not introduce architectural boundaries just to split agent work.

Run the affected gates once on final changes, as selected by the workflow
registry. Report Korean-first outcomes and unresolved dependencies.
