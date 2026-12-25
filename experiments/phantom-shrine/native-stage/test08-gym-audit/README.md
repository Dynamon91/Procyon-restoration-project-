# Test 08 — native Ryokuou Gym and clean campaign audit

Exact unchanged Test 08 SHA256 9687404fd21d231132505052f77801b04c1c694c1590da9846e566e01d1f6cda (CRC32 39717B6D). Unmodified mGBA 0.10.5 libretro Linux. No new ROM patch in this checkpoint.

## Late Gym regression (controlled, disposable QA track)
The earlier late-game checkpoint did not have prior badges/HM moves because it was created to test the original Shrine gate. To exercise the original Gym puzzle, the native required Strength badge flag 0x823 and Strength move #70 (15 PP) were introduced only in private emulator RAM and a valid party checksum was retained. The existing late QA starter was boosted in private RAM for the native battles. No ROM, opponent, puzzle, reward, or story script was modified and no Gym door or victory flag was directly set.

- Native Strength prompt from boulder event local ID13 successfully activated the original strength flag0x805.
- Pushed original boulders through the actual map using controller inputs, not event/flag injection. Local13 reached (12,27), set 0x117b and opened west door. Local14 reached (37,9), set 0x117c and opened east barrier. Local15 reached (25,18), set 0x117d and opened final leader door. All flags were observed at their native RAM locations.
- Fought and defeated all six existing native Gym trainers (IDs 343,342,54,55,345,257) and leader Ryugan trainer419. Native reward showed Furudo Badge (フルドバッジ), Waterfall outside battle, 6,720 yen and TM07 (item295 ×1); badge flag 0x826 and reward flag 0x254 set. The exact Japanese badge label is authoritative; English romanization provisional.
- Native 128 KiB save / cold Continue at (25,11), map12:0 retained all three door flags, badge and TM07. Actual native walk back to Gym exit succeeded, and the player returned to Ryokuou City (3:8,17,10).
- The Gym was not cleared in the separate clean campaign yet. Original later branch at script0x37c1c0 points to placeholder 0x08AAAAAA under flag0x1102; this remains a static unresolved branch, not an observed crash and not introduced by Test08. Do not edit it without confirming its original trigger and intended message.

## Separate clean playthrough (no fixtures at all)
Fresh boot of exact Test08, no imported save, via native home exit. Native introductory character escorted player to lab; received original Bajiru grass starter Lv5. The first scripted rival battle and follow-up moved the original story variable 0x4071 from 1 to 2, granting five native Poké Balls. No victory is claimed for that first battle. Native wild Chitchi Lv3 was weakened through battle and caught using the second of two ordinary Poké Balls. Subsequent original trainer6 challenge was beaten, Bajiru reached Lv6 and story value advanced to 3. Walked the real route to Tsuyukusa Town (3:12), healed both Pokémon in its original Pokémon Center, and used a native save. Independent cold Continue verifies:
- map34:1, player (11,14)
- story3, milestone flag byte 0x110e–0x1111 all zero
- Bajiru Lv6 HP23/23, Chitchi Lv3 HP16/16, 3 Poké Balls
- battery size 131072 bytes SHA256 f9ebd51ca3f25980fe7b7c8f21e919db902ed9d35f4c60713b68a27624970e17.

Keep these two test tracks separate. The early clean save was earned entirely with native input and will be used to continue normal campaign; the late Gym save is a controlled fixture and cannot certify early campaign progression.

## Input automation (private saves not supplied)
The included Python helper scripts plan ordinary movement and boulder pushes, using read-only runtime coordinates and native input, not RAM writes. Place copies of `map_render.py` and `emulator_harness.py` (rename the latter to `harness.py`) from rom-test-06 in the working directory. Supply the user's own exact Japanese ROM, Test08 patch, and proper local mGBA libretro core. The helpers rely on the same supported build and local workspace names. They stop if NPC dialogue interrupts a move; battle and dialogue must be handled independently. The save checkpoints are preserved privately, not distributed here.

**Next milestone:** start at the clean Tsuyukusa Pokémon Center, replay native story onward without modifying flags, player stats, moves, items or experience. Verify the genuine route through the earlier Gyms and eventually reach the Shrine and Ryokuou naturally. Keep Test08 intact.
