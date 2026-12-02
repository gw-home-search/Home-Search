# UI/UX Migration


## Goal

Redesign the frontend around map exploration while preserving the public API
contract.

구현 위치는 `apps/web`이며 현재 흐름은 [MAP_DISPLAY_FLOW.md](MAP_DISPLAY_FLOW.md)를 따른다.
전체 리디자인의 개념·색상 후보·구현 준비는 [DESIGN.md](DESIGN.md)를 참고한다.
해당 문서의 제안 값은 아래 현재 동작을 자동 변경하지 않는다.

## 현재 화면

Use a map-first layout:

- Full-screen map as the primary surface.
- Floating search, filter, account/help, and map controls above the map canvas.
- Search remains visible while the information panel is collapsed.
- One information panel switches between exploration, detail, and route content,
  with collapsed, standard, and expanded states.
- Horizontally scrollable filter controls with an independently visible reset action.
- Detail opens from a complex marker; a covered selection pans only as far as needed.
- Trade chart and list inside the detail drawer.
- Optional authenticated favorite toggle in the detail identity header. Its
  failure state is non-blocking and never hides public detail or trade data.

## Behavior Rules

- API routes do not change for UI/UX work.
- Search remains backed by `/api/v1/search/complexes?q=`.
- Region navigation remains backed by `/api/v1/region` and
  `/api/v1/region/{regionId}`.
- Complex markers remain backed by `/api/v1/map/complexes`.
- Detail drawer uses `/api/v1/detail/{parcelId}` when parcel identity is available,
  adding `?complexId={complexId}` only when a complex is selected. A complex-only
  selection uses `/api/v1/complex/{complexId}`.
  It resolves the complex, loads `/trade-areas`, and chooses the default or user-selected
  exclusive area before requesting `/trades` and `/trade-trend` with `exclArea`.
  Existing parcel-scoped public API contracts remain available.
- Favorite state uses user-service `/api/v1/favorites/{complexId}` with the
  memory-only access token. Anonymous users can still use every public map and
  detail flow and are prompted to log in only when activating the heart.
- Chatbot submit captures the current map bounds, map level, and a complete
  `complexId`/`parcelId` selection pair. The server treats these values only as
  hints and revalidates the selected complex against property facts.
- New conversations never inherit another conversation's memory. A saved
  conversation may keep only the version 1 complex/region memory patch in its
  browser IndexedDB record; the server does not persist the conversation or UI
  context.
- `BEST_EFFORT`, `PARTIAL`, and `NO_RESULT` are answer states, not retry-only
  errors. The answer renders first, followed only when present by at most three
  applied assumptions and the omitted items. A retry action is reserved for a
  hard transient HTTP error.
- Decision reports render in this order: direct result, representative map
  action, applied basis, primary table, grounded candidate differences, other
  candidates, follow-up, and sources. `uiReport` does not suppress a verified
  `uiSummary.followUp`, and applied criteria are not repeated as warnings.
- Recommendation and comparison data use native tables. Vertical rules and
  nested card surfaces are avoided; only data rows use subtle horizontal rules.
- Candidate detail uses native `details`; rank one starts open and later rows
  start closed. Empty sections are omitted.
- Opening the panel selects the greatest `updatedAt` conversation and reveals
  its final turn. Submitting reveals the new question. A completed answer follows
  only when the reader remains near the bottom; otherwise a `새 답변 보기`
  control appears.
- A recommendation with two or more verified candidates stores only their ranked
  `complexId` values in browser-owned conversation memory v2. Follow-up comparison
  requests reuse and revalidate those ids; a new conversation starts without them.

## Component Direction

Current feature groups:

- `features/map`: Kakao map, marker layers, bounds state.
- `features/search`: search input and results.
- `features/region`: region navigation.
- `features/filters`: unit, price, area, and age controls.
- `features/complex-detail`: detail drawer, trade chart, trade table.
- `shared`: common buttons, panel shell, formatters.

`MapApp` 조립부에서 각 hook의 상태와 표시 컴포넌트의 연결이 드러나게 유지한다.
패널 배치만을 위해 feature 상태와 이벤트 타입을 복제하지 않는다.

## Visual Direction

- Keep UI dense and practical.
- Avoid marketing-page composition.
- Prefer compact map controls and panels.
- Make marker labels readable at a glance.
- Avoid hiding current map context when opening details.

## Mobile Direction

The current mobile layout preserves map context:

- Exploration, detail, and route content share a bottom panel with standard and
  expanded heights capped to preserve map space around the floating controls.
- Short landscape layouts use a side panel with scrollable content.
- Search and horizontally scrollable filters stay outside the panel.
- Current viewport dimensions and panel limits are defined in the Map Canvas
  And Floating Panels section of `apps/web/DESIGN_DECISIONS.md`.

## Acceptance Criteria

- Users can start from the map, search a complex, move the map, and open
  detail without losing context.
- The same API contract works before and after UI/UX redesign.
- Filter changes refresh complex markers.
- Detail drawer clearly shows complex info and trade list.

## Search landing routes

- `/regions/:id`와 `/complexes/:id`는 server-rendered landing content와 React
  hydration에서 동일한 표현 컴포넌트를 사용한다.
- 각 문서는 고유 title, description, 절대 canonical, Open Graph/Twitter,
  breadcrumb와 `Place` 또는 `ApartmentComplex` JSON-LD를 제공한다.
- 외부 데이터 문자열은 text로 escape하며 `Offer`와 `RealEstateListing`을
  생성하지 않는다.
- SPA가 해당 URL에서 시작해도 `/`로 redirect하지 않는다. 사용자는 landing에서
  root 지도 화면으로 이동할 수 있다.
- bot과 일반 사용자에 대한 User-Agent 기반 본문 분기는 금지한다.

## Additive Map Insights Route

- Public `/insights` renders the same `MapApp`, Kakao map, and filter bar as
  `/`; it is a fourth rail mode rather than an independent page.
- The flat rail navigation contains region plus five visible trade metrics. Metric
  changes reuse the already loaded response for the current scope.
- It supports nationwide/SIDO filtering and separately renders `FRESH`,
  `STALE`, `UNAVAILABLE`, loading, empty, and error states. Map and insight
  failures remain isolated from each other.
- User copy says `최근 계약 · 직전 거래 비교`, shows
  `최근 7일 · M.D–M.D` and `계약 M.D · 등록 M.D`, and never invents a
  registration time from a date. An uncanceled fallback row says
  `등록일 미제공 · 계약일 기준`.
  The criteria disclosure says current contracts are limited to one calendar
  month; rise/fall use the same complex, exact area, and a previous contract
  within six calendar months. Record-high requires that recent previous
  contract but displays its separate all-time historical maximum baseline.
  Comparison rows show the applicable baseline date. Registration-date
  fallback counts are not shown as a prominent quality message. The copy does
  not expose `DAILY`, snapshot, work-unit, or collection internals.
- Scope/region responses are cached with `fetchedAt`. Re-entering insights or
  returning to a visible browser tab refreshes only when the cache is at least
  five minutes old or the KST date changed. There is no polling; stale request
  responses cannot overwrite the newly selected scope.
- Trade rows open the existing map detail drawer. Closing detail restores the
  `/insights` metric, scope, list scroll, and prior row focus.
- `/insights` without a scope is replaced with Seoul SIDO scope before the first
  request. The inline region chooser reuses the existing 3-column SIDO tile
  anatomy and keeps nationwide available as an explicit scope.
- On mobile, direct `/insights` access opens the shared standard bottom panel;
  its expansion and map-space limits follow the same workspace rules.
- `/my/insights` combines authenticated inbox and opt-in delivery settings.
- External news strings are rendered as text. The web app never renders NAVER
  title/description HTML.

## News Rail And Complex Detail

- `/insights/news` keeps `MapApp`, the active map viewport, search, and region
  state. Only the rail/mobile sheet content changes.
- News is separated from the five trade metrics in `MapModeNavigation`.
  Scope, root SIDO, and category are URL state; pagination cursor is not.
- `VITE_MARKET_NEWS_ENABLED=false` is the rollback path: it removes the news
  navigation and detail tab and redirects direct news-hub entry to the map.
- Seven text category tabs support arrow, Home, and End keys. Rows are a
  divider list with category, two-line visual title, region, provider date, and
  an external-link cue. The full title remains the accessible link name.
- Links use `target="_blank"` and `rel="noopener noreferrer"`. No external
  HTML, description, thumbnail, AI summary, inferred publisher, or internal
  exclusion count is rendered.
- Detail adds a fourth mobile tab, `뉴스`, and a desktop `관련 뉴스` section
  after basic information. Its independent request may fail without blocking
  information, prices, trades, or charts.

## Chatbot Answer Presentation

- `focusComplex/v1` auto-run의 이동·상세 열기가 완료되면 button을 제거하고
  `✓ 지도와 단지 상세에 표시됨` 상태 문구를 표시한다. 실패 또는 restore처럼 실제
  실행이 필요한 경우에만 button을 유지한다.
- 단지 선택 근거는 `<details>`가 아닌 flat section으로 표시한다. exact unique 단지는
  서버가 선택 근거를 생성하지 않는다.
- `trendTable/v1`은 실제 table semantics와 네 열을 유지하며 고정 최소 폭이나 내부
  horizontal scroll을 두지 않는다. 금액은 `25억 5,500만원` 형식을 공통 사용하고,
  관찰 월 수·총 거래 수·최근 관찰월을 표 위에 분리한다.
- partial 답변은 성공 fragment를 먼저 표시하고 실패 source는 하단
  `확인하지 못한 정보`에 모은다. `TEMPORARY_FAILURE`는 같은 assistant turn의
  `다시 시도`와 request ID를 노출하지 않는 `문제 코드 복사`를 제공한다.
- mobile chat이 열리면 compact public footer를 숨기고 composer 하단에
  `env(safe-area-inset-bottom)`을 반영한다.
