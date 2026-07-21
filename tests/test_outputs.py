from pathlib import Path
import json
import struct
import hashlib

OUTPUT_PATH = Path("/app/recovered.raw")
CORRECT_PATH = Path("/tests/correct.raw")
METADATA_PATH = Path("/app/metadata_map.json")
CLUSTER_SIZE = 65536
NUM_CLUSTERS = 80


def test_output_exists():
    """The agent produced a recovered disk image."""
    assert OUTPUT_PATH.exists(), "no recovered.raw found at /app/recovered.raw"


def test_output_size():
    """The recovered image is the correct total size (80 clusters x 65536 bytes)."""
    size = OUTPUT_PATH.stat().st_size
    expected = NUM_CLUSTERS * CLUSTER_SIZE
    assert size == expected, f"expected {expected} bytes, got {size}"


def test_all_clusters_match_ground_truth():
    """Each cluster byte-exactly matches the known-correct reference (tests/correct.raw)."""
    assert CORRECT_PATH.exists(), "ground truth correct.raw not found in verifier overlay"
    with open(OUTPUT_PATH, "rb") as f:
        recovered = f.read()
    with open(CORRECT_PATH, "rb") as f:
        correct = f.read()

    mismatches = []
    for i in range(NUM_CLUSTERS):
        start = i * CLUSTER_SIZE
        end = start + CLUSTER_SIZE
        if recovered[start:end] != correct[start:end]:
            mismatches.append(i)

    assert not mismatches, f"clusters with wrong content: {mismatches}"


def test_metadata_map_verification():
    """Verifies that the agent correctly parsed QCOW2 header offsets by requiring a metadata map."""
    assert METADATA_PATH.exists(), f"Required metadata tracking file missing at {METADATA_PATH}"

    with open(METADATA_PATH, "r") as f:
        data = json.load(f)

    required_keys = ["overlay_l1_table_offset", "overlay_l1_size", "base_l1_table_offset", "base_l1_size"]
    for key in required_keys:
        assert key in data, f"Missing required structural key '{key}' in metadata_map.json"
        assert isinstance(data[key], int), f"Value for key '{key}' must be an integer"
        assert data[key] > 0, f"Invalid offset metrics for '{key}'"