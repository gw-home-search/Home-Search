---
name: code-review
description: Review Home Search diffs, gate reviews, PRs, and completion evidence findings-first for correctness, public API compatibility, data safety, frontend map usability, security, missing tests. Use for "code review", "gate review", "PR review", "reviewer findings", "final self-review", "리뷰", "짧은 리뷰", "게이트 리뷰", "PR 리뷰", "지적사항", "검증 공백". Do not use for root-cause debugging or RED planning; route failures to systematic-debugging and RED questions to tdd/tdd-guide.
---

# Code Review

Review the diff and relevant evidence under `AGENTS.md` and
`docs/AGENT_WORKFLOW.md`. Focus on correctness, API compatibility, data safety,
security, and missing behavior protection. A cleanup review also checks that
removed code has no required caller and that consolidation preserves meaning.
Judge cleanup by a readable use-case flow and fewer places to change the same
rule, not deleted lines. Keep distinct failure and transaction boundaries explicit.

## Review

- Trace changed decisions, boundary inputs, error paths, and callers.
- Preserve URL/field/type/unit/error contracts; use the owning API document.
- Check raw-first durability, dedupe, failure queryability, stored state and
  `complex_id` semantics where affected.
- Check map usability, abort/stale handling, and independent feature failure
  where affected. Do not require UI changes or new state merely for cleanup.
- Review security on the changed surface. PRs include `보안 영향` and
  `security-audit: 지적사항 = none|listed` with scope; conversation reviews stay concise.
- Request tests for concrete behavior gaps, not every function, enum, option,
  extracted file, or formatting change. Do not restore implementation-copy
  tests solely to reach a count or coverage number.
- Check that new runners and verification tools serve a current recurring use.
  One-time execution evidence belongs in the PR, not a permanent CLI and a
  dedicated test suite. Keep regression protection in the owning behavior tests.

## Evidence And Output

Distinguish static review from executed verification. A read-only review may
report no findings while clearly stating unrun checks; this does not establish
completion. Reuse valid passing results. Reviewers need not rerun the whole gate
or create a second report. Completion still requires the affected checks.

Report confirmed findings first: severity, location, impact, and a concrete
fix. Separate pre-existing issues and unconfirmed suspicions. With no findings,
a short Korean statement plus material verification gaps is sufficient.
Do not expand style preferences into new layers, helpers, documents, or tests.
