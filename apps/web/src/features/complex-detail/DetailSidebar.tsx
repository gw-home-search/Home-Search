import { lazy, Suspense, useEffect, useRef, useState, type KeyboardEvent, type ReactNode } from 'react';
import { Link } from 'react-router-dom';

import type { ComplexDetail, PricePrediction } from './api/fetchComplexDetail';
import type { ParcelComplexSummary } from './api/fetchParcelComplexes';
import type { ParcelTrades, TradeItem } from './api/fetchComplexTrades';
import type { TradeTrendPoint } from './api/fetchTradeTrend';
import type { TradeAreas } from './api/fetchTradeAreas';
import type { RegionComplexSummary } from '../region/api/fetchRegions';
import { RequestStateNotice } from '../../shared/RequestStateNotice';
import { BackIcon, CloseIcon, HelpIcon } from '../../shared/icons';
import { FavoriteToggle } from '../favorites/FavoriteToggle';
import type { FavoriteState } from '../favorites/favoriteTypes';
import type { RequestFailure } from '../../shared/http/requestFailure';
import { feedbackForFailure } from '../../shared/feedback/feedbackForFailure';
import {
  getUserFeedback,
  type UserFeedbackId,
} from '../../shared/feedback/feedbackCatalog';
import { NewsRows } from '../news/NewsRows';
import { useComplexNews } from '../news/hooks/useComplexNews';
import { MARKET_NEWS_ENABLED } from '../news/newsFeature';
import { BuildingProfilePanel } from './BuildingProfilePanel';
import {
  formatAmount,
  formatApproxPyeong,
  formatExactArea,
} from './formatDetailValue';

type DetailRequestState = 'idle' | 'loading' | 'ready' | 'error';
type TradeMoreState = 'idle' | 'loading' | 'error';

type DetailSidebarProps = {
  complexDetail: ComplexDetail | null;
  detailError: RequestFailure | null;
  detailState: DetailRequestState;
  favoriteError?: UserFeedbackId | null;
  favoriteLiveMessage?: string;
  favoriteState?: FavoriteState;
  panelResizeControl?: ReactNode;
  onBack: () => void;
  onClose?: () => void;
  onComplexSelect: (complex: ParcelComplexSummary | RegionComplexSummary) => void;
  onRetryDetail: () => void;
  onRetryTrades?: () => void;
  onRetryTrend?: () => void;
  onLoadMoreTrades: () => void;
  onFavoriteToggle?: (trigger?: HTMLElement) => void;
  onRetryFavorite?: () => void;
  parcelComplexes: ParcelComplexSummary[];
  parcelTrades: ParcelTrades | null;
  tradeTrend: TradeTrendPoint[];
  tradeAreas?: TradeAreas | null;
  selectedExclArea?: number | null;
  areaError?: RequestFailure | null;
  areaState?: DetailRequestState;
  tradeRows: TradeItem[];
  tradeError?: RequestFailure | null;
  tradeMoreState?: TradeMoreState;
  tradeState?: DetailRequestState;
  trendError?: RequestFailure | null;
  trendState?: DetailRequestState;
  newsEnabled?: boolean;
  onExclAreaChange?: (exclArea: number) => void;
  onRetryTradeAreas?: () => void;
};

const TradeTrendChart = lazy(() =>
  import('./TradeTrendChart').then((module) => ({ default: module.TradeTrendChart })));

type DetailMobileTab = 'info' | 'trend' | 'trades' | 'news';

export function DetailSidebar({
  complexDetail,
  detailError,
  detailState,
  favoriteError = null,
  favoriteLiveMessage = '',
  favoriteState = { phase: 'auth-checking', favorite: null },
  panelResizeControl,
  onBack,
  onClose = onBack,
  onComplexSelect,
  onRetryDetail,
  onRetryTrades = onRetryDetail,
  onRetryTrend = onRetryDetail,
  onLoadMoreTrades,
  onFavoriteToggle = () => undefined,
  onRetryFavorite = () => undefined,
  parcelComplexes,
  parcelTrades,
  tradeTrend,
  tradeAreas = null,
  selectedExclArea = null,
  areaError = null,
  areaState = 'ready',
  tradeRows,
  tradeError = null,
  tradeMoreState = 'idle',
  tradeState = 'ready',
  trendError = null,
  trendState = 'ready',
  newsEnabled = MARKET_NEWS_ENABLED,
  onExclAreaChange = () => undefined,
  onRetryTradeAreas = () => undefined,
}: DetailSidebarProps) {
  const [mobileTab, setMobileTab] = useState<DetailMobileTab>('info');
  const tabRefs = useRef<Partial<Record<DetailMobileTab, HTMLButtonElement | null>>>({});
  const isMobileLayout = useMediaQuery('(max-width: 720px) and (orientation: portrait), (max-width: 720px) and (min-height: 501px)');
  const shouldRenderTradeChart = !isMobileLayout || mobileTab === 'trend';
  const complexNews = useComplexNews(newsEnabled ? complexDetail?.complexId ?? null : null);
  const latestTrade = (parcelTrades?.trades ?? []).slice().sort(compareTradesNewestFirst)[0];
  const detailTabs: DetailMobileTab[] = newsEnabled
    ? ['info', 'trend', 'trades', 'news']
    : ['info', 'trend', 'trades'];

  return (
    <section aria-label="단지 상세 패널" className="detail-sidebar" data-ui-layer="detail-sidebar">
      <div className="detail-drawer-header" data-detail-order="identity" data-detail-section="identity">
        <button
          type="button"
          aria-label="상세에서 뒤로가기"
          className="detail-back-button"
          onClick={onBack}
        >
          <BackIcon aria-hidden="true" />
        </button>
        <div className="detail-drawer-identity">
          <p className="detail-drawer-address">{complexDetail ? formatAddress(complexDetail.address) : '선택한 단지'}</p>
          <h2>{complexDetail?.displayName ?? complexDetail?.name ?? '단지 상세'}</h2>
        </div>
        <div className="detail-header-actions">
          {detailState === 'ready' && complexDetail ? (
            <FavoriteToggle state={favoriteState} liveMessage={favoriteLiveMessage} onToggle={onFavoriteToggle} />
          ) : null}
          {panelResizeControl}
          <button
            type="button"
            aria-label="상세 닫기"
            className="detail-close-button"
            onClick={onClose}
          >
            <CloseIcon aria-hidden="true" />
          </button>
        </div>
      </div>

      {favoriteError == null ? null : (
        <div
          className="favorite-error-row"
          role={getUserFeedback(favoriteError).announcement === 'alert' ? 'alert' : 'status'}
        >
          <span>{getUserFeedback(favoriteError).title}</span>
          {getUserFeedback(favoriteError).actionLabel ? (
            <button type="button" onClick={onRetryFavorite}>
              {getUserFeedback(favoriteError).actionLabel}
            </button>
          ) : null}
        </div>
      )}

      <div
        className={`detail-mobile-tabs${newsEnabled ? '' : ' detail-mobile-tabs--three'}`}
        role="tablist"
        aria-label="상세 섹션"
      >
        {([
          ['info', '정보'],
          ['trend', '시세'],
          ['trades', parcelTrades == null ? '거래' : `거래 ${parcelTrades.totalElements.toLocaleString()}`],
          ...(newsEnabled ? [['news', '뉴스'] as [DetailMobileTab, string]] : []),
        ] as Array<[DetailMobileTab, string]>).map(([tab, label]) => (
          <button
            ref={(element) => { tabRefs.current[tab] = element; }}
            type="button"
            role="tab"
            key={tab}
            id={`detail-tab-${tab}`}
            aria-controls={`detail-tabpanel-${tab}`}
            aria-label={`${tab === 'trades' ? '거래' : label} 보기`}
            aria-selected={mobileTab === tab}
            tabIndex={mobileTab === tab ? 0 : -1}
            onClick={() => setMobileTab(tab)}
            onKeyDown={(event) => moveDetailTabFocus(event, tab, setMobileTab, tabRefs.current, detailTabs)}
          >
            {label}
          </button>
        ))}
      </div>

      <RequestStateNotice
        className="detail-request-state"
        state={detailState}
        loadingMessage="단지 상세를 불러오는 중"
        emptyMessage="표시할 단지 상세가 없습니다"
        feedback={feedbackForFailure(detailError, 'COMPLEX_UNAVAILABLE', {
          notFoundId: 'COMPLEX_NOT_FOUND',
        })}
        onRetry={detailError?.kind === 'not-found' ? onBack : onRetryDetail}
      />

      {detailState === 'ready' && complexDetail ? (
        <>
          <div
            id="detail-tabpanel-trend"
            role="tabpanel"
            aria-labelledby="detail-tab-trend"
            className="detail-tab-panel detail-trend-panel"
            data-detail-flow="stacked"
            data-mobile-tab-panel="trend"
            data-mobile-tab-active={mobileTab === 'trend' ? 'true' : 'false'}
            hidden={isMobileLayout && mobileTab !== 'trend'}
          >
            <section className="detail-price-overview" data-detail-order="summary">
              <AreaSelector
                areas={tradeAreas}
                error={areaError}
                selectedExclArea={selectedExclArea}
                state={areaState}
                onChange={onExclAreaChange}
                onRetry={onRetryTradeAreas}
              />
              <dl className="detail-key-stats">
                <div className="detail-metric">
                  <dt>최근 거래</dt>
                  <dd>
                    {latestTrade == null ? '최근 거래 없음' : formatAmount(latestTrade.dealAmount)}
                    {latestTrade == null ? null : (
                      <time dateTime={latestTrade.dealDate}>{latestTrade.dealDate} 거래</time>
                    )}
                  </dd>
                </div>
                <div className="detail-metric"><dt>단지 규모</dt><dd>{complexScaleLabel(complexDetail)}</dd></div>
              </dl>
              <PricePredictionPanel prediction={complexDetail.prediction} />
            </section>
            <RequestStateNotice
              state={trendState}
              loadingMessage="시세를 불러오는 중"
              emptyMessage="표시할 시세가 없습니다"
              feedback={feedbackForFailure(trendError, 'TREND_UNAVAILABLE')}
              onRetry={onRetryTrend}
            />
            {shouldRenderTradeChart && trendState === 'ready' && tradeTrend.length === 0 ? (
              <section className="trade-chart" aria-label="거래가 차트" data-detail-order="trend" data-detail-section="trade-chart">
                <div className="trade-section-header">
                  <div><h3>{selectedExclArea == null ? '실거래가 흐름' : `${formatExactArea(selectedExclArea)} 실거래가 흐름`}</h3>
                    <p className="trade-chart-description">선택 전용면적의 월별 평균 거래금액</p></div>
                </div>
                <p className="trade-chart-empty">표시할 거래가 없습니다</p>
              </section>
            ) : null}
            {shouldRenderTradeChart && trendState === 'ready' && tradeTrend.length > 0 ? (
              <Suspense fallback={<TradeChartFallback selectedExclArea={selectedExclArea} />}>
                <TradeTrendChart trend={tradeTrend} selectedExclArea={selectedExclArea} />
              </Suspense>
            ) : null}
          </div>

          <div
            id="detail-tabpanel-info"
            role="tabpanel"
            aria-labelledby="detail-tab-info"
            className="detail-tab-panel detail-info-panel"
            data-detail-flow="stacked"
            data-mobile-tab-panel="info"
            data-mobile-tab-active={mobileTab === 'info' ? 'true' : 'false'}
            hidden={isMobileLayout && mobileTab !== 'info'}
          >
            <section
              aria-label="같은 필지 단지 선택"
              className="detail-complex-switcher"
              data-detail-order="switcher"
              hidden={parcelComplexes.length <= 1}
            >
              <div className="detail-section-heading"><h3>같은 필지 단지</h3><span>{parcelComplexes.length.toLocaleString()}개</span></div>
              <ul>
                {parcelComplexes.map((complex) => (
                  <li key={complex.complexId}>
                    <button type="button" aria-label={`같은 필지 단지 선택 ${complex.complexName}`} aria-current={complex.complexId === complexDetail.complexId ? 'true' : undefined} onClick={() => onComplexSelect(complex)}>
                      <span>{complex.complexName}</span><span>{complexSummaryMeta(complex)}</span>
                    </button>
                  </li>
                ))}
              </ul>
            </section>
            <section className="detail-basic-information" data-detail-order="information">
              <h3>단지 기본정보</h3>
              <dl>
                {detailInformationRow('주소', formatAddress(complexDetail.address), 'address')}
                {detailInformationRow('사용승인일', complexDetail.useDate)}
                {detailInformationRow('세대수', formatNumber(complexDetail.unitCnt, '세대'), 'unitCnt')}
                {detailInformationRow('동수', formatNumber(complexDetail.dongCnt, '개동'))}
              </dl>
              <NameInformation detail={complexDetail} />
            </section>
            <BuildingProfilePanel detail={complexDetail} profile={complexDetail.buildingProfile} />
          </div>

          {newsEnabled ? <section
            id="detail-tabpanel-news"
            role="tabpanel"
            aria-labelledby="detail-tab-news"
            className="detail-related-news detail-tab-panel"
            data-detail-order="news"
            data-mobile-tab-panel="news"
            data-mobile-tab-active={mobileTab === 'news' ? 'true' : 'false'}
            hidden={isMobileLayout && mobileTab !== 'news'}
          >
            <div className="detail-section-heading"><h3>관련 뉴스</h3></div>
            {complexNews.state === 'loading' ? (
              <p className="detail-news-state" role="status">관련 뉴스를 불러오는 중</p>
            ) : null}
            {complexNews.state === 'error' ? (
              <div className="detail-news-state">
                <p>관련 뉴스를 불러오지 못했어요</p>
                <button type="button" onClick={complexNews.retry}>다시 시도</button>
              </div>
            ) : null}
            {complexNews.state === 'ready' && complexNews.items.length === 0 ? (
              <p className="detail-news-state">
                최근 30일에 이 단지나 주변 지역을 직접 확인할 수 있는 뉴스가 없어요
              </p>
            ) : null}
            {complexNews.items.length > 0 ? <NewsRows items={complexNews.items} showRelation /> : null}
            {complexNews.items[0]?.region?.code ? (
              <Link
                className="detail-all-news-link"
                onClick={onBack}
                to={`/insights/news?scope=SIDO&regionCode=${complexNews.items[0].region.code.slice(0, 2)}&category=ALL`}
              >
                이 지역 뉴스 모두 보기
              </Link>
            ) : null}
          </section> : null}

          <div
            id="detail-tabpanel-trades"
            role="tabpanel"
            aria-labelledby="detail-tab-trades"
            className="detail-tab-panel"
            data-detail-order="trades"
            data-mobile-tab-panel="trades"
            data-mobile-tab-active={mobileTab === 'trades' ? 'true' : 'false'}
            hidden={isMobileLayout && mobileTab !== 'trades'}
          >
            {areaState !== 'ready' ? (
              <RequestStateNotice
                state={areaState}
                loadingMessage="거래 면적을 불러오는 중"
                emptyMessage="거래 가능한 전용면적이 없습니다"
                feedback={feedbackForFailure(areaError, 'TRADES_UNAVAILABLE')}
                onRetry={onRetryTradeAreas}
              />
            ) : (
              <>
                <RequestStateNotice
                  state={tradeState}
                  loadingMessage="거래를 불러오는 중"
                  emptyMessage="표시할 거래가 없습니다"
                  feedback={feedbackForFailure(tradeError, 'TRADES_UNAVAILABLE')}
                  onRetry={onRetryTrades}
                />
                {tradeState === 'ready' ? (
                  <TradeList
                    rows={tradeRows}
                    selectedExclArea={selectedExclArea}
                    totalElements={parcelTrades?.totalElements ?? 0}
                    onLoadMore={onLoadMoreTrades}
                    moreState={tradeMoreState}
                  />
                ) : null}
              </>
            )}
          </div>
        </>
      ) : null}
    </section>
  );
}

function moveDetailTabFocus(
  event: KeyboardEvent<HTMLButtonElement>,
  current: DetailMobileTab,
  select: (tab: DetailMobileTab) => void,
  refs: Partial<Record<DetailMobileTab, HTMLButtonElement | null>>,
  tabs: DetailMobileTab[],
) {
  const currentIndex = tabs.indexOf(current);
  let nextIndex: number | null = null;
  if (event.key === 'ArrowRight') nextIndex = (currentIndex + 1) % tabs.length;
  if (event.key === 'ArrowLeft') nextIndex = (currentIndex - 1 + tabs.length) % tabs.length;
  if (event.key === 'Home') nextIndex = 0;
  if (event.key === 'End') nextIndex = tabs.length - 1;
  if (nextIndex == null) return;
  event.preventDefault();
  const next = tabs[nextIndex];
  select(next);
  refs[next]?.focus();
}

function useMediaQuery(query: string): boolean {
  const [matches, setMatches] = useState(() => mediaQueryMatches(query));

  useEffect(() => {
    if (typeof window.matchMedia !== 'function') {
      return undefined;
    }

    const mediaQuery = window.matchMedia(query);
    const handleChange = (event: MediaQueryListEvent) => setMatches(event.matches);
    setMatches(mediaQuery.matches);
    mediaQuery.addEventListener('change', handleChange);
    return () => mediaQuery.removeEventListener('change', handleChange);
  }, [query]);

  return matches;
}

function mediaQueryMatches(query: string): boolean {
  return typeof window !== 'undefined'
    && typeof window.matchMedia === 'function'
    && window.matchMedia(query).matches;
}

function TradeChartFallback({ selectedExclArea }: { selectedExclArea: number | null }) {
  return (
    <section className="trade-chart trade-chart-fallback" aria-label="거래가 차트 불러오는 중">
      <div className="trade-section-header"><h3>{selectedExclArea == null ? '실거래가 흐름' : `${formatExactArea(selectedExclArea)} 실거래가 흐름`}</h3></div>
      <div className="trade-chart-canvas" role="status" aria-live="polite">차트 불러오는 중</div>
    </section>
  );
}

function formatAddress(address: string | null): string {
  return address ?? '주소 정보 없음';
}

function detailInformationRow(label: string, value: string | null, field?: string) {
  return (
    <div className="detail-information-row" key={label} data-detail-field={field}>
      <dt>{label}</dt>
      <dd>{value ?? '-'}</dd>
    </div>
  );
}

function AreaSelector({
  areas,
  error,
  selectedExclArea,
  state,
  onChange,
  onRetry,
}: {
  areas: TradeAreas | null;
  error: RequestFailure | null;
  selectedExclArea: number | null;
  state: DetailRequestState;
  onChange: (exclArea: number) => void;
  onRetry: () => void;
}) {
  if (state === 'loading') {
    return <p className="trade-area-state" role="status">전용면적을 불러오는 중</p>;
  }
  if (state === 'error') {
    return (
      <RequestStateNotice
        state="error"
        feedback={feedbackForFailure(error, 'TRADES_UNAVAILABLE')}
        onRetry={onRetry}
      />
    );
  }
  if (areas == null || areas.areas.length === 0 || selectedExclArea == null) {
    return <p className="trade-area-state">거래 가능한 전용면적이 없습니다</p>;
  }
  return (
    <div className="trade-area-selector">
      <label htmlFor="detail-excl-area">전용면적</label>
      <select
        id="detail-excl-area"
        value={String(selectedExclArea)}
        onChange={(event) => onChange(Number(event.currentTarget.value))}
      >
        {areas.areas.map((area) => (
          <option key={area.exclArea} value={area.exclArea}>
            {formatExactArea(area.exclArea)} · {formatApproxPyeong(area.exclArea)} · {area.tradeCount.toLocaleString('ko-KR')}건
          </option>
        ))}
      </select>
      <p>평 표시는 전용면적을 단순 환산한 참고값입니다.</p>
    </div>
  );
}

function NameInformation({ detail }: { detail: ComplexDetail }) {
  const representativeName = detail.displayName ?? detail.name;
  const names = [
    detail.tradeName == null || detail.tradeName === representativeName
      ? null
      : { label: '거래명', value: detail.tradeName },
    detail.name === representativeName || detail.name === detail.tradeName
      ? null
      : { label: '단지명', value: detail.name },
  ].filter((value): value is { label: string; value: string } => value != null);
  if (names.length === 0) return null;
  return (
    <details className="detail-additional-information">
      <summary>명칭 정보</summary>
      <dl>{names.map((name) => detailInformationRow(name.label, name.value))}</dl>
    </details>
  );
}

function PricePredictionPanel({ prediction }: { prediction: PricePrediction | null }) {
  if (prediction == null) {
    return null;
  }

  if (prediction.status === 'READY') {
    return (
      <section
        aria-label="AI 예상가"
        className="prediction-panel"
        data-prediction-status={prediction.status}
      >
        <div className="prediction-heading">
          <p className="prediction-kicker">AI 예상 거래가</p>
          <div className="prediction-help">
            <button
              type="button"
              aria-describedby="prediction-help-copy"
              aria-label="AI 예상가 계산 방식 안내"
              className="prediction-help-button"
            >
              <HelpIcon aria-hidden="true" />
            </button>
            <div className="prediction-help-popover" id="prediction-help-copy" role="tooltip">
              <strong>AI 예상가 안내</strong>
              <p>최근 실거래를 기준으로 면적, 층, 지역 정보를 반영해 계산한 예상가입니다.</p>
              <p>직전 거래 흐름과 월별 시장 흐름도 함께 참고합니다.</p>
              <p>예상 범위는 최근 검증 데이터의 오차를 기준으로 산정했습니다.</p>
            </div>
          </div>
        </div>
        <strong className="prediction-amount">{formatPredictionAmount(prediction.predictedDealAmount)}</strong>
        {prediction.intervalLow != null && prediction.intervalHigh != null ? (
          <p className="prediction-range">
            예상 범위 {formatAmount(prediction.intervalLow)} ~ {formatAmount(prediction.intervalHigh)}
          </p>
        ) : null}
        <p className="prediction-basis">{predictionBasisLabel(prediction)}</p>
      </section>
    );
  }

  return (
    <section
      aria-label="AI 예상가"
      className="prediction-panel"
      data-prediction-status={prediction.status}
    >
      <p className="prediction-kicker">{predictionStatusTitle(prediction)}</p>
      <p className="prediction-message">{predictionStatusMessage(prediction)}</p>
    </section>
  );
}

function predictionStatusTitle(prediction: PricePrediction): string {
  switch (prediction.status) {
    case 'PENDING':
      return 'AI 예상가 계산 중';
    case 'FAILED':
      return getUserFeedback('PREDICTION_FAILED').title;
    case 'UNAVAILABLE':
      return getUserFeedback('PREDICTION_UNAVAILABLE').title;
    case 'READY':
      return 'AI 예상 거래가';
  }
}

function predictionStatusMessage(prediction: PricePrediction): string {
  switch (prediction.status) {
    case 'PENDING':
      return '잠시 후 자동으로 갱신됩니다';
    case 'FAILED':
      return getUserFeedback('PREDICTION_FAILED').description ?? '';
    case 'UNAVAILABLE':
      return getUserFeedback('PREDICTION_UNAVAILABLE').description ?? '';
    case 'READY':
      return '';
  }
}

function predictionBasisLabel(prediction: PricePrediction): string {
  const values = [
    prediction.targetAreaM2 == null ? null : `기준 ${formatArea(prediction.targetAreaM2)}`,
    prediction.targetFloor == null ? null : `${prediction.targetFloor}층`,
    prediction.basisDealDate == null ? null : `최근 거래 ${prediction.basisDealDate}`,
  ].filter((value): value is string => value != null);

  return values.length === 0 ? '기준 거래 정보 없음' : values.join(' · ');
}

function formatArea(value: number): string {
  const labels = areaLabels(value);
  return `${labels.squareMeters} (${labels.pyeong})`;
}

function areaLabels(value: number): { squareMeters: string; pyeong: string } {
  return {
    squareMeters: formatExactArea(value),
    pyeong: formatApproxPyeong(value),
  };
}

function formatPredictionAmount(amount: number | null): string {
  return amount == null ? '예상가 없음' : formatAmount(amount);
}

function complexSummaryMeta(complex: ParcelComplexSummary | RegionComplexSummary): string {
  const values = [
    formatNumber(complex.unitCnt, '세대'),
    complex.useDate,
    formatAddress(complex.address),
  ].filter((value): value is string => value != null);

  return values.length === 0 ? '요약 정보 없음' : values.join(' · ');
}

function formatNumber(value: number | null, suffix: string): string | null {
  if (value == null) {
    return null;
  }

  return `${value.toLocaleString()}${suffix}`;
}

function complexScaleLabel(detail: ComplexDetail): string {
  const values = [
    formatNumber(detail.unitCnt, '세대'),
    formatNumber(detail.dongCnt, '개동'),
    detail.useDate == null ? null : `${detail.useDate.slice(0, 4)}년`,
  ].filter((value): value is string => value != null);
  return values.length === 0 ? '-' : values.join(' · ');
}

function TradeList({
  rows,
  totalElements,
  selectedExclArea,
  onLoadMore,
  moreState,
}: {
  rows: TradeItem[];
  totalElements: number;
  selectedExclArea: number | null;
  onLoadMore: () => void;
  moreState: TradeMoreState;
}) {
  const hasMore = rows.length < totalElements;
  return (
    <section className="trade-list" aria-label="거래 목록" data-detail-section="trade-history">
      <div className="trade-section-header">
        <h3>{selectedExclArea == null ? '거래 내역' : `${formatExactArea(selectedExclArea)} 거래 내역`}</h3>
        {totalElements > 0 ? (
          <p>{rows.length.toLocaleString()} / {totalElements.toLocaleString()}건</p>
        ) : null}
      </div>
      {rows.length === 0 ? (
        <p>거래 내역이 없습니다</p>
      ) : (
        <>
          <table>
            <caption className="sr-only">
              {selectedExclArea == null
                ? '선택한 단지의 실거래 목록'
                : `${formatExactArea(selectedExclArea)} 선택 전용면적의 실거래 목록`}
            </caption>
            <thead>
              <tr>
                <th scope="col">일자</th>
                <th scope="col">금액</th>
                <th scope="col">면적</th>
                <th scope="col">층</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((trade) => {
                const area = areaLabels(trade.exclArea);
                const location = tradeLocationLabels(trade);
                return (
                  <tr key={trade.tradeId}>
                    <td>{trade.dealDate}</td>
                    <td className="trade-amount-value" data-trade-cell="amount">
                      <span className="trade-amount-label">{formatAmount(trade.dealAmount)}</span>
                    </td>
                    <td className="trade-area-value" data-trade-cell="area">
                      <span>{area.squareMeters}</span>
                      <span className="trade-area-pyeong">{area.pyeong}</span>
                    </td>
                    <td className="trade-location-value" data-trade-cell="floor">
                      {location.building == null ? null : <span className="trade-building">{location.building}</span>}
                      {location.building == null ? null : ' '}
                      <span className="trade-floor">{location.floor}</span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
          {hasMore ? (
            moreState === 'error' ? (
              <RequestStateNotice
                state="error"
                feedback={getUserFeedback('TRADES_MORE_UNAVAILABLE')}
                onRetry={onLoadMore}
              />
            ) : (
              <button
                type="button"
                className="trade-load-more"
                aria-label={moreState === 'loading' ? '거래 더 불러오는 중' : '거래 더 보기'}
                disabled={moreState === 'loading'}
                onClick={onLoadMore}
              >
                {moreState === 'loading' ? '불러오는 중' : '더보기'}
              </button>
            )
          ) : null}
        </>
      )}
    </section>
  );
}

function compareTradesNewestFirst(first: TradeItem, second: TradeItem): number {
  return second.dealDate.localeCompare(first.dealDate) || second.tradeId - first.tradeId;
}

function tradeLocationLabels(trade: TradeItem): { building: string | null; floor: string } {
  const aptDong = trade.aptDong?.trim() || null;
  return {
    building: aptDong == null ? null : /^\d+$/.test(aptDong) ? `${aptDong}동` : aptDong,
    floor: trade.floor == null ? '층 정보 없음' : `${trade.floor}층`,
  };
}
