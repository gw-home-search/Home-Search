# apps/web Context


This file defines frontend-specific Home Search terms. Canonical decisions remain in root `docs/*.md`.

## Frontend Shape

**Web app** is the Vite React frontend under `apps/web`.

**Map-first layout** means the Kakao map is the primary screen, with search, filters, region navigation, and details arranged around it.

**API adapter** is the frontend boundary that calls public APIs and normalizes temporary source field variants.

**Marker adapter** normalizes region and complex marker responses for rendering.

## Map Terms

**Kakao map** is the interactive map surface.

**Map level** is the Kakao zoom level used to decide region markers versus complex markers.

**Region marker** is returned by `/api/v1/map/regions`.

**Complex marker** is returned by `/api/v1/map/complexes`.

**Complex marker canonical fields** are `parcelId`, `lat`, `lng`, `latestDealAmount`, and `unitCntSum`.

**Exploration panel** is the compact search and region navigation surface.

**Filter controls** are map controls for unit, price, area, and age filters.

**Detail drawer** resolves the selected complex from a marker or complex-only deep link, then shows its detail and area-scoped trades.

**Trade list** uses `/api/v1/complex/{complexId}/trades` with the selected `exclArea`. The parcel-scoped trade endpoint remains a public server contract.

**Non-blocking map error** means marker API failure does not navigate away from the map or make the map unusable.

## Authentication Terms

**Auth UI** is the header login/account control and social-login dialog. It is
independent from the public map/search/detail/trade request path.

**User API adapter** uses browser same-origin in approved production releases.
`VITE_USER_API_SERVER_IP` remains an optional local/test or explicit deployment
override. Access JWTs stay in adapter memory; refresh tokens remain in the
user-service HttpOnly cookie.

**OAuth callback** means `/auth/success` or `/auth/failure`. The frontend
restores or reports the session and then replaces the browser URL with `/`.

## Authenticated Favorite

**Favorite toggle** is an optional authenticated action in the detail drawer.
It calls user-service with the memory-only access token and never changes or
blocks public property-data detail/trade requests.

## Frontend Non-Scope

The web app must not introduce later-scope ranking, alarm, mail, or
recommendation flows. Login and favorite remain optional and must not enter or
block the public map/trade display path.
