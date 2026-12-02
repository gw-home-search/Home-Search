# Home Search Web Design Decisions

현재 UI를 유지보수할 때 지킬 결정만 정리한다. 디자인 개념과 조사 출처는
[디자인 기반](../../docs/DESIGN.md), 데이터·단위·API 동작은
[API 계약](../../docs/API_CONTRACT.md)을 따른다.

현재 웜 코퍼 팔레트와 지도 중심 배치는 적용값이며, 최종 브랜드 확정이나
사용자·실기기 접근성 검증 완료를 뜻하지 않는다. 변경 이유·전후 평가·실행한
검증은 PR에, 후속 작업은 이슈에 남긴다. 이 문서에 적용 차수와 테스트 수치를
누적하지 않는다.

## Product And API Boundary

Home Search is a calm, map-first real-estate trade exploration tool. Keep the
map, search, region, filters, detail, and trades in one dense operational flow.
Do not add gradients, glass, glow, marketing composition, ranking, alarms, or
other later-scope features. Optional OAuth login and the detail-drawer favorite
toggle are the current account surfaces. Header and filter layers use flat
semantic surfaces separated by subtle borders.

UI changes preserve the existing map, search, region, detail, trend, and trade
URLs, fields, types, coordinates, and amount units. API hooks and adapters own
contract behavior; visual components do not reinterpret it.

## Map Canvas And Floating Panels

The map host fills the viewport. Search, filters, account/help, map controls,
and one optional information panel sit above it; there is no full-width header
or reserved sidebar/map grid. Initial `/` shows the map with the panel closed.
Direct detail, My Page, Insights, and News still open their requested content.

| Viewport | Search / filters | Information panel |
| --- | --- | --- |
| `>=1200px` | search left 16/top 16/width 360; filters beside it | left 16/top 80/width 360 |
| `721–1199px` | search first row; filters left 16/top 80 | left 16/top 144/width 336 |
| `<=720px` | left 8; search top 8, filters top 64; account/help right | bottom 28, side insets 8; standard `min(42dvh, 100dvh - 360px)` |
| short landscape `<=900px`, `<=500px` | search width 300; filters below at top 76 | left 12/top 140/width 300; bottom 28 |

Desktop expanded width is `clamp(360px, 45vw, 480px)`; short landscape uses
`clamp(320px, 48vw, 420px)`. Mobile expansion is `min(70dvh, 100dvh - 360px)`.
Search remains mounted outside the hidden panel. Collapsing preserves query,
selection, area, and map instance. Closing clears detail; back returns to context.
The toggle remains the focus return target. Search focus opens exploration;
entering a new query leaves the prior detail. Compact search closes chat.

Panels use a quiet 1px boundary, 10px corners, and an overlay shadow. Search and
filter surfaces use 8px corners. They leave map visible around the edges and do
not intercept pointer input outside their own boxes. Attribution remains below
the information panel. A native details menu holds the public footer links.

The selected marker's actual bounds are checked after a new selection and when
panel/workspace geometry changes. Only the hidden portion is panned into the
space between the controls and panel. Off-screen selections are not pulled back
and unchanged data refreshes do not recenter. `ResizeObserver` still preserves
the map center around `map.relayout()`; panel changes do not recreate the map.

## My Page And Favorites

`/my`, `/my/favorites`, and `/my/account` are map-workspace states, not
standalone pages. They replace the left exploration rail while preserving the
same Kakao map instance, map center, level, filters, and search input. The panel
uses the shared Map Canvas And Floating Panels geometry above and a 44px
text-only route navigation. The selected route uses
action-colored type plus a 2px underline; the UI does not add a second large
page heading, a 216px nested navigation, or a tinted page background.

At `<=720px`, My Page uses the shared standard or expanded bottom panel.
At `<=900px`, `<=500px` landscape, it uses the same side panel as exploration.
The panel has no
decorative drag handle because it is not draggable.

Overview and account content use flat definition and summary rows. Favorite
collections have no outer card; 1px dividers separate 96px rows, and the only
repeated accent is the 40px favorite action (44px mobile). The row body opens
the existing complex detail without navigating away from `/my/favorites`.
Closing detail restores the list scroll and the previous row focus, or the
current route link if that row was removed. The map stays focused on the
selected complex. Pagination is an explicit `더 보기` action that appends 20
items; it never clears already loaded rows when a later page fails.

Anonymous My Page routes render the map and an inline login invitation first.
They do not call favorite APIs or automatically open the login dialog. The
header account disclosure contains only the identity summary, `마이페이지`,
and `로그아웃`; `관심 단지` remains inside My Page navigation. On widths below
1280px, an open AI drawer temporarily hides rather than unmounts My Page so its
section and scroll position return when chat closes.

## Header And Icons

The brand is a 30px filled copper building/path image inside the left search
surface (24px mobile). No permanent wordmark/subtitle band consumes map height.
A screen-reader h1 names the map. Account and help share a compact white surface
at top right; mobile stacks their separate targets, while short landscape keeps
them in a row. The same brand image supplies browser and Apple touch icons.

Public map icons live under `src/shared/icons`, use `currentColor`, 1.8px round
strokes, and no icon dependency or raster asset. Icon-only buttons require an
accessible name and 40px desktop or 44px mobile target where the layout allows.

The auth dialog is a 440px native `dialog` on desktop and an `<=720px`
bottom sheet. Its header login action pairs a restrained account icon with the
label without changing the app-bar height. Provider buttons have equal geometry
and preserve each official identity: Kakao yellow with the black talk symbol,
Naver `#03A94D` with the white N, and Google white with a neutral border and the
standard color G. Kakao provider corners remain 12px per its login design guide;
the same geometry keeps all three providers equally prominent. The dialog
centers each provider icon and label in an 8px-gap flex row so stale plain-text
markup during hot reload still remains centered and cannot wrap vertically. It
explains automatic signup and keeps access JWTs out of UI state and Web Storage.
The full-viewport map stays mounted across auth states.
The authenticated account trigger is an unframed 44px header action: avatar,
single-line display name, and a down chevron only. Provider identity stays in
the opened account menu. Hover uses Surface Muted; expanded state uses Brand
Soft plus chevron rotation, avoiding a permanent card-like box in the app bar.
The trigger is content-sized and right-aligned so the name and chevron remain
a compact group instead of being separated by a flexible middle column. At
`<=720px`, only the avatar remains visible so brand, chatbot Beta action, and
account access fit without compressing the app bar.

## Chatbot

The authenticated chatbot entry is a compact, borderless app-header action
beside the account control. It uses three compact rounded data bars, rendered as
a local SVG so the mark stays crisp and aligns with the 20px `AI` label baseline.
The compact app-bar action pairs the mark
with the visible `AI` label, and the same mark appears beside the open drawer
title without adding a surrounding tile or badge. `Beta` stays out of the app bar and appears only beside the
`홈서치 AI` title after the drawer opens. The open state stays borderless and
does not add a persistent box around the app-bar action. The conversation opens
as a floating right panel, inset top 80/right 16/bottom 32, with width
`clamp(420px, 30vw, 460px)`. It overlays the map rather than resizing the host.
At <=1279px it temporarily hides the information panel. Search focus, submit, or
panel restore closes the conversation in compact layouts. At <=900px portrait
it becomes a bottom panel. Closing either surface preserves its data.

Conversation history stays in browser IndexedDB, but a blank conversation is a
memory-only draft. Opening the drawer or repeatedly selecting `새 대화` does
not create stored records; the first submitted question creates the record and
its title. A legacy record with no messages is removed on the next load, while
every conversation containing a message is retained. The main drawer never
shows a persistent conversation sidebar or a second brand block. The flat
toolbar uses an asymmetric Home Search composition: the AI data mark, title,
and small `Beta` stay grouped on the left, while a labeled new-conversation
action, history, and close controls stay on the right. History opens a 320px
`내 대화` popover grouped by `오늘`, `어제`, `최근 7일`, and `이전`.
Selection is a quiet muted row; deletion lives in each row's `⋯` menu and uses
a recoverability warning. Import, export, and delete-all live in the popover
header menu rather than in a permanently visible tool footer. The empty
conversation uses a left-anchored 440px
content column instead of centering the narrower content block. Its greeting is
15px, the task heading is 23px, and guidance is 15/24px. Mobile keeps the same
left edge while stepping the task heading to 21px and guidance to 14/22px. Three
separate soft recommendation cards share that left edge. The section
heading is 15px, each card uses a 14px radius, and the category and 14px question
copy keep a lighter hierarchy than the previous table-like divider rows. Each card names one
supported capability (`최근 실거래`, `가격 흐름`, or `단지 정보`) and uses a
different apartment complex so the available question range is visible before
selection. Example copy asks for specific output such as transaction date,
floor, monthly volume, or identity details instead of using short generic
prompts.
On desktop, the examples consume the empty conversation column's remaining
space and settle above the composer, with a 34px minimum separation from the
introduction when height is constrained. Mobile uses a fixed 32px separation
so the examples remain reachable inside the bottom split.
The app-bar AI action and drawer toolbar actions keep transparent surfaces in
hover, pressed, and expanded states; only icon/text color changes. Keyboard
`focus-visible` outlines remain, so removing the gray press box does not remove
the accessible focus signal.
User questions are right-aligned muted bubbles without a border, shadow,
avatar, or visible speaker name. Assistant answers occupy the full left column
as ordinary content without a bubble, avatar, or repeated `홈서치 AI` label.
Whitespace separates turns; horizontal dividers do not. Structured answers
keep headings, tables, and interpretation order, but scope notices, fact lists,
limitations, and follow-ups use flat text and data rows rather than nested
tinted cards. Recommendation results alone keep a neutral 1px outlined surface
to distinguish separate complexes.

The composer starts as a 56px white pill and grows with the question up to four
24px lines. A single-line textarea is optically centered against the 40px send
action; as the question grows, only the circular send action stays aligned to
the lower edge. Longer questions scroll inside the textarea so the send action
and map context stay visible. Enter submits once, Shift+Enter inserts a newline,
and IME composition Enter never submits. The action uses a heavier upward
arrow, a brand focus ring, and 16px input text. While a response is pending,
the thread shows the flat `데이터를 확인하고 있어요` status and the send
action exposes the accessible name `답변 생성 중`. The
small italic `Beta` wordmark uses Inter/SF Pro Display without a badge box or
all-caps treatment. Evidence metadata (`requestId`, data date, counts, and
grade) remains stored for validation and archive compatibility but is not
rendered as a separate evidence panel. With no citations, no source UI is
rendered. With actual citations, unique source names appear at the end of the
answer; four or more sources use a compact `출처 전체 보기` menu. No chatbot
UI decision changes the JSON/SSE contract or adds server-side conversation
persistence.

## Exploration

Search is an independent floating form: brand/home, 16px input, explicit search
submit, and the persistent panel toggle. Its height is 52px desktop/48px mobile.
Input focus reveals exploration without clearing a selection; editing or submitting
starts search and leaves detail. Debounce and Enter submit
remain. Search results, suggestions, and region complexes share the reusable
`ComplexList` divider-row anatomy. Rows avoid individual cards, repeated
shadows, and a left accent bar; optional approval year and scale values occupy
the same secondary positions used by region complex rows.

Exploration typography is token-controlled rather than DOM-order-controlled.
Panel headings use 18/26px, result names use 15/22px and wrap, and
addresses/metadata use 13/20px. Result markup uses explicit
`complex-list-name` and `complex-list-address` classes. The breadcrumb root
owns a centered 32px control and each trail label owns its own ellipsis box.

Region navigation uses a quiet single-line breadcrumb as the only visible
region heading on the white panel. Its stage actions are unframed text, the
current stage uses 14px action-colored text and a 2px underline while ancestors step back
to smaller muted text. Each transition uses a quiet 12px right chevron
separator. Breadcrumb items never compress their labels;
the row scrolls horizontally and brings the current stage into view. Region
choices are a three-column grid of 52px
white tiles with restrained, visibly rounded 4px corners and brand hover/selection states. Tile labels stay
optically centered and use an emergency two-line wrap for long, unspaced names
such as `세종특별자치시`; the selected Check icon is absolutely positioned so
it does not shift the label. Selected tiles expose `aria-pressed=true`, a Check
icon, and a brand border and fill. The complex-list step uses at least 84px
comparison rows: a 15px complex name and address/approval context on the left,
with household/building counts aligned on the right.

The breadcrumb is the only region-stage navigation label. Do not render a
separate `시군구 선택` or `읍면동 선택` summary row. `시도 선택` and every
selected ancestor are 32px breadcrumb buttons; selecting an ancestor reloads
that region, truncates deeper trail items, and returns to its child grid. A map
marker extends the trail only when its id is present in the currently loaded
child grid; otherwise it starts a new trail so unrelated regions are never
presented as an administrative hierarchy.

Region complex rows are leaf-only. Their list uses at least 84px comparison rows without
an outer rounded card: complex name plus address/approval year stay on the left,
while unit and building counts use a fixed right-aligned numeric column. The
section count is quiet text rather than an outlined pill. A selected region with non-empty `children`
shows only the next region grid and must not request or render
`/api/v1/region/{regionId}/complexes`. The complex request starts only when the
selected region has no children; changing stages clears stale complex rows
before the next response.

## Market Insights

The map rail exposes region navigation plus five user-facing trade metrics:
new, highest deal, record high, rise, and fall. Cancellation evidence remains
an API and data-quality concern and is not presented as a visible metric,
badge, quality notice, or empty state. A legacy `metric=cancellation` deep link
is replaced with the default new-trade view while keeping the selected scope
and region.

News is a separate editorial list below the trade modes. Its navigation uses a
generic line newspaper icon, never a provider initial, logo, or provider brand
color. The rail uses neutral Ink typography, thin row dividers, category and
date metadata, and two-line headlines without thumbnails or nested cards. The
map remains visible and the same anatomy becomes the docked mobile sheet.

## Filters

Filter buttons are 44px tall and size to their content, with a 64px minimum
(60px mobile). Unapplied filters show a 14/20px label and a 14px chevron.
The household, area, and price conditions use a neutral muted surface; building
attributes follow with additional spacing and a transparent surface. Applied
filters show a 12/16px label above an untruncated 13/18px range summary on Brand
Soft. The button's accessible description points to that same summary.
Opening adds a 1px action border, upward chevron, and `aria-expanded`; keyboard
focus has its own Ink outline. Hover/press use neutral feedback. Controls have
4px corners; popovers have 8px corners.

The flex row shrinks only its chip scroller. Reset follows outside the scroller
and remains reachable while conditions scroll; it is a quiet desktop action and
44px mobile icon target. The mobile search submit and panel toggle are both 44×44px. Thin
scrollbars indicate horizontal overflow when the platform displays them. Do not
add an applied-filter count or hide range conditions inside a command menu.

The filter bar is a content-sized white floating surface with a 1px neutral
boundary, 8px corners, and a small separation shadow. It has no full-width strip. Brand color identifies applied/open
chips; a separate Ink outline identifies keyboard focus.

Desktop popovers are at most 320px wide. Mobile popovers keep 8px viewport
insets; short landscape uses a 300px popover below the left filter surface. It has two range inputs plus min/max number fields. Number draft
state is authoritative. Its 16/24px range title sits inside the content box
rather than cutting through the fieldset border. Blank bounds stay `null`;
untouched slider thumbs only
display floor/default ceiling. Default ceilings are 5000 units, 120 pyeong,
80 eok, 40 years, 100% building coverage, and 1000% floor-area ratio, with
steps 1/1/0.1/1/0.1/0.1. A draft above the default expands
the slider ceiling. Only Apply or Enter commits. Escape/outside click discards;
negative, non-finite, and reversed ranges do not commit. Group reset writes its
two request fields as `null`; global reset clears all groups.

Range layout uses `minmax(0, 1fr) / 20px / minmax(0, 1fr)`. Fieldset, labels,
and number controls all set `min-width: 0`; native number spinners are hidden,
the unit owns a fixed non-wrapping slot, and both popover actions are equal-width
nowrap buttons. This contract prevents `최소 / 평 / – / 최대 / 평` and
`이 필터 초기화` from fragmenting at narrow widths.

The unselected range track is neutral; the selected interval uses the action
color. Thumbs use an action-colored border and an Ink focus ring. Number fields
are 44px tall with 16/24px input text, a Line Strong boundary, and an Ink
focus outline. Avoid outlining the transparent range input's entire track.

## Detail

Desktop order is fixed: identity header, optional favorite error row, API status, key-stat/prediction
summary, same-parcel switcher, trend, basic information, trade table. The 76px
white header shows address and complex name. Its left-aligned identity sits
between a 40px back target and the favorite/resize/close action group; the back action is an unframed arrow
inside a full hit target. Hide same-parcel switching for
zero or one complex. Basic information is a label/value list with 94px labels
and `-` for missing values.

Price and prediction use separate semantic roles: Ink for values and Red plus
a label/icon for failure. The prediction heading uses a fixed 32px alignment
row; its transparent help target centers the question icon without adding a
second visible container. The prediction card keeps an explicit 4px corner
radius independent of shared rail controls. The trend uses the action color. The selected
area precedes a flat recent-trade summary: 24/32px amount, the same trade's date,
then a quieter complex-scale row. Spacing connects these values without a
divider between each metric. Missing trades render no date. Trades use a divider table
with 56px minimum rows, 13/20px text, and right-aligned amount/area/floor columns.
Amounts may wrap at spaces while keeping number/unit words together; numeric apartment buildings and floors
split into explicit `동` and `층` lines. Square meters and pyeong stay as
primary/secondary area lines. The more button remains full-width and 44px tall.

The desktop identity header uses `40px minmax(0, 1fr) auto`, with a 17/24px
two-line name. Mobile places 44px back/favorite/resize/close targets on the first
row and the identity across the full second row. The heart uses outline/filled shape plus `aria-pressed`, not color
alone. Both states use the Favorite Red semantic color and a transparent hit
area without a white circular surface. Favorite failures render a compact non-blocking row below the
identity header.

Mobile has no drag handle because the sheet is not draggable. The identity header
scrolls with the content; only the 44px tabs stick at the top. The name can
use two lines at 16/22px, with the address at 13/20px. Short landscape hides tabs
and renders the chart and all detail sections in one continuous scroll surface.
Information shows switcher/basic data; price shows overview/chart;
trades shows the table. Back restores the previous exploration state. X closes
detail and sheet and restores focus to the mobile search action.

## Markers

Complex markers are white 96–148px price cards with a 3px neutral leading
rail, a small kicker, Ink price, and compact complex name. The base price/name
type is 16/22px and 12/18px, with existing zoom-density overrides. The default state
keeps deep action color out of the main text; selected state alone adds the
brand outline/ring and `aria-pressed=true`. Dense idle markers hide the
`recent trade` kicker and show only price plus complex name; the selected
marker restores the full three-line anatomy.

Region markers preserve the same Soft Split Card anatomy at every zoom: a white
name row above a Brand Soft household-count row with brand text. Level 10 uses
the 130×64px standard card, levels 8–9 use 112×54px compact cards, levels 5–7
use 98×48px dense cards, and levels 11–12 use 92×46px overview cards. The map
caps zoom-out at level 12. Hover strengthens only the neutral border, rather
than filling the marker with a darker color. Shape, not only color,
distinguishes marker types. Kakao `CustomOverlay` and fallback renderers share
the same view-model, key, accessible label, shape, values, and selected state.

## Color, Layer, Scroll, And State

Raw public colors live only in `design-system.css` `--hs-map-*` and
`--hs-auth-*` declarations.
Warm copper `#9A4E24` is the first applied brand/action candidate. Ink `#202722`
owns prices and primary text; muted `#647069` owns secondary text. Brand Soft
`#FAF0E8` identifies selection. Functional input borders use `#7B867E`; quiet
dividers use `#DDE2DC`. Error `#B42318` and favorite pink have separate roles.
App bars and information sections are white. The local logo uses the copper
candidate; OAuth provider identities retain their own assets and colors.
Inner map controls/markers use 4px corners, tool surfaces/popovers use 8px,
and workspace/chat panels use 10px. Circular targets and provider-specific geometry
retain their own roles. Tool groups share a subtle shadow; floating panels use an
overlay shadow and their internal information sections have no shadow. Markers use a small separation shadow and
popovers use a stronger overlay shadow. The root uses the system font stack;
it does not assume an unloaded web font is installed.

Layers are host 0, markers 10, notices 20, controls 30, rail/sheet 40,
popover/chat drawer 60, and app header 61. The filter form also uses the popover
layer so its open fieldset stays above the sheet controls. The map surface has no enclosing stacking context; an open map control menu
rises to 60 so the information panel cannot cover it. Notice and zoom stay at map top corners; the map-type toggle shares
the right-side tool rail below zoom without covering Kakao attribution. Body/workspace are hidden. Search/region and detail each own one vertical
scroll; chips own horizontal scroll; only constrained popovers scroll.

The right-side map-type toggle sits below the zoom stack and shows only the current
mode while closed. Activating it expands a compact segmented menu to the left:
`지도` maps to Kakao `ROADMAP`, `지형` to `ROADMAP` plus the `TERRAIN` overlay,
and `위성` to labeled `HYBRID`. Selection closes the menu, which uses
`aria-expanded` and `aria-pressed`, and does not persist across a full page refresh.
The zoom actions share one bordered group, vertical on desktop and horizontal
on mobile. A second tool toggle follows the same left-opening menu pattern for
`거리뷰`, `지적`, and `거리`; only one menu can be open. `시설` is a separate,
always-visible category-settings button. It is not a working mode and selected
facilities remain visible while distance, cadastral, or display-mode controls are
used. Roadview temporarily clears facility requests and overlays while preserving
the category selection for restoration. The control is enabled as soon as the
Kakao runtime is ready and does not require a selected complex.

Roadview replaces the map stage at every viewport. Search, filters, information
panel, and account/help are hidden while it is active and return on exit.
Its 44px header provides back, title/status, and close actions while the Roadview fills
the remaining map area, keeping Kakao Roadview controls unobstructed. Distance
measurement uses a compact bottom-center action bar with explicit undo, reset, complete,
and exit actions. Cadastral mode adds a map-local reference disclaimer. All tool states
reset on full-page refresh and must not change Home Search public API requests.

Facilities opens an eight-item picker to the left of its rail button in the fixed
order `대형마트`, `편의점`, `음식점`, `어린이집·유치원`, `학교`, `학원`, `지하철역`, `병원`.
Zero to three categories may be selected; a visible Check plus `aria-pressed`
identifies selection, and an accessible status message explains the maximum.
Closing the picker does not clear POIs. Desktop uses a 336px 4-by-2 grid; narrow
screens use a 2-by-4 grid with 44px targets. Level 5 or wider never calls the
viewport API and displays a zoom prompt. Each
category contributes at most five symbols and the combined layer is capped at
fifteen, with duplicate Kakao place ids rendered once.

POIs use a 40px hit area containing a 30px white symbol tile with 4px radius and
action-colored outline. Icons share one `currentColor`, 1.75px rounded-stroke descriptor
between React controls and imperative Kakao overlays. There are no pin tails,
emoji, or letter markers. Selection expands to an icon plus a place-name label
and changes background, border, and size together. A compact bottom-center info
bar shows only the selected place name, category, address, optional phone, and a
validated Kakao link. Routine loading, empty, and zoom states stay visually quiet;
only partial/error recovery uses the same compact footprint with retry.
Ordinary apartment markers remain visible and interactive while the selected
complex keeps its normal emphasis.

Loading is delayed to avoid flash, empty/error copy is task-local, and marker
errors keep the map usable. Focus, selected, open, disabled, and error states do
not rely on color alone. Reduced motion disables nonessential transitions.

## Chatbot Decision Report

The chatbot is a map-side decision aid, not a second dashboard. User questions
use one quiet right-aligned bubble; assistant responses remain flat, left-aligned
documents without repeated avatars, speaker labels, or turn dividers.

Recommendation responses keep a stable reading order: result, representative map action, basis, comparison
table, two grounded differences, candidate details, actions, and sources. The
comparison table uses native table semantics and horizontal row rules only.
Candidate one is open by default; candidates two through five are native collapsed
details. Gray tint is reserved for the user bubble, selected tab, and compact
status controls rather than large panel backgrounds.

The composer grows from one to four lines. Enter submits, Shift+Enter inserts a
line break, and IME composition never submits. On submit the question itself is
revealed immediately. Answers follow only while the reader is near the bottom;
otherwise a compact `새 답변 보기` action preserves the reader's position.

Successful observation notes such as scope and source method belong in report
basis or Sources, not under `확인할 점`. Internal source abbreviations and policy
identifiers never appear in visible prose. Legacy artifacts remain readable,
including narrow-panel table overflow contained inside the table surface.

Recommendation follow-ups keep only ranked complex ids in the current
conversation's IndexedDB memory. The assistant can therefore compare “1위와
2위” without asking the user to repeat names, while a new conversation has no
candidate memory.

## Controlled Error Experience

User-visible request failures are selected only through the typed feedback
catalog. Server ProblemDetail text, HTTP status, exception names, URLs, abort
reasons, and JavaScript `Error.message` never become React display state.
Adapters retain only the safe failure kind, service, operation, status, approved
domain code, and numeric retry delay needed for control flow.

Failures stay beside the task they affect. A marker refresh keeps existing
markers and uses a compact map notice; detail, trade, trend, and nearby-place
failures leave successful sibling data visible. Caller cancellation is silent.
Region and marker failures caused by the same active navigation are announced
once, while Kakao runtime and property-data failures remain distinct because
their recovery actions differ.

An initial authentication restore outage remains `unavailable` instead of
being presented as an anonymous session. Public map reads stay independent,
while My Page offers the authentication recovery action rather than asking the
user to log in again. Initial region failure copy never claims prior region
data exists; only a refresh failure with retained region rows uses that
explanation.

An unresolved detail request uses the human label `선택한 단지`; operational
complex and parcel ids are never used as fallback headings. Favorite actions
remain hidden until the selected complex detail has been verified. Detail
feedback keeps a 16px gutter from the drawer edge, and map feedback is capped
at 320px at every breakpoint so it does not compete with map controls.
At mobile map heights the feedback title and recovery action share one compact
row; its longer description remains available to assistive technology without
consuming most of the 180px map surface.

Error surfaces use the normal white surface and neutral border. Red is limited
to the error title or status mark, not a full-width band. Recovery labels name
the task (`단지 다시 불러오기`, `가격 흐름 다시 불러오기`) instead of the
generic `다시 시도`. Blocking mutations and expired authentication use
`role="alert"`; recoverable reads and partial refresh failures use a single
polite status region. Feature error boundaries isolate exploration, map,
my-page, and chatbot rendering so one failure cannot remove the remaining app
surfaces.

Public property reads use one 15-second browser timeout while preserving caller
cancellation as a silent state. HTTP `408` and `504` are classified as timeout,
not as generic service failure. Loading an additional trade page or refreshing
an existing favorite list never clears rows that are already visible; recovery
stays inside that list. The app root has a final safe reload boundary, while
Roadview and other map tools use the same allowlisted feedback catalog instead
of feature-local error strings.

## Verification

Run `npm run lint`, `npm run test`, and `npm run build`. For meaningful visual changes, inspect
1536×1024, 1280×800, 1024×768, 390×844, and 844×390 states. If browser evidence
is unavailable, report visual QA as `Partial` and do not claim visual completion.
