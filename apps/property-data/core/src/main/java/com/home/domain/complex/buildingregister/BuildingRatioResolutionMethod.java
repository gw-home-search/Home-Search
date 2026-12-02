package com.home.domain.complex.buildingregister;

public enum BuildingRatioResolutionMethod {
    RECAP_DIRECT,
    RECAP_COMPONENT_CALC,
    TITLE_DIRECT_CONSENSUS,
    RECAP_NUMERATOR_TITLE_DENOMINATOR,
    TITLE_AGGREGATE_CALC,
    STANDALONE_TITLE_DIRECT,
    STANDALONE_TITLE_COMPONENT_CALC;

    public boolean usesTitleHierarchyEvidence() {
        return switch (this) {
            case TITLE_DIRECT_CONSENSUS, RECAP_NUMERATOR_TITLE_DENOMINATOR, TITLE_AGGREGATE_CALC -> true;
            case RECAP_DIRECT, RECAP_COMPONENT_CALC, STANDALONE_TITLE_DIRECT, STANDALONE_TITLE_COMPONENT_CALC -> false;
        };
    }
}
