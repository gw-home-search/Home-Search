import { normalizeComplexIdentity, type ComplexIdentity } from '../../../shared/api/complexSummary';
import { resolveApiUrl } from '../../map/api/resolveApiUrl';
import { readValidatedJson, requestFailureFromResponse } from '../../../shared/http/requestFailure';
import { fetchWithTimeout } from '../../../shared/http/fetchWithTimeout';

export type ComplexSuggestion = ComplexIdentity;

const SEARCH_SUGGESTIONS_PATH = '/api/v1/search/complexes/suggestions';

export async function fetchComplexSuggestions(
  query: string,
  signal?: AbortSignal,
): Promise<ComplexSuggestion[]> {
  const trimmedQuery = query.trim();
  if (trimmedQuery.length === 0) {
    return [];
  }

  const response = await fetchWithTimeout(
    resolveApiUrl(`${SEARCH_SUGGESTIONS_PATH}?${new URLSearchParams({ q: trimmedQuery })}`),
    {
      method: 'GET',
      signal,
    },
  );

  if (!response.ok) {
    throw await requestFailureFromResponse(response, {
      service: 'property-data',
      operation: 'complex-suggestions',
    });
  }

  return readValidatedJson(response, {
    service: 'property-data',
    operation: 'complex-suggestions',
  }, normalizeComplexSuggestions);
}

function normalizeComplexSuggestions(payload: unknown): ComplexSuggestion[] {
  if (!Array.isArray(payload)) {
    throw new Error('Invalid public API complex suggestion response: expected an array');
  }

  return payload.map((item) => normalizeComplexIdentity(item, 'complex suggestion'));
}
