POKEMON PROCYON / PHANTOM SHRINE TEST 05
Isolated cumulative Japanese April 2018 restoration experiment, NOT an
original 2019 build and NOT a patch for Raizen English or any prior patched ROM.

Apply the cumulative BPS to the exact original Japanese Procyon 2018-04-01 ROM
(CRC32 5DF0FDD0). Drag the original .zip or .gba onto Apply_Shrine_Test.bat
(Python 3 required) or use a BPS patcher. Use a fresh save. Do not overwrite
your original ROM or previous saves. No full ROM, save or original video included.

What changed:
* Recovered the Cosmo logo silhouette and colors from the user-preserved 2019
  clip, without AI artwork. This is a palette-reduced approximation of compressed
  footage, not recovered original raw 2019 tiles. All 16289 opaque pixels of
  the derived RGB555 mask match the native stable transition capture.
* The original engine's Big Pokeball wave and shrinking transition now displays
  the reconstructed Cosmo logo ONLY for the appended stage trainer ID743.
  Existing trainers and wild transition selectors retain the native path.
  Matched 10/10 frames of an unmodified native big Pokeball transition on a
  separate existing trainer in a controlled cave-mode negative test.
* The last party record is now Dampire Lv37, because the native 2018 engine
  calculates rewards using the final stored party-slot level. The three
  opponents and levels are unchanged; native AI selects subsequent opponents.
  Test04 gave 1440; Test05 gave the observed 1480. All original 743 records are
  preserved. This internal order is inferred from reward evidence.
* Fresh normal-game starter, guard start, wild Meadoa Lv34, two wild escapes,
  Ataranine pickup, 128 KiB cold boot and no item respawn all passed again.
* In a private controlled QA battle, a strengthened Lv100 Bajiru allowed
  defeating all three native opponents without editing battle behavior. The
  1480 reward, repeated dialogue, exit/reentry, cold Continue and defeated
  guard persistence passed. That enhanced party and save are NOT supplied
  in this patch or included in the repository.

Still unrecovered:
* Original Meadoa back sprite, shiny palette and hidden pixels remain unknown.
  Earlier February/March 2018 patches are partly dependent on the exact clean
  Japanese FireRed base; their literal/target-copy bytes do not establish the
  missing artwork. Original 2018 April native back is a question mark.
* Original 2019 full route, entrance story gate, exact encounter table and
  guard placement remain unknown; this stays a provisional isolated test.
* No full original campaign completion claim is made.

Rebuild: use exact Test04 ROM and the original source ROM plus the private
video-derived logo PNG. Run extract_cosmo_logo.py on the preserved unmodified
clip to generate this PNG. Run build_test_patch.py with source, Test04, PNG and
a fresh output directory (Python, Pillow, Keystone, Capstone required).
No original source video/ROM or full sprite sheet is redistributed.

Next: recover the other visible Shrine guard route/dialogue and original
entrance connection from evidence; only restore Meadoa back/shiny when an
authentic source becomes available.
