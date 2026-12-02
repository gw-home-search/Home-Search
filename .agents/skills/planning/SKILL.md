---
name: planning
description: Resolve a concrete open design or scope decision, or prepare a plan when the user asks for one. Ordinary edits and cleanup do not need this skill as a prerequisite.
---

# Planning

Start from the user's question and relevant code. Use this skill only when a
choice materially affects behavior, ownership, compatibility, or data safety.
Follow `AGENTS.md` and reuse context already checked in this task.

State the smallest useful next change and the decision behind it in the
conversation. Compare alternatives only when the outcome differs. Ask only for
an unresolved user decision; clear, authorized work can proceed directly.

Keep one coherent concern in focus. Separate deployment or schema transitions
when their ordering matters, without turning ordinary work into a roadmap or
parallel implementation campaign.

Do not require plan files, work IDs, repeated planning passes, skill-use tables,
or a second execution report. Keep completed changes and verification in the PR.
Update canonical product documentation only for a lasting maintenance decision.

Preserve public contracts, raw-first ingest, dedupe, failed-match queryability,
and `complex_id` meaning. Select checks for the changed surface; cleanup can
reuse existing tests without invented RED evidence or waiver documents.
