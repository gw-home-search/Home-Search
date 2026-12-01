# Home Search Figma Workflow

Use this reference only when a Home Search design task includes Figma input or
asks to translate a Figma frame into `apps/web`.

## Boundary

Figma is design evidence, not the product contract. The public API contract and
Home Search map workflow remain authoritative.

If Figma asks for data or behavior outside the current project scope, reduce the
UI or mark the gap.
Do not change public API shape to satisfy a visual comp.

## Required Flow

1. Extract the exact Figma node or selected frame.
2. Fetch structured design context for that node.
3. Capture a screenshot for visual comparison.
4. If the node is too large, inspect metadata and fetch only the needed child
   nodes.
5. Identify which Home Search UI unit the design affects.
6. Map visible data to documented Home Search endpoint fields.
7. Translate the design into project conventions rather than copying generated
   React or utility classes directly.
8. Validate with browser screenshots after implementation.

If a Figma tool or node is unavailable, use user-provided exports or the
accessible design evidence. State what could not be inspected; continue
independent contract checks and mark visual parity `Partial` until verified.

## Translation Rules

- Preserve `apps/web` API adapter boundaries.
- Read marker fields from `docs/API_CONTRACT.md`; preserve selected-complex
  identity through the documented map/detail flow rather than copying a field list.
- Keep temporary source variants inside adapters only.
- Use existing map shell, panel, filter, marker, drawer, and table patterns
  before creating new primitives.
- Prefer Home Search's restrained operational style over literal Figma
  decoration.

## Figma Conflict Handling

Stop or revise the design if Figma requires:

- Capabilities outside the approved service documents; distinguish maintenance
  of approved account/favorite/chatbot surfaces from new scope.
- Backend audit fields in public UI.
- New public response fields.
- Map secondary to hero, content cards, or dashboard tiles.
- Color-only state communication.

## Visual Parity Priority

Aim for useful parity:

1. Task flow and information hierarchy.
2. Home Search data compatibility.
3. Responsive behavior.
4. Accessibility and keyboard behavior.
5. Pixel-level spacing and color similarity.

Pixel parity must not override API compatibility, map usability, or
accessibility.
