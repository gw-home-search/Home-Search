# Frontend Work Execute Prompt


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
- Read root AGENTS.md, apps/web/AGENTS.md, CONTEXT.md, apps/web/CONTEXT.md, docs/API_CONTRACT.md, docs/MAP_DISPLAY_FLOW.md, and docs/UI_UX_MIGRATION.md before editing.
- Preserve public API URLs, request fields, response fields, units, coordinate conventions, and empty/error behavior.
- Keep the map usable on marker API failure.
- Use only scripts that exist in `apps/web/package.json`; PR/CI evidence requires `npm run lint`, `npm run test`, and `npm run build`. Select other affected services and shared-library consumers from `.codex/harness/verification_policy.py`.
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
