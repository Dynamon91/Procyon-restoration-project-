POKEMON PROCYON / PHANTOM SHRINE TEST 06
Isolated cumulative Japanese April 2018 restoration experiment, NOT an
original 2019 build and NOT a patch for Raizen English or prior patched ROMs.

Apply the cumulative BPS to the exact original Japanese Procyon 2018-04-01 ROM
(CRC32 5DF0FDD0). Drag the original .zip or .gba onto Apply_Shrine_Test.bat
(Python 3 required) or use a BPS patcher. Use a fresh save. Do not overwrite
your original ROM or previous saves. No full ROM, save or original video included.

What changed:
* Identified the original Futaai Town (3:14) exterior from the 2019 footage.
  All 11 sampled camera offsets register to the native map. The original
  terrain, temple facade, path, layout/collision and tilesets are preserved.
  The two existing entrance placeholders now route the original two door
  cells into Shrine 1:59. Exit returns to the actual Futaai facade.
* The two original entrance-blocking guard objects now use the observed
  2019 positions (9,7), (14,8) and transcribed Japanese conversation.
  Other original NPCs and their scripts are retained. The first interior
  female guard moves to the observed (8,23), with her distinct post-battle
  line from the footage restored. The other interior female guard is
  placed at (24,5), facing left following native sprite comparison, with
  the stood-on floor cell made walkable. Her dialogue and party are unknown;
  she is only an idle observed NPC, no invented battle or reward.
* Original Futaai east route connection to Route 612 (3:31) and reciprocal
  west return, plus original connections/doors, preserved and tested.
  Route 612 further connects east to Ryokuou City (3:8). The native story
  unlock of the Shrine entrance is NOT yet established.
* The temporary starting-house exit takes you to Futaai's path (11,9)
  for testing only. An explicitly test-only return helper at (12,18)
  returns to Shirahana so a fresh player can choose the normal starter.
  Original main campaign integration remains open; no historical claim about
  that helper or the temporary access warp.
* Fresh start, original two door warps and exterior dialogue, no-party gate,
  native starter, normal wild Meadoa escape, Ataranine x1 and 128 KiB cold
  save verified. The native first guard's full battle and 1480 reward were
  repeated with an enhanced private QA party, and the observed new dialogue
  remained after Futaai exit/reentry and cold boot. Enhanced party not included.
  The final source-proofread release has the correct サボってても line.

Previous restoration remains:
* Meadoa visible front from source still, original Cosmo transition restored
  using video-derived logo, native enemy roster and reward. The second guard
  has no known original roster. Original Meadoa back/shiny remain unrecovered.
* Sources and old patches retained on the development branch. No original
  source ROM or developer video is distributed.
* To rebuild, pass clean source and exact Test05 ROM to build_test_patch.py
  with a fresh output directory. Optional match_reference.py validates frame
  registration from the exact original user clip with FFmpeg + NumPy/SciPy/Pillow.

Next: trace the native Route 612/Ryokuou story gate and the original
Futaai access progression before replacing temporary test access.
