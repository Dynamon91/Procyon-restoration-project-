# Test 04 verification
Core: official mGBA 0.10.5, compiled unmodified from upstream. Fresh new game,
no altered player stats. Separate branches from the same before-guard state.
All screenshots in preview are actual native frames.

- Native gate denies empty party, normal lab starter obtained, gate clears.
- Meadoa spawned as male Lv34, two natural flee outcomes. Pixel comparison at
  native screen origin (144,16) using RGB channels shifted right three bits:
  1273 matching visible opaque source pixels, 0 mismatches.
- Cosmo guard invokes native trainer battle. First enemy displayed female Lv36.
  Live encrypted party records checksum-verified: species 363 / lv36 / HP100,
  21 / lv37 / HP107, 107 / lv36 / HP109. This verifies opponent roster, not victory.
- Vanilla native transition was observed without the video logo; this is open.
- Ataranine found, quantity 1; cold 131072-byte battery import; bag PNG
  SHA256 7d368a65bfaeeee9f0d2ba393f3dbeae0739a1ba44c91a8bb5d99af03d4e7386
  identical before/after cold boot. Leave/reentry shows no ball.
- Gate flag 0x1E9 absent original 1411 bounded object records and literal
  set/clear/check flag byte pattern scan. Staging-only, not globally certified.
- Back/shiny artwork is not proven. The visible front is restored from source.
- No changes to prior trainer records; no claim of historical gate/rate/position.
- BPS independently applies to exact Japanese base; previous patched base refused.
