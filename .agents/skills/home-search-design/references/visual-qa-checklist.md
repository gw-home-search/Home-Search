# Home Search Visual QA Checklist

Use this checklist before accepting a Home Search design change or Figma
translation.

## Affected Screens

Check the changed flow, applicable control states, and affected viewport widths.
A shared layout change needs desktop exploration, desktop detail, and narrow
bottom-sheet coverage. A local change needs only the combinations it affects.
Map fetch changes include loading, empty, error, and ready behavior.

For visual captures, record dimensions, data state, route, browser, and the
changed interaction. Cleanup that leaves rendering unchanged does not require
new screenshots. Preserve applicable accessibility states using native elements
and CSS; do not add component state or props solely for this checklist.

When browser automation is available, also check:

- Console has no critical runtime errors.
- Network has no unexpected `4xx` or `5xx` for the touched public API flow.
- No visible overflow, clipped labels, or incoherent overlap at desktop and
  narrow widths.

## Map Priority

Pass only if:

- The map remains visible and dominant.
- Panels do not cover critical marker clusters by default.
- Detail drawer opens without destroying spatial context.
- Zoom controls and marker labels remain reachable.
- Non-blocking errors do not navigate away from the map.

## Readability

Pass only if:

- Marker labels are short and readable at a glance.
- Button and input text fits without clipping.
- Panel rows and trade table columns align predictably.
- Numeric values keep consistent units.
- Prices, counts, dates, and table numbers use stable alignment.
- Text contrast is sufficient against surfaces and map fallback states.

## Accessibility

Pass only if:

- Interactive elements are native buttons, inputs, links, or equivalent
  accessible controls.
- Form fields have usable labels.
- Icon-only buttons have accessible names.
- Alert and status messages use appropriate live region semantics.
- Focus order follows the visible task flow.
- Focus indicators are visible against map, panel, and drawer surfaces.
- Meaning is not communicated by color alone.

## Anti-AI Visual Review

Fail if the design includes:

- Decorative gradient wash.
- Glass or blurred translucent panels.
- Glow effects around controls or markers.
- Nested cards inside panels or drawers.
- Generic bento grid sections.
- Hero-scale typography or marketing slogans.
- Decorative blobs, orbs, abstract background art, or generated filler images.
- Large soft shadows used as decoration rather than layer separation.
- Gradient text or glowing primary buttons.
- Unmodified library defaults presented as final design.
- Uniform card/grid styling where rows, tables, or map controls would be more
  scannable.

Exceptions must support a concrete function, such as a simple map
runtime fallback grid or a subtle active-layer shadow.

## Contract Review

Pass only if:

- No public API URL changes.
- No project request or response field changes.
- No unit changes for prices, coordinates, dates, or areas.
- No later-scope feature enters the map path.
- Detail and trade drawers preserve parcel identity and the selected complex
  when supplied, including A→B→A selection on the same parcel.

## Completion Evidence

Final design review should report:

- `지적사항`
- `검증 근거 확인`
- `검증 공백`
- `잔여 위험`
