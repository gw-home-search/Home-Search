package com.home.application.ingest.buildingprofile;

public record BuildingProfileAnalysisSummary(
        int assignmentCount, int complexMatchCount, int comparisonCount, int fieldCount, boolean alreadyCompleted) {}
