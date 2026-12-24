POKEMON PROCYON / PHANTOM SHRINE TEST 04
Isolated Japanese April 2018 restoration experiment, NOT an original 2019 build
and NOT a patch for Raizen English or other previous patched ROMs.

Apply the cumulative BPS to the exact original Japanese Procyon 2018-04-01 ROM
(CRC32 5DF0FDD0). Drag the original .zip or .gba onto Apply_Shrine_Test.bat
(Python 3 required) or use a BPS patcher. Use a fresh save. Do not overwrite
your original ROM or previous saves. No full ROM, save or original video included.

What is native and verified:
* A new game cannot pass the test entrance without a Pokemon. Obtain a starter
  through the native lab story; come back to the player's house and exit to Shrine.
* The temporary access helper disappears after it verifies a party.
* Normal wild Meadoa Lv34 can appear along the broad hall floor. The original
  April 2018 native species ID210 exists, but its original front was a question
  mark. The visible front artwork is restored directly from the 2019 still.
  Native 5-bit capture compares 1273/1273 visible pixels, with no generated art.
* Recreated Cosmo guard starts native battle with the original female portrait.
  The three native enemy slots are Kazeconco Lv36, Dampire Lv37, Nera Lv36.
  All three species and levels were verified in the live battle's party records.
  The first enemy was displayed. Full victory and 1480 reward remain unverified.
* Ataranine pickup, native 128 KiB save, cold Continue, identical bag screenshot
  and no respawn verified. Test 03 and earlier versions remain preserved.

What is staged or unrecovered:
* Entrance helper, exact guard placement, rate 7 and 72 encounter cells are
  reconstruction choices. Original 2019 encounter table and event flags unknown.
* Guard IVs/default moves and post-battle repeat text are provisional; no claim
  that these were the 2019 values. The native transition does not yet show the
  2019 Team Cosmo logo. Meadoa's hidden artwork/back sprite and original shiny
  palette remain missing; the normal recovered palette is a test fallback.
  Do not treat this as a complete releasable campaign or species restoration.
* Native trainer table relocated without editing the 743 prior records; 22
  aligned base references redirected. Test guard is appended as ID743.
* To rebuild, pass clean source ROM and exact Test03 ROM to build_test_patch.py,
  with the privately preserved Meadoa_2019_Visible_Front.png in current directory.
  The source still/raw sprites/ROMs are deliberately not republished here.

Next: restore the verified Cosmo battle transition; test full victory, reward,
and reentry. Seek original missing Meadoa artwork before completing species.
