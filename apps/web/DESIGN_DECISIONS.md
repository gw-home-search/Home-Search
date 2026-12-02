# Home Search Web Design Decisions

This file records stable UI decisions for `apps/web`. Canonical API behavior
still lives in root `docs/API_CONTRACT.md`.

리디자인 근거는 [디자인 기반](../../docs/DESIGN.md)과
[현재 UI 감사](../../docs/design/CURRENT_UI_AUDIT.md)를 참고한다.
2026-12-02 지도 탐색의 첫 적용은 웜 코퍼 후보를 사용한다. 아래 결정은
1–4차는 적용 당시의 기록이며, 현재 전체 배치는 4차의 지도 구조에 5차의 마감을 적용한다.
브랜드색 최종 확정이나 사용자 검증을 마친 리디자인 완료를 뜻하지 않는다.

## 1차 적용과 비교 평가 — 2026-12-02

목표는 **지도에서 후보를 찾고, 선택 면적의 거래 금액과 시점을 읽는 흐름을
가볍게 만드는 것**이다. 기존 shell과 상태 소유권을 유지하면서 토큰·CSS를
조정하고, 최근 거래 요약에 같은 거래의 날짜를 추가했다. 새로운 컴포넌트
계층·의존성·평가 스크립트는 추가하지 않았다.

### 관찰 조건

- 기준 화면: `871cc3cb74e4271907334df8ef2dae88c7ce32d7`의 앱 코드.
  변경 전·후 같은 로컬 앱과 가상 단지/거래를 Chrome에서 관찰했다.
- 데스크톱은 브라우저 배율 100%, 화면 폭 1512 CSS px.
  적용 후 기기 에뮬레이션은 `390×844`, `360×844`, `320×844`, `844×390`.
  에뮬레이션의 화면 맞춤 축소는 실제 휴대폰의 글자 크기 검증으로 취급하지 않는다.
- 실제 Kakao SDK·지도와 임시 API 응답을 함께 사용했다. 가상 단지 2개,
  전용면적 59.98/84.93㎡, 거래 3건으로 선택·필터·표시를 확인했다.
  검증용 서버와 데이터 파일은 확인 후 삭제했다. 실제 데이터/DB는 변경하지 않았다.
- 참고 서비스 관찰 범위는 [참고 조사](../../docs/design/REFERENCE_RESEARCH.md#2-브라우저에서-관찰한-참고-서비스)에 따른다.
  경쟁 서비스는 배율·데이터·로그인 조건이 달라 전체 점수나 순위를 만들지 않는다.

### 동일 과업의 전후 평가

`0`은 과업 방해 또는 필요한 정보 없음, `1`은 가능하지만 해석·시각적 부담이 남음,
`2`는 관찰한 범위에서 기준 충족이다. 미관 선호와 실제 사용자 성과는 별도다.
관찰하지 않은 항목은 0점으로 계산하지 않고 `미평가`로 둔다. 합산 점수는 내지 않는다.

| 기준 | 이전 | 적용 후 | 근거와 한계 |
|---|---:|---:|---|
| 선택 면적의 최근 금액·시점이 연결되어 읽힘 | 1 | 2 | 분할 요약에서 면적 → 큰 금액 → 같은 거래의 날짜 순서로 변경. 84.93㎡의 12억 5,000만원/2025-12-01에서 59.98㎡의 9억 8,000만원/2025-09-03으로 함께 갱신 |
| 정보 위계와 반복 목록의 읽기 | 1 | 2 | 목록 이름 15/22px, 메타 13/20px, 표 본문 13/20px. 강한 굵기와 상자형 요약을 줄임. 화면 관찰에 따른 설계 판단이며 읽기 속도 측정은 아님 |
| 검색 → 선택 → 상세의 지도 맥락 | 2 | 2 | 같은 rail에서 전환하고 실제 지도에서 선택 마커를 확인. 새 기능이나 탐색 단계 없이 기존 흐름 유지 |
| 브랜드의 일관성 | 미평가 | 1 | 선택·행동·차트 색은 통일됐으나 기존 파란 로고는 남음. 코퍼 선호와 최종 로고는 미확정 |
| 좁은 화면과 핵심 키보드 조작 | 미평가 | 2* | 320/360px 거래 표의 날짜·금액·㎡·동/층 확인, 844×390 좌측 rail 유지. Enter 적용, Escape 초안 폐기와 트리거 포커스 복원 확인. 전체 접근성 합격을 뜻하지 않음 |

가격 필터에 최대 12억을 적용하면 가상 마커가 2개에서 1개로 줄고, 초기화하면
2개로 돌아왔다. 검색 목록의 긴 단지명은 한 줄 생략 규칙을 없앴다. 모바일
상세 헤더는 기존 한 줄 생략을 유지하므로 320px에서 전체 이름 확인은 별도 과제다.
거래 표의 우측 정렬과 단위는 유지했고, 표를 맞추기 위한 11px 축소는 제거했다.

### 참고 서비스에서 배운 것을 적용한 결과

| 참고한 개념 | 이번 구현 | 다음 확인 |
|---|---|---|
| 네이버 지도: 안정된 검색·콘텐츠·지도 도구 위치 | 기존 좌측 rail·상단 조건·우측 지도 도구 위치 유지 | 처음 쓰는 사람도 조작 위치를 찾는가 |
| 호갱노노: 반복되는 부동산 값과 조건 상태 | 선택 면적·금액·날짜 연결, 적용 범위 요약 유지 | 실제 밀집 지역의 마커 식별과 겹침 |
| 부동산플래닛: 정렬된 숫자와 거래 맥락 | 금액 우측 정렬, 정확한 ㎡와 참고 평, 날짜 병기 | 큰 금액·긴 단지명·많은 거래의 비교 효율 |

### 검증 공백과 다음 적용 순서

1. 실제 API와 밀집 지역 데이터로 마커·긴 이름·더 보기·빈 결과·오류를 확인한다.
   임시 응답은 모든 필터와 페이지네이션의 서버 동작을 재현하지 않았다.
2. 파란 로고와 코퍼 후보의 관계를 정하고, 인증 후 My Page·AI 응답 화면을
   같은 기준으로 확인한다. 이번 브라우저 확인은 로그인 창의 시각적 상태까지만 포함한다.
3. 실제 모바일·Safari·키보드 전체 동선·200% 확대·텍스트 간격 변경과
   소수 사용자의 과업 성공/오해를 확인한다. 현재 점수로 WCAG AA나 사용성 향상을 확정하지 않는다.

브라우저 콘솔의 `/auth/access` 404는 임시 서버가 인증을 제공하지 않아 발생했다.
차트 마운트/크기 전환 때 Recharts의 초기 `width(-1)/height(-1)` 경고도 관찰했다.
차트는 이후 정상 렌더링됐지만 경고 원인 해소는 이번 시각 변경의 검증 범위 밖이다.

### 검증 근거 확인

- TDD 근거: 기존 상세 테스트에 금액과 같은 거래의 `<time>`을 검증하는 단언을
  추가했다. 최초 RED는 `dateTime`이 없어 실패했고, 날짜 표시 후 GREEN을 확인했다.
- 최종 `npm run test`: **71개 파일, 375개 테스트 통과**. 첫 전체 실행에서 발견한
  모바일 테스트의 화면 조건 누락은 `matchMedia`를 모바일로 명시하여 수정했다.
  차트 로딩 속도에 따라 DOM 순서 기대값이 달라지는 원인을 제거했다.
- `npm run lint`: 오류 0, 변경하지 않은 파일의 기존 경고 5건.
  마지막 테스트 수정 파일의 ESLint도 별도로 통과했다.
- `npm run build`: 웹 번들과 SEO renderer 빌드 통과. `git diff --check` 통과.
- 계약 영향: 공개 URL·요청·응답·금액 단위 변경 없음. 브라우저 관찰은 위 조건에 한정한다.
- 보안 영향: CSS·표시 날짜·차트/지도 색상 변경. 인증·데이터 저장·외부 전송 변경 없음.
  `security-audit: 지적사항 = none`.

## 2차 적용 — 로고, 조작 마감, 지도 공간 제어

2026-12-02의 후속 적용이다. 위 1차 평가는 당시 화면의 기록이며, 아래 결정이
로고와 패널 동작의 현재 상태를 설명한다.

### 배운 개념과 적용 판단

| 조사 근거 | 우리 화면에 적용한 판단 |
|---|---|
| [Google의 2015년 아이덴티티 사례](https://design.google/library/evolving-google-identity): 작은 공간에서도 식별되는 표식과 일관된 브랜드 사용 | 윤곽선 대신 건물의 면과 집·길 모양의 빈 공간으로 구성한 코퍼 로고. 특정 브랜드의 형태를 복제하지 않음 |
| [IBM UI icon 설계](https://www.ibm.com/design/language/iconography/ui-icons/design/): 그리드·비례·굵기·모서리를 하나의 체계로 관리 | 기존 24px viewBox와 round cap/join을 유지하고 공용 아이콘은 1.8 stroke로 통일. 20px 표시에서는 약 1.5px로 읽힘. 구분선까지 같은 굵기로 만들지는 않음 |
| [Carbon 버튼 상태](https://www.carbondesignsystem.com/building-blocks/core/components/button/specifications): hover·active·focus의 구별 | 누르는 동안 배경색, 지속 선택은 기존 테두리·색·ARIA 상태, 키보드 포커스는 별도 outline. 필터 열린 테두리는 inset shadow로 표현해 내용이 밀리지 않게 함 |
| [Fluent drawer](https://fluent2.microsoft.design/components/web/react/core/drawer/usage): 본문과 함께 쓰는 inline surface, collapse와 dismiss의 구별 | 지도와 상세를 나란히 유지. 접기는 내용을 보존하고, 상세 닫기/뒤로는 기존 탐색 흐름으로 돌아감. 새 모달이나 드래그 라이브러리 없음 |
| [WAI disclosure](https://www.w3.org/WAI/ARIA/apg/patterns/disclosure/): button·aria-expanded·aria-controls와 Enter/Space | 접기 버튼을 패널 밖에 두어 접은 후에도 포커스를 유지. 기본 HTML의 조작 계약 위에 제품의 시각 상태를 입힘 |
| [CSS container queries](https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Containment/Container_queries): 실제 컨테이너 크기에 따른 배치 | 화면 폭만으로 추측하지 않고 지도 높이 320px 이하에서 도구를 두 줄로 배치. 시설 목록 높이는 지도 안으로 제한하고 내부 스크롤 |

[네이버 지도](https://map.naver.com/)의 데스크톱 패널 접기/복원을 직접 조작했다.
배운 것은 색상이나 외형보다 **지도 공간을 회수해도 조작 위치와 탐색 맥락을 잃지 않는 관계**다.
경쟁 서비스 전체 품질이나 사용자 성과에 대한 비교 점수는 만들지 않았다.

### 현재 구현

- 패널 상태는 `collapsed | standard | expanded` 하나로 표현한다. 검색어·상세·선택 면적은
  기존 소유자가 유지한다. 화면 resize와 좁은 화면의 chat 열기/닫기는 사용자가 정한 상태를 초기화하지 않는다.
- 데스크톱은 기존 380/360/336px 기본 폭에서 최대 480px로 넓힐 수 있다.
  접으면 빈 rail 없이 지도에 공간을 돌려준다. 펼칠 때는 기본 크기로 돌아온다.
- 모바일 상세 기본 높이는 50dvh, 크게 보기는 최대 72dvh이며 기존 최소 지도 높이와
  화면 높이 제한을 함께 지킨다. 짧은 가로 화면은 좌측 rail로 전환한다.
- 제목·주소는 왼쪽으로 정렬하고 제목은 최대 두 줄로 읽는다. 제목 18/24px,
  주소 13/20px로 차이를 주고 주소의 과한 굵기를 줄였다. 320px의 매우 긴 이름은
  여전히 두 줄 이후 생략되므로 전체 이름 확인 방식은 남은 과제다.
- 공용 아이콘의 굵기와 마감, 조작 버튼의 눌림·포커스 상태를 보완했다. 면적 선택은
  native select의 키보드·모바일 선택 동작을 유지한다. 단순한 스타일 변경을 위해 새 JS 위젯을 만들지 않는다.
- 로고는 내장 `image_gen`으로 생성·수정한 투명 PNG다. 프롬프트 핵심은
  “두 건물의 면, 집과 길을 드러내는 빈 공간, 웜 코퍼, 작은 크기에서 식별, 윤곽선 장식 최소화”.
  `public/home-search-logo.png` 256px, `favicon-32.png` 32px, `apple-touch-icon.png` 180px로 저장했다.
  현재 raster 시안이며, 최종 브랜드 확정이나 벡터 원본 완성을 의미하지 않는다.

### 검증 근거 확인과 한계

- 최초 RED: `App.map-shell.test.tsx`에서 접기 버튼이 없어 실패. 최소 GREEN은
  shell의 패널 상태·외부 조작 버튼과 기존 패널의 `hidden` 연결이다.
- 상세 회귀 검증은 실제 선택 면적 97.9㎡를 접기/복원 후 유지하며, 상세·면적·거래·추이를
  다시 요청하지 않는지 확인한다. 지도 크기 변경에 필요한 마커 요청은 금지하지 않는다.
- 실제 Kakao 지도 + 임시 가상 응답으로 데스크톱 1512px, 모바일 390×844/320×844,
  가로 844×390을 관찰했다. 검색어 `한빛`과 결과 복원, 59.98㎡/9억 8,000만원 복원,
  키보드 Enter로 펼치기, 확장/축소, 작은 지도에서 시설 목록 끝까지 스크롤을 확인했다.
- 리뷰에서 발견한 모바일 `hidden` 우선순위와 가로 화면 grid 충돌을 수정했다.
  새 의존성·상시 검증 서버·평가 스크립트는 추가하지 않았다.
- 최종 gate: `npm run lint` 오류 0/기존 경고 5건, `npm run test` 71개 파일·375개 통과,
  `npm run build` 웹·SEO renderer 통과. `git diff --check` 통과.
- 실제 API·로그인 후 화면·실기기·Safari·전체 키보드 및 스크린리더 감사는 미검증이다.
  임시 서버의 인증 404와 기존 Recharts 초기 크기 경고를 전체 서비스 장애로 해석하지 않는다.
- 계약 영향: 공개 API URL·요청·응답·좌표·금액 단위 변경 없음.
- 보안 영향: UI 상태, 공용 SVG, 로컬 PNG, MyPage 인증 분기를 검토했다.
  인증·토큰 저장·데이터 전송 변경 없음. `security-audit: 지적사항 = none`.

## 3차 적용 — 조건의 크기, 선의 의미, 색의 관계

2026-12-02의 후속 적용이다. 기준은 **조건 이름은 빠르게 찾고, 적용값은 정확히
읽으며, 지도 공간은 유지하는 것**이다. 같은 너비의 테두리 상자를 반복하던
필터를 내용에 맞는 너비와 상태별 위계로 바꿨다.

### 조사 근거와 적용 판단

| 근거 | 배운 개념 | 우리 화면에서의 결정 |
|---|---|---|
| [Spectrum border width](https://spectrum.adobe.com/foundations/styles/object-styles/border-width), [spacing](https://spectrum.adobe.com/page/spacing) | 가까운 간격과 정렬로 먼저 관계를 만들고, 경계가 필요한 곳에 선을 사용 | 기본 필터 테두리 제거. 세대수·평형·가격은 옅은 중립 면, 건물 속성 조건 앞은 12px 추가 간격. 입력 경계·열린 필터·표의 행 구분은 유지 |
| [Spectrum content browsing](https://spectrum.adobe.com/foundations/app-frame/content-area-browsing-context), [component spacing](https://spectrum.adobe.com/foundations/layout-and-structure/spacing/component-spacing) | 정보 밀도와 컴포넌트 크기는 별개. 밀도를 위해 글자와 조작 영역까지 작게 만들지 않음 | 44px 조작 높이 유지. 고정 104/96/92px 너비와 범위값 말줄임 제거. 짧은 이름은 간결하게, 긴 세대수 범위는 필요한 폭으로 표시 |
| [Fluent color](https://fluent2.microsoft.design/color) | 중립색은 구조를, 브랜드색은 제한된 강조를 담당 | 흰 면·옅은 회녹색·짙은 잉크가 기본. 코퍼는 적용값·열린 상태·주요 행동에 사용. 모든 경계를 코퍼로 칠하지 않음 |
| [Carbon filtering](https://www.carbondesignsystem.com/building-blocks/core/patterns/filtering), [Fluent toolbar](https://fluent2.microsoft.design/components/web/react/core/toolbar/usage) | 조건 상태·초기화의 발견 가능성, 콘텐츠에 맞는 조작 배치 | 이름/범위 요약·화살표·열림/포커스를 구분. 전체 초기화는 가로 스크롤 밖에 유지. 명령 toolbar의 overflow 메뉴를 범위 입력에 그대로 가져오지 않음 |
| [GOV.UK summary list](https://design-system.service.gov.uk/components/summary-list/) | 선은 한 행의 값과 행동을 따라 읽는 데 도움이 됨. 모든 정보 묶음에 필요한 것은 아님 | 상세 면적·최근 금액·날짜 사이의 반복 선을 줄이고, 거래 표의 행 경계는 유지 |

세대수·평형·가격을 앞쪽 조건으로 보는 것은 현재 화면과 탐색 목적에 따른 설계
가설이다. 실제 사용 빈도를 측정한 결과는 아니다. 새로운 색상이나 위젯을 더하지
않고 기존 팔레트의 **사용 면적과 강도**, 여백, 글자 크기의 관계를 조정했다.

### 검증 근거 확인과 한계

- 기존 필터 테스트에 적용 범위의 접근 가능한 설명을 확인하는 단언을 추가했다.
  최초 RED는 `aria-describedby` 부재, 최소 GREEN은 화면의 범위 요약과 버튼 연결이다.
  관련 필터·앱 테스트 2개 파일/10개 통과. 숫자 파싱·단위·적용 조건은 변경하지 않았다.
- 실제 Kakao 지도와 임시 가상 응답으로 데스크톱 1512px, `320×844`, `390×844`,
  `844×390`을 관찰했다. `3,000–12,000세대`의 전체 표시, 평형 `20–34평` 적용/재열기,
  Escape, 가로 이동 후 마지막 조건 접근과 전체 초기화를 확인했다.
- 작은 화면에서 입력창 제목이 패널 조작 버튼에 가려지는 문제를 발견해 필터
  stacking context를 popover 층으로 올렸다. 새 전역 z-index나 portal은 만들지 않았다.
- 좁은 화면에서는 모든 조건이 동시에 보이지 않는다. 가로 이동을 유지해 지도 높이를
  보존한다. 에뮬레이션에서 마지막 필터의 키보드 초점이 부분 노출되는 경우가 있어
  방향키로 전체 노출을 확인했다. 실기기·보조기술의 탐색 편의는 추가 확인이 필요하다.
- 임시 응답은 이번 모든 필터의 서버 조건을 재현하지 않았다. 브라우저 검증은 표시·입력·
  상태 전환에 한정하며 실제 검색 결과 정확도나 사용자 성과 측정으로 해석하지 않는다.
  임시 서버/파일은 확인 후 제거했다.
- 최종 gate: `npm run lint` 오류 0/기존 경고 5건, `npm run test` 71개 파일·375개 통과,
  `npm run build` 웹·SEO renderer 통과. `git diff --check` 통과.
- 계약 영향: 공개 API URL·요청·응답·단위 변경 없음.
- 보안 영향: 표시·CSS·ARIA 연결 변경. 인증·저장·외부 전송 변경 없음.
  `security-audit: 지적사항 = none`.

## 4차 적용 — 지도를 전체 화면의 바탕으로 재배치

앞선 적용은 기존 전폭 헤더·필터 띠·고정 좌측 분할을 유지했다. 그래서 내부
밀도를 줄여도 지도가 나머지 칸에 갇혀 보였다. 이번 목표는 **지도를 먼저
보고, 검색·비교할 때만 필요한 정보를 그 위에 여는 것**이다.

### 직접 관찰과 해석

2026-12-02 macOS Apple 지도에서 사이드바 표시/숨김을, 네이버 지도 웹에서
패널 펼침/접힘을 직접 조작했다. Apple 지도는 OS의 어두운 테마에서 관찰했다.
네이버의 광고·카테고리 밀도나 Apple의 유리 효과를 가져오지 않는다.
두 서비스 전체를 감사하거나 동일 조건의 사용성 점수를 측정한 것은 아니다.

| 근거 | 배운 개념 | Home Search 적용 |
| --- | --- | --- |
| [Apple Maps HIG](https://developer.apple.com/design/human-interface-guidelines/maps) | 장소를 선택한 뒤에도 지도 위 위치를 확인할 수 있어야 함 | 상세와 지도를 함께 두고, 새 선택·패널 크기 변경 때 가려진 마커만 필요한 만큼 이동 |
| [Apple Layout HIG](https://developer.apple.com/design/human-interface-guidelines/layout) | 콘텐츠가 전체 공간을 쓰고 도구는 계층과 정렬로 구별됨 | 전폭 헤더·필터 행과 지도 전용 열 제거. 전체 지도 위 좌상단 검색, 조건, 우상단 계정, 우측 지도 조작 |
| [Apple Sidebars HIG](https://developer.apple.com/design/human-interface-guidelines/sidebars) | 패널은 공간을 쓰므로 숨김과 복구 경로를 명확히 제공 | 기본 진입은 닫힘. 검색창은 항상 남고 결과·상세만 접기/복구/확장 |
| [Apple Toolbars HIG](https://developer.apple.com/design/human-interface-guidelines/toolbars) | 관련 과업을 묶고 불필요한 배경과 도구 경쟁을 줄임 | 확대/축소는 한 묶음, 지도 형식·도구·시설은 별도 묶음. 안내 링크는 작은 펼침 메뉴 |
| [Apple Sheets HIG](https://developer.apple.com/design/human-interface-guidelines/sheets) | 모달 여부와 높이는 과업에 맞춰 정함 | 모바일 상세는 배경을 막지 않는 하단 패널. 실제 드래그 없는 손잡이는 넣지 않음 |
| 네이버 지도 웹 직접 관찰 | 검색·콘텐츠 패널과 우측 지도 조작의 위치가 안정적임 | 검색은 패널을 닫아도 유지. 사용자의 검색어와 선택 면적을 복구 |

### 전체 배치의 전후

| 과업 | 이전 | 이번 적용 |
| --- | --- | --- |
| 처음 지도 보기 | 헤더·필터·좌측 패널이 고정 공간을 차지 | 지도는 화면 전체, 정보 패널은 기본 닫힘 |
| 검색하고 위치 비교 | 검색창이 패널 내부에 귀속 | 좌상단 검색을 항상 유지하고 결과만 열기 |
| 단지 자세히 읽기 | 지도 열 옆 고정 분할 | 여백을 둔 부유 패널, 모바일 하단 패널. 크게/작게/접기/닫기 구분 |
| 지도 도구 사용 | 필터·상세와 쌓임 맥락 충돌 가능 | 열린 메뉴는 상세 위로, 거리뷰는 별도 전체 화면과 명확한 복귀 |
| 좁은 화면에서 채팅 후 검색 | 결과가 채팅 상태 때문에 숨겨질 수 있음 | 검색을 시작하면 채팅을 접고 결과 표시. 대화 데이터는 유지 |

지도 DOM이 전체 화면을 채우는 것과 실제로 가리지 않은 면적은 다르다.
패널이 열리면 그만큼 지도는 가려진다. 따라서 ‘지도 100% 사용’ 같은 점수 대신
기본 진입의 개방감, 선택 마커 가림, 복구 가능성, 조작의 겹침을 확인한다.

### 검증 근거 확인과 한계

- TDD 근거: 기본 패널 닫힘, 390/1180px 채팅→검색 전환, 선택 마커 가림 보정이
  기존 구현에서 실패함을 각각 확인한 후 수정했다.
- 실제 Kakao 지도와 계약 필드·식별자·면적 단위가 같은 가상 데이터로
  검색→결과→상세, 마커 이동, 320px 상세 확장, 시설 메뉴, 거리뷰 복귀,
  667×375 필터 입력·적용 버튼 위치를 눈으로 확인했다.
- 마커 보정은 [Kakao panBy](https://apis.map.kakao.com/web/documentation/#Map_panBy)의
  픽셀 이동을 사용한다. 아래쪽 가림에서 양수 y 이동으로 마커가 위로 드러나는
  것까지 실제 SDK로 확인했다. 일반 데이터 재수신은 사용자의 지도 이동을 되돌리지 않는다.
- 최종 gate: `npm run lint` 오류 0·기존 경고 5, `npm run test` 71개 파일·377개
  테스트 통과, `npm run build` web·SSR renderer 통과. `git diff --check` 통과.
- 568×320에서는 지도 도구 아래로 선택 마커가 드러나고, 320×844 확장 상태에서도
  마커와 지도 조작 영역이 상세 위에 남는 것을 추가 확인했다.
- API·실제 거래 데이터·실제 OAuth·실물 모바일 키보드 검증은 이번 시각 확인의
  범위가 아니다. 임시 preview와 가상 데이터는 제품 코드에 남기지 않는다.

### 보안 영향

검증 범위: 검색·패널·채팅 표시 전환, 지도 마커 이동, footer 렌더링과 인증 진입점.
인증·저장·외부 전송·공개 API 계약을 바꾸지 않았다.

security-audit: 지적사항 = none

## 5차 적용 — 박스의 역할, 모서리 관계, 작은 화면의 여유

목표는 **지도 위 도구를 적은 수의 의미 있는 묶음으로 읽고, 좁은 화면에서도
단지명과 정보를 편하게 확인하는 것**이다. 둥글기를 일괄 늘리거나 글자를 줄이는
방식 대신 표면·내부 조작·콘텐츠의 역할을 나눴다.

### 조사 근거와 적용 판단

| 근거 | 개념 | 적용 |
| --- | --- | --- |
| [Spectrum containers](https://spectrum.adobe.com/foundations/layout-and-structure/containers) | 목적이 다른 내용에 컨테이너를 주고, 낮은 강조에는 여백을 사용 | 지도 형식·도구·시설의 개별 박스 3개를 공통 표면 1개로 묶음. 내부 버튼의 반복 테두리·그림자 제거 |
| [Apple toolbars](https://developer.apple.com/design/human-interface-guidelines/toolbars) | 내부 조작의 모서리는 바깥 그룹과 함께 고려 | 내부 버튼 4px, 도구 표면 8px, 상세·채팅 패널 10px. Apple의 캡슐 형태를 복제하지 않고 우리 화면의 비례로 결정 |
| [Spectrum component spacing](https://spectrum.adobe.com/foundations/layout-and-structure/spacing/component-spacing) | 배치 간격과 조작 내부 간격은 별개이며 밀도 때문에 전체를 축소하지 않음 | 데스크톱 검색·필터·계정 표면 높이 52px 정렬. 모바일 검색 실행·접기 영역을 36×44에서 44×44px로 확장 |

검색·필터·계정·지도 도구는 같은 작은 그림자를 쓴다. 상세 패널과 열린 메뉴는
그보다 높은 층을 표현한다. 입력 경계·선택·키보드 포커스는 유지한다. 숫자 자체가
보편적인 디자인 정답은 아니며, 현재 화면의 관계를 맞추기 위한 토큰이다.

### 재평가와 수정 결과

`Pass`는 아래 관찰 조건에서 기준 충족, `Partial`은 추가 검증 필요를 뜻한다.
경쟁 서비스의 품질 점수나 실제 사용자 성과 점수는 만들지 않는다.

| 평가 기준 | 결과 | 관찰과 수정 |
| --- | --- | --- |
| 지도 도구가 목적별로 묶여 보임 | Pass | 확대/축소와 지도 모드를 각각 한 표면으로 묶음. 모바일 계정·도움도 공통 표면 사용 |
| 상단 정렬과 모서리의 일관성 | Pass | 검색·필터·계정의 높이 및 바깥 8px/내부 4px 곡률 정리. 데스크톱 전체 화면에서 비교 |
| 상세 제목과 조작의 읽기 | Pass | 별도 40px 크기 조절 행을 상세 헤더에 통합. 320px에서 이름이 좁아지는 것을 발견해 모바일은 조작 줄과 전체 폭 제목 줄로 재배치 |
| 작은 화면의 지도·상세 공존 | Pass | 320×844, 390×844의 기본/확장 패널과 선택 마커 노출 확인. 제목은 본문과 스크롤되고 탭만 상단에 유지 |
| 짧은 가로 화면의 본문 접근 | Pass | 568×320에서 CSS와 React 조건의 불일치로 차트·거래가 숨겨지던 문제 수정. 제목이 스크롤되어 거래 목록 마지막 행까지 접근 |
| 메뉴가 패널에 잘리지 않음 | Pass | 320px 확장 상세 위 시설 메뉴 8개가 모두 노출. 모드 그룹에 overflow clipping을 적용하지 않음 |
| 실기기 읽기·실제 데이터 사용성 | Partial | Chrome 에뮬레이션과 가상 데이터 관찰. 실기기·Safari·전체 키보드/보조기술·사용자 과업 평가는 별도 |

### 검증 근거 확인

- 브라우저: 데스크톱 1512px, 1024×768, 390×844, 320×844, 568×320.
  화면 맞춤 축소는 글자의 실제 물리적 크기를 검증한 것으로 취급하지 않는다.
- 실제 Kakao 지도와 임시 가상 단지/거래 응답을 사용했다. 공개 필드·단위는 유지했으며
  검증 후 임시 서버와 파일은 제거했다. 인증 API의 404는 임시 서버 범위의 한계다.
- TDD 근거: `DetailSidebar.test.tsx`의 1440×900 사례는 통과하고 568×320 사례는
  `hidden=true`로 실패하는 최초 RED를 확인했다. 화면 크기를 해석하는 matchMedia로
  시세·거래 섹션 노출과 차트 렌더링을 검증하고, 실제 CSS 조건에 맞춘 후 GREEN.
- 최종 gate: `npm run lint` 오류 0·기존 경고 5, `npm run test` 71개 파일·378개
  통과, `npm run build` web·SSR renderer 통과, `git diff --check` 통과.
- 계약 영향: 공개 API URL·요청·응답·금액/면적 단위 변경 없음.

### 보안 영향

검증 범위는 CSS, 상세 크기 조절 버튼 전달, 반응형 섹션 렌더링이다.
인증·저장·외부 전송 경로는 변경하지 않았다.

security-audit: 지적사항 = none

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

## Historical KOSA Team5 Baseline

This earlier reference record is not the current shell specification. The map
canvas rules above and below supersede its header, sidebar, and filter geometry.

The table below records the initial KOSA team5 migration reference, including
historical dimensions and exclusions. Later sections and current target code
describe subsequent decisions. Normal design work does not require opening the
external source repository.

| KOSA team5 source | Adopted in Home Search | Intentional adaptation |
| --- | --- | --- |
| `src/app/App.tsx`, `styles/app-shell.css` | 38px CSS house/search mark and wordmark/subtitle anatomy | use a 56px flat white header and 380px rail so the map keeps priority; omit KOSA operational badges and reserve the right side for the optional login/account control; compact to 58px on mobile |
| `components/SearchPanel.tsx`, `styles/exploration.css` | 42px outlined search, visible Sky search action, 58px result cards, 3-column region grid | compact region tiles to 56px while retaining debounce, Enter submit, target loading/error states, accessible buttons, and docked mobile sheet |
| `components/MarkerFilterPanel.tsx`, `styles/map.css` | 62px map-top filter band, 92×46 two-line chips, reset pill, 320px dropdown, dual range slider | retain nullable drafts, explicit Apply/Enter, validation, dynamic ceiling, and target request fields |
| `features/complex-detail/DetailSidebar.tsx`, `styles/detail-sidebar.css` | 72px cyan identity band, 3-column API status and key-stat rows, 54px same-parcel cards, 94px labels | retain prediction, pagination, target mobile tabs, and current detail/trade API ownership |
| `styles/map.css`, `components/MarkerPreviewList.tsx` | white complex price card with 4px Sky rail and 6px radius; white/Sky split region card; `yAnchor=1` | Kakao and fallback share one view-model; retain selected `aria-pressed`, canonical amount unit, and null household semantics |
| `presentation-deck/src/imports/home-search-right-example.png`, `image-3.png`, `image-4.png` | visual density, header/rail/filter/detail/marker composition | exclude KOSA chatbot, AI 집찾기 launcher/panel, recommendation and RAG flows |

The source repository remains read-only. Geometry is re-expressed through local
React/CSS components; no Tailwind, `lucide-react`, Redux, or
`react-kakao-maps-sdk` dependency is imported.

## Stable Test Seams

- `data-ui-surface="map-first"`: public map shell.
- `data-layout-region="map-column"`: full-viewport map canvas.
- `data-ui-layer="filter-controls"`: floating map filter controls.
- `data-ui-layer="exploration-panel"`: search/region rail or docked sheet.
- `data-ui-layer="detail-sidebar"`: selected complex rail or docked sheet.
- `data-exploration-open` and `data-sidebar-mode`: responsive workspace state.
- `data-detail-order`: desktop detail sequence.
- `data-marker-shape`: shared renderer shape (`price-card` or `split-card`).
- `data-marker-density`: zoom-level marker scale (`dense`, `compact`, `standard`, or `overview`).
- `data-map-level`: current clamped Kakao map level used for visual QA.
- `data-map-display-mode`: active Kakao base/terrain view (`roadmap`, `terrain`, or `hybrid`).
- `data-ui-layer="map-control-rail"`: shared zoom, map-display, and map-tool rail.
- `data-map-tool`: active interactive map tool (`none`, `roadview`, or `distance`).
- `data-cadastral-visible`: independent cadastral overlay state.
- `data-roadview-state` and `data-distance-phase`: public UI seams for tool progress and completion.
- `data-auth-status`: header auth state without exposing token or email data.
- `data-my-page-section`: persistent map-rail section (`overview`, `favorites`, or `account`).
- `data-ui-component="auth-dialog"` and `data-auth-provider`: login dialog and
  allowlisted provider actions.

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
