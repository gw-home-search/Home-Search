import { normalizeComplexSummary, type ComplexSummary } from '../../../shared/api/complexSummary';
import { resolveApiUrl } from '../../map/api/resolveApiUrl';
import { readValidatedJson, requestFailureFromResponse } from '../../../shared/http/requestFailure';
import { fetchWithTimeout } from '../../../shared/http/fetchWithTimeout';

export type ParcelComplexSummary = ComplexSummary;

const DETAIL_PATH = '/api/v1/detail';

export async function fetchParcelComplexes(
  parcelId: number,
  signal?: AbortSignal,
): Promise<ParcelComplexSummary[]> {
  const response = await fetchWithTimeout(resolveApiUrl(`${DETAIL_PATH}/${parcelId}/complexes`), {
    method: 'GET',
    signal,
  });

  if (!response.ok) {
    throw await requestFailureFromResponse(response, {
      service: 'property-data',
      operation: 'parcel-complexes',
    });
  }

  return readValidatedJson(response, {
    service: 'property-data',
    operation: 'parcel-complexes',
  }, normalizeParcelComplexes);
}

function normalizeParcelComplexes(payload: unknown): ParcelComplexSummary[] {
  if (!Array.isArray(payload)) {
    throw new Error('Invalid public API parcel complexes response: expected an array');
  }
  return payload.map((item) => normalizeComplexSummary(item, 'parcel complexes'));
}
