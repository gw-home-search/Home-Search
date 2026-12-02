# 현재 UI 구조와 리디자인 적용 지도

기준: `871cc3cb74e4271907334df8ef2dae88c7ce32d7`의 `apps/web` 코드. 조사일: 2026-12-01~02 KST. **소스 정적 감사이며 현재 실행 화면의 시각 QA가 아니다.** 수치는 CSS 선언값이고 실제 폰트·겹침·가독성 결과는 미확인이다.

목표 방향과 제안 값은 [DESIGN.md](../DESIGN.md)에 있다. 이 문서는 현황을 반복 갱신해야 하는 별도 정본이 아니라 리디자인 시작 시점의 기준 기록이다. 이후 채택한 지속적 결정은 [DESIGN_DECISIONS.md](../../apps/web/DESIGN_DECISIONS.md)에 반영한다.

## 1. 현재 스타일의 출발점

CSS는 `main.tsx → App.tsx → App.css`에서 진입한다. `App.css`는 design-system, app-shell, map, exploration, detail, insights, news, auth, chat, chat-artifacts, my-page, responsive 순서로 전역 스타일을 가져온다. `App.css` 자체의 footer/legal/analytics 규칙과 별도 SEO·favorite CSS도 있다. 따라서 값뿐 아니라 import 순서와 selector 적용 범위를 확인해야 한다.

근거: [App.css](../../apps/web/src/app/App.css), [design-system.css](../../apps/web/src/app/design-system.css).

| 영역 | 현재 선언 |
|---|---|
| 기본 font stack | Inter, Pretendard, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif |
| 주요 map 색 | primary `#0ea5b7`, action/brand/trend/region `#0e7490`, hover `#155e75` |
| 글자 | ink `#172033`, ink-soft `#344054`, muted `#667085` |
| 표면 | white `#ffffff`, muted `#f6f8f9`, tint `#f9fdfd`, map `#edf2f3` |
| 선 | line `#dce4e8`, strong `#c7d2d9`, header `#e6e9ec` |
| 상태 | error와 favorite 모두 `#e11d48` |
| 간격 토큰 | 4, 8, 12, 16, 24px |
| 타입 토큰 | panel title 15/20px, control·row title 13/18px, meta·caption 11/16px |
| 반경 토큰 | marker 6px, map 10px, control 12px, panel 16px, pill 999px; rail-panel/control/compact 1px |
| 크기 | header 56px/mobile 58px, filter row 62px, control 40px/mobile 44px |
| 레이어 | host 0, marker 10, notice 20, control 30, rail 40, filter popover 60, appbar 61 |
| 그림자 | card 0 2px 10px brand 7%, marker 0 2px 7px ink 14%, popover 0 14px 34px ink 16%, rail 0 0 12px ink 6% |

**토큰을 바꾸기 전에 확인할 소비자:** 옛 `--hs-*`와 새 map 토큰이 함께 사용된다. 옛 primary는 `#0e6b5e`, rail은 352px, header는 54px이다. `app-shell.css`의 지도 표면과 `insights.css`의 warning 등에서 옛 토큰 사용이 남아 있다. 이름이 옛것이라는 이유만으로 삭제하거나 새 팔레트를 두 체계에 무차별 적용하지 않는다.

chat은 별도 font stack을 사용한다. `index.html`, `src`, `public`에서 폰트 파일 로딩 선언을 찾지 못했으므로 Inter/Pretendard가 실제 제공되는지는 미확인이다. 새 디자인의 글자 폭과 행간은 공급할 실제 폰트와 fallback 모두에서 확인해야 한다.

색 소비자는 CSS 밖에도 있다. [거리 측정](../../apps/web/src/features/map/kakao/useKakaoDistanceMeasure.ts)의 `#0e7490`, [거래 차트](../../apps/web/src/features/complex-detail/TradeTrendChart.tsx)의 fallback, SEO 독립 표면을 함께 살핀다. `#0ea5b7`와 흰색의 대비는 약 2.96:1이지만 **이 값만으로 실제 특정 컨트롤의 위반을 단정하지 않는다.** 실제 사용처·상태·전경/배경을 확인한다.

## 2. 현재 반응형 규칙

근거: [responsive.css](../../apps/web/src/app/styles/responsive.css), [app-shell.css](../../apps/web/src/app/styles/app-shell.css), [MapApp.tsx](../../apps/web/src/app/MapApp.tsx), [chat.css](../../apps/web/src/features/chat/chat.css).

| 조건 | 현재 동작 |
|---|---|
| 1440px 이상 | rail 380px |
| 1101~1439px | rail 360px |
| 721~1100px | rail 336px |
| chat 열림, 721~1279px | 탐색 rail 닫기, 지도 공간 유지 |
| chat 열림, 1280~1679px | rail 360px |
| 720px 이하 | 열린 탐색·상세가 하단 docked sheet |
| 모바일 sheet | 지도 행 최소 242px = filter 62px + 지도 180px; 탐색 약 46dvh, insight 58dvh, My Page 52dvh, detail 68dvh의 제약식 사용 |
| 360px 이하 | subtitle 숨김, chip 폭 84px, 거래 글자 11px |
| 세로 720px 이하·높이 700px 이하 | 차트 150px |
| 가로 900px 이하·높이 500px 이하 | 320px 좌측 rail로 전환 |
| 900px 이하·높이 501px 이상 | chat bottom split |

chat 데스크톱 폭은 `clamp(420px, 30vw, 460px)`다. 720/1279 조건은 JS에도 있다. 새 레이아웃에서 CSS breakpoint와 열림/닫힘 상태 규칙을 함께 맞추고, 창 크기 변화로 검색·지역 상태를 잃지 않는지 확인한다.

## 3. 바꾸는 위치와 보존할 동작

아래 링크는 실제 구현 진입점이다. 파일 분리를 더 하라는 권고가 아니다.

| 표면 | 구현 진입점 | 리디자인 중 보존 |
|---|---|---|
| shell·패널 조립 | [MapApp](../../apps/web/src/app/MapApp.tsx) | detail → search → news → insight → region 우선순위; 검색·지역 hidden 상태 보존 |
| 지도 크기 | [useKakaoMapRuntime](../../apps/web/src/features/map/kakao/useKakaoMapRuntime.ts) | ResizeObserver의 중심 저장 → relayout → 중심 복원 |
| 지도 도구·표면 | [MapWorkspace](../../apps/web/src/features/map/MapWorkspace.tsx) | 도구·안내·roadview의 실제 가용 상태 |
| 마커 의미 | [markerViewModel](../../apps/web/src/features/map/markerViewModel.ts) | 단지/지역 값, 이름·단위·식별자 |
| 실제/fallback 마커 | [useKakaoMarkerOverlays](../../apps/web/src/features/map/kakao/useKakaoMarkerOverlays.ts), [MapOverlayPanels](../../apps/web/src/features/map/MapOverlayPanels.tsx) | 양쪽 표현 일치, selected·접근 가능한 이름 |
| 검색 | [SearchToolbar](../../apps/web/src/features/exploration/SearchToolbar.tsx), [useComplexSearch](../../apps/web/src/features/search/hooks/useComplexSearch.ts) | native form, 300ms debounce, 최소 2 code points, Enter 검색, abort/sequence 보호 |
| 반복 결과 | [ComplexList](../../apps/web/src/features/exploration/ComplexList.tsx) | 단지명·주소·식별에 필요한 metadata, native list/button |
| 필터 | [FilterPanel](../../apps/web/src/features/filters/FilterPanel.tsx) | 6그룹; Apply/Enter commit, blank/null과 0 구분, Escape/바깥 클릭 draft 취소와 focus 복귀 |
| 상세·거래 | [DetailSidebar](../../apps/web/src/features/complex-detail/DetailSidebar.tsx) | 정확한 단지와 면적, 거래 단위, 더보기 실패 후 기존 행 유지 |
| 추이 | [TradeTrendChart](../../apps/web/src/features/complex-detail/TradeTrendChart.tsx) | 평균/최저/최고/건수 구분, 동등 데이터의 screen-reader table |
| 뉴스 | [NewsRailContent](../../apps/web/src/features/news/NewsRailContent.tsx), [NewsRows](../../apps/web/src/features/news/NewsRows.tsx) | URL 조건·scroll·7개 tab 키보드·stale/error/empty 구분·외부 링크 안전성 |
| 질문 도움 | [ChatbotPanel](../../apps/web/src/features/chat/ChatbotPanel.tsx), [ChatComposer](../../apps/web/src/features/chat/ChatComposer.tsx) | 비모달 사용, 닫기 focus 복귀, IME·전송 중복 방지·읽는 위치 보존 |
| 인증 | [AuthDialog](../../apps/web/src/features/auth/AuthDialog.tsx) | native showModal, provider focus, Escape와 닫기 focus 복귀 |
| 요청 안내 | [RequestStateNotice](../../apps/web/src/shared/RequestStateNotice.tsx) | 지연 로딩 안내·국소 feedback·중복 실패 안내 억제 |

현재 검색은 native search form이며 방향키 자동완성 combobox 동작을 구현했다고 가정하면 안 된다. 모바일 상세·뉴스 tab에는 ArrowLeft/Right·Home·End 동작이 있다. 모양이 비슷해도 서로 다른 패턴의 키보드 계약을 보존한다.

chat은 바닥으로부터 48px 이내에서만 새 답변을 따라가고, 위를 읽으면 `새 답변 보기`를 제공한다. 대화 삭제 확인과 인증 dialog는 모달이지만 질문 drawer는 비모달이다. 현재 일부 JS smooth scroll은 CSS reduced-motion만으로 제어되지 않으므로 모션 변경 범위에 포함한다.

## 4. 기존 문서와 소스가 다른 지점

새 시안을 만들 때 다음 이전 문구를 현재 동작으로 가져오지 않는다. 표는 기준 커밋에서 발견한 차이이며 이번 준비에서 관련 문서 설명을 정정했다. 기능을 변경한 내역은 아니다.

| 문서 설명 | 소스에서 확인한 사실 | 처리 방향 |
|---|---|---|
| DESIGN_DECISIONS 초반 KOSA 표의 카드·tile 치수와 chatbot 제외 | 후반 결정과 현재 코드는 divider list·52px tile·현재 질문 drawer | 초반 표를 참고 이력으로 읽고 후반/코드와 구분 |
| filter desktop 92×46px·4그룹·muted 표면 | desktop 94×42px, tablet 88×42px, mobile 88×46px, 실제 6그룹·tint 표면 | 현재 수치로 기준 정리 후 새 시안 비교 |
| UI_UX_MIGRATION의 floating filter·모바일 full-height detail | 고정 filter 행 + 지도 최소 영역을 남기는 docked sheet | 현재 설명을 정정 |
| MAP_DISPLAY_FLOW의 marker 실패 시 삭제 | 현재 hook·테스트는 기존 marker 유지 | 기존 결과 유지와 오류 안내를 현행 동작으로 기록 |
| 상세 기본정보 뒤 trend라는 설명 | 현재 JSX·CSS는 trend group 뒤 info group | 새 정보 순서는 제품 선택으로 별도 비교 |
| 답변 result/action/table/basis 또는 result/basis/table | 실제 DecisionAnswerReport는 opening → 대표 action → basis → primary artifact | 설명을 맞추고 새 시안 순서와 분리 |
| chat z-index 61이라는 설명 | chat CSS는 60, header는 61; analytics는 10000 | 숫자 통일 전에 실제 stacking context·가림 확인 |

차이의 근거: [map.css](../../apps/web/src/app/styles/map.css), [detail.css](../../apps/web/src/app/styles/detail.css), [DecisionAnswerReport](../../apps/web/src/features/chat/DecisionAnswerReport.tsx), [useMapMarkers](../../apps/web/src/features/map/hooks/useMapMarkers.ts). 구현 경로가 바뀌면 파일명으로 현재 위치를 다시 찾는다.

## 5. 적용 순서와 검증의 경계

1. **공통 언어:** 실제 font 공급, 주 텍스트/가격/보조 정보 역할, 브랜드 후보를 동일 화면에서 비교한다.
2. **핵심 탐색:** search → filter → marker/list → detail의 대표 과업을 하나 완성한다. shell 반응형과 지도 relayout을 같이 확인한다.
3. **공통 표현:** 선택한 값과 구조를 기존 CSS·컴포넌트에 연결하고 실제로 사용하지 않는 이전 값만 제거한다.
4. **부가 표면:** 뉴스·insight·My Page·질문 도움의 타입·행·상태 표현을 맞춘다. 각 실패 경계와 접근성 동작은 유지한다.
5. **영향 범위 검증:** 기존 App.map-shell/filter/search-region/detail/news/tools/nearby, ChatbotPanel/AuthDialog 등의 테스트를 재사용한다. 이후 최종 web lint/test/build를 한 번 수행한다.

이번 산출물은 문서와 독립 팔레트 연구 화면이다. 앱 CSS·React·API는 변경하지 않았으므로 애플리케이션 회귀 테스트를 새로 수행한 것으로 기록하지 않는다. 문서의 경로·표준 해석·색 계산·기존 구현과의 연결을 확인한다. 리디자인 구현 시 실제 화면, 키보드·확대·지도 선택·오류 복구의 시각/행동 QA가 남아 있다.
