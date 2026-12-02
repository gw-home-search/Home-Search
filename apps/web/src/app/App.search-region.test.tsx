import { act } from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import {
  createFakeKakaoSdk,
  deferred,
  errorResponse,
  flushAsyncState,
  jsonResponse,
  renderApp,
  resetAppTestState,
  resolveApiUrl,
  submitForm,
  unmount,
  waitForMillis,
} from './appTestHarness';

describe('App 검색과 지역', () => {
  afterEach(resetAppTestState);

  it('검색 진입점에서 지역 내비게이션을 열 수 있다', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(jsonResponse([])));

    const { root, rootElement } = await renderApp();
    await flushAsyncState();
    await act(async () => rootElement.querySelector<HTMLButtonElement>('button[aria-label="검색 패널 열기"]')?.click());

    const explorationPanel = rootElement.querySelector<HTMLElement>('#exploration-panel');
    const regionPanel = rootElement.querySelector<HTMLElement>('#exploration-panel-region');

    expect(rootElement.querySelector('[role="tablist"]')).toBeNull();
    expect(explorationPanel?.getAttribute('aria-label')).toBe('탐색 패널');
    expect(
      Array.from(explorationPanel?.querySelectorAll('p') ?? [])
        .some((element) => element.textContent?.trim() === '탐색'),
    ).toBe(false);
    expect(regionPanel?.getAttribute('aria-label')).toBe('지역 탐색 패널');
    expect(
      Array.from(regionPanel?.querySelectorAll('p') ?? [])
        .some((element) => element.textContent?.trim() === '지역'),
    ).toBe(false);
    expect(rootElement.querySelector('input[aria-label="단지 검색"]')).not.toBeNull();
    expect(rootElement.querySelector('#exploration-panel-region')?.hasAttribute('hidden')).toBe(false);

    unmount(root);
  });

  it('같은 지역 URL을 선택해도 검색을 끝내고 늦은 추천 응답을 무시한다', async () => {
    const suggestionRequest = deferred<Response>();
    const fetchMock = vi.fn<typeof fetch>((input) => (
      String(input).includes('/api/v1/search/complexes/suggestions?q=Sample')
        ? suggestionRequest.promise
        : Promise.resolve(jsonResponse([]))
    ));
    vi.stubGlobal('fetch', fetchMock);
    const { root, rootElement } = await renderApp();
    await flushAsyncState();
    const input = rootElement.querySelector<HTMLInputElement>('input[aria-label="단지 검색"]');
    await act(async () => {
      if (input) {
        input.value = 'Sample';
        input.dispatchEvent(new Event('input', { bubbles: true }));
      }
    });
    await waitForMillis(350);
    expect(window.location.pathname).toBe('/');
    expect(rootElement.querySelector<HTMLElement>('#exploration-panel')?.dataset.sidebarMode).toBe('search');

    await act(async () => rootElement.querySelector<HTMLAnchorElement>('a[aria-label="지역 탐색"]')?.click());
    expect(window.location.pathname).toBe('/');
    expect(rootElement.querySelector<HTMLElement>('#exploration-panel')?.dataset.sidebarMode).toBe('region');
    expect(input?.value).toBe('Sample');
    const request = fetchMock.mock.calls.find(([url]) => String(url).includes('/complexes/suggestions?q=Sample'));
    expect(request?.[1]?.signal?.aborted).toBe(true);

    await act(async () => suggestionRequest.resolve(jsonResponse([])));
    await flushAsyncState();
    expect(rootElement.querySelector<HTMLElement>('#exploration-panel')?.dataset.sidebarMode).toBe('region');
    unmount(root);
  });

  it('단지 입력은 debounce suggestion만 호출하고 submit 후 검색 목록 모드로 전환한다', async () => {
    const fetchMock = vi.fn((url: RequestInfo | URL) => {
      const requestUrl = String(url);

      if (requestUrl === resolveApiUrl('/api/v1/map/regions')) {
        return Promise.resolve(jsonResponse([]));
      }

      if (requestUrl === resolveApiUrl('/api/v1/search/complexes/suggestions?q=Sample')) {
        return Promise.resolve(jsonResponse([]));
      }

      if (requestUrl === resolveApiUrl('/api/v1/search/complexes?q=Sample')) {
        return Promise.resolve(jsonResponse([
          {
            complexId: 501,
            complexName: 'Sample Apartment',
            parcelId: 1001,
            latitude: 37.5123,
            longitude: 127.0456,
            address: 'Sample address',
          },
        ]));
      }

      return Promise.resolve(errorResponse(404));
    });
    vi.stubGlobal('fetch', fetchMock);

    const { root, rootElement } = await renderApp();
    await flushAsyncState();

    const searchInput = rootElement.querySelector<HTMLInputElement>(
      'input[aria-label="단지 검색"]',
    );
    await act(async () => {
      if (searchInput) {
        searchInput.value = 'Sample';
        searchInput.dispatchEvent(new Event('input', { bubbles: true }));
      }
    });
    await waitForMillis(350);
    await flushAsyncState();

    expect(fetchMock).toHaveBeenCalledWith(
      resolveApiUrl('/api/v1/search/complexes/suggestions?q=Sample'),
      expect.objectContaining({ method: 'GET' }),
    );
    expect(fetchMock.mock.calls.some(([url]) => (
      String(url) === resolveApiUrl('/api/v1/search/complexes?q=Sample')
    ))).toBe(false);

    const searchForm = rootElement.querySelector<HTMLFormElement>('form[aria-label="단지 검색"]');
    await act(async () => submitForm(searchForm));
    await flushAsyncState();

    expect(fetchMock).toHaveBeenCalledWith(
      resolveApiUrl('/api/v1/search/complexes?q=Sample'),
      expect.objectContaining({ method: 'GET' }),
    );
    expect(rootElement.querySelector<HTMLElement>('#exploration-panel')?.dataset.sidebarMode).toBe(
      'search',
    );
    expect(rootElement.querySelector('#exploration-panel-search')?.hasAttribute('hidden')).toBe(
      false,
    );
    expect(rootElement.querySelector('#exploration-panel-region')?.hasAttribute('hidden')).toBe(
      true,
    );
    expect(
      rootElement.querySelector('button[aria-label="검색 결과 선택 Sample Apartment"]'),
    ).not.toBeNull();

    unmount(root);
  });

  it('검색 실패는 결과 heading과 오류 제목을 중복해서 읽히지 않는다', async () => {
    const fetchMock = vi.fn((url: RequestInfo | URL) => {
      const requestUrl = String(url);
      if (requestUrl === resolveApiUrl('/api/v1/search/complexes?q=Sample')) {
        return Promise.resolve(errorResponse(500));
      }
      return Promise.resolve(jsonResponse([]));
    });
    vi.stubGlobal('fetch', fetchMock);

    const { root, rootElement } = await renderApp();
    await flushAsyncState();

    const searchInput = rootElement.querySelector<HTMLInputElement>('input[aria-label="단지 검색"]');
    const searchForm = rootElement.querySelector<HTMLFormElement>('form[aria-label="단지 검색"]');
    await act(async () => {
      if (searchInput) searchInput.value = 'Sample';
      submitForm(searchForm);
    });
    await flushAsyncState();

    expect(rootElement.textContent?.match(/검색 결과/g)).toHaveLength(1);
    expect(rootElement.textContent).toContain('입력한 검색어는 그대로 유지돼요.');

    unmount(root);
  });

  it('documented URL로 complex를 search하고 선택한 parcel detail을 연다', async () => {
    const fetchMock = vi.fn((input: RequestInfo | URL) => {
      const url = String(input);
      if (url === resolveApiUrl('/api/v1/search/complexes?q=Sample')) {
        return Promise.resolve(jsonResponse([
          {
            complexId: 501,
            complexName: 'Sample Apartment',
            parcelId: 1001,
            latitude: 37.5123,
            longitude: 127.0456,
            address: 'Sample address',
          },
        ]));
      }
      if (url === resolveApiUrl('/api/v1/detail/1001?complexId=501')) {
        return Promise.resolve(jsonResponse({
          parcelId: 1001,
          complexId: 501,
          latitude: 37.5123,
          longitude: 127.0456,
          address: 'Sample address',
          tradeName: 'Sample trade name',
          name: 'Sample complex name',
        }));
      }
      if (url === resolveApiUrl('/api/v1/complex/501/trade-areas')) {
        return Promise.resolve(jsonResponse({
          complexId: 501,
          defaultExclArea: 84.94,
          areas: [{ exclArea: 84.94, tradeCount: 1, latestDealDate: '2026-07-16' }],
        }));
      }
      if (url === resolveApiUrl('/api/v1/complex/501/trades?exclArea=84.94')) {
        return Promise.resolve(jsonResponse({
          parcelId: 1001,
          complexId: 501,
          content: [],
          page: 0,
          size: 20,
          totalElements: 0,
          totalPages: 0,
        }));
      }
      if (url === resolveApiUrl('/api/v1/detail/1001/complexes')) {
        return Promise.resolve(jsonResponse([
          {
            complexId: 501,
            complexName: 'Sample Apartment',
            parcelId: 1001,
            latitude: 37.5123,
            longitude: 127.0456,
            address: 'Sample address',
          },
        ]));
      }
      return Promise.resolve(jsonResponse([]));
    });
    vi.stubGlobal('fetch', fetchMock);

    const { root, rootElement } = await renderApp({ initialMapLevel: 4 });
    await flushAsyncState();

    const searchInput = rootElement.querySelector<HTMLInputElement>(
      'input[aria-label="단지 검색"]',
    );
    const searchButton = rootElement.querySelector<HTMLButtonElement>(
      'button[aria-label="단지 검색 실행"]',
    );
    const searchForm = rootElement.querySelector<HTMLFormElement>(
      'form[aria-label="단지 검색"]',
    );
    expect(searchInput).not.toBeNull();
    expect(searchButton).not.toBeNull();
    expect(searchForm).not.toBeNull();

    await act(async () => {
      if (searchInput) {
        searchInput.value = 'Sample';
      }
      submitForm(searchForm);
    });
    await flushAsyncState();

    expect(fetchMock).toHaveBeenCalledWith(
      resolveApiUrl('/api/v1/search/complexes?q=Sample'),
      expect.objectContaining({ method: 'GET' }),
    );

    const searchResult = rootElement.querySelector<HTMLButtonElement>(
      'button[aria-label="검색 결과 선택 Sample Apartment"]',
    );
    expect(searchResult).not.toBeNull();
    expect(searchResult?.classList.contains('complex-list-row')).toBe(true);
    expect(searchResult?.closest('[data-ui-component="complex-list"]')).not.toBeNull();
    expect(searchResult?.querySelector('.complex-list-name')?.textContent).toBe('Sample Apartment');
    expect(searchResult?.querySelector('.complex-list-address')?.textContent).toBe('Sample address');

    await act(async () => {
      searchResult?.click();
    });
    await flushAsyncState();

    expect(fetchMock).toHaveBeenCalledWith(
      resolveApiUrl('/api/v1/detail/1001?complexId=501'),
      expect.objectContaining({ method: 'GET' }),
    );
    expect(fetchMock).toHaveBeenCalledWith(
      resolveApiUrl('/api/v1/complex/501/trades?exclArea=84.94'),
      expect.objectContaining({ method: 'GET' }),
    );
    expect(fetchMock).toHaveBeenCalledWith(
      resolveApiUrl('/api/v1/detail/1001/complexes'),
      expect.objectContaining({ method: 'GET' }),
    );
    expect(fetchMock).toHaveBeenCalledWith(
      resolveApiUrl('/api/v1/map/complexes'),
      expect.objectContaining({
        method: 'POST',
        body: expect.stringContaining('"swLat":37.5023'),
      }),
    );
    expect(rootElement.querySelector('[aria-label="단지 상세 패널"]')).not.toBeNull();
    expect(rootElement.textContent).toContain('Sample complex name');

    await act(async () => rootElement.querySelector<HTMLButtonElement>('button[aria-label="상세에서 뒤로가기"]')?.click());
    expect(rootElement.querySelector<HTMLElement>('#exploration-panel')?.dataset.sidebarMode).toBe('search');
    expect(searchInput?.value).toBe('Sample');
    expect(rootElement.querySelector('button[aria-label="검색 결과 선택 Sample Apartment"]')).not.toBeNull();

    unmount(root);
  });

  it('좌표 대기 search result도 complexId scope를 유지하고 detail/trade sidebar를 연다', async () => {
    const fetchMock = vi.fn((input: RequestInfo | URL) => {
      const url = String(input);
      if (url === resolveApiUrl('/api/v1/search/complexes?q=pending')) {
        return Promise.resolve(jsonResponse([
          {
            complexId: 801,
            complexName: 'Coordinate Pending Complex',
            parcelId: 3001,
            latitude: null,
            longitude: null,
            address: 'Coordinate pending address',
          },
        ]));
      }
      if (url === resolveApiUrl('/api/v1/detail/3001?complexId=801')) {
        return Promise.resolve(jsonResponse({
          parcelId: 3001,
          complexId: 801,
          latitude: null,
          longitude: null,
          address: 'Coordinate pending address',
          tradeName: 'Coordinate Pending Trade',
          name: 'Coordinate Pending Complex',
        }));
      }
      if (url === resolveApiUrl('/api/v1/complex/801/trade-areas')) {
        return Promise.resolve(jsonResponse({
          complexId: 801,
          defaultExclArea: 84.94,
          areas: [{ exclArea: 84.94, tradeCount: 1, latestDealDate: '2026-07-16' }],
        }));
      }
      if (url === resolveApiUrl('/api/v1/complex/801/trades?exclArea=84.94')) {
        return Promise.resolve(jsonResponse({
          parcelId: 3001,
          complexId: 801,
          content: [],
          page: 0,
          size: 20,
          totalElements: 0,
          totalPages: 0,
        }));
      }
      if (url === resolveApiUrl('/api/v1/detail/3001/complexes')) {
        return Promise.resolve(jsonResponse([
          {
            complexId: 801,
            complexName: 'Coordinate Pending Complex',
            parcelId: 3001,
            latitude: null,
            longitude: null,
            address: 'Coordinate pending address',
          },
        ]));
      }
      return Promise.resolve(jsonResponse([]));
    });
    vi.stubGlobal('fetch', fetchMock);

    const { root, rootElement } = await renderApp();
    await flushAsyncState();

    const searchInput = rootElement.querySelector<HTMLInputElement>(
      'input[aria-label="단지 검색"]',
    );
    const searchForm = rootElement.querySelector<HTMLFormElement>(
      'form[aria-label="단지 검색"]',
    );

    await act(async () => {
      if (searchInput) {
        searchInput.value = 'pending';
      }
      submitForm(searchForm);
    });
    await flushAsyncState();

    const searchResult = rootElement.querySelector<HTMLButtonElement>(
      'button[aria-label="검색 결과 선택 Coordinate Pending Complex"]',
    );
    expect(searchResult).not.toBeNull();

    await act(async () => {
      searchResult?.click();
    });
    await flushAsyncState();

    expect(fetchMock).toHaveBeenCalledWith(
      resolveApiUrl('/api/v1/detail/3001?complexId=801'),
      expect.objectContaining({ method: 'GET' }),
    );
    expect(fetchMock).toHaveBeenCalledWith(
      resolveApiUrl('/api/v1/complex/801/trades?exclArea=84.94'),
      expect.objectContaining({ method: 'GET' }),
    );
    expect(fetchMock).toHaveBeenCalledWith(
      resolveApiUrl('/api/v1/complex/801/trade-areas'),
      expect.objectContaining({ method: 'GET' }),
    );
    expect(rootElement.querySelector('[aria-label="단지 상세 패널"]')).not.toBeNull();
    expect(rootElement.textContent).toContain('Coordinate Pending Complex');
    expect(rootElement.textContent).toContain('거래 내역이 없습니다');

    unmount(root);
  });

  it('children이 있는 시도·시군구 단계에서는 단지 목록을 요청하거나 표시하지 않는다', async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce(jsonResponse([]))
      .mockResolvedValueOnce(
        jsonResponse([
          {
            id: 1,
            name: 'Seoul',
            code: '11',
          },
        ]),
      )
      .mockResolvedValueOnce(
        jsonResponse({
          id: 1,
          name: 'Seoul',
          code: '11',
          latitude: 37.5663,
          longitude: 126.978,
          children: [
            {
              id: 11,
              name: 'Gangnam-gu',
              code: '11680',
            },
          ],
        }),
      )
      .mockResolvedValueOnce(jsonResponse([]));
    vi.stubGlobal('fetch', fetchMock);

    const { root, rootElement } = await renderApp();
    await flushAsyncState();

    const loadRegionsButton = rootElement.querySelector<HTMLButtonElement>(
      'button[aria-label="지역 처음으로"]',
    );
    expect(loadRegionsButton).not.toBeNull();

    await act(async () => {
      loadRegionsButton?.click();
    });
    await flushAsyncState();

    expect(fetchMock).toHaveBeenCalledWith(
      resolveApiUrl('/api/v1/region'),
      expect.objectContaining({ method: 'GET' }),
    );

    const regionButton = rootElement.querySelector<HTMLButtonElement>(
      'button[aria-label="지역 이동 Seoul"]',
    );
    expect(regionButton).not.toBeNull();

    await act(async () => {
      regionButton?.click();
    });
    await flushAsyncState();

    expect(fetchMock).toHaveBeenCalledWith(
      resolveApiUrl('/api/v1/region/1'),
      expect.objectContaining({ method: 'GET' }),
    );
    expect(fetchMock).not.toHaveBeenCalledWith(
      resolveApiUrl('/api/v1/region/1/complexes?limit=20&offset=0'),
      expect.anything(),
    );
    expect(fetchMock).toHaveBeenLastCalledWith(
      resolveApiUrl('/api/v1/map/regions'),
      expect.objectContaining({
        method: 'POST',
        body: expect.stringContaining('"region":"si-gun-gu"'),
      }),
    );
    expect(rootElement.textContent).toContain('Gangnam-gu');
    expect(rootElement.textContent).not.toContain('Region Complex');

    unmount(root);
  });

  it('탐색 패널은 지역 목록을 바로 불러오고 단계적으로 drill-down한다', async () => {
    const fetchMock = vi.fn((url: RequestInfo | URL) => {
      const requestUrl = String(url);

      if (requestUrl === resolveApiUrl('/api/v1/map/complexes')) {
        return Promise.resolve(jsonResponse([]));
      }

      if (requestUrl === resolveApiUrl('/api/v1/map/regions')) {
        return Promise.resolve(jsonResponse([]));
      }

      if (requestUrl === resolveApiUrl('/api/v1/region')) {
        return Promise.resolve(jsonResponse([{ id: 1, name: 'Seoul', code: '11' }]));
      }

      if (requestUrl === resolveApiUrl('/api/v1/region/1')) {
        return Promise.resolve(jsonResponse({
          id: 1,
          name: 'Seoul',
          code: '11',
          latitude: 37.5663,
          longitude: 126.978,
          children: [{ id: 11, name: 'Gangnam-gu', code: '11680' }],
        }));
      }

      if (requestUrl === resolveApiUrl('/api/v1/region/1/complexes?limit=20&offset=0')) {
        return Promise.resolve(jsonResponse([]));
      }

      if (requestUrl === resolveApiUrl('/api/v1/region/11')) {
        return Promise.resolve(jsonResponse({
          id: 11,
          name: 'Gangnam-gu',
          code: '11680',
          latitude: 37.5172,
          longitude: 127.0473,
          children: [{ id: 111, name: 'Apgujeong-dong', code: '11680110' }],
        }));
      }

      if (requestUrl === resolveApiUrl('/api/v1/region/11/complexes?limit=20&offset=0')) {
        return Promise.resolve(jsonResponse([]));
      }

      if (requestUrl === resolveApiUrl('/api/v1/region/111')) {
        return Promise.resolve(jsonResponse({
          id: 111,
          name: 'Apgujeong-dong',
          code: '11680110',
          latitude: 37.5271,
          longitude: 127.0287,
          children: [],
        }));
      }

      if (requestUrl === resolveApiUrl('/api/v1/region/111/complexes?limit=20&offset=0')) {
        return Promise.resolve(jsonResponse([
          {
            complexId: 901,
            complexName: 'Apgujeong Region Complex',
            parcelId: 3001,
            latitude: 37.5271,
            longitude: 127.0287,
            address: 'Apgujeong address',
            unitCnt: 810,
            dongCnt: 12,
            useDate: '2018-04-20',
          },
        ]));
      }

      return Promise.resolve(errorResponse(404));
    });
    vi.stubGlobal('fetch', fetchMock);

    const { root, rootElement } = await renderApp({ initialRegionLoad: true });
    await flushAsyncState();
    await flushAsyncState();

    expect(rootElement.querySelector('[role="tablist"]')).toBeNull();
    expect(fetchMock).toHaveBeenCalledWith(
      resolveApiUrl('/api/v1/region'),
      expect.objectContaining({ method: 'GET' }),
    );
    expect(rootElement.textContent).toContain('시도 선택');
    expect(rootElement.querySelector('button[aria-label="지역 처음으로"]')?.getAttribute('aria-current')).toBe('page');
    expect(rootElement.querySelector('.region-step-summary')).toBeNull();

    const sidoButton = rootElement.querySelector<HTMLButtonElement>(
      'button[aria-label="지역 이동 Seoul"]',
    );
    await act(async () => {
      sidoButton?.click();
    });
    await flushAsyncState();

    expect(rootElement.textContent).toContain('Seoul');
    expect(rootElement.querySelector('button[aria-label="지역 처음으로"]')?.hasAttribute('aria-current')).toBe(false);
    expect(rootElement.textContent).not.toContain('시군구 선택');
    expect(rootElement.querySelector('button[aria-label="지역 단계 이동 Seoul"]')).not.toBeNull();
    expect(fetchMock).not.toHaveBeenCalledWith(
      resolveApiUrl('/api/v1/region/1/complexes?limit=20&offset=0'),
      expect.anything(),
    );
    expect(fetchMock).toHaveBeenLastCalledWith(
      resolveApiUrl('/api/v1/map/regions'),
      expect.objectContaining({
        method: 'POST',
        body: expect.stringContaining('"region":"si-gun-gu"'),
      }),
    );

    const sigunguButton = rootElement.querySelector<HTMLButtonElement>(
      'button[aria-label="지역 이동 Gangnam-gu"]',
    );
    await act(async () => {
      sigunguButton?.click();
    });
    await flushAsyncState();

    expect(rootElement.textContent).toContain('Gangnam-gu');
    expect(rootElement.textContent).not.toContain('읍면동 선택');
    expect(fetchMock).not.toHaveBeenCalledWith(
      resolveApiUrl('/api/v1/region/11/complexes?limit=20&offset=0'),
      expect.anything(),
    );
    expect(fetchMock).toHaveBeenLastCalledWith(
      resolveApiUrl('/api/v1/map/regions'),
      expect.objectContaining({
        method: 'POST',
        body: expect.stringContaining('"region":"eup-myeon-dong"'),
      }),
    );

    const emdButton = rootElement.querySelector<HTMLButtonElement>(
      'button[aria-label="지역 이동 Apgujeong-dong"]',
    );
    await act(async () => {
      emdButton?.click();
    });
    await flushAsyncState();

    expect(rootElement.textContent).toContain('Apgujeong Region Complex');
    const regionComplexCard = rootElement.querySelector<HTMLButtonElement>(
      'button[aria-label="지역 단지 선택 Apgujeong Region Complex"]',
    );
    expect(regionComplexCard?.classList.contains('complex-list-row')).toBe(true);
    expect(regionComplexCard?.closest('[data-ui-component="complex-list"]')).not.toBeNull();
    expect(regionComplexCard?.querySelector('.complex-list-name')?.textContent).toBe('Apgujeong Region Complex');
    expect(regionComplexCard?.querySelector('.complex-list-address')?.textContent).toBe('Apgujeong address');
    expect(regionComplexCard?.querySelector('.complex-list-context')?.textContent).toContain('2018년 승인');
    expect(regionComplexCard?.querySelector('.complex-list-unit')?.textContent).toBe('810세대');
    expect(regionComplexCard?.querySelector('.complex-list-building')?.textContent).toBe('12동');
    expect(fetchMock).toHaveBeenCalledWith(
      resolveApiUrl('/api/v1/region/111/complexes?limit=20&offset=0'),
      expect.objectContaining({ method: 'GET' }),
    );
    expect(fetchMock).toHaveBeenLastCalledWith(
      resolveApiUrl('/api/v1/map/complexes'),
      expect.objectContaining({ method: 'POST' }),
    );

    await act(async () => {
      rootElement.querySelector<HTMLButtonElement>('button[aria-label="지역 단계 이동 Seoul"]')?.click();
    });
    await flushAsyncState();

    expect(rootElement.querySelector('button[aria-label="지역 단계 이동 Seoul"]')).not.toBeNull();
    expect(rootElement.querySelector('button[aria-label="지역 단계 이동 Gangnam-gu"]')).toBeNull();
    expect(rootElement.textContent).not.toContain('Apgujeong Region Complex');
    expect(rootElement.querySelector('button[aria-label="지역 이동 Gangnam-gu"]')).not.toBeNull();

    expect(rootElement.querySelector('input[aria-label="단지 검색"]')).not.toBeNull();

    unmount(root);
  });

  it('지역 첫 로드 실패는 존재하지 않는 이전 데이터를 언급하지 않는다', async () => {
    const fetchMock = vi.fn((url: RequestInfo | URL) => {
      if (String(url) === resolveApiUrl('/api/v1/region')) {
        return Promise.resolve(errorResponse(500));
      }
      return Promise.resolve(jsonResponse([]));
    });
    vi.stubGlobal('fetch', fetchMock);

    const { root, rootElement } = await renderApp({ initialRegionLoad: true });
    await flushAsyncState();
    await flushAsyncState();

    expect(rootElement.textContent).toContain('지도와 검색은 계속 사용할 수 있어요.');
    expect(rootElement.textContent).not.toContain('이전에 불러온 지역은 계속 볼 수 있어요.');

    unmount(root);
  });

  it('기존 지역을 유지한 갱신 실패에서만 이전 지역 안내를 제공한다', async () => {
    let rootRegionRequests = 0;
    const fetchMock = vi.fn((url: RequestInfo | URL) => {
      if (String(url) === resolveApiUrl('/api/v1/region')) {
        rootRegionRequests += 1;
        return rootRegionRequests === 1
          ? Promise.resolve(jsonResponse([{ id: 1, name: 'Seoul', code: '11' }]))
          : Promise.resolve(errorResponse(500));
      }
      return Promise.resolve(jsonResponse([]));
    });
    vi.stubGlobal('fetch', fetchMock);

    const { root, rootElement } = await renderApp({ initialRegionLoad: true });
    await flushAsyncState();
    await flushAsyncState();

    await act(async () => {
      rootElement.querySelector<HTMLButtonElement>('button[aria-label="지역 처음으로"]')?.click();
    });
    await flushAsyncState();
    await flushAsyncState();

    expect(rootElement.textContent).toContain('Seoul');
    expect(rootElement.textContent).toContain('이전에 불러온 지역은 계속 볼 수 있어요.');

    unmount(root);
  });

  it.each(['region', 'root'] as const)(
    '지역 재시도 중 새 선택(%s)을 적용하고 이전 응답은 무시한다',
    async (selection) => {
      const pendingSeoul = deferred<Response>();
      const regions = [
        { id: 1, name: 'Seoul', code: '11' },
        { id: 2, name: 'Busan', code: '26' },
      ];
      const detail = (index: number) => ({
        ...regions[index], latitude: 37.5 + index, longitude: 127 + index,
        children: [{ id: 10 + index, name: 'Child', code: '11110' }],
      });
      let seoulRequests = 0;
      const fetchMock = vi.fn((url: RequestInfo | URL) => {
        const path = String(url);
        if (path === resolveApiUrl('/api/v1/region')) return Promise.resolve(jsonResponse(regions));
        if (path === resolveApiUrl('/api/v1/region/1')) {
          seoulRequests += 1;
          return seoulRequests === 1 ? Promise.resolve(errorResponse(503)) : pendingSeoul.promise;
        }
        if (path === resolveApiUrl('/api/v1/region/2')) return Promise.resolve(jsonResponse(detail(1)));
        return Promise.resolve(jsonResponse([]));
      });
      const sdk = createFakeKakaoSdk({
        bounds: { swLat: 37.45, swLng: 126.85, neLat: 37.7, neLng: 127.2 },
        level: 10,
      });
      vi.stubGlobal('fetch', fetchMock);
      vi.stubGlobal('kakao', sdk.kakao);
      const { root, rootElement } = await renderApp({ initialRegionLoad: true });
      await flushAsyncState();
      await act(async () => rootElement.querySelector<HTMLButtonElement>('button[aria-label="검색 패널 열기"]')?.click());
      await act(async () => {
        rootElement.querySelector<HTMLButtonElement>('button[aria-label="지역 이동 Seoul"]')?.click();
      });
      await flushAsyncState();
      const retry = [...rootElement.querySelectorAll<HTMLButtonElement>('button')]
        .find((button) => button.textContent === '지역 다시 불러오기');
      expect(retry).toBeDefined();
      await act(async () => retry?.click());
      await flushAsyncState();
      await act(async () => {
        rootElement.querySelector<HTMLButtonElement>('button[aria-label="지역 이동 Seoul"]')?.click();
      });
      expect(seoulRequests).toBe(2);
      const next = rootElement.querySelector<HTMLButtonElement>(selection === 'region'
        ? 'button[aria-label="지역 이동 Busan"]' : 'button[aria-label="지역 처음으로"]');
      expect(next).not.toBeNull();
      await act(async () => next?.click());
      await flushAsyncState();
      const navigationRequests = fetchMock.mock.calls.map(([url]) => String(url));
      if (selection === 'region') expect(navigationRequests).toContain(resolveApiUrl('/api/v1/region/2'));
      else expect(navigationRequests.filter((url) => url === resolveApiUrl('/api/v1/region'))).toHaveLength(2);
      await act(async () => pendingSeoul.resolve(jsonResponse(detail(0))));
      await flushAsyncState();
      const trail = rootElement.querySelector('[aria-label="지역 단계"]')?.textContent ?? '';
      expect(trail).not.toContain('Seoul');
      expect(sdk.map.setCenter.mock.calls.some(([center]) =>
        center.getLat() === 37.5 && center.getLng() === 127,
      )).toBe(false);
      if (selection === 'region') expect(trail).toContain('Busan');
      else expect(rootElement.querySelector('button[aria-label="지역 이동 Busan"]')).not.toBeNull();
      unmount(root);
    },
  );

  it('단지 검색 입력은 suggestion API를 사용하고 suggestion 선택으로 detail을 연다', async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce(jsonResponse([]))
      .mockResolvedValueOnce(
        jsonResponse([
          {
            complexId: 501,
            complexName: 'Suggested Apartment',
            parcelId: 1001,
            address: 'Suggestion address',
          },
        ]),
      )
      .mockResolvedValueOnce(
        jsonResponse({
          parcelId: 1001,
          complexId: 501,
          latitude: 37.5123,
          longitude: 127.0456,
          address: 'Suggestion address',
          name: 'Suggested Apartment',
        }),
      )
      .mockResolvedValueOnce(
        jsonResponse({
          parcelId: 1001,
          complexId: 501,
          content: [],
          page: 0,
          size: 20,
          totalElements: 0,
          totalPages: 0,
        }),
      )
      .mockResolvedValueOnce(jsonResponse([]))
      .mockResolvedValueOnce(jsonResponse([]));
    vi.stubGlobal('fetch', fetchMock);

    const { root, rootElement } = await renderApp();
    await flushAsyncState();

    const searchInput = rootElement.querySelector<HTMLInputElement>(
      'input[aria-label="단지 검색"]',
    );
    await act(async () => {
      if (searchInput) {
        searchInput.value = 'Suggested';
        searchInput.dispatchEvent(new Event('input', { bubbles: true }));
      }
    });
    await waitForMillis(350);
    await flushAsyncState();

    expect(fetchMock).toHaveBeenCalledWith(
      resolveApiUrl('/api/v1/search/complexes/suggestions?q=Suggested'),
      expect.objectContaining({ method: 'GET' }),
    );
    const suggestion = rootElement.querySelector<HTMLButtonElement>(
      'button[aria-label="검색 제안 선택 Suggested Apartment"]',
    );
    expect(suggestion).not.toBeNull();

    await act(async () => {
      suggestion?.click();
    });
    await flushAsyncState();

    expect(fetchMock).toHaveBeenCalledWith(
      resolveApiUrl('/api/v1/detail/1001?complexId=501'),
      expect.objectContaining({ method: 'GET' }),
    );
    expect(rootElement.textContent).toContain('Suggested Apartment');

    unmount(root);
  });

  it('key가 없어도 대체 지도 위에 지역 marker를 표시하고 바로 다음 단계로 이동한다', async () => {
    const fetchMock = vi.fn((url: RequestInfo | URL) => {
      if (String(url) === resolveApiUrl('/api/v1/map/regions')) {
        return Promise.resolve(jsonResponse([
          {
            id: 1,
            name: 'Seoul',
            lat: 37.5663,
            lng: 126.978,
            unitCntSum: 1200,
          },
        ]));
      }
      if (String(url) === resolveApiUrl('/api/v1/region/1')) {
        return Promise.resolve(jsonResponse({ id: 1, name: 'Seoul', code: '11', latitude: 37.5663, longitude: 126.978, children: [{ id: 11, name: 'Gangnam-gu', code: '11680' }] }));
      }

      return Promise.resolve(jsonResponse([]));
    });
    vi.stubGlobal('fetch', fetchMock);

    const { root, rootElement } = await renderApp({ kakaoMapAppKey: '' });
    await flushAsyncState();
    await flushAsyncState();

    const fallbackMarkerLayer = rootElement.querySelector('[aria-label="대체 지도 마커"]');
    const fallbackMarker = rootElement.querySelector<HTMLButtonElement>(
      '[data-fallback-marker-id="region-1"]',
    );
    expect(fallbackMarkerLayer).not.toBeNull();
    expect(fallbackMarker?.textContent).toContain('Seoul');
    expect(fallbackMarker?.textContent).toContain('1,200세대');

    await act(async () => {
      fallbackMarker?.click();
    });
    await flushAsyncState();
    await flushAsyncState();

    expect(fetchMock).toHaveBeenCalledWith(
      resolveApiUrl('/api/v1/region/1'),
      expect.objectContaining({ method: 'GET', signal: expect.any(AbortSignal) }),
    );
    expect(rootElement.querySelector('[aria-label="지역 단계"]')?.textContent).toContain('Seoul');

    unmount(root);
  });

  it('현재 상세의 child가 아닌 지도 지역 marker를 누르면 잘못된 breadcrumb를 이어 붙이지 않는다', async () => {
    const fetchMock = vi.fn((url: RequestInfo | URL) => {
      const requestUrl = String(url);
      if (requestUrl === resolveApiUrl('/api/v1/region')) {
        return Promise.resolve(jsonResponse([{ id: 1, name: 'Seoul', code: '11' }]));
      }
      if (requestUrl === resolveApiUrl('/api/v1/region/1')) {
        return Promise.resolve(jsonResponse({
          id: 1,
          name: 'Seoul',
          code: '11',
          latitude: 37.5663,
          longitude: 126.978,
          children: [{ id: 11, name: 'Gangnam-gu', code: '11680' }],
        }));
      }
      if (requestUrl === resolveApiUrl('/api/v1/region/26')) {
        return Promise.resolve(jsonResponse({
          id: 26,
          name: 'Busan',
          code: '26',
          latitude: 35.1796,
          longitude: 129.0756,
          children: [{ id: 261, name: 'Haeundae-gu', code: '26350' }],
        }));
      }
      if (requestUrl === resolveApiUrl('/api/v1/map/regions')) {
        return Promise.resolve(jsonResponse([{
          id: 26,
          name: 'Busan',
          lat: 35.1796,
          lng: 129.0756,
          unitCntSum: 900,
        }]));
      }
      return Promise.resolve(jsonResponse([]));
    });
    vi.stubGlobal('fetch', fetchMock);

    const { root, rootElement } = await renderApp({ initialRegionLoad: true, kakaoMapAppKey: '' });
    await flushAsyncState();
    await flushAsyncState();

    await act(async () => {
      rootElement.querySelector<HTMLButtonElement>('button[aria-label="지역 이동 Seoul"]')?.click();
    });
    await flushAsyncState();
    expect(rootElement.querySelector('[aria-label="지역 단계"]')?.textContent).toContain('Seoul');

    const unrelatedMapMarker = rootElement.querySelector<HTMLButtonElement>(
      '[data-fallback-marker-id="region-26"]',
    );
    expect(unrelatedMapMarker).not.toBeNull();
    await act(async () => unrelatedMapMarker?.click());
    await flushAsyncState();
    await flushAsyncState();

    const breadcrumb = rootElement.querySelector('[aria-label="지역 단계"]');
    expect(breadcrumb?.textContent).toContain('Busan');
    expect(breadcrumb?.textContent).not.toContain('Seoul');

    unmount(root);
  });

  it('지역 marker 세대수가 없으면 0세대 대신 세대수 없음으로 표시한다', async () => {
    const fetchMock = vi.fn((url: RequestInfo | URL) => {
      if (String(url) === resolveApiUrl('/api/v1/map/regions')) {
        return Promise.resolve(jsonResponse([
          {
            id: 1,
            name: 'Seoul',
            lat: 37.5663,
            lng: 126.978,
            unitCntSum: null,
          },
        ]));
      }

      return Promise.resolve(jsonResponse([]));
    });
    vi.stubGlobal('fetch', fetchMock);

    const { root, rootElement } = await renderApp({ kakaoMapAppKey: '' });
    await flushAsyncState();
    await flushAsyncState();

    const fallbackMarker = rootElement.querySelector<HTMLButtonElement>(
      '[data-fallback-marker-id="region-1"]',
    );
    expect(fallbackMarker?.textContent).toContain('세대수 없음');
    expect(fallbackMarker?.textContent).not.toContain('0세대');

    unmount(root);
  });

  it.each([{ level: 10, retry: false, targetLevel: 9 }, { level: 6, retry: true, targetLevel: 4 }])(
    '지역 마커 선택은 재시도 후에도 같은 지도 단계로 이동한다 (level=$level, retry=$retry)',
    async ({ level, retry, targetLevel }) => {
      let detailAttempts = 0;
      const fetchMock = vi.fn((url: RequestInfo | URL) => {
        const requestUrl = String(url);
        if (requestUrl === resolveApiUrl('/api/v1/map/regions')) return Promise.resolve(jsonResponse([
            {
              id: 1,
              name: 'Seoul',
              lat: 37.5663,
              lng: 126.978,
              unitCntSum: 1200,
            },
          ]));
        if (requestUrl === resolveApiUrl('/api/v1/region/1')) {
          detailAttempts += 1;
          if (retry && detailAttempts === 1) return Promise.reject(new Error('offline'));
          return Promise.resolve(jsonResponse({ id: 1, name: 'Seoul', code: '11', latitude: 37.5663, longitude: 126.978, children: [{ id: 11, name: 'Gangnam-gu', code: '11680' }] }));
        }
        return Promise.resolve(jsonResponse([]));
      });
      const sdk = createFakeKakaoSdk({
        bounds: {
          swLat: 37.45,
          swLng: 126.85,
          neLat: 37.7,
          neLng: 127.2,
        },
        level,
      });
      vi.stubGlobal('fetch', fetchMock);
      vi.stubGlobal('kakao', sdk.kakao);

      const { root, rootElement } = await renderApp({ initialMapLevel: level });
      await flushAsyncState();
      await flushAsyncState();

      const regionOverlayButton = sdk.overlays[0]?.content as HTMLButtonElement | undefined;
      expect(regionOverlayButton).not.toBeNull();
      expect(regionOverlayButton?.getAttribute('aria-label')).toBe('지역 이동 Seoul');
      expect(regionOverlayButton?.textContent).toContain('1,200세대');
      expect(rootElement.querySelector('[aria-label="지역 마커"]')).toBeNull();

      await act(async () => {
        regionOverlayButton?.click();
      });
      await flushAsyncState();
      await flushAsyncState();

      if (retry) {
        const retryButton = [...rootElement.querySelectorAll<HTMLButtonElement>('button')]
          .find((button) => button.textContent === '지역 다시 불러오기');
        expect(retryButton).toBeDefined();
        await act(async () => retryButton?.click());
        await flushAsyncState();
        await flushAsyncState();
        expect(detailAttempts).toBe(2);
      }

      expect(fetchMock).toHaveBeenCalledWith(
        resolveApiUrl('/api/v1/region/1'),
        expect.objectContaining({ method: 'GET', signal: expect.any(AbortSignal) }),
      );
      expect(rootElement.querySelector('[aria-label="지역 단계"]')?.textContent).toContain('Seoul');
      expect(sdk.map.setCenter).toHaveBeenCalled();
      expect(sdk.map.setLevel).toHaveBeenLastCalledWith(targetLevel);
      expect(fetchMock).toHaveBeenLastCalledWith(
        resolveApiUrl(targetLevel === 4 ? '/api/v1/map/complexes' : '/api/v1/map/regions'),
        expect.objectContaining({
          method: 'POST',
          body: expect.stringContaining(targetLevel === 4 ? '"pyeongMin":null' : '"region":"si-gun-gu"'),
        }),
      );

      unmount(root);
    },
  );
});
