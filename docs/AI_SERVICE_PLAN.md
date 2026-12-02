# 근거 데이터 중심 AI 챗봇 범위와 실행 기준

## 상태와 목표

ai-service는 지도·거래 조회와 분리된 승인 확장이다. 현재 지원 범위는
Capability Registry와 runtime 설정을 따르며, 완료된 작업과 검증 결과는 PR에 기록한다.

목표는 검증된 전국 데이터로 답할 수 있는 질문만 단계적으로 활성화하는 것이다.

- 기존 부동산 사실은 `home_search.ai_read`를 SELECT-only로 사용한다.
- 신규 공식 dataset은 원본 보존과 품질 검사를 통과한 active snapshot만 사용한다.
- 모든 사실 답변은 observation 검증을 통과하며 LLM 문장 정리는 선택 단계로 둔다.
- 대화는 서버에 저장하지 않고 브라우저 IndexedDB에만 저장한다.
- 기존 property-data 공개 API URL과 응답 계약은 변경하지 않는다.

세부 기준은 다음 문서가 소유한다.

- [CHATBOT_CAPABILITY_REGISTRY.md](CHATBOT_CAPABILITY_REGISTRY.md)
- [CHATBOT_DATA_SOURCES.md](CHATBOT_DATA_SOURCES.md)
- [CHATBOT_API_CONTRACT.md](CHATBOT_API_CONTRACT.md)
- [ADR 0001](adr/0001-evidence-grounded-chatbot-and-browser-memory.md)

## 서비스와 데이터 경계

```text
Browser IndexedDB -> recent conversationContext -> chat-bff
Browser -> chat-bff (JWT, rate limit, JSON/SSE) -> ai-service
ai-service -> home_search.ai_read (SELECT only)
ai-service -> home_search_ai (dataset metadata, quality, reference, RAG)
```

- `apps/ai`: FastAPI, intent/capability routing, readiness, tools, fact validation,
  recommendation calculation, legal RAG, LLM supervisor/fallback.
- `apps/chat-bff`: Java 21 Spring WebFlux, JWT double verification boundary,
  subject rate limit, request ID, AI timeout/error mapping, public JSON/SSE.
- `apps/web`: chatbot UI, IndexedDB multi-conversation, context selection,
  import/export/delete.
- `home_search`: property-data ownership. AI write와 public schema direct access 금지.
- `home_search_ai`: reference dataset과 품질·게시·RAG evidence. 대화 저장 금지.

AI는 두 DB에 별도 pool을 사용하고 DB 간 SQL join을 하지 않는다. 결합은
`complex_id`, 행정구역 코드, 검증된 좌표 등 명시된 key로 application에서 수행한다.

## 답변 생성 계약

1. 질문을 Capability로 분해한다.
2. 필수 dataset의 active version, 품질, freshness를 검사한다.
3. 도구가 `factId`, 값, 단위, 출처, version/조회 시각, evidence grade를 생성한다.
4. LLM에는 검증된 fact, limitation, 제한된 context만 전달한다.
5. LLM은 답변과 사용한 `factId`를 구조적으로 반환한다.
6. 서버가 fact 존재, 수치·단위 일치, citation 누락을 검증한다.
7. 검증된 fact로만 citation을 조립한다.
8. 실거래·추이의 exact 결과가 없으면 요청 기간·면적·지역을 자동 완화하지 않고,
   대표 단지 기본정보와 exact 0건 사유 및 사용자가 선택할 후속 질문을 반환한다.
9. primary model 1회와 secondary model 1회가 모두 실패하면 결정형 router와
   presenter로 복구한다. 검증된 근거가 전혀 없거나 안전 invariant를 복구할 수 없을
   때만 `503`/SSE error로 종료한다.

### Answer-first orchestration

답변은 `COMPLETE`, `BEST_EFFORT`, `PARTIAL`, `NO_RESULT` 중 하나로 끝난다.
단순 0건, 일부 reference source 장애, 누락된 기간·반경, 동명 단지는 HTTP 오류가
아니다. 확인된 결과를 먼저 제공하고 적용한 기본값과 제외 항목을 version 1
`conversationResolution`에 기록한다.

- 기간 미지정 거래·추이는 최근 1년, 결과 수는 5건을 기본으로 한다.
- 시설 반경은 학교·학원·어린이집 800m, 대규모점포 1,000m, 철도 1,500m다.
- 동명 후보는 최대 6개를 조회하고, exact 관찰값이 있는 후보를 우선해 대표 하나를
  선택한다. selector 실패 시 marker-safe, 세대수, 관찰 최신일, `complexId` 순의
  결정형 fallback을 사용한다.
- 최근 거래와 추이가 0건이면 기간·면적을 넓히지 않고 검증된 단지 기본정보와
  exact 0건 사유를 반환한다.
- 복합 질문은 entity group별로 exact 지원 goal 수가 가장 많은 대표 `complexId`를 먼저
  한 번 선택해 모든 fragment가 공유한다. fragment 실행과 오류 격리는 독립적으로
  유지하며 하나의 오류가 다른 성공 결과를 제거하지 않는다.
- 추천은 현재 scope의 marker-safe 후보를 최대 5,000건까지 bounded query로 관찰한 뒤
  전체 eligible 집합에서 최대 5곳을 결정론적으로 선택한다. exact 세대수 후보가
  없거나 exact 예산 후보가 없으면 조건 차이가 작은 후보를 별도 가까운 후보로 표시한다.
- LLM draft와 grounding/품질 gate가 실패하면 fact payload 기반 결정형 한국어 답변을
  1회 조립한다. 마지막 5초는 답변 조립·검증을 위해 예약한다.
- 서버 구조화 로그에는 answer mode, goal 상태별 개수, 소요시간만 남기며 질문,
  대화 context, UI context는 기록하지 않는다.

기존 추천 후보 필터와 점수는 A/B 데이터와 사용자의 명시 조건으로 결정론적으로
계산한다. 신규 Agentic v2 경로에서는 서버가 hard filter와 bounded 후보군을 만들고
AI가 검증 후보 안에서 최종 후보·순서·설명을 선택한다. 서버는 선택 ID, 수치·단위,
`factIds`, citation과 금지 주장을 검증하며 AI가 점수나 사실을 만들게 하지 않는다.
상세 결정은 [ADR 0010](adr/0010-grounded-agentic-chatbot-selection.md)이 소유한다.

### Agentic orchestration

- 최대 4 tool round, 12 function call, 후보 40개, shortlist 10개, 최종 5개로 제한한다.
- 조건 없는 추천은 `BALANCED_V1`로 즉시 실행한다.
- primary → 동일 facts repair 1회 → secondary → `PARTIAL` 최소 fallback 순서다.
- Agentic loop는 `live-capable`, legacy archive는 `live-capable archive compatibility`,
  결정형 presenter는 `maintenance fallback`으로 분류한다.
- 공식 웹 D등급은 최신성 또는 내부 근거 공백이 있을 때만 선택적으로 사용한다.

## 현재 구현 책임

- 데이터 수집은 원본 보존, checksum 멱등성, 품질·격리 상태, atomic publish와
  rollback을 소유한다. 운영 조회는 품질을 통과한 active snapshot만 사용한다.
- 부동산 조회는 단지 식별·실거래·가격 흐름을 제공하며 `complex_id`, `complex_pk`,
  `apt_seq`, `source`, `source_key` 의미를 유지한다. 금액은 원본 `10_000_KRW`와
  서버가 계산한 `KOREAN_KRW_DISPLAY` claim을 함께 사용해 임의 단위 환산을 막는다.
- 학교·학원·철도·대규모점포는 source별 license, freshness, coverage와 활성 조건을
  따른다. 현재 지원·미지원 항목과 허용 주장은 Capability Registry가 소유한다.
- 비교는 같은 기간·단위·평형을 사용하고 공식 dataset과 Kakao 탐색 결과를 구분한다.
  추천은 사용자가 명시한 조건, 검증된 후보와 근거만 사용한다.
- Kakao 탐색은 기존 web viewport overlay를 사용한다. ai-service가 Kakao를 직접
  호출하지 않으며 `showNearbyCategory/v1`의 병원·어린이집 결과를 공식 원장으로
  표현하지 않는다. `focusComplex/v1`은 marker-safe fact와 단지·좌표가 일치할 때만
  생성한다. action과 JSON/SSE의 세부 계약은 `CHATBOT_API_CONTRACT.md`를 따른다.
- BFF는 JWT 재검증, Redis subject rate limit, timeout/error와 JSON/SSE 변환을
  담당한다. rate limit과 미승인 allowlist는 fail-closed한다. AI query budget보다
  BFF timeout을 길게 두며, 값과 rollout·rollback 설정은 `INFRA_AND_ENV.md`를 따른다.
  검증된 완성 답변만 Unicode-safe `answer_delta`로 나누며 delta 결합은 final 답변과
  byte-for-byte 동일하다.
- Web은 IndexedDB 다중 대화, import/export/delete와 context 선택을 소유한다.
- 공식 웹 근거는 기관 allowlist, 원문 URL·게시일·확인일과 D등급 한계를 지킨다.
  복합 질문은 하위 결과를 독립 검증하고 성공한 근거와 부분 실패를 구분한다.

## 변경과 검증

현재 구현과 계약에서 필요한 한 가지 변경을 시작한다. 검증은
[AGENT_WORKFLOW.md](AGENT_WORKFLOW.md#검증-선택)의 영향 범위에 따라 선택한다.
동작·데이터·계약·보안 검토 결과와 실제 실행 근거, 검증 공백은 PR에 남긴다.
완료된 slice 순서나 별도 준비 보고서를 반복 작성하지 않는다.

fixture와 fake provider의 성능 수치는 실제 provider·운영 snapshot의 응답 성능을
증명하지 않는다. 운영 성능 판단에는 해당 환경에서 측정한 결과를 사용한다.

## 전체 인수 기준

- 회귀 검증의 답변 수치가 DB 또는 active snapshot과 일치한다.
- 모든 사실 문장이 유효한 fact ID와 citation을 가진다.
- 제공되지 않은 수치·시설·정비사업 단계 생성은 응답을 차단한다.
- stale/failed dataset의 Capability는 자동 비활성화된다.
- Kakao를 전체 현황, 공식 학군, 통근 정보로 표현하지 않는다.
- 대화 원문은 서버 DB·로그·trace에 남지 않는다.
- 기존 property-data 공개 계약을 유지한다.
- Docker volume 삭제나 기존 전국 부동산 데이터 재수집 없이 구축한다.

## 중단 조건

다음 상황은 구현을 중단하고 재협의한다.

- 출처, 이용허락, 표시·저장 조건이 불명확하다.
- 전국 coverage 또는 이전 version 대비 증감 검사가 실패한다.
- `complex_id` 의미 변경이나 기존 데이터 재해석이 필요하다.
- 기존 공개 API 또는 응답 변경이 필요하다.
- 데이터 손실 migration 또는 Docker volume 초기화가 필요하다.
- 확보하지 않은 통근시간, 학교 품질, 투자 수익을 사실로 요구한다.
- LLM이 검증된 observation 밖의 사실을 사용해야 답할 수 있다.
