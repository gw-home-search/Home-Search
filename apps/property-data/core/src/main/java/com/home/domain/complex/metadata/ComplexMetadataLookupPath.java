package com.home.domain.complex.metadata;

/**
 * 단지 메타데이터 원천 후보를 찾은 조회 경로를 나타내며 enrichment attempt 증거로 저장된다.
 */
public enum ComplexMetadataLookupPath {
    CANONICAL_PNU,
    CANONICAL_PNU_NAME,
    APPROVED_PREFIX_ALIAS,
    APPROVED_PREFIX_ALIAS_NAME,
    COMPLEX_PK_DIAGNOSTIC,
    BUILDING_PNU,
    NONE;
}
