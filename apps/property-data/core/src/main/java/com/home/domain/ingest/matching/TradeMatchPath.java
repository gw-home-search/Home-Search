package com.home.domain.ingest.matching;

import java.util.Arrays;

/**
 * RTMS 거래가 complex에 연결된 근거 경로를 나타내며 match evidence의 저장값을 소유한다.
 */
public enum TradeMatchPath {
    APTSEQ("APTSEQ"),
    PNU_UNIQUE("PNU_UNIQUE"),
    PNU_NAME("PNU_NAME"),
    PNU_ALIAS_NAME("PNU_ALIAS_NAME"),
    LEGACY_APT_SEQ("APT_SEQ");

    private final String storedValue;

    TradeMatchPath(String storedValue) {
        this.storedValue = storedValue;
    }

    public String storedValue() {
        return storedValue;
    }

    public static TradeMatchPath fromStoredValue(String value) {
        if (value == null || value.isBlank()) {
            throw new IllegalArgumentException("matchPath is required");
        }
        String normalized = value.trim();
        return Arrays.stream(values())
                .filter(path -> path.storedValue.equals(normalized))
                .findFirst()
                .orElseThrow(() -> new IllegalArgumentException("unsupported matchPath: " + normalized));
    }
}
