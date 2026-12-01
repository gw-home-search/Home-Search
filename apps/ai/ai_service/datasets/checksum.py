from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable


def canonical_json_bytes(value: object) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


def normalized_dataset_checksum_from_hashes(
    *,
    source_id: str,
    normalization_schema_version: str,
    temporal_basis: str,
    semantic_temporal_value: str,
    row_hashes: Iterable[str],
) -> str:
    if temporal_basis not in {"SOURCE_DATE", "OBSERVED_AT"}:
        raise ValueError("normalized checksum temporal basis is invalid")
    sorted_hashes = sorted(row_hashes)
    document = {
        "sourceId": source_id,
        "normalizationSchemaVersion": normalization_schema_version,
        "temporalBasis": temporal_basis,
        "temporalValue": semantic_temporal_value,
        "rowCount": len(sorted_hashes),
        "rowHashes": sorted_hashes,
    }
    return hashlib.sha256(canonical_json_bytes(document)).hexdigest()
