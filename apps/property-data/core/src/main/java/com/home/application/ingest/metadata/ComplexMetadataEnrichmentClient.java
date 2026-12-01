package com.home.application.ingest.metadata;

@FunctionalInterface
public interface ComplexMetadataEnrichmentClient {

    ComplexMetadataResolution resolve(ComplexMetadataLookup lookup);

    default boolean isConfigured() {
        return true;
    }
}
