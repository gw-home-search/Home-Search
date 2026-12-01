---
name: planning
description: Convert Home Search /goal, ambiguous requests, cleanup/refactor goals, next-slice choices, acceptance criteria, module-separation ideas, code-smell reduction, test/DB pruning, and public API/data guardrail questions into evidence-backed, decision-complete plans. Use for "plan", "planning", "roadmap", "next slice comparison", "acceptance criteria", "API contract impact", "cleanup", "refactor", "code smell", "test diet", "DB cleanup", "module split", "spec", "requirements", "PRD", "목표", "플랜", "계획", "로드맵", "다음 slice 비교", "인수 기준", "요구사항", "정리", "리팩터링", "테스트 다이어트", "DB 정리", "분리". Do not use for failed command debugging or final diff review; route failures to systematic-debugging and review to code-review/reviewer.
---

# Planning

Use when scope or a meaningful design decision is unclear. Follow root
`AGENTS.md` and `docs/AGENT_WORKFLOW.md`; read only the canonical documents and
code relevant to the decision, reusing context already checked in this task.

## Decide And Proceed

1. Identify the desired behavior, affected owner, current callers, and existing
   tests. Check `git status --short` before editing.
2. Choose the smallest change that makes the core flow clear. Prefer existing
   functions and boundaries; a placement rule is not a request for new layers.
3. State the scope, decision, and verification briefly. For a clear, authorized
   cleanup this can be a short paragraph in the conversation, then implement.

Compare alternatives only when they would change the outcome. Use a roadmap,
rollback sequence, or `vertical-slice-implementation` only for real ordering or
compatibility dependencies. Do not manufacture options, phase documents,
checklists, or agent handoffs to fill a template.

## Cleanup

- Trace runtime/configuration callers before deleting code. An unscheduled
  runner or empty table is not proof that a capability is unused.
- Remove unused arguments, options, wrappers, metadata, and duplicate checks
  when current behavior remains covered. Shared business meaning and genuine
  external boundaries still need an owner.
- Keep behavior and invariant tests. Duplicate, static existence, or
  implementation-copy tests can be removed while production behavior stays.
- Consolidate only the same rule. Similar code with different failure, unit,
  freshness, or state-transition semantics should stay separate.
- For DB removal, check migrations, readers/writers, row evidence, backup,
  and a forward migration. This is separate from ordinary source cleanup.

## Boundaries And Verification

Preserve public contracts, raw-first ingest, dedupe, failed-match queryability,
and `complex_id` meaning. Use the owning API/data docs for an affected boundary.
Ask only when an unresolved contract, data, or scope decision requires it;
existing user authorization remains valid.

Use `tdd` for observable behavior changes or reproduced bugs when a valid RED
is feasible. Refactors, unused-code removal, and docs need no invented RED or
waiver artifact. Select existing checks through `docs/AGENT_WORKFLOW.md`; run
the final affected gate once and reuse passing results until invalidated.
Record durable product decisions only when future maintenance needs them.
Report concise Korean-first decisions and material verification gaps.
