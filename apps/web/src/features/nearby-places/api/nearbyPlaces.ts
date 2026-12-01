export const NEARBY_PLACE_CATEGORIES = [
  'CAFE',
  'RESTAURANT',
  'CONVENIENCE_STORE',
  'HOSPITAL',
  'PHARMACY',
  'SCHOOL',
  'SUPERMARKET',
  'DAYCARE_KINDERGARTEN',
  'ACADEMY',
  'SUBWAY_STATION',
] as const;

export type NearbyPlaceCategory = typeof NEARBY_PLACE_CATEGORIES[number];

export const MAP_NEARBY_PLACE_CATEGORIES = [
  'SUPERMARKET',
  'CONVENIENCE_STORE',
  'RESTAURANT',
  'DAYCARE_KINDERGARTEN',
  'SCHOOL',
  'ACADEMY',
  'SUBWAY_STATION',
  'HOSPITAL',
] as const satisfies readonly NearbyPlaceCategory[];

export const NEARBY_PLACE_CATEGORY_LABELS: Readonly<Record<NearbyPlaceCategory, string>> = {
  CAFE: '카페',
  RESTAURANT: '음식점',
  CONVENIENCE_STORE: '편의점',
  HOSPITAL: '병원',
  PHARMACY: '약국',
  SCHOOL: '학교',
  SUPERMARKET: '대형마트',
  DAYCARE_KINDERGARTEN: '어린이집·유치원',
  ACADEMY: '학원',
  SUBWAY_STATION: '지하철역',
};

export type NearbyPlace = {
  placeId: string;
  name: string;
  categoryDetail: string | null;
  lat: number;
  lng: number;
  distanceMeters: number;
  address: string | null;
  roadAddress: string | null;
  phone: string | null;
  placeUrl: string | null;
};
