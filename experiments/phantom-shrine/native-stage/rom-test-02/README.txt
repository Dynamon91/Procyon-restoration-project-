PROCYON PHANTOM SHRINE — PRIVATE TEST PATCH 02
Supersedes private Test 01; not the English campaign patch.

Test 01 entered the real game map but inherited the old mansion's Flash
darkness. Test 02 changes only the two cave bytes (1 to 0) in the two
staged map headers, and maintains the same game-format assets, collision
data and provisional test warps. The corrected lighting was verified
on actual mGBA 0.10.5 emulated Game Boy Advance gameplay.

Windows use:
1. Extract this ZIP into a new test folder.
2. Double-click Apply_Shrine_Test.bat. It looks for the original
   Downloads\procyon-2018-04-01.zip. Alternatively drag the original
   Japanese .gba or ZIP onto the BAT. Standard Python 3 is required;
   your normal Python install is detected. You can also use a BPS patcher.
3. It creates Procyon_Phantom_Shrine_Test_02.gba only after all checks
   pass. It will not overwrite a different existing file.
4. Open the TEST ROM with a fresh test save. Start a new game, go
   downstairs, finish the mother's dialogue, and leave the house. The
   exit is temporarily redirected to the Shrine. Go north to the main
   hall, east across the hall, north up the eastern corridor, and up at
   the doorway into the item room. The room's south entrance returns
   to the main hall. South at the main entrance returns to Shirahana
   Town. This development route is not the final story progression.
5. The test only includes visible room geometry and provisional warps.
   The Team Cosmo guard, wild Meadoa and Ataranine pickup are not enabled
   yet. Unshown original map geometry remains blocked.

VERIFIED on unmodified official mGBA 0.10.5 libretro Linux core:
- Fresh new game, original house and mother dialogue.
- House exit to Shrine (map 1:59, x7 y32); full-light appearance.
- Walk through the hall and eastern corridor, collision stops at boundary.
- Shrine door to item room (1:60, x7 y7).
- Item room movement (x9 y4).
- Return warp to hall (1:59, x21 y3).
- Main entrance returns to town (3:0, x17 y15).
- Fresh native battery save (131072 bytes, valid 14-sector first saved slot).
- Independent fresh emulator process imports battery only, cold Continue
  returns to item room (1:60, x9 y4) with byte-identical rendered frame;
  return warp still works.
- Exact original Japanese source SHA1 9245bb00cdea9b963910a3e1d4b9ae1a98c53921,
  CRC32 5DF0FDD0; target CRC32 5B0EBD7F; target SHA256
  bc03af91f6f0b9ae8b6b11a285307a46f77a0c42cd2c02935bdb2d1eb5ee62eb.
- Patch's native tiles, palette split, map pointers, warp records and
  visual decode verified. Original ROM unchanged, no existing save used.

Phantom_Shrine_Test_02_mGBA.png is actual gameplay evidence, not a mockup.
controller-tape.json and emulator_harness.py are for test reproduction with
the official mGBA libretro core built from tag 0.10.5 (no emulator binaries
included). No full ROM, save or state is included.

NEXT: verify native Team Cosmo trainer graphics/roster/event identities and
Ataranine item records; preserve original progression and avoid making up
unseen rooms, wild rates, dialogue, or ending. No repo publication.
