# Phantom Shrine — 2019 evidence restoration, Test 02

This checkpoint is an independent **Japanese-ROM development experiment**. The production v0.20 English restoration on `main` is unchanged. Do **not** apply this patch to the English Raizen ROM, the v0.20 campaign, clean FireRed, or an earlier continuation.

![Actual mGBA tests including the corrected darkness setting](native-stage/rom-test-02/Phantom_Shrine_Test_02_mGBA.png)

## Verified milestone (2026-12-23)

- [x] Reassembled and reviewed the surviving original 2015 and 2019 development evidence.
- [x] Identified the original April 2018 Phantom Shrine placeholder map slots 1:59–61. They had mansion layouts, not the later temple designs.
- [x] Reconstructed the visible portions of the 2019 entrance, main hall, east corridor and item room from 101 gameplay frames. Unseen areas remain blocked.
- [x] Generated GBA-format assets: 822 distinct 8×8 tiles, 330 base metatiles, 12 RGB555 palette banks; 157 floor cells matched exact original-still patterns and survived graphics decoding.
- [x] Native Test 02 introduced two separate layouts in 1:59–60, three provisional warp records, and a temporary early entry from the starting house's exit. Slot 1:61 remains untouched.
- [x] Inherited placeholder cave-darkness issue reproduced in Test 01 and fixed in Test 02.
- [x] Official mGBA 0.10.5 fresh-game test: home entry, movement, both room transitions and return to Shirahana Town.
- [x] Fresh native 128 KiB save and cold Continue at item room (9,4), identical rendered frame, return warp still working.
- [x] Test 03: restore native Ataranine item ID 62; native pickup, bag quantity ×1, no respawn on room return and cold save/reload verified in mGBA.
- [ ] Verify and stage Team Cosmo guard roster/event IDs and Meadoa encounter (original internal IDs and placeholder wild table now audited).
- [ ] Reconcile further unknown geometry and integrate only after testing original progression; no unrecovered original ending claimed.

## Download and rebuild

- [Test 02 package](native-stage/rom-test-02/Procyon_Phantom_Shrine_Test_02.zip) (BPS patch, safe Windows apply BAT/Python, manifest, input tape, actual screenshot preview). No ROM or personal saves bundled.
- [Standalone BPS](native-stage/rom-test-02/Procyon_Phantom_Shrine_Test_02.bps). Source: **Japanese Procyon 2018-04-01**, CRC32 `5DF0FDD0`, SHA1 `9245bb00cdea9b963910a3e1d4b9ae1a98c53921`. Target CRC32 `5B0EBD7F`, SHA256 `bc03af91f6f0b9ae8b6b11a285307a46f77a0c42cd2c02935bdb2d1eb5ee62eb`.
- [Full manifest](native-stage/rom-test-02/patch-manifest.json) and [input tape](native-stage/rom-test-02/controller-tape.json).
- The parent `native-stage/` directory contains the exact generated binary tile, palette, metatile, map and walkability data used by the patch builder. The builder is reproducible with these files. Run it in a copy; it regenerates the manifest as an *unverified* candidate. Reuse the archived verified manifest to apply the byte-identical verified patch, never claim new emulation verification from the builder alone. The compositor/compiler source is provided for future refinements but requires the private evidence mosaics/coverage, which are not distributed publicly.
- The original Japanese ROM, original video/still archives, original/personal saves, emulator states, binaries, or credentials are **not included**. The full reference archive stays private; the repository contains only the generated work, BPS delta, evidence map metadata and test screenshot. No AI-generated graphics.

## Evidence distinction

The 2019 official development footage confirmed the named Phantom Shrine hallway, Team Cosmo battle, wild male Lv34 Meadoa encounter, and Ataranine item room. The original 2019 map ROM is not recovered. The geometry is evidence-guided reconstruction, not original 2019 source data. The temporary door placement, walkability and reverse transitions are fan-made staging for testing, not verified historical logic. Unknown original parts and unrecovered event data must remain clearly marked.

Next milestone: identify the native guard/item IDs and verify their event logic before adding them to the isolated test. Keep this checkpoint intact and do not modify the English campaign.

## Current Test 03 checkpoint

![Native Ataranine pickup and save verification](native-stage/rom-test-03/Phantom_Shrine_Test_03_Ataranine.png)

[Test 03 package](native-stage/rom-test-03/Procyon_Phantom_Shrine_Test_03.zip) • [BPS](native-stage/rom-test-03/Procyon_Phantom_Shrine_Test_03.bps) • [Native event audit](native-stage/rom-test-03/NATIVE-EVENT-AUDIT.md). Japanese 2018-04-01 base only, target CRC32 `1C710CFD`. Start fresh: Test 02 item-room saves may retain old object templates. Original item record is unchanged, and the pickup flag is a provisional staging flag, not a recovered 2019 flag. The 2018 Shrine wild tables are all placeholder Bajiru; Meadoa was observed at level 34 in 2019. Exact trainer party is not present in the scanned older grunt records. No wild encounters or guard battle enabled yet.
