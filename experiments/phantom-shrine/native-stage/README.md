# Phantom Shrine GBA asset staging (2019 restoration)

Private work-in-progress, not a ROM or release patch. Original ROM and saves unchanged.

This is the next stage after the 101-frame evidence mosaic. It translates visible scenery into native GBA-style 4bpp tile, RGB555 palette, 16x16 metatile, and map-index data; geometry fits the known Japanese April 2018 1:59 (38×35) and 1:60 (38×38) placeholder layout dimensions. These are **proposed** mappings, not verified original 2019 map IDs. Slot 1:61 remains untouched/reserved.

- 822 distinct 8×8 tiles, 32 bytes per tile, using indexed nibbles.
- 12 banks of 16 little-endian RGB555 words. Index 0 black/transparent depending on drawing mode. No engine-specific palette-bank placement is certified.
- 330 metatile records of eight little-endian tile descriptors (four lower-layer tiles in row-major order, four blank top-layer descriptors). Descriptor bits 0–9 tile ID, 10 horizontal flip, 11 vertical flip, 12–15 palette bank.
- Each .map16 is a row-major array of little-endian metatile IDs; it does NOT contain engine-specific collision/elevation data. Each .walk file contains separate byte flags, 1 allowed in provisional test, 0 blocked. The test map includes visually inferred walkable cells as well as observed movement cells. Unshown parts are padded/blocked, not invented.
- 157 matched floor cells were substituted with exact 2019 still crops and remain pixel-exact through binary decoding. The 157 placements are approximate pattern matches, not a claim that the original ROM tile identities were recovered. Video-derived wall art is quantized/approximate; near-identical compressed 8×8 patterns are merged only with bounded RGB555 error. Source NPC/item overlays were removed to separate them from static backgrounds. Occluded fragments were estimated using repeated visible props and nearby source floor/pillar/border patterns.
- Independent readback verified full decoded rooms and rejected an out-of-range metatile index. Graph search reached the proposed main entrance-to-door and item-room entry-to-pickup approach and reverse main route. This is a static collision graph test; no actual native warp, game event, emulator or patch integration was tested.

## Reproduce
Unzip with directory layout intact, then run in native-stage:
python compile_stage.py
python verify_stage.py
Requires Python with NumPy, Pillow, scikit-learn and its dependencies. The parent contains the video-derived map images, coverage and exact source floor samples. No original ROM needed for these steps.

## Pending native integration
Confirm actual FireRed derivative tileset allocation, primary/secondary bank limits and metatile attribute format. Map, palette and graphics addresses must be placed only in reviewed unused ROM areas; preserve all game saves and progression. Wire test-only transitions through staged map headers without inherited mansion scripts. Restore observed guard battle, item and encounters only when the original IDs/behavior can be established. Test both directions from fresh emulator save before any campaign integration. Native reverse transition and full original map geometry unknown.
