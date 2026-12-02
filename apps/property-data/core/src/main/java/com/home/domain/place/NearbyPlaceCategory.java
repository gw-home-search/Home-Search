package com.home.domain.place;

public enum NearbyPlaceCategory {
    CAFE("카페"),
    RESTAURANT("음식점"),
    CONVENIENCE_STORE("편의점"),
    HOSPITAL("병원"),
    PHARMACY("약국"),
    SCHOOL("학교"),
    SUPERMARKET("대형마트"),
    DAYCARE_KINDERGARTEN("어린이집·유치원"),
    ACADEMY("학원"),
    SUBWAY_STATION("지하철역");

    private final String titleKo;

    NearbyPlaceCategory(String titleKo) {
        this.titleKo = titleKo;
    }

    public String titleKo() {
        return titleKo;
    }
}
