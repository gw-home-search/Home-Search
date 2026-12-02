import { afterEach, describe, expect, it, vi } from 'vitest';

import { fetchComplexTrades } from './fetchComplexTrades';
import { resolveApiUrl } from '../../map/api/resolveApiUrl';

describe('fetchComplexTrades API 어댑터', () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it('선택한 단지의 거래 목록을 가져온다', async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      jsonResponse({
        parcelId: 1001,
        complexId: 501,
        content: [
          {
            tradeId: 9001,
            dealDate: '2025-12-01',
            exclArea: 84.93,
            dealAmount: 125000,
            aptDong: '101',
            floor: 12,
          },
        ],
        page: 0,
        size: 20,
        totalElements: 1,
        totalPages: 1,
      }),
    );
    vi.stubGlobal('fetch', fetchMock);

    await expect(fetchComplexTrades(501)).resolves.toEqual({
      parcelId: 1001,
      complexId: 501,
      trades: [
        {
          tradeId: 9001,
          dealDate: '2025-12-01',
          exclArea: 84.93,
          dealAmount: 125000,
          aptDong: '101',
          floor: 12,
        },
      ],
      page: 0,
      size: 20,
      totalElements: 1,
      totalPages: 1,
    });

    expect(fetchMock).toHaveBeenCalledWith(
      resolveApiUrl('/api/v1/complex/501/trades'),
      expect.objectContaining({ method: 'GET' }),
    );
  });

  it('valid empty trade page를 empty array로 유지한다', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(
        jsonResponse({
          parcelId: 1001,
          complexId: 501,
          content: [],
          page: 0,
          size: 20,
          totalElements: 0,
          totalPages: 0,
        }),
      ),
    );

    await expect(fetchComplexTrades(501)).resolves.toEqual({
      parcelId: 1001,
      complexId: 501,
      trades: [],
      page: 0,
      size: 20,
      totalElements: 0,
      totalPages: 0,
    });
  });

  it('complexId 단독 trade URL을 page 옵션과 함께 호출한다', async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      jsonResponse(emptyTradePage(1001, 502)),
    );
    vi.stubGlobal('fetch', fetchMock);

    await expect(fetchComplexTrades(502, { page: 1, size: 5 })).resolves.toMatchObject({
      parcelId: 1001,
      complexId: 502,
      trades: [],
    });

    expect(fetchMock).toHaveBeenCalledWith(
      resolveApiUrl('/api/v1/complex/502/trades?page=1&size=5'),
      expect.objectContaining({ method: 'GET' }),
    );
  });

  it('단지 거래 URL에 정확한 전용면적을 전달한다', async () => {
    const fetchMock = vi.fn().mockResolvedValue(jsonResponse(emptyTradePage(1001, 502)));
    vi.stubGlobal('fetch', fetchMock);

    await fetchComplexTrades(502, { page: 1, size: 5, exclArea: 84.94 });

    const urls = fetchMock.mock.calls.map(([url]) => String(url));
    expect(urls[0]).toBe(resolveApiUrl('/api/v1/complex/502/trades?page=1&size=5&exclArea=84.94'));
  });

  it('invalid trade item object를 reject한다', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(
        jsonResponse({
          parcelId: 1001,
          content: [null],
        }),
      ),
    );

    await expect(fetchComplexTrades(501)).rejects.toMatchObject({
      failure: { kind: 'invalid-response', operation: 'complex-trades' },
    });
  });

  it('trade lookup 실패 시 ProblemDetail 원문 없이 구조화한다', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(
        errorResponse(404, {
          detail: 'Complex not found.',
        }),
      ),
    );

    await expect(fetchComplexTrades(501)).rejects.toMatchObject({
      failure: {
        kind: 'not-found',
        operation: 'complex-trades',
        status: 404,
      },
    });
  });
});

function emptyTradePage(parcelId: number, complexId: number | null) {
  return {
    parcelId,
    complexId,
    content: [],
    page: 0,
    size: 20,
    totalElements: 0,
    totalPages: 0,
  };
}

function jsonResponse(body: unknown): Response {
  return {
    ok: true,
    status: 200,
    json: () => Promise.resolve(body),
  } as Response;
}

function errorResponse(status: number, body: unknown): Response {
  return {
    ok: false,
    status,
    json: () => Promise.resolve(body),
  } as Response;
}
