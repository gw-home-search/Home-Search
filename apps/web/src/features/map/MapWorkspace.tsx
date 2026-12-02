import { useEffect, useMemo, useRef, useState } from 'react';

import type {
  ComplexSelection,
  MapDisplayMode,
  MapFocusTarget,
  MapUiCommand,
  MapViewport,
} from '../../app/mapAppTypes';
import type { MapMarkersResult } from './api/fetchMapMarkers';
import { useKakaoMapRuntime } from './kakao/useKakaoMapRuntime';
import { useKakaoMarkerOverlays } from './kakao/useKakaoMarkerOverlays';
import { useKakaoNearbyPlaceOverlays } from './kakao/useKakaoNearbyPlaceOverlays';
import { useKakaoRoadview } from './kakao/useKakaoRoadview';
import { useKakaoDistanceMeasure } from './kakao/useKakaoDistanceMeasure';
import { RoadviewPane } from './tools/RoadviewPane';
import { MapOverlayPanels } from './MapOverlayPanels';
import { MapControlRail } from './controls/MapControlRail';
import { DistanceMeasureBar } from './tools/DistanceMeasureBar';
import type { MapPoint } from './tools/mapToolTypes';
import { useMapToolState } from './tools/useMapToolState';
import { NearbyPlaceInfoBar } from '../nearby-places/NearbyPlaceInfoBar';
import type { NearbyPlaceCategory } from '../nearby-places/api/nearbyPlaces';
import { createMapNearbyPlaces } from '../nearby-places/mapNearbyPlaces';
import { useViewportNearbyPlaces } from '../nearby-places/useViewportNearbyPlaces';
import type { RequestFailure } from '../../shared/http/requestFailure';

type ComplexMapMarker = Extract<MapMarkersResult, { kind: 'complex' }>['markers'][number];
type RegionMapMarker = Extract<MapMarkersResult, { kind: 'region' }>['markers'][number];

type MapWorkspaceProps = {
  hasActiveFilters: boolean;
  appKey: string;
  focusTarget: MapFocusTarget | null;
  initialLevel: number;
  markerError: RequestFailure | null;
  markerState: 'loading' | 'ready' | 'empty' | 'error';
  markers: MapMarkersResult | null;
  hiddenMarkerCount: number;
  selectedComplex: ComplexSelection | null;
  viewport: MapViewport;
  uiCommand: MapUiCommand | null;
  onComplexMarkerSelect: (marker: ComplexMapMarker) => void;
  onFilterReset: () => void;
  onRegionMarkerSelect: (marker: RegionMapMarker) => void;
  onRetryMarkers: () => void;
  onViewportChange: (viewport: MapViewport) => void;
  onZoomIn: () => void;
  onZoomOut: () => void;
  onUiCommandConsumed: (actionId: string) => void;
  suppressMarkerFeedback?: boolean;
};

export function MapWorkspace({
  hasActiveFilters,
  appKey,
  focusTarget,
  initialLevel,
  markerError,
  markerState,
  markers,
  hiddenMarkerCount,
  selectedComplex,
  viewport,
  uiCommand,
  onComplexMarkerSelect,
  onFilterReset,
  onRegionMarkerSelect,
  onRetryMarkers,
  onViewportChange,
  onZoomIn,
  onZoomOut,
  onUiCommandConsumed,
  suppressMarkerFeedback = false,
}: MapWorkspaceProps) {
  const [roadviewHost, setRoadviewHost] = useState<HTMLDivElement | null>(null);
  const [mapRuntimeRetrySequence, setMapRuntimeRetrySequence] = useState(0);
  const [mapDisplayMode, setMapDisplayMode] = useState<MapDisplayMode>('roadmap');
  const toolToggleRef = useRef<HTMLButtonElement>(null);
  const mapTools = useMapToolState();
  const exitActiveTool = mapTools.exitActiveTool;
  const [facilityCategories, setFacilityCategories] = useState<NearbyPlaceCategory[]>([]);
  const [selectedNearbyPlaceId, setSelectedNearbyPlaceId] = useState<string | null>(null);
  const { hostRef, map, maps, runtimeState, runtimeError } = useKakaoMapRuntime({
    activeTool: mapTools.activeTool,
    appKey,
    cadastralEnabled: mapTools.cadastralEnabled,
    focusTarget,
    initialLevel,
    level: viewport.level,
    mapDisplayMode,
    retrySequence: mapRuntimeRetrySequence,
    onViewportChange,
  });
  const facilitiesEnabled = runtimeState === 'ready'
    && facilityCategories.length > 0
    && mapTools.activeTool !== 'roadview';
  const nearbyPlaces = useViewportNearbyPlaces(viewport, facilityCategories, facilitiesEnabled);
  const visibleNearbyPlaces = useMemo(
    () => createMapNearbyPlaces(nearbyPlaces.data, facilityCategories),
    [facilityCategories, nearbyPlaces.data],
  );
  const selectedNearbyPlace = visibleNearbyPlaces
    .find((item) => item.place.placeId === selectedNearbyPlaceId)?.place ?? null;
  const roadviewInitialPoint = useMemo(
    () => resolveRoadviewInitialPoint(markers, selectedComplex, focusTarget),
    [focusTarget, markers, selectedComplex],
  );

  useKakaoMarkerOverlays({
    activeTool: mapTools.activeTool,
    level: viewport.level,
    map,
    maps,
    markers,
    runtimeState,
    selectedComplex,
    onComplexMarkerSelect,
    onRegionMarkerSelect,
  });
  useKakaoNearbyPlaceOverlays({
    facilitiesEnabled,
    map,
    maps,
    nearbyPlaces: visibleNearbyPlaces,
    runtimeState,
    selectedNearbyPlaceId,
    onNearbyPlaceSelect: setSelectedNearbyPlaceId,
  });
  useKakaoRoadview({
    active: mapTools.activeTool === 'roadview',
    initialPoint: roadviewInitialPoint,
    map,
    maps,
    roadviewHost,
    onStateChange: mapTools.setRoadviewState,
  });
  useKakaoDistanceMeasure({
    active: mapTools.activeTool === 'distance',
    map,
    maps,
    state: mapTools.distance,
    onLengthChange: mapTools.setDistanceLength,
    onPointAdd: mapTools.addDistancePoint,
  });

  useEffect(() => {
    if (mapTools.activeTool === 'roadview') setSelectedNearbyPlaceId(null);
  }, [mapTools.activeTool]);

  useEffect(() => {
    if (uiCommand == null) return;
    exitActiveTool();
    setFacilityCategories([uiCommand.category]);
    setSelectedNearbyPlaceId(null);
    onUiCommandConsumed(uiCommand.actionId);
  }, [exitActiveTool, onUiCommandConsumed, uiCommand]);

  return (
    <section
      aria-label="지도 화면"
      className="map-surface"
      data-cadastral-visible={mapTools.cadastralEnabled}
      data-map-display-mode={mapDisplayMode}
      data-map-level={viewport.level}
      data-map-tool={mapTools.activeTool}
      data-facilities-active={facilityCategories.length > 0}
    >
      <div className="kakao-map-stage">
        <div
          ref={hostRef}
          aria-label="카카오 지도 화면"
          className="kakao-map-host"
          data-kakao-map-state={runtimeState}
          hidden={mapTools.activeTool === 'roadview'}
        />
        {mapTools.activeTool === 'roadview' ? (
          <RoadviewPane
            ref={setRoadviewHost}
            state={mapTools.roadviewState}
            onClose={mapTools.exitActiveTool}
          />
        ) : null}
      </div>

      {mapTools.activeTool === 'roadview' ? null : (
        <MapControlRail
          activeTool={mapTools.activeTool}
          cadastralEnabled={mapTools.cadastralEnabled}
          facilityCategories={facilityCategories}
          facilityLoading={nearbyPlaces.state === 'loading'}
          disabled={runtimeState !== 'ready'}
          displayMode={mapDisplayMode}
          level={viewport.level}
          toolToggleRef={toolToggleRef}
          onCadastralChange={mapTools.setCadastralEnabled}
          onFacilityCategoriesChange={(categories) => {
            setFacilityCategories(categories);
            setSelectedNearbyPlaceId(null);
          }}
          onDisplayModeChange={setMapDisplayMode}
          onToolModeChange={mapTools.changeTool}
          onZoomIn={onZoomIn}
          onZoomOut={onZoomOut}
        />
      )}

      {mapTools.activeTool === 'distance' ? (
        <DistanceMeasureBar
          state={mapTools.distance}
          onComplete={mapTools.completeDistance}
          onExit={mapTools.exitActiveTool}
          onReset={mapTools.resetDistance}
          onUndo={mapTools.undoDistancePoint}
        />
      ) : null}

      {facilityCategories.length > 0 && mapTools.activeTool !== 'roadview' ? (
        <NearbyPlaceInfoBar
          place={selectedNearbyPlace}
          state={nearbyPlaces.state}
          onRetry={nearbyPlaces.retry}
        />
      ) : null}

      {mapTools.activeTool === 'roadview' ? null : (
        <MapOverlayPanels
          hasActiveFilters={hasActiveFilters}
          bounds={viewport.bounds}
          cadastralEnabled={mapTools.cadastralEnabled}
          mapRuntimeError={runtimeError}
          mapRuntimeState={runtimeState}
          markerError={markerError}
          markerState={markerState}
          suppressMarkerFeedback={suppressMarkerFeedback}
          level={viewport.level}
          markers={markers}
          hiddenMarkerCount={hiddenMarkerCount}
          selectedComplex={selectedComplex}
          onComplexMarkerSelect={onComplexMarkerSelect}
          onRegionMarkerSelect={onRegionMarkerSelect}
          onRetryMarkers={onRetryMarkers}
          onRetryMap={() => setMapRuntimeRetrySequence((current) => current + 1)}
          onResetFilters={onFilterReset}
        />
      )}
    </section>
  );
}

function resolveRoadviewInitialPoint(
  markers: MapMarkersResult | null,
  selectedComplex: ComplexSelection | null,
  focusTarget: MapFocusTarget | null,
): MapPoint | null {
  if (markers?.kind === 'complex' && selectedComplex) {
    const selectedMarker = markers.markers.find((marker) =>
      marker.parcelId === selectedComplex.parcelId
      && (selectedComplex.complexId == null || marker.complexId === selectedComplex.complexId));
    if (selectedMarker) return { lat: selectedMarker.lat, lng: selectedMarker.lng };
  }
  return focusTarget ? { lat: focusTarget.lat, lng: focusTarget.lng } : null;
}
