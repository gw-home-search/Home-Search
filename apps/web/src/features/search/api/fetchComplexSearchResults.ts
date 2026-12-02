import { normalizeComplexLocation, type ComplexLocation } from '../../../shared/api/complexSummary';
import { resolveApiUrl } from '../../map/api/resolveApiUrl';
import { readValidatedJson, requestFailureFromResponse } from '../../../shared/http/requestFailure';
import { fetchWithTimeout } from '../../../shared/http/fetchWithTimeout';

export type ComplexSearchResult = ComplexLocation;

const SEARCH_COMPLEXES_PATH = '/api/v1/search/complexes';

export async function fetchComplexSearchResults(
  query: string,
  signal?: AbortSignal,
): Promise<ComplexSearchResult[]> {
  const trimmedQuery = query.trim();
  if (trimmedQuery.length === 0) {
    return [];
  }

  const response = await fetchWithTimeout(
    resolveApiUrl(`${SEARCH_COMPLEXES_PATH}?${new URLSearchParams({ q: trimmedQuery })}`),
    {
      method: 'GET',
      signal,
    },
  );

  if (!response.ok) {
    throw await requestFailureFromResponse(response, {
      service: 'property-data',
      operation: 'complex-search',
    });
  }

  return readValidatedJson(response, {
    service: 'property-data',
    operation: 'complex-search',
  }, normalizeComplexSearchResults);
}

function normalizeComplexSearchResults(payload: unknown): ComplexSearchResult[] {
  if (!Array.isArray(payload)) {
    throw new Error('Invalid public API complex search response: expected an array');
  }

  return payload.map((item) => normalizeComplexLocation(item, 'complex search'));
}
