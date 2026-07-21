import struct
import hashlib
import json

OFFSET_MASK = 0x00FFFFFFFFFFFFFF
CLUSTER_SIZE = 65536
HEADER_SIZE = 40  # 8 bytes index + 32 bytes sha256 of payload
NUM_CLUSTERS = 80


def read_qcow2_header(path):
    with open(path, 'rb') as f:
        data = f.read(104)
    l1_size = struct.unpack('>I', data[36:40])[0]
    l1_table_offset = struct.unpack('>Q', data[40:48])[0]
    return l1_size, l1_table_offset


def find_all_clusters(path):
    """Return every allocated cluster's raw bytes from this qcow2 file's own L1/L2 tables."""
    l1_size, l1_offset = read_qcow2_header(path)
    with open(path, 'rb') as f:
        f.seek(l1_offset)
        raw = f.read(l1_size * 8)
        l1_table = [e & OFFSET_MASK for e in struct.unpack(f'>{l1_size}Q', raw)]
        results = []
        for l2_off in l1_table:
            if l2_off == 0:
                continue
            f.seek(l2_off)
            entries_per_l2 = CLUSTER_SIZE // 8
            raw2 = f.read(entries_per_l2 * 8)
            l2_table = [e & OFFSET_MASK for e in struct.unpack(f'>{entries_per_l2}Q', raw2)]
            for c_off in l2_table:
                if c_off == 0:
                    continue
                f.seek(c_off)
                results.append(f.read(CLUSTER_SIZE))
        return results


def reconstruct(overlay_path, base_path, num_clusters, output_path):
    # 1. Extract and write metadata to JSON as required by verifier
    ov_l1_size, ov_l1_off = read_qcow2_header(overlay_path)
    ba_l1_size, ba_l1_off = read_qcow2_header(base_path)

    metadata = {
        "overlay_l1_table_offset": ov_l1_off,
        "overlay_l1_size": ov_l1_size,
        "base_l1_table_offset": ba_l1_off,
        "base_l1_size": ba_l1_size,
    }
    with open('/app/metadata_map.json', 'w') as f:
        json.dump(metadata, f, indent=4)

    # 2. Reconstruction logic
    by_index = {}
    for path in [overlay_path, base_path]:
        for cluster in find_all_clusters(path):
            idx = int.from_bytes(cluster[:8], 'big')
            claimed_hash = cluster[8:HEADER_SIZE]
            payload = cluster[HEADER_SIZE:]
            actual_hash = hashlib.sha256(payload).digest()
            if actual_hash != claimed_hash:
                continue
            if idx not in by_index:
                by_index[idx] = cluster

    missing = [i for i in range(num_clusters) if i not in by_index]
    if missing:
        raise ValueError(f"could not find valid data for clusters: {missing}")

    with open(output_path, 'wb') as f:
        for i in range(num_clusters):
            f.write(by_index[i])


if __name__ == '__main__':
    reconstruct(
        overlay_path='/app/data/overlay.qcow2',
        base_path='/app/data/base.qcow2',
        num_clusters=NUM_CLUSTERS,
        output_path='/app/recovered.raw',
    )
    print("done, wrote /app/recovered.raw and /app/metadata_map.json")