export type ComplexIdentity = {
  complexId: number;
  complexName: string;
  parcelId: number;
  address: string | null;
};

export type ComplexLocation = ComplexIdentity & {
  latitude: number | null;
  longitude: number | null;
};

export type ComplexSummary = ComplexLocation & {
  dongCnt: number | null;
  unitCnt: number | null;
  useDate: string | null;
};

export function normalizeComplexIdentity(payload: unknown, responseName: string): ComplexIdentity {
  const item = payload as Record<string, unknown>;
  if (typeof item.complexName !== 'string' || item.complexName.length === 0) {
    throw new Error(`Invalid public API ${responseName} response: complexName must be a non-empty string`);
  }
  return {
    complexId: requiredNumber(item.complexId, 'complexId', responseName),
    complexName: item.complexName,
    parcelId: requiredNumber(item.parcelId, 'parcelId', responseName),
    address: nullableString(item.address),
  };
}

export function normalizeComplexLocation(payload: unknown, responseName: string): ComplexLocation {
  const item = payload as Record<string, unknown>;
  return {
    ...normalizeComplexIdentity(item, responseName),
    latitude: nullableNumber(item.latitude, 'latitude', responseName),
    longitude: nullableNumber(item.longitude, 'longitude', responseName),
  };
}

export function normalizeComplexSummary(payload: unknown, responseName: string): ComplexSummary {
  const item = payload as Record<string, unknown>;
  return {
    ...normalizeComplexLocation(item, responseName),
    dongCnt: nullableNumber(item.dongCnt, 'dongCnt', responseName),
    unitCnt: nullableNumber(item.unitCnt, 'unitCnt', responseName),
    useDate: nullableString(item.useDate),
  };
}

function requiredNumber(value: unknown, field: string, responseName: string): number {
  if (typeof value !== 'number' || !Number.isFinite(value)) {
    throw new Error(`Invalid public API ${responseName} response: ${field} must be a number`);
  }
  return value;
}

function nullableNumber(value: unknown, field: string, responseName: string): number | null {
  return value == null ? null : requiredNumber(value, field, responseName);
}

function nullableString(value: unknown): string | null {
  return typeof value === 'string' && value.length > 0 ? value : null;
}
