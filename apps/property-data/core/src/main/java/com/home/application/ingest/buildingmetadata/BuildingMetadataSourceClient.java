package com.home.application.ingest.buildingmetadata;

import com.home.domain.complex.buildingmetadata.BuildingMetadataSourceKind;

@FunctionalInterface
public interface BuildingMetadataSourceClient {
    BuildingMetadataSourceResponse fetch(BuildingMetadataSourceKind sourceKind, String pnu);

    default boolean isConfigured() {
        return true;
    }
}
