from ai_service.datasets.checksum import normalized_dataset_checksum_from_hashes


def test_normalized_checksum_ignores_row_hash_order() -> None:
    identity = {
        "source_id": "edu.school-location",
        "normalization_schema_version": "school-location-v2",
        "temporal_basis": "SOURCE_DATE",
        "semantic_temporal_value": "2026-03-20",
    }

    assert normalized_dataset_checksum_from_hashes(
        **identity, row_hashes=["row-b", "row-a"]
    ) == normalized_dataset_checksum_from_hashes(
        **identity, row_hashes=["row-a", "row-b"]
    )


def test_normalized_checksum_distinguishes_temporal_basis() -> None:
    identity = {
        "source_id": "fixture.source",
        "normalization_schema_version": "v1",
        "semantic_temporal_value": "2026-07-19",
        "row_hashes": ["same-row"],
    }

    assert normalized_dataset_checksum_from_hashes(
        **identity, temporal_basis="SOURCE_DATE"
    ) != normalized_dataset_checksum_from_hashes(
        **identity, temporal_basis="OBSERVED_AT"
    )
