# 리디자인 참고 조사와 해석

조사일: 2026-12-01~02 KST. 적용 기준은 [DESIGN.md](../DESIGN.md), 현재 구현 기준은 [UI 결정](../../apps/web/DESIGN_DECISIONS.md)과 해당 코드를 본다.

이 문서는 공개 서비스 관찰, 공식 설계 자료, 접근성 표준, Home Search 제안을 구분한다. 경쟁 서비스의 내부 의도·사용자 성과·정확한 CSS 값은 외형만 보고 추정하지 않는다.

## 1. 사용자에게 받은 방향

| 확정한 방향 | 설계로 옮길 의미 |
|---|---|
| 친근하고 쉬운 부동산 탐색 | 읽기 쉬운 정보와 용어, 익숙한 검색·지도·상세 흐름 |
| 네이버 지도처럼 너무 무겁지 않게 | 탐색과 지도 조작의 위치가 예측 가능하게 |
| 호갱노노·부동산플래닛 같은 정보 앱의 형식 | 위치·가격·면적·거래일과 비교 가능한 반복 구조 |
| 보라·연파랑 계열을 벗어난 우리 색 | 기존 서비스 색을 복제하지 않고 지도 위 독자 역할색 검토 |
| 과하게 아기자기하거나 둥근 형태 지양 | 직사각형과 작은 반경, 평평한 목록, 제한된 그림자 |
| AI가 시각적으로 튀지 않는 친절함 | 질문 도움을 같은 디자인 언어로 제공, 근거와 AI 안내는 유지 |

색 후보의 선호 순위는 아직 확정되지 않았다. 웜 코퍼와 딥 그린은 이 방향을 구체적으로 비교하기 위한 제안이다. 특정 색이 신뢰·안정·친절을 자동으로 만든다는 문화 불변의 심리 법칙은 전제하지 않는다.

## 2. 브라우저에서 관찰한 참고 서비스

### 관찰 범위와 한계

사용자가 지정한 세 서비스의 공개 데스크톱 웹을 Chrome에서 직접 열고 접근성 트리와 화면을 확인했다. 전용 브라우저 연결이 없어 별도 Chrome 창을 사용했다. 계정 로그인·위치 권한 허용·유료 기능 사용은 하지 않았다. 마지막에는 사용자 브라우저 전환이 감지되어 추가 조작을 중단했다.

호갱노노의 Chrome 사이트 배율은 **80%**로 표시되었다. 따라서 캡처의 상대 배치는 관찰했지만 화면 픽셀을 CSS px로 재어 경쟁 서비스의 정확한 font/padding/폭이라고 기록하지 않았다. 다른 서비스도 DevTools computed style을 측정하지 않았다. 캡처는 대화의 도구 근거로 확인했으며 저장소에 경쟁 서비스 이미지나 자산을 복사하지 않았다.

| 서비스 | 실제 확인한 상태 | 확인하지 못한 범위 |
|---|---|---|
| [네이버 지도](https://map.naver.com/) | 지도 홈, 검색 진입, 좌측 서비스/콘텐츠 영역, 상단 주제, 우측 지도 도구 | 검색 결과 전환과 상세 과업 완료, 모바일, 키보드 전체 동선 |
| [호갱노노](https://hogangnono.com/) | 게이트웨이 광고 닫기 후 지도, 가격·면적 마커, 좌측 탐색, 가격 필터 열기 | 실제 값 적용 후 결과, 단지 상세, 모바일, 전체 접근성 |
| [부동산플래닛](https://map.bdsplanet.com/) | 안내 팝업 닫기 후 실거래 지도, 검색/조건, 거래 행, 우측 도구; 거래 행 클릭 | 거래 상세는 로그인 창으로 전환되어 내부 관찰 제외; 모바일·유료 기능 |

### 네이버 지도에서 가져올 것

**관찰:** 좌측의 서비스 이동과 검색·콘텐츠, 중앙의 지도, 우측의 지도 도구가 위치로 구분된다. 흰 표면과 짙은 글자 위에 주요 선택색을 사용한다. 홈에는 광고·기획전·주변 추천도 많이 보였다.

**해석:** 위치가 안정적이면 조작 종류를 찾기 쉽다. 사용자 표현의 “가벼운 네이버 지도 느낌”은 현재 홈페이지의 모든 요소를 줄 단위로 복제하라는 의미로 해석하지 않는다.

**Home Search 적용 제안:** 검색·조건·목록과 지도 조작을 서로 다른 위치에 묶고, 결과와 선택 단지 상세를 같은 탐색 맥락에서 이어 준다. 서비스 수가 적은 현재 제품에 별도 다기능 세로 메뉴를 추가하지 않는다. 광고·기획전·주변 상업 콘텐츠는 참고 대상이 아니다.

### 호갱노노에서 가져올 것

**관찰:** 지도 마커에 면적과 가격이 반복 배치되고 일부는 매물 수 등 부가 정보를 가진다. 좌측에는 검색·거래 유형·조건 조작이 있으며 가격 필터를 열면 범위 슬라이더와 눈금, 다른 조건, 초기화 형태의 아이콘과 닫기 조작이 나타난다. 많은 마커와 보라 계열 강조가 한 화면에 공존한다.

**해석:** 사용자가 부동산 정보를 읽는 관습인 위치·면적·가격의 반복 구조를 배울 수 있다. 마커 밀도·색 사용·동시 기능 수가 우리 서비스에 그대로 적합하다는 근거는 아니다.

**Home Search 적용 제안:** 마커와 상세의 단위·면적 관계를 유지하고 현재 조건을 항상 알 수 있게 한다. 부가 배지와 상시 기능 수는 줄여 핵심 거래 탐색을 드러낸다. 해당 서비스의 모양·보라색·로고·분양/랭킹 등 기능 범위를 가져오지 않는다.

### 부동산플래닛에서 가져올 것

**관찰:** 상단 서비스 내비게이션, 좌측 검색/조건과 거래 목록, 지도, 우측 도구가 구분된다. 거래 행은 이름·주소·전용 면적과 금액을 나누고 금액을 우측에서 비교하게 한다. 목록의 업데이트 날짜·건수·정렬·단위 전환을 확인했다. 지도에는 여러 종류의 작은 점과 요약 값이 함께 보였다.

**해석:** 숫자 열의 반복 정렬과 업데이트 맥락은 정보 제공 제품에 유용하다. 다종 부동산·분석·예측·자산관리까지 포함한 메뉴의 양은 Home Search의 현재 범위와 다르다.

**Home Search 적용 제안:** 가격 열의 정렬, 단위·기준일의 명시, 조용한 행 구분을 채택 후보로 삼는다. 로그인 뒤 상세가 어떤 순서인지 관찰하지 않았으므로 그 구조를 근거로 설계하지 않는다. 기존 공개 지도·단지·거래 흐름에 로그인 의존성을 추가하지 않는다.

### 공통 결론

세 서비스에서 참고할 것은 **익숙한 위치 관계와 반복되는 정보 형식**이다. 서로 다른 사업 범위·수익 모델·지도 공급자를 가진 서비스의 기능 수, 브랜드색, 자산, 초기 광고 노출은 복제하지 않는다. 우리의 친근함은 읽기·탐색·복구에서 만들어야 한다.

## 3. 공식 자료에서 확인한 원칙과 적용의 경계

| 주제 | 원문에서 얻은 원칙 | Home Search로 번역한 판단 | 그대로 가져오지 않을 것 |
|---|---|---|---|
| 색 역할 | 배경·그 위 텍스트·경계의 역할을 구분 | 기능 경계와 장식 구분선을 다른 토큰으로 | Material 팔레트·컴포넌트 일괄 도입 |
| 작업용 타입 | 반복 작업과 표현 중심 화면은 읽기 방식이 다름 | 단지·가격·단위의 제한된 타입 위계 | Carbon의 영문 폰트에 맞춘 수치 |
| 간격 | 제한된 척도와 요소 사이 관계 | 그룹 내부보다 그룹 사이 간격을 크게 | 모든 값은 8의 배수라는 규칙 |
| elevation | 표면과 그림자로 층위 표현 | 지도 도구·popover에만 필요한 깊이 | 카드마다 높은 그림자 |
| 모션 | 작업의 반응과 공간 변화를 설명 | 짧은 피드백, 지도 재배치 억제 | 과한 등장·반복·표현용 애니메이션 |
| 지도 색 | 데이터 종류·배경과 맞는 표현 | 선택색과 데이터색 분리, 실제 지도에서 확인 | 공급자가 지원하지 않는 배경 스타일 가정 |
| 토큰 교환 | 도구 사이의 형식 일관성 | 실제 연동 필요가 있을 때 DTCG 검토 | 단순 리디자인에 토큰 생성 시스템 추가 |
| Auto layout | 콘텐츠와 크기·간격의 제약 표현 | Grid/Flex 관계와 반응형 제약으로 전달 | 화면 절대 좌표 export를 앱 구조로 사용 |

구체적인 원문과 적용 위치는 아래 목록에 연결했다. 각 제안의 값은 외부 표준이 아닌 제품 설계 선택이다.

## 4. 접근성 기준에서 특히 잘못 읽기 쉬운 부분

규범적 기준은 [WCAG 2.2](https://www.w3.org/TR/WCAG22/)다. W3C Understanding 문서는 공식 해설이며 각 성공 기준의 적용 판단을 돕는다. 아래 표를 전체 AA 인증 체크리스트로 사용하지 않는다.

| 흔한 해석 | 정확한 구분 |
|---|---|
| “모든 버튼은 44px가 AA 의무” | AA 2.5.8은 24×24 CSS px 또는 예외, 44×44는 AAA 2.5.5. 44px는 별도로 선택할 제품 목표 |
| “작은 버튼도 주변에 여백이 있으면 통과” | 간격 예외는 작은 대상 중심의 지름 24px 원과 다른 대상/작은 대상의 원이 겹치지 않는 조건 등으로 판단 |
| “모든 선은 대비 3:1” | 조작·상태·이해에 필요한 비텍스트 정보가 대상. 장식용 행 구분선과 구분 |
| “포커스는 무조건 2px가 AA” | AA는 visible/완전 가림 방지; 2px 둘레 상당 면적 등의 상세 외형 기준은 AAA |
| “focus가 일부 가려져도 안 되는 것이 AA” | 2.4.11 AA는 완전히 가려지지 않는 조건. 제품은 더 잘 보이도록 설계할 수 있음 |
| “지도 앱 전체는 리플로 예외” | 의미상 2차원 배치가 필요한 부분의 예외. 주변 검색·필터·설명까지 면제되지 않음 |
| “키보드로 되면 드래그 접근성 완료” | 키보드, 복잡한 제스처, 드래그 없는 단일 포인터 대안은 별도 조건 |
| “line-height: 1.5가 기본 CSS 의무” | 사용자 간격 override에도 내용·기능 손실이 없어야 한다는 기준 |
| “모션 끄기는 모두 AA” | 인터랙션 애니메이션 해제는 AAA 2.3.3. 조건에 맞는 자동 움직임·갱신 제어 A 2.2.2와 구분 |
| “11px이면 WCAG 실패” | WCAG의 일반적인 최소 font-size 규정으로 판정하지 않음. 대비·확대·가독성 제품 목표를 각각 평가 |
| “한국어는 keep-all이 정답” | 글자·어절 단위 줄바꿈이 모두 존재. 콘텐츠와 너비에 맞춰 결정 |

[최소 타깃](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html), [비텍스트 대비](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html), [포커스 외형](https://www.w3.org/WAI/WCAG22/Understanding/focus-appearance.html), [리플로](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html), [드래그 대안](https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements.html), [글 간격](https://www.w3.org/WAI/WCAG22/Understanding/text-spacing.html).

W3C 한국어 조판 문서는 조사 시점 **2026-03-21 Group Note Draft**다. WCAG 같은 준수 수준을 판정하는 규범 문서로 인용하지 않는다. DTCG 2025.10도 안정된 Community Group 형식이지만 W3C Standards Track Recommendation은 아니다. 이 구분은 자료의 유용성과 별개다.

## 5. 다음 참고 화면을 역분석하는 방법

리버스 엔지니어링의 목적은 소스·자산 복제가 아니라 **보이는 결정과 그 결정이 해결하는 과업**을 알아내는 것이다. 공개 UI 관찰과 허용된 자신의 코드 분석 범위에서 진행한다. 경쟁 서비스 내부 API·비공개 데이터·로그인 우회는 디자인 준비에 필요하지 않다.

1. **동일 과업을 고른다.** 예: 지역 검색 → 후보 선택 → 면적과 거래 확인 → 뒤로가기. 비교 대상마다 다른 화면 종류를 놓고 전체 우열을 판정하지 않는다.
2. **관찰 조건을 적는다.** 날짜, URL, 로그인 여부, viewport, zoom, 언어, 선택된 필터. 모르면 미확인으로 둔다.
3. **영역과 우선순위를 기록한다.** 검색·조건·목록·지도·상세의 관계, 첫눈에 읽히는 정보, 반복되는 기준선.
4. **상태를 확인한다.** 선택·필터 열림·로딩·빈 결과·뒤로가기·focus 중 접근 가능한 상태만 기록한다. 실패를 유발하려고 실제 데이터를 변경하지 않는다.
5. **측정과 추정을 나눈다.** computed style은 선언/계산값, screenshot은 렌더링 결과, 사용성은 과업 수행 결과다. 하나로 다른 것을 입증하지 않는다.
6. **적용 가설을 쓴다.** “가격을 우측 정렬하면 반복 비교가 쉬워질 수 있다”처럼 우리 데이터로 검증 가능한 문장으로 번역한다.
7. **우리 제약으로 검증한다.** 실제 한글 이름·긴 가격·null·좁은 패널·지도 API·현재 state flow를 넣어 본다.

기록은 `관찰 → 해석 → 우리 적용 → 확인 필요` 네 칸이면 충분하다. 이를 위한 별도 스크래퍼·영구 점검 코드·모든 페이지의 캡처 저장소를 만들지 않는다. 참고 화면의 특정 색·도형·로고·문구를 우리 브랜드 자산으로 복사하지 않는다.

## 6. 1차 자료 목록

### 시각 설계와 지도

| 자료 | 이 조사에서 사용한 범위 |
|---|---|
| [Material 3 — Color system](https://m3.material.io/styles/color/the-color-system/) | 표면·텍스트·경계·강조의 역할 구분 |
| [Carbon — Typography](https://www.carbondesignsystem.com/building-blocks/foundations/typography/overview) | 반복 작업용 타입 위계 |
| [Apple HIG — Typography](https://developer.apple.com/design/human-interface-guidelines/typography) | 가독성, 굵기, 확대와 위계 |
| [Atlassian — Spacing](https://atlassian.design/foundations/spacing/) | 척도와 광학 보정 |
| [GOV.UK — Spacing](https://design-system.service.gov.uk/styles/spacing/) | 다른 척도·반응형 간격의 사례 |
| [GOV.UK — Layout](https://design-system.service.gov.uk/styles/layout/) | 기기 이름보다 화면 조건에 맞춘 배치 |
| [GOV.UK — Font overrides](https://design-system.service.gov.uk/styles/font-override-classes/) | 숫자 표기와 비교 |
| [Atlassian — Elevation](https://atlassian.design/foundations/elevation) | 표면과 그림자의 관계 |
| [Atlassian — Radius](https://atlassian.design/foundations/radius/) | 형태를 역할로 관리하는 사례 |
| [Carbon — Motion](https://www.carbondesignsystem.com/building-blocks/foundations/motion/overview) | 작업에 필요한 움직임 |
| [Apple HIG — Motion](https://developer.apple.com/design/human-interface-guidelines/motion) | 목적·반응·방해 최소화 |
| [Carbon — Data visualization palettes](https://www.carbondesignsystem.com/building-blocks/data-visualization/color-palettes) | 범주형·순차형·발산형 색 |
| [Esri — Visualization best practices](https://developers.arcgis.com/javascript/latest/visualization-best-practices/index.html) | 지도 데이터와 배경의 관계 |
| [Esri — Accessibility for GIS and mapping](https://www.esri.com/arcgis-blog/products/instant-apps/mapping/accessibility-essentials-for-gis-and-mapping) | 색 외 표현, 지도 정보 접근 |
| [Nielsen Norman Group — Visual principles](https://media.nngroup.com/media/articles/attachments/Visual-Design-Principles-Poster.pdf#page=1) | 위계·근접성 등 설명 도구 |

### 구현·전달·표준

| 자료 | 이 조사에서 사용한 범위 |
|---|---|
| [WCAG 2.2](https://www.w3.org/TR/WCAG22/) | 규범적 성공 기준; 관련 해설은 DESIGN.md의 각 행에 연결 |
| [WAI ARIA APG — Read me first](https://www.w3.org/WAI/ARIA/apg/practices/read-me-first/) | 역할과 실제 키보드 동작, native 우선 |
| [WAI — Selecting evaluation tools](https://www.w3.org/WAI/test-evaluate/tools/selecting/) | 자동 점검의 한계 |
| [W3C — Korean layout requirements](https://www.w3.org/TR/klreq/) | 한글 조판·줄바꿈 맥락; Group Note Draft |
| [MDN — word-break](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/word-break) | CJK 줄바꿈 |
| [MDN — overflow-wrap](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/overflow-wrap) | 긴 문자열의 비상 줄바꿈 |
| [MDN — Stacking context](https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Positioned_layout/Stacking_context) | 실제 겹침 순서의 경계 |
| [MDN — Container queries](https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Containment/Container_queries) | 부모 영역에 따른 컴포넌트 표현 |
| [MDN — prefers-reduced-motion](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@media/prefers-reduced-motion) | 사용자의 움직임 선호 반영 |
| [MDN — status role](https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Reference/Roles/status_role) | 비동기 상태 안내 |
| [DTCG — Technical reports](https://www.designtokens.org/technical-reports/) | 2025.10 안정 버전 확인 |
| [DTCG — Format 2025.10](https://www.designtokens.org/tr/2025.10/format/) | 토큰 교환 형식 |
| [DTCG — FAQ](https://www.designtokens.org/faq/) | 표준 지위·범위 구분 |
| [Figma — Auto layout](https://help.figma.com/hc/en-us/articles/360040451373-Guide-to-auto-layout-in-Figma) | 크기·간격·정렬·wrap 전달 |
| [Figma — Variables](https://help.figma.com/hc/en-us/articles/15145852043927-Create-and-manage-variables-and-collections) | 역할 값과 개발 전달 |
| [Figma — Variable modes](https://help.figma.com/hc/en-us/articles/15343816063383-Modes-for-variables) | 실제 필요한 조건별 값 관리 |

## 7. 이번 조사로 확정하지 않은 것

모바일 경쟁 서비스의 실제 동작, 전체 키보드 접근성, 경쟁 서비스의 정확한 CSS, 사용자 과업 성공률은 확인하지 않았다. 현재 Home Search 실행 화면의 시각 QA도 수행하지 않았다. 따라서 경쟁 서비스가 접근성을 충족한다거나 특정 색이 전환율을 높인다는 결론은 내리지 않는다.

다음 디자인 작업에서는 먼저 핵심 과업의 정보 관계와 조작을 회색조 스케치로 확인한다. 이후 같은 구조에 코퍼/그린을 적용해 실제 Kakao 지도·실제 한글 폰트로 비교한다. 사용자가 현재 지역·선택 단지·면적·금액·거래일을 정확히 설명할 수 있는지, 조건을 바꾸고 원래 흐름으로 돌아올 수 있는지를 관찰한다. 이 결과로 팔레트와 상세 위계를 확정한다.

## 8. 심화 조사: 양식을 선택하기 전에 이해할 것

2026-12-02 재검토에서는 기존 준비안의 요소별 지침에 **선택 이유와 적용 조건**을 보강했다. 결과는 [DESIGN_REASONING.md](DESIGN_REASONING.md)에 연결했다. 새로운 앱 기능이나 강제 절차를 추가한 것은 아니다.

| 보완점 | 새로 연결한 판단 |
|---|---|
| 팔레트와 치수가 먼저 읽힐 수 있음 | 과업·정보·상태·패턴을 먼저 정하고 값은 비교 후보로 유지 |
| 시각 위계가 크기·색의 서열로 축소될 수 있음 | 발견·식별·읽기·비교가 요구하는 표현을 구분 |
| 상태 종류만 나열하면 이유가 약함 | 사용자가 행동 전후에 무엇을 예상하고 확인해야 하는지 설명 |
| 같은 행·카드면 동일 컴포넌트로 합칠 위험 | 의미·조작이 반복되는 경우에 구현을 공유 |
| 정렬과 색이 잘못된 비교를 쉽게 만들 수 있음 | 대상·면적·기간·단위가 맞는지 먼저 확인 |
| 테스트·선호를 사용성 증거로 오해할 수 있음 | 구현 보존, 정보 이해, 실제 조작의 검증을 구분 |

### 근거의 성격을 구분한다

**표준**은 적용 조건이 있는 요구사항이다. **실험·연구 모델**은 특정 과업·대상·조건에서 얻은 근거이며 제품 성과를 바로 보장하지 않는다. **원저자의 이론·실무 해설**은 문제를 설명하고 해법을 생각하는 도구다. **공식 운영 가이드**는 조직이 사용하는 방법을 설명한다. **Home Search 제안**은 이들을 현재 제품에 적용한 해석이며 별도 검증이 필요하다.

검색 결과의 수집 날짜를 논문 출판일로 사용하지 않았다. Shneiderman은 1996년, Munzner는 2009년, Larkin·Simon은 확인한 원고 1986년/논문 출판 1987년으로 구분했다. Fitts 1954·Hick 1952 PDF는 검색되었으나 접근 실패한 자료를 읽은 근거로 사용하지 않고, 접근 가능한 저자 논문·후속 모델을 사용했다.

### 심화 자료와 Home Search 적용 범위

| 자료·성격 | 이 조사에서 가져온 질문·경계 |
|---|---|
| [NN/g Design Guidance](https://www.nngroup.com/articles/design-guidance/) · 실무 해설 | 원칙·heuristic·패턴을 같은 강제 규칙으로 취급하지 않음 |
| [Design Council Framework](https://www.designcouncil.org.uk/resources/framework-for-innovation/) · 공식 방법 가이드 | 문제와 해법의 탐색·정의·반복, 승인 단계 양식으로 사용하지 않음 |
| [GOV.UK User needs](https://www.gov.uk/service-manual/user-research/start-by-learning-user-needs) · 공식 조사 가이드 | 해결 수단보다 사용자 결과, 가정과 관찰 분리 |
| [Munzner 2009](https://www.cs.ubc.ca/labs/imager/tr/2009/NestedModel/NestedModel.pdf) · 연구 모델 | 과업·데이터 의미·표현·구현의 서로 다른 실패와 검증 |
| [Norman Design as Communication](https://jnd.org/design-as-communication/) · 원저자 이론 해설 | 설계자의 개념과 사용자의 이해를 화면·용어·반응이 연결하는가 |
| [Norman Signifiers](https://jnd.org/signifiers-not-affordances/) · 원저자 이론 해설 | 실제 행동과 행동을 예고하는 시각 단서의 구분 |
| [Norman Affordance, Conventions and Design](https://jnd.org/affordance-conventions-and-design-part-2/) · 원저자 해설 | 행동 가능성·관습·제약의 경계 |
| [Natural Mappings](https://www.nngroup.com/articles/natural-mappings/) · 연구 기반 실무 해설 | 조작과 결과의 대응, 문화·학습 조건 |
| [Two UX Gulfs](https://www.nngroup.com/articles/two-ux-gulfs-evaluation-execution/) · 이론 해설 | 실행 방법과 결과 해석을 각각 지원 |
| [Recognition and Recall](https://www.nngroup.com/articles/recognition-and-recall/) · 인지심리 실무 해설 | 현재 기준과 맥락을 기억에만 맡기지 않음 |
| [Modes](https://www.nngroup.com/articles/modes/) · 실무 해설 | 같은 입력의 해석이 달라지는 경계와 종료 방법 |
| [IA and Navigation](https://www.nngroup.com/articles/ia-vs-navigation/) · 실무 해설 | 대상·관계·명명과 화면 이동 패턴의 구분 |
| [Shneiderman 1996](https://vis.csail.mit.edu/classes/6.859/readings/pdfs/Shneiderman-TheEyesHaveIt.pdf) · 연구·설계 분류 | 개요·필터·상세는 출발점, 알려진 대상 검색을 강제 단계로 막지 않음 |
| [Progressive Disclosure](https://www.nngroup.com/articles/progressive-disclosure/) · 원저자 실무 해설 | 현재 필요한 정보와 보조 정보를 과업에 따라 나눔 |
| [Wolfe 2021](https://search.bwh.harvard.edu/new/pubs/Wolfe2021_GS6.pdf) · 시각 탐색 연구 모델 | 주의 유도와 식별·읽기는 같은 성과가 아님 |
| [Palmer 1992](https://e-edu.nbu.bg/pluginfile.php/951829/mod_resource/content/1/Stephen-Palmer%20-%20Common%20region%20-%20A%20new%20principle%20of%20perceptual%20grouping%201992.pdf) · 지각 그룹화 연구 | 경계가 정보 관계를 바꾸어 보이게 할 수 있음 |
| [Heer·Bostock 2010](https://hci.stanford.edu/publications/2010/crowd-perception/heer-chi2010.pdf) · 특정 비율 추정 실험 | 공통 비교 척도의 효용과 과업 범위; 모든 표현의 절대 서열 아님 |
| [Larkin·Simon 원고](https://iiif.library.cmu.edu/file/Simon_box00014_fld00953_bdl0001_doc0001/Simon_box00014_fld00953_bdl0001_doc0001.pdf) · 표현·추론 모델 | 같은 정보가 같은 탐색·기억 노력을 뜻하지 않음 |
| [Crameri 등 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7595127/) · 과학적 색 사용 연구·지침 | 데이터에 없는 경계·순서를 색으로 만들지 않음; 브랜드색 규정 아님 |
| [MacKenzie 1989](https://www.yorku.ca/mack/JMB89.html) · 운동 시간 모델 분석 | 거리·목표 폭과 과업 조건, 버튼 크기의 만능 공식 아님 |
| [Cockburn 등 2007](https://ir.canterbury.ac.nz/bitstream/10092/662/1/12602883_paper191-cockburn.pdf) · 메뉴 성능 모델·실험 | 선택·시각 탐색·포인팅·숙련을 함께 고려 |
| [Miller 1956](https://psychclassics.yorku.ca/Miller/) · 기억·판단 연구 | 메뉴 개수 제한과 기억 chunk를 혼동하지 않음 |
| [F-pattern 설명](https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content/) · 연구자 해설 | 본문 읽기의 관찰을 모든 UI의 고정 경로로 쓰지 않음 |
| [Beyond the Golden Section](https://doi.org/10.1037/a0017316) · 비율 선호 실험 | 도형 선호·개인차를 웹앱 최적 비율로 일반화하지 않음 |
| [WAI Forms](https://www.w3.org/WAI/tutorials/forms/) · 공식 구현 가이드 | 그룹·레이블·설명·입력·복구를 연결 |
| [GOV.UK Table](https://design-system.service.gov.uk/components/table/) · 공식 패턴 가이드 | 행·열 비교에 맞는 사용, 페이지 배치와 구분 |
| [GOV.UK Usability testing](https://www.gov.uk/service-manual/user-research/using-moderated-usability-testing) · 공식 조사 가이드 | 방법을 가르치지 않는 과업, 실제 이용자와 내부 검토 구분 |
| [Google HEART, CHI 2010](https://research.google/pubs/measuring-the-user-experience-on-a-large-scale-user-centered-metrics-for-web-applications/) · 연구 프레임워크 | Goal → Signal → Metric, 체류·질문 횟수를 성과로 단정하지 않음 |

60:30:10·Z 패턴에 대해 보편적 사용성 법칙이라는 근거를 확보하지 못했다는 사실은 모든 적용이 틀렸다는 증명이 아니다. 출처의 범위를 넘는 단정을 피하고 구성 가설로만 사용한다. 황금비 논문은 조사에서 확인한 저자 공개 원문을 바탕으로 안정적인 DOI를 연결했다.
