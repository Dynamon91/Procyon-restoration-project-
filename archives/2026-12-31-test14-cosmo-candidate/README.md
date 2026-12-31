# Test14 — supplemental Cosmo commander return (verified)
This cumulative Japanese restoration candidate preserves Test13b, all eight badges, Kihada/Higan, Kamukamu, original trainer records and prior Shrine events. The English patch/main branch is unchanged. The supplemental Aran climax is verified; the League is not complete. See QA_Cosmo_Victory.md for the completed native run.

Use exact Japanese 2018-04-01 base SHA1 9245bb00cdea9b963910a3e1d4b9ae1a98c53921. Drag original ZIP/GBA onto Apply_Cosmo_Test.bat (Python 3), or run apply_guarded.py. Do not stack patches. Copy your battery first; save outside modified chamber before upgrading. No ROM supplied.

## Original evidence vs new reconstruction
Native trainer 408 Aran, portrait 0x0B, factory OW graphic 0x31, retained three species and exact original items/moves. The new supplementary encounter (trainer 765) raises levels to 52, 53, 54; all eight badge flags and Shine defeat are prerequisites. Its dialogue and seal state are newly authored using native Cosmo lore, not recovered official scenes. Legendary identity remains unknown; no new legendary or species has been inserted. The League guard redirects toward Shrine before Aran and still protects the corrupt lobby after victory pending actual repair.

## mGBA 0.10.5 verification
- PASS cold Continue from legitimate eight-badge Test13b battery, native Fly to Futaai, walk through Shrine to chamber.
- PASS seven-badge negative test from genuine Test12 battery after leaving and reentering room (cached object list refreshes). Aran refuses battle.
- PASS all three opponent species entered battle; Chekkid and Galaxia defeated normally. Tentacruel was subsequently defeated using native pickups and medicines; postbattle persistence and full cold Continue verified (see QA_Cosmo_Victory.md).
- PASS Rokusho gate redirects toward Shrine before Aran; facade intact, lobby still protected.
- PASS 128 KiB cold Continue outside Shrine in Futaai, all eight badges, Shine/Higan flags true and Aran flag false; fully healed party, no cheat/RAM writes. Save SHA256 e88b9ef8edaca4709486f86b05dea1f00777f6bac47c31d0ede3393cb1dfc8dc.
- Exact candidate SHA256 88ee1f7568c8880d98501148c9bc1e76ac457cc8119e4579c817debb34ec0d0a.

Next: investigate native Victory Road layouts and repair League lobby; legendary identity still unresolved.
