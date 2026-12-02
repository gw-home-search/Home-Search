import { normalizeComplexSummary, type ComplexSummary } from '../../../shared/api/complexSummary';
import { resolveApiUrl } from '../../map/api/resolveApiUrl';
import { readValidatedJson, requestFailureFromResponse } from '../../../shared/http/requestFailure';
import { fetchWithTimeout } from '../../../shared/http/fetchWithTimeout';

export type RegionSummary = {
  id: number;
  name: string;
  code: string;
};

export type RegionDetail = RegionSummary & {
  latitude: number;
  longitude: number;
  children: RegionSummary[];
};

export type RegionComplexSummary = ComplexSummary;

type RegionSummaryResponse = {
  id?: number | string;
  name?: string;
  code?: string;
};

type RegionDetailResponse = RegionSummaryResponse & {
  latitude?: number | string;
  longitude?: number | string;
  children?: unknown;
};

type RegionComplexPageOptions = {
  limit?: number;
  offset?: number;
};

const REGION_PATH = '/api/v1/region';

export async function fetchRootRegions(): Promise<RegionSummary[]> {
  const response = await fetchWithTimeout(resolveApiUrl(REGION_PATH), {
    method: 'GET',
  });

  if (!response.ok) {
    throw await requestFailureFromResponse(response, {
      service: 'property-data',
      operation: 'root-regions',
    });
  }

  return readValidatedJson(response, {
    service: 'property-data',
    operation: 'root-regions',
  }, normalizeRootRegions);
}

export async function fetchRegionDetail(regionId: number, signal?: AbortSignal): Promise<RegionDetail> {
  const response = await fetchWithTimeout(resolveApiUrl(`${REGION_PATH}/${regionId}`), {
    method: 'GET',
    signal,
  });

  if (!response.ok) {
    throw await requestFailureFromResponse(response, {
      service: 'property-data',
      operation: 'region-detail',
    });
  }

  return readValidatedJson(response, {
    service: 'property-data',
    operation: 'region-detail',
  }, normalizeRegionDetailPayload);
}

export async function fetchRegionComplexes(
  regionId: number,
  options: RegionComplexPageOptions = {},
): Promise<RegionComplexSummary[]> {
  const params = new URLSearchParams();
  if (options.limit != null) {
    params.set('limit', String(options.limit));
  }
  if (options.offset != null) {
    params.set('offset', String(options.offset));
  }
  const query = params.toString();
  const response = await fetchWithTimeout(
    resolveApiUrl(`${REGION_PATH}/${regionId}/complexes${query ? `?${query}` : ''}`),
    {
      method: 'GET',
    },
  );

  if (!response.ok) {
    throw await requestFailureFromResponse(response, {
      service: 'property-data',
      operation: 'region-complexes',
    });
  }

  return readValidatedJson(response, {
    service: 'property-data',
    operation: 'region-complexes',
  }, normalizeRegionComplexes);
}

function normalizeRootRegions(payload: unknown): RegionSummary[] {
  if (!Array.isArray(payload)) {
    throw new Error('Invalid public API root region response: expected an array');
  }
  return payload.map((item) => normalizeRegionSummary(item as RegionSummaryResponse, 'root region'));
}

function normalizeRegionDetailPayload(payload: unknown): RegionDetail {
  if (!isRecord(payload)) {
    throw new Error('Invalid public API region detail response: expected an object');
  }
  return normalizeRegionDetail(payload);
}

function normalizeRegionComplexes(payload: unknown): RegionComplexSummary[] {
  if (!Array.isArray(payload)) {
    throw new Error('Invalid public API region complexes response: expected an array');
  }
  return payload.map((item) => normalizeComplexSummary(item, 'region complexes'));
}

function normalizeRegionDetail(detail: RegionDetailResponse): RegionDetail {
  if (!Array.isArray(detail.children)) {
    throw new Error('Invalid public API region detail response: children must be an array');
  }

  return {
    ...normalizeRegionSummary(detail, 'region detail'),
    latitude: toRequiredNumber(detail.latitude, 'latitude', 'region detail'),
    longitude: toRequiredNumber(detail.longitude, 'longitude', 'region detail'),
    children: detail.children.map((child) =>
      normalizeRegionSummary(child as RegionSummaryResponse, 'region child'),
    ),
  };
}


function normalizeRegionSummary(
  region: RegionSummaryResponse,
  responseName: 'root region' | 'region detail' | 'region child',
): RegionSummary {
  return {
    id: toRequiredNumber(region.id, 'id', responseName),
    name: toRequiredString(region.name, 'name', responseName),
    code: toRequiredString(region.code, 'code', responseName),
  };
}

function isRecord(value: unknown): value is RegionDetailResponse {
  return typeof value === 'object' && value !== null;
}

function toRequiredNumber(
  value: unknown,
  field: string,
  responseName: 'root region' | 'region detail' | 'region child',
): number {
  if (typeof value !== 'number' || !Number.isFinite(value)) {
    throw new Error(`Invalid public API ${responseName} response: ${field} must be a number`);
  }

  return value;
}


function toRequiredString(
  value: unknown,
  field: string,
  responseName: 'root region' | 'region detail' | 'region child',
): string {
  if (typeof value !== 'string' || value.length === 0) {
    throw new Error(`Invalid public API ${responseName} response: ${field} must be a non-empty string`);
  }

  return value;
}
