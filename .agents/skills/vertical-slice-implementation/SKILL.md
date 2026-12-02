---
name: vertical-slice-implementation
description: Order a change when deployment, schema compatibility, or real dependencies require separate steps. Ordinary edits need no slice plan or approval document.
---

# Vertical Slice Implementation

Use only for a real ordering constraint. Multiple folders alone do not require
slices or parallel workers. Follow `AGENTS.md` and `docs/AGENT_WORKFLOW.md`.

Explain the next usable outcome, its blocking dependency, and the relevant
verification in the conversation. Complete and review that concern before
expanding into independent work. Do not create a separate plan or per-step log.

Preserve producer/consumer compatibility and data ownership. For schema changes,
order expand, consumer switch, and cleanup; applied migrations may need a
forward fix. Keep breaking changes separate unless the user authorized them.

Use existing tests for cleanup. Add a behavior regression test when there is a
real failure to protect. Record the final change and verification in the PR.
