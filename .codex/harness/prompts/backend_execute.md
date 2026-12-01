# Backend Work Execute Prompt


home-search-harness mode=execute

Work item: {{WORK_ID}}
Preset: {{PRESET}}
Target: {{TARGET}}
Branch: {{BRANCH_NAME}}

Allowed edit scope:
- {{ALLOWED_SCOPE}}

Forbidden edit scope:
- {{FORBIDDEN_SCOPE}}
- docs/**
- AGENTS.md
- README.md
- scripts/**
- infra/**
- package-lock.json
- build output

Instructions:
- Read root AGENTS.md, apps/property-data/AGENTS.md, CONTEXT.md, apps/property-data/CONTEXT.md, and relevant canonical docs before editing.
- Preserve the public API contract and data invariants.
- Read docs/AGENT_WORKFLOW.md for approved expansion ownership. Keep public map/trade independent; do not reject maintenance of already approved service capabilities as new scope.
- Select all affected service/infra checks through .codex/harness/verification_policy.py; a backend worker target does not imply every edited service uses backendQualityCheck.
- Treat `cd apps/property-data && ./gradlew backendQualityCheck` as the backend canonical PR/CI gate.
- Implement the smallest authorized change and leave a short Korean-first gate summary.
- Use $tdd for observable behavior changes or bugs when a valid RED test can be created. Refactoring and deletion reuse existing checks; no RED waiver or separate evidence file is required.

Skill routing:
{{SKILL_ROUTING}}

Required verification:
- {{VERIFICATION_COMMANDS}}
- Use exact evidence line format: ``- `command` = pass|fail|not run (Korean reason)``.

Final user-facing evidence labels:
- 상태:
- 검증:
- 보안 영향:
- security-audit: 지적사항 = none|listed
- 주요 위험:
- 다음 행동:
