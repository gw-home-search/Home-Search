package com.home.domain.coordinate;

/**
 * complex 표시 좌표의 저장 source를 나타낸다. 저장 값은 enum 상수명이며 public API 응답 필드로 노출하지 않는다.
 */
public enum CoordinateSource {
    BUILDING_FOOTPRINT,
    PARCEL_FALLBACK;

    /**
     * DB에 저장되는 안정적인 source 값을 반환한다.
     */
    public String storedValue() {
        return name();
    }

    /**
     * 저장된 source 값과 현재 source가 같은지 판단한다.
     */
    public boolean matches(String value) {
        return storedValue().equals(value);
    }

    /**
     * 이 source가 건물 footprint 기반 표시 좌표인지 판단한다.
     */
    public boolean isBuildingFootprint() {
        return this == BUILDING_FOOTPRINT;
    }
}
