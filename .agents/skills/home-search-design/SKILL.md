---
name: home-search-design
description: Review or plan Home Search map design, Figma translation, polish, accessibility, and visual QA when the user explicitly requests design work. Not an automatic implementation or harness step.
---

# Home Search Design Skill

Use only when the user requests design, Figma translation, polish, accessibility,
or visual review. Keep this skill out of automatic implementation/harness routing.
Follow root/app rules and the authorized scope. React work uses `frontend-web`;
contract changes use `api-contract` when relevant.

## Work from the Affected UI

1. Identify the map task, affected control/panel, and real usability problem.
   Read relevant map/UI guidance and `apps/web/DESIGN_DECISIONS.md`; reuse known
   context. The API contract owns data fields and units.
   For redesign preparation, use `docs/DESIGN.md` and its linked research/audit.
   Distinguish confirmed user direction, current behavior, standards, and proposed
   visual values; do not apply a proposed palette or geometry as an existing rule.
   For structural decisions, use `docs/design/DESIGN_REASONING.md` to connect
   the user task, information relationships, interaction, pattern, and visual
   expression. Explain the relevant tradeoff and what observation would change
   the decision; do not require a filled template for every edit.
2. Select only the reference needed for that problem from the list below.
   Prefer existing components, native controls, CSS states, and product tokens.
   Do not introduce React state, props, abstractions, or decorative features
   merely to cover every checklist item.
3. Verify the affected flow and viewport/state combinations. Preserve map
   context, keyboard/focus behavior, error recovery, and API compatibility.
   Record a design decision only when it changes durable product guidance.

## Design Boundaries

Keep the map primary, panels compact, structured data in rows/tables, and status
messages short and local. Use color for meaning with a non-color signal; motion
must explain state or spatial continuity. Avoid marketing composition, nested
cards, gradients, glow, and decorative dependencies. Functional layer separation
and loading fallbacks are acceptable without a separate exception document.

Resolve unavailable data, unapproved capabilities, or breaking API changes before
implementation. If browser evidence is unavailable for a visual change, continue
deterministic verification, report visual QA as `Partial`, and state the gap.

## References — Read as Needed

- `references/map-ux-principles.md`: map hierarchy and UI units.
- `references/interface-polish-principles.md`: spacing, typography, hit areas.
- `references/design-system-audit.md`: visual consistency review.
- `references/accessibility-motion-rules.md`: labels, focus, motion.
- `references/figma-workflow.md`: Figma work only.
- `references/visual-qa-checklist.md`: affected visual changes.

Keep findings and verification gaps concise and Korean-first. Do not repeat the
same implementation, design, contract, and test evidence in separate reports.
