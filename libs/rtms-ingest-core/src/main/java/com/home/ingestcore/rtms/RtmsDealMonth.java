package com.home.ingestcore.rtms;

/**
 * RTMS 거래월입니다. 저장 값은 `yyyyMM` 문자열이며 월 범위는 01부터 12까지입니다.
 */
public record RtmsDealMonth(String value) {

    private static final String REQUIRED_MESSAGE = "dealYmd is required";
    private static final String INVALID_MESSAGE = "dealYmd must be yyyyMM";

    public static RtmsDealMonth of(String value) {
        return new RtmsDealMonth(value);
    }

    public RtmsDealMonth {
        if (value == null || value.isBlank()) {
            throw new IllegalArgumentException(REQUIRED_MESSAGE);
        }
        value = value.trim();
        if (!value.matches("\\d{6}") || !validMonth(value)) {
            throw new IllegalArgumentException(INVALID_MESSAGE);
        }
    }

    private static boolean validMonth(String value) {
        int month = Integer.parseInt(value.substring(4, 6));
        return month >= 1 && month <= 12;
    }
}
