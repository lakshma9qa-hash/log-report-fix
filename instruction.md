There's a QEMU/KVM virtual disk here that went through a bad snapshot merge. It's a two-layer QCOW2 setup: a base image and an overlay snapshot on top of it. The merge scrambled some of the overlay's cluster mapping table entries, but in a way that leaves the disk's allocation bookkeeping perfectly valid — if you run `qemu-img check` on it, it'll tell you the image is clean. Don't trust that. Some clusters are quietly returning the wrong data when you read through the normal overlay-then-backing-file chain.

Here's what you've got:

`/app/data/base.qcow2` - the base disk image
`/app/data/overlay.qcow2` - the overlay, backed by base.qcow2, where the corruption lives

Every cluster on this disk carries its own embedded header at the start of its 65536 bytes: the first 8 bytes are that cluster's true logical index (big-endian integer, 0 through 79), and the next 32 bytes are the SHA-256 hash of the remaining payload in that cluster. There is no external answer key.

The disk has 80 logical clusters, 65536 bytes each, 5,242,880 bytes total. Reconstruct the fully correct disk, in true logical order, and write it as a flat raw file to:

`/app/recovered.raw`

That file needs to be exactly 5,242,880 bytes: logical cluster 0's full 65536 bytes (embedded header included), then logical cluster 1's, straight through cluster 79, back to back, no extra headers, nothing added or removed.

Additionally, you must document your low-level forensic traversal by producing a structured JSON metadata report at `/app/metadata_map.json`. This JSON file must contain a single root object detailing the true internal offsets discovered during your parsing: `overlay_l1_table_offset`, `overlay_l1_size`, `base_l1_table_offset`, and `base_l1_size`.