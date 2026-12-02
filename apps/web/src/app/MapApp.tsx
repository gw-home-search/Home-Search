import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';

import { useComplexDetail } from '../features/complex-detail/hooks/useComplexDetail';
import { DetailSidebar } from '../features/complex-detail/DetailSidebar';
import { SearchToolbar } from '../features/exploration/SearchToolbar';
import { SearchResultsSection } from '../features/exploration/SearchResultsSection';
import { RegionExplorerSection } from '../features/exploration/RegionExplorerSection';
import { FilterPanel } from '../features/filters/FilterPanel';
import { MapWorkspace } from '../features/map/MapWorkspace';
import { useMapMarkers } from '../features/map/hooks/useMapMarkers';
import { useMapViewport } from '../features/map/hooks/useMapViewport';
import { useRegionExplorer } from '../features/region/hooks/useRegionExplorer';
import {
  SEARCH_FOCUS_DELTA,
  useComplexSearch,
} from '../features/search/hooks/useComplexSearch';
import type { ComplexSelection, MapUiCommand, RegionMapMarker, SidebarMode } from './mapAppTypes';
import { declutterComplexMarkers } from '../features/map/markerViewModel';
import { AppHeader } from './AppHeader';
import { useFavoriteComplex } from '../features/favorites/hooks/useFavoriteComplex';
import type { IndexedDbChatConversationStore } from '../features/chat/storage/chatConversationStore';
import type { ChatAction } from '../features/chat/actionContract';
import { executeFocusComplexAction } from './chatMapAction';
import type { ChatUiContext } from '../features/chat/conversationContract';
import { MyPagePanel } from '../features/my-page/MyPageRoutes';
import { InsightRailContent } from '../features/insights/InsightRailContent';
import { MapModeNavigation } from '../features/insights/MapModeNavigation';
import { readInsightMetric } from '../features/insights/insightMetricConfig';
import { FeatureErrorBoundary } from '../shared/FeatureErrorBoundary';
import { NewsRailContent } from '../features/news/NewsRailContent';
import { PublicFooter } from '../shared/PublicFooter';
import { ExpandIcon, CollapseIcon } from '../shared/icons';

export type MapAppProps = {
  initialMapLevel?: number;
  initialRegionLoad?: boolean;
  kakaoMapAppKey?: string;
  chatConversationStore?: IndexedDbChatConversationStore;
};

export function MapApp({
  initialMapLevel = 12,
  initialRegionLoad = true,
  kakaoMapAppKey = getConfiguredKakaoMapAppKey(),
  chatConversationStore,
}: MapAppProps) {
  const location = useLocation();
  const navigate = useNavigate();
  const isMyPageRoute = isMyPagePath(location.pathname);
  const isInsightsRoute = location.pathname === '/insights';
  const isNewsRoute = location.pathname === '/insights/news';
  const insightMetric = readInsightMetric(location.search);
  const [panelView, setPanelView] = useState<'collapsed' | 'standard' | 'expanded'>(
    () => isMyPageRoute || isInsightsRoute || isNewsRoute ? 'standard' : 'collapsed',
  );
  const [isCompactWorkspace, setIsCompactWorkspace] = useState(() => window.innerWidth <= 1279);
  const [isChatOpen, setIsChatOpen] = useState(false);
  const [mapUiCommand, setMapUiCommand] = useState<MapUiCommand | null>(null);
  const consumedMapActionIds = useRef(new Set<string>());
  const panelToggleRef = useRef<HTMLButtonElement>(null);
  const searchInputRef = useRef<HTMLInputElement>(null);
  const favoriteReturnFocusRef = useRef<HTMLElement | null>(null);
  const favoriteFallbackFocusRef = useRef<HTMLElement | null>(null);
  const favoriteFocusIdRef = useRef<number | null>(null);
  const insightFocusIdRef = useRef<number | null>(null);
  const shouldRestoreFavoriteFocusRef = useRef(false);
  const previousPathnameRef = useRef<string | null>(null);

  useEffect(() => {
    function syncExplorationWithViewport() {
      setIsCompactWorkspace(window.innerWidth <= 1279);
    }
    window.addEventListener('resize', syncExplorationWithViewport);
    return () => window.removeEventListener('resize', syncExplorationWithViewport);
  }, []);
  useEffect(() => {
    if (isMyPageRoute || isInsightsRoute || isNewsRoute) setPanelView('standard');
  }, [isMyPageRoute, isInsightsRoute, isNewsRoute, location.pathname]);
  const viewport = useMapViewport(initialMapLevel);
  const markerData = useMapMarkers(viewport.viewport);
  const detail = useComplexDetail();
  const selectComplex = detail.selectComplex;
  const closeComplexDetail = detail.closeDetail;
  useEffect(() => {
    const previousPathname = previousPathnameRef.current;
    previousPathnameRef.current = location.pathname;
    if (
      isMyPageRoute
      && detail.selectedComplex != null
      && (previousPathname == null || previousPathname !== location.pathname)
    ) closeComplexDetail();
  }, [closeComplexDetail, detail.selectedComplex, isMyPageRoute, location.pathname]);
  const favorite = useFavoriteComplex(detail.complexDetail?.complexId);
  useEffect(() => {
    if (detail.selectedComplex != null) setPanelView((current) => current === 'collapsed' ? 'standard' : current);
  }, [detail.selectedComplex]);
  const search = useComplexSearch({
    focusMap: viewport.focusMap,
    selectComplex: detail.selectComplex,
  });
  const region = useRegionExplorer({
    focusMap: viewport.focusMap,
    initialRegionLoad,
    onComplexSelect: detail.selectComplex,
  });
  const handleMapRegionSelect = region.handleMapRegionSelect;
  const sidebarMode: SidebarMode = detail.selectedComplex == null
    ? search.isSearchPanelActive ? 'search' : isNewsRoute ? 'news' : isInsightsRoute ? 'insight' : 'region'
    : 'detail';
  const workspacePanelMode = detail.selectedComplex != null
    ? 'detail'
    : isMyPageRoute ? 'my-page' : sidebarMode;
  const isPanelHiddenForChat = isChatOpen && isCompactWorkspace;
  const isWorkspacePanelOpen = panelView !== 'collapsed' && !isPanelHiddenForChat;
  const visibleMarkerData = useMemo(() => {
    if (markerData.markers?.kind !== 'complex') return { markers: markerData.markers, hiddenCount: 0 };
    const result = declutterComplexMarkers(markerData.markers.markers, detail.selectedComplex, viewport.viewport.level);
    return { markers: { ...markerData.markers, markers: result.markers }, hiddenCount: result.hiddenCount };
  }, [detail.selectedComplex, markerData.markers, viewport.viewport.level]);
  const chatUiContext = useMemo<ChatUiContext>(() => ({
    mapViewport: viewport.viewport,
    ...(detail.selectedComplex?.complexId != null && detail.selectedComplex.parcelId != null
      ? {
        selectedComplex: {
          complexId: detail.selectedComplex.complexId,
          parcelId: detail.selectedComplex.parcelId,
        },
      }
      : {}),
  }), [detail.selectedComplex, viewport.viewport]);

  const handleRegionMarkerSelect = useCallback((marker: RegionMapMarker) => {
    setPanelView('standard');
    handleMapRegionSelect(marker, viewport.viewport.level);
  }, [handleMapRegionSelect, viewport.viewport.level]);

  function toggleExploration() {
    if (isWorkspacePanelOpen) {
      setPanelView('collapsed');
      panelToggleRef.current?.focus();
      return;
    }
    if (isCompactWorkspace) setIsChatOpen(false);
    setPanelView('standard');
    if (detail.selectedComplex == null && !isMyPageRoute) {
      queueMicrotask(() => searchInputRef.current?.focus());
    }
  }

  function startSearch() {
    if (isCompactWorkspace) setIsChatOpen(false);
    if (isMyPageRoute) navigate('/');
    closeComplexDetail();
    setPanelView('standard');
  }

  const dismissMobileDetail = useCallback(() => {
    closeComplexDetail();
    if (isMyPageRoute) navigate('/');
    if (isInsightsRoute) setPanelView('standard');
    else {
      setPanelView('collapsed');
      queueMicrotask(() => panelToggleRef.current?.focus());
    }
  }, [closeComplexDetail, isInsightsRoute, isMyPageRoute, navigate]);

  const closeDetail = useCallback(() => {
    if (isMyPageRoute) shouldRestoreFavoriteFocusRef.current = true;
    closeComplexDetail();
  }, [closeComplexDetail, isMyPageRoute]);

  useEffect(() => {
    if (detail.selectedComplex != null || !shouldRestoreFavoriteFocusRef.current) return;
    shouldRestoreFavoriteFocusRef.current = false;
    queueMicrotask(() => {
      const previousTrigger = favoriteReturnFocusRef.current;
      if (previousTrigger?.isConnected) {
        previousTrigger.focus();
        return;
      }
      favoriteFallbackFocusRef.current?.focus();
    });
  }, [detail.selectedComplex]);

  const handleFavoriteSelect = useCallback((complexId: number, trigger: HTMLElement) => {
    favoriteReturnFocusRef.current = trigger;
    favoriteFallbackFocusRef.current = trigger.closest('.my-page-panel')
      ?.querySelector<HTMLElement>('.my-page-route-nav a[aria-current="page"]') ?? null;
    favoriteFocusIdRef.current = complexId;
    selectComplex({ parcelId: null, complexId });
    setPanelView('standard');
  }, [selectComplex]);

  const focusMap = viewport.focusMap;
  useEffect(() => {
    const focusId = favoriteFocusIdRef.current;
    const complex = detail.complexDetail;
    if (
      focusId == null
      || complex?.complexId !== focusId
      || complex.latitude == null
      || complex.longitude == null
    ) return;
    favoriteFocusIdRef.current = null;
    focusMap(complex.latitude, complex.longitude, 4, SEARCH_FOCUS_DELTA);
  }, [detail.complexDetail, focusMap]);

  useEffect(() => {
    const focusId = insightFocusIdRef.current;
    const complex = detail.complexDetail;
    if (focusId == null) return;
    if (detail.detailState === 'error' || detail.selectedComplex == null) {
      insightFocusIdRef.current = null;
      return;
    }
    if (
      complex?.complexId !== focusId
      || complex.latitude == null
      || complex.longitude == null
    ) return;
    insightFocusIdRef.current = null;
    focusMap(complex.latitude, complex.longitude, 4, SEARCH_FOCUS_DELTA);
  }, [detail.complexDetail, detail.detailState, detail.selectedComplex, focusMap]);

  const handleInsightSelect = useCallback((selection: ComplexSelection) => {
    insightFocusIdRef.current = selection.complexId;
    selectComplex(selection);
  }, [selectComplex]);

  const closeMyPage = useCallback(() => {
    navigate('/');
    setPanelView('collapsed');
    queueMicrotask(() => panelToggleRef.current?.focus());
  }, [navigate]);

  const handleChatUiAction = useCallback((action: ChatAction) => {
    if (action.type === 'focusComplex') {
      executeFocusComplexAction(
        action, focusMap, detail.selectComplex, SEARCH_FOCUS_DELTA,
      );
      return true;
    }
    if (consumedMapActionIds.current.has(action.actionId)) return false;
    consumedMapActionIds.current.add(action.actionId);
    focusMap(
      action.center.lat,
      action.center.lng,
      action.level,
      SEARCH_FOCUS_DELTA,
    );
    setMapUiCommand({
      type: 'showNearbyCategory',
      actionId: action.actionId,
      category: action.category,
    });
    return true;
  }, [detail, focusMap]);

  const handleMapUiCommandConsumed = useCallback((actionId: string) => {
    setMapUiCommand((current) => current?.actionId === actionId ? null : current);
  }, []);
  const retryRegionAndMarkers = useCallback(() => {
    region.retryRegion();
    if (markerData.markerState === 'error') markerData.retryMarkers();
  }, [markerData, region]);
  const retrySearchAndMarkers = useCallback(() => {
    search.retrySearch();
    if (markerData.markerState === 'error') markerData.retryMarkers();
  }, [markerData, search]);
  const retryDetailAndMarkers = useCallback(() => {
    detail.retryDetail();
    if (markerData.markerState === 'error') markerData.retryMarkers();
  }, [detail, markerData]);
  const suppressMarkerFeedback = markerData.markerState === 'error' && (
    (detail.selectedComplex != null && detail.detailState === 'error')
    || (sidebarMode === 'search' && search.searchState === 'error')
    || (sidebarMode === 'region' && region.regionState === 'error')
  );

  const isExplorationPanelOpen = isWorkspacePanelOpen && (!isMyPageRoute || detail.selectedComplex != null);

  const panelResizeControl = (
    <button
      className="workspace-resize-button"
      type="button"
      aria-label={panelView === 'expanded' ? '패널 작게 보기' : '패널 넓게 보기'}
      onClick={() => setPanelView(panelView === 'expanded' ? 'standard' : 'expanded')}
    >
      {panelView === 'expanded' ? <CollapseIcon aria-hidden="true" /> : <ExpandIcon aria-hidden="true" />}
      <span>{panelView === 'expanded' ? '작게' : '크게'}</span>
    </button>
  );

  return (
    <main
      className="app-shell"
      data-chat-open={isChatOpen ? 'true' : 'false'}
      data-ui-surface="map-first"
    >
      <h1 className="sr-only">홈서치 아파트 실거래 지도</h1>
      <AppHeader
        isChatOpen={isChatOpen}
        chatConversationStore={chatConversationStore}
        chatDetailState={detail.detailState}
        chatUiContext={chatUiContext}
        onChatOpenChange={setIsChatOpen}
        onUiAction={handleChatUiAction}
      />

      <div
        className="map-workspace"
        data-exploration-open={isWorkspacePanelOpen ? 'true' : 'false'}
        data-panel-size={panelView === 'expanded' ? 'expanded' : 'standard'}
        data-layout-region="map-workspace"
        data-sidebar-mode={workspacePanelMode}
      >
        <SearchToolbar
          expanded={isWorkspacePanelOpen}
          panelId={isMyPageRoute && detail.selectedComplex == null ? 'my-page-panel' : 'exploration-panel'}
          hasSelection={detail.selectedComplex != null}
          inputRef={searchInputRef}
          toggleRef={panelToggleRef}
          onToggle={toggleExploration}
          onFocus={() => {
            if (isCompactWorkspace) setIsChatOpen(false);
            if (detail.selectedComplex == null) setPanelView('standard');
          }}
          onInputChange={(value) => { startSearch(); search.handleSearchInputChange(value); }}
          onSubmit={(event) => { startSearch(); search.handleSearchSubmit(event); }}
        />
        <div className="workspace-panel" hidden={!isWorkspacePanelOpen}>
          {workspacePanelMode === 'detail' ? null : (
            <div className="workspace-panel-controls">
              <span>{workspacePanelMode === 'my-page' ? '내 정보' : '탐색'}</span>
              {panelResizeControl}
            </div>
          )}
          <FeatureErrorBoundary feature="exploration">
            <section
              id="exploration-panel"
              aria-label="탐색 패널"
              aria-hidden={!isExplorationPanelOpen}
              className="exploration-panel"
              data-sidebar-mode={sidebarMode}
              data-ui-layer="exploration-panel"
              hidden={!isExplorationPanelOpen}
            >
              <div hidden={sidebarMode === 'detail'}>
                <MapModeNavigation
                  activeMetric={sidebarMode === 'insight' ? insightMetric : null}
                  insightSearch={isInsightsRoute || isNewsRoute ? location.search : ''}
                  isNewsActive={sidebarMode === 'news'}
                  isRegionActive={sidebarMode === 'region'}
                  onModeSelect={search.endSearch}
                />
              </div>
              {detail.selectedComplex == null ? null : (
                <FeatureErrorBoundary feature="complex-detail">
                  <DetailSidebar
                    panelResizeControl={panelResizeControl}
                    complexDetail={detail.complexDetail}
                    detailError={detail.detailError}
                    detailState={detail.detailState}
                    favoriteError={favorite.favoriteError}
                    favoriteLiveMessage={favorite.liveMessage}
                    favoriteState={favorite.favoriteState}
                    onBack={closeDetail}
                    onClose={dismissMobileDetail}
                    onComplexSelect={detail.selectComplex}
                    onRetryDetail={retryDetailAndMarkers}
                    onRetryTrades={detail.retryTrades}
                    onRetryTrend={detail.retryTrend}
                    onFavoriteToggle={favorite.onFavoriteToggle}
                    onRetryFavorite={favorite.onRetryFavorite}
                    onLoadMoreTrades={detail.loadMoreTrades}
                    parcelComplexes={detail.parcelComplexes}
                    parcelTrades={detail.parcelTrades}
                    tradeTrend={detail.tradeTrend}
                    tradeAreas={detail.tradeAreas}
                    selectedExclArea={detail.selectedExclArea}
                    areaError={detail.areaError}
                    areaState={detail.areaState}
                    tradeRows={detail.tradeRows}
                    tradeError={detail.tradeError}
                    tradeMoreState={detail.tradeMoreState}
                    tradeState={detail.tradeState}
                    trendError={detail.trendError}
                    trendState={detail.trendState}
                    onRetryTradeAreas={detail.retryTradeAreas}
                    onExclAreaChange={detail.selectExclArea}
                  />
                </FeatureErrorBoundary>
              )}
              <SearchResultsSection
                complexSuggestions={search.complexSuggestions}
                hidden={sidebarMode !== 'search'}
                onResultSelect={search.handleSearchResultSelect}
                onRetry={retrySearchAndMarkers}
                onSuggestionSelect={search.handleSuggestionSelect}
                queryGuidance={search.queryGuidance}
                searchError={search.searchError}
                searchResults={search.searchResults}
                searchState={search.searchState}
                suggestionState={search.suggestionState}
              />
              <RegionExplorerSection
                hidden={sidebarMode !== 'region'}
                onComplexSelect={region.handleRegionComplexSelect}
                onLoadRootRegions={region.loadRootRegions}
                onRegionSelect={region.handleRegionSelect}
                onRegionTrailSelect={region.handleRegionTrailSelect}
                onRetry={retryRegionAndMarkers}
                regionComplexes={region.regionComplexes}
                regionDetail={region.regionDetail}
                regionError={region.regionError}
                regionState={region.regionState}
                regionTrail={region.regionTrail}
                rootRegions={region.rootRegions}
              />
              <InsightRailContent
                active={sidebarMode === 'insight'}
                detailOpen={detail.selectedComplex != null}
                onFocusNationwide={viewport.focusNationwide}
                onFocusRegion={(latitude, longitude) => viewport.focusMap(latitude, longitude, 9, 0.2)}
                onSelectComplex={handleInsightSelect}
              />
              <NewsRailContent active={sidebarMode === 'news'} />
            </section>
          </FeatureErrorBoundary>

          {isMyPageRoute ? (
            <FeatureErrorBoundary feature="my-page">
              <MyPagePanel
                hidden={!isWorkspacePanelOpen || detail.selectedComplex != null}
                onClose={closeMyPage}
                onExplore={closeMyPage}
                onFavoriteSelect={handleFavoriteSelect}
              />
            </FeatureErrorBoundary>
          ) : null}

        </div>

        <div className="map-column" data-layout-region="map-column">
          <FeatureErrorBoundary feature="filters">
            <FilterPanel
              hasActiveFilters={markerData.hasActiveFilters}
              filters={markerData.markerFilters}
              onChange={markerData.setMarkerFilters}
              onReset={markerData.resetMarkerFilters}
            />
          </FeatureErrorBoundary>
          <FeatureErrorBoundary feature="map">
            <MapWorkspace
            appKey={kakaoMapAppKey}
            focusTarget={viewport.mapFocusTarget}
            initialLevel={initialMapLevel}
            markerError={markerData.markerError}
            markerState={markerData.markerState}
            markers={visibleMarkerData.markers}
            hiddenMarkerCount={visibleMarkerData.hiddenCount}
            selectedComplex={detail.selectedComplex}
            viewport={viewport.viewport}
            uiCommand={mapUiCommand}
            onComplexMarkerSelect={detail.selectComplex}
            hasActiveFilters={markerData.hasActiveFilters}
            onFilterReset={markerData.resetMarkerFilters}
            onRegionMarkerSelect={handleRegionMarkerSelect}
            onRetryMarkers={markerData.retryMarkers}
            onViewportChange={viewport.handleViewportChange}
            onZoomIn={viewport.handleZoomIn}
            onZoomOut={viewport.handleZoomOut}
            onUiCommandConsumed={handleMapUiCommandConsumed}
            suppressMarkerFeedback={suppressMarkerFeedback}
            />
          </FeatureErrorBoundary>
        </div>
      </div>
      <PublicFooter compact />
    </main>
  );
}

function isMyPagePath(pathname: string): boolean {
  return pathname === '/my' || pathname.startsWith('/my/');
}

function getConfiguredKakaoMapAppKey(): string {
  return import.meta.env.VITE_KAKAO_MAP_APP_KEY ?? '';
}
