import { act } from 'react';
import { createRoot, type Root } from 'react-dom/client';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import type { ComplexSelection } from '../../../app/mapAppTypes';
import type { MapMarkersResult } from '../api/fetchMapMarkers';
import type { KakaoCustomOverlay, KakaoMap, KakaoMapsApi } from './loadKakaoMapSdk';
import { useKakaoMarkerOverlays } from './useKakaoMarkerOverlays';

const MARKERS: Extract<MapMarkersResult, { kind: 'complex' }> = {
  kind: 'complex',
  markers: [
    { parcelId: 1, complexId: 101, name: '첫 단지', lat: 37.1, lng: 127.1, latestDealAmount: 100000, unitCntSum: 500 },
    { parcelId: 2, complexId: 202, name: '둘째 단지', lat: 37.2, lng: 127.2, latestDealAmount: 90000, unitCntSum: 300 },
  ],
};

describe('useKakaoMarkerOverlays 마커 lifecycle', () => {
  let host: HTMLDivElement;
  let root: Root;
  let fake: ReturnType<typeof createFakeOverlayRuntime>;

  beforeEach(() => {
    host = document.createElement('div');
    root = createRoot(host);
    fake = createFakeOverlayRuntime();
  });

  afterEach(() => {
    act(() => root.unmount());
    vi.unstubAllGlobals();
  });

  it('같은 marker key의 selection 변경은 overlay를 재생성하지 않고 DOM 상태만 갱신한다', async () => {
    await renderProbe(root, fake, MARKERS, null);
    const firstOverlay = fake.overlays[0];
    expect(fake.overlays).toHaveLength(2);
    expect(firstOverlay?.content.dataset.state).toBe('idle');

    await renderProbe(root, fake, MARKERS, { parcelId: 1, complexId: 101 });

    expect(fake.overlays).toHaveLength(2);
    expect(fake.overlays[0]).toBe(firstOverlay);
    expect(firstOverlay?.content.dataset.state).toBe('selected');
    expect(firstOverlay?.content.getAttribute('aria-pressed')).toBe('true');
  });

  it('새 선택과 패널 크기 변경 때 가려진 마커를 드러내고 데이터 갱신은 사용자 이동을 되돌리지 않는다', async () => {
    const frames: FrameRequestCallback[] = [];
    const resizeCallbacks: Array<() => void> = [];
    vi.stubGlobal('requestAnimationFrame', (callback: FrameRequestCallback) => { frames.push(callback); return frames.length; });
    vi.stubGlobal('cancelAnimationFrame', vi.fn());
    vi.stubGlobal('ResizeObserver', class {
      constructor(callback: () => void) { resizeCallbacks.push(callback); }
      observe() {}
      disconnect() {}
    });
    const workspace = document.createElement('div');
    workspace.className = 'map-workspace';
    const panel = document.createElement('div');
    panel.className = 'workspace-panel';
    workspace.append(panel);
    document.body.append(workspace);
    vi.spyOn(workspace, 'getBoundingClientRect').mockReturnValue(new DOMRect(0, 0, 390, 844));
    const panelRect = vi.spyOn(panel, 'getBoundingClientRect').mockReturnValue(new DOMRect(8, 462, 374, 354));
    const panBy = vi.fn();
    Object.assign(fake.map, { panBy });
    await renderProbe(root, fake, MARKERS, null);
    const marker = fake.overlays[0]!.content;
    workspace.append(marker);
    const markerRect = vi.spyOn(marker, 'getBoundingClientRect').mockReturnValue(new DOMRect(145, 400, 100, 80));
    const selection = { parcelId: 1, complexId: 101 };
    await renderProbe(root, fake, MARKERS, selection);
    frames.splice(0).forEach(callback => callback(0));
    expect(panBy).toHaveBeenCalledWith(0, expect.any(Number));
    expect(panBy.mock.calls[0]![1]).toBeGreaterThan(0);

    markerRect.mockReturnValue(new DOMRect(145, 320, 100, 80));
    panelRect.mockReturnValue(new DOMRect(8, 350, 374, 466));
    resizeCallbacks.at(-1)?.();
    frames.splice(0).forEach(callback => callback(0));
    expect(panBy).toHaveBeenCalledTimes(2);

    markerRect.mockReturnValue(new DOMRect(145, -100, 100, 80));
    await renderProbe(root, fake, { ...MARKERS }, selection);
    frames.splice(0).forEach(callback => callback(0));
    expect(panBy).toHaveBeenCalledTimes(2);
    workspace.remove();
  });

  it('marker가 제거되면 해당 overlay만 map에서 해제한다', async () => {
    await renderProbe(root, fake, MARKERS, null);
    const [retained, removed] = fake.overlays;

    await renderProbe(root, fake, { ...MARKERS, markers: [MARKERS.markers[0]!] }, null);

    expect(removed?.setMap).toHaveBeenLastCalledWith(null);
    expect(retained?.setMap).not.toHaveBeenCalledWith(null);
  });

  it('unmount하면 남아 있는 모든 overlay를 해제한다', async () => {
    await renderProbe(root, fake, MARKERS, null);
    const overlays = [...fake.overlays];

    act(() => root.unmount());

    overlays.forEach((overlay) => expect(overlay.setMap).toHaveBeenLastCalledWith(null));
    root = createRoot(host);
  });
});

function Probe({
  fake,
  markers,
  selectedComplex,
}: {
  fake: ReturnType<typeof createFakeOverlayRuntime>;
  markers: MapMarkersResult;
  selectedComplex: ComplexSelection | null;
}) {
  useKakaoMarkerOverlays({
    activeTool: 'none',
    level: 4,
    map: fake.map,
    maps: fake.maps,
    markers,
    runtimeState: 'ready',
    selectedComplex,
    onComplexMarkerSelect: fake.onComplexMarkerSelect,
    onRegionMarkerSelect: fake.onRegionMarkerSelect,
  });
  return null;
}

async function renderProbe(
  root: Root,
  fake: ReturnType<typeof createFakeOverlayRuntime>,
  markers: MapMarkersResult,
  selectedComplex: ComplexSelection | null,
): Promise<void> {
  await act(async () => {
    root.render(<Probe fake={fake} markers={markers} selectedComplex={selectedComplex} />);
  });
}

function createFakeOverlayRuntime() {
  const overlays: Array<KakaoCustomOverlay & { content: HTMLButtonElement }> = [];
  const map = {} as KakaoMap;
  const maps = {
    LatLng: class {
      constructor(_lat: number, _lng: number) {}
    },
    CustomOverlay: class {
      content: HTMLButtonElement;
      setMap = vi.fn();
      constructor(options: { content: HTMLElement | string }) {
        this.content = options.content as HTMLButtonElement;
        overlays.push(this);
      }
    },
  } as unknown as KakaoMapsApi;
  return {
    map,
    maps,
    overlays,
    onComplexMarkerSelect: vi.fn(),
    onRegionMarkerSelect: vi.fn(),
  };
}
