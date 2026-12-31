# Procyon restoration — Test 12 (2026-12-31)

**Experimental Japanese restoration.** This is a supplemental story reconstruction, not a recovered official 2019 build. The English patch and older Japanese checkpoints are unchanged.

Apply the cumulative BPS directly to the exact original Japanese Procyon 2018-04-01 ROM (SHA-1 `9245bb00cdea9b963910a3e1d4b9ae1a98c53921`). Drag the original ZIP/GBA onto Apply_Shrine_Test.bat (Python 3 required) or run apply_guarded.py. The utility checks original and changed byte ranges, BPS CRC, and complete output digest; it never overwrites unrelated files. Do not stack on Test11 or English patches.

## What's reconstructed
- Seven-badge gate plus defeated Cosmo guard opens a deeper Shrine chamber. Native unused map slot 1:61 and the previous reconstructed shrine materials; no original layout is erased.
- Shine (シャイン) is a native Cosmo commander: trainer301/82, portrait 0x0C; factory map1:52 object4 gfx0x4E. Her new encounter copies trainer301's original four species, items and moves at levels 45–48. The rematch, room, gate, dialogue and award placement are newly authored, not an original recovered event.
- Native story texts at 0xBF661F, 0xBF6808, 0xBF6A40, 0xBF11D2 refer to the battle deity, Shrine, Cosmo objectives and League. Exact deity identity remains unresolved; no legendary is invented or unlockable.
- HM06 (native item344 and move249) is awarded after victory. Existing field logic executes Rock Smash normally.
- Earlier 2019 footage-supported guard, Ataranine and protected incomplete Meadoa continue to function.

## Verified play (mGBA 0.10.5)
- Imported legitimate seven-badge Test11 battery; native travel, guard defeat, item pickup, Meadoa capture protection.
- New chamber gate accessible; HM denied before fight; Shine defeated using normal battle inputs; talk again without repeat; native HM obtained once; cold Continue in chamber.
- HM06 taught to Bajirus, replacing Grass Whistle; Flash, Mega Drain and Cut retained. Exited shrine, Flew to Kokutan, Route 614, broke native rock (17,9) and stepped through.
- Saved using Report; 131072-byte battery cold reboot confirmed location, seven badges, story stage11, move249 and all new/previous shrine flags. Rock can reset on re-entry by design of native field logic.
- Guard script statically checks all seven badges and prior guard flag; lower-badge runtime negative replay is pending. No completed eighth badge or League claimed.

Migration: use a copy of the supported Test11 save. If saved inside B1 when switching versions, leave to the upper floor and re-enter so the new map layout loads. Prefer saving outside revised rooms before migration. Never overwrite your only save. For the supplied checkpoint, rename the battery file to match the verified Test12 ROM filename. No ROM is supplied.

Next milestone: inspect and reconstruct the late route progression, eighth gym, Cosmo climax and League only with verified native evidence where possible; distinguish supplemental design from recovered material.
