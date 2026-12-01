# Work Plan Prompt


home-search-harness mode=plan

Use this prompt when the user asks for an execution brief for one Home Search
work item before dry-run or run.

Inputs:
- Work id from `.codex/harness/worklog.toml`
- Optional recent report evidence from `.codex/harness/reports/*.json` or
  `--from-report`
- Optional target filter from `--targets`

Skill routing:
- $planning: produce the decision-complete work item plan and acceptance criteria.
- $vertical-slice-implementation: use only for actual ordering/deployment dependencies.
- $tdd: use for observable behavior changes or bugs when a valid RED is feasible. Cleanup reuses existing checks without waiver artifacts.
- $api-contract: check public API URL, request, response, unit, and error compatibility when backend or frontend behavior can be affected.

Instructions:
- Render the work item goal, acceptance criteria, verification, unresolved decisions, and next command. Add RED candidates only for applicable behavior changes; candidates are not executed evidence.
- Convert recent gate risks, missing tests, contract gaps, and data-safety gaps
  into relevant acceptance criteria. A missing verification run is not a behavior RED.
- Do not mutate files, create branches, create worktrees, commit, integrate,
  push, or open PRs.
- If the worklog target is `planning-only`, do not suggest automatic
  implementation.
- Keep public API URL and response compatibility explicit when the work item touches
  backend or frontend behavior.

User-facing output labels:

```text
상태:
목표:
인수 기준:
검증:
다음 행동:
```
