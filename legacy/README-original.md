# Pokémon Procyon recovery and QA checkpoint
2026-12-19. Private project backup, not a new game patch. The last public deliverable in this project remains Ridge Survey v0.6.

This archive preserves editable v0.5 and v0.6 scripts, baseline verification, the Route 606/607 test harness, and selected emulator proof. No ROM, emulator core, fixture save, emulator state, or player save is included. Work in a fresh directory, never in the folder containing your own save.

## Inputs
The archive IDs and SHA-256 values in INPUTS.tsv identify existing saved inputs. Download those copies separately where authorized. The release zips contain patches rather than a playable ROM.

Place these files beside the scripts:
- 'original.gba' extracted from 'procyon-2018-04-01.zip' (original Japanese for comparison only).
- 'translation.bps' taken from 'procyon_english_expansion_firered.bps' inside the supplied Raizen RAR. If an archive manager is not available, invoke 'python extract_raizen_bps.py /path/to/raizen.rar' with Python 3 and system libarchive.
- 'Procyon-Victory-Road-Ridge-Survey-v0.6.bps' from the v0.6 ZIP.
- 'Procyon-Rokusho-Isle-v0.4.bps' from the v0.4 ZIP (needed only for the editable regeneration drill).

Under 'base-src/', provide a clean English FireRed Rev0 as 'pokefirered.gba' and the public pret 'charmap.txt'. The verified local build followed https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/INSTALL.md with agbcc revision da598c1d918402c42c0c0d7128ba14567f3175e9 from https://github.com/pret/agbcc. The reference build used Debian’s ARM binutils 2.44 and libpng 1.6 headers. 'make compare' in that checkout verifies the clean build.

## Two different recovery checks
1. 'python recover_baselines.py' reapplies Raizen, then reapplies the saved v0.6 BPS. It verifies the original JP, clean FireRed, Raizen, and v0.6 hashes and writes 'verified.gba' and 'verified-v06-bps.gba'.
2. 'python rebuild_editable.py' reapplies the earlier v0.4 BPS, then runs the editable Victory Road v0.5 and Ridge Survey v0.6 sources. It verifies both editable outputs and compares v0.6 to the already re-applied release byte for byte. It does not regenerate the exact container bytes of the historical BPS or rebuild v0.4 from its unpublished original scripts.

## Test scene
Use Python 3 with Pillow and place a libretro mGBA core at './mgba_libretro.so'. The verified core hash is in INPUTS.tsv; its original source is the Linux x86-64 mGBA nightly from https://buildbot.libretro.com/nightly/linux/x86_64/latest/. A different core can require input-timing changes. No GBA BIOS was needed.

Run in order:
    python compare_shores.py
    python check_shores.py
    python test_intro.py
    python island_qa.py
    python island_cross.py
    python island_return.py
    python island_save.py

The two fixtures seed Pikachu with Surf, badge/party flags, and a starting shore through the bedroom TV; they are not organically earned playthroughs. The Surf launch, landing, pickup, relaunch, return, saving, and cold reload then run on the exact released v0.6 ROM using normal controls. Route 606 is Mystic Water; Route 607 is Iron. The QA scripts create disposable files only in 'shore-tests/'. Selected screenshots show native pickups, disembarking, and items after cold reboot; the additional '-cold-raizen' frames came from opening those test saves on the exact unmodified English port.

Earlier private trade, Fly, tutor, fossil and Day Care emulator states were not recovered. Route 614 is still research only: original Hantama to Lopple/Spelven, with the inherited English trade and argument bug observed separately. No fix is included here. Do not equate any diagnostic workaround with a released trade, Waterfall route, or League finale.

## Restore drill result
An empty-directory restore re-applied the original published patch and separately rebuilt the byte-identical v0.6 ROM from editable source. Both shore round trips and cold saves reproduced in mGBA; the two final Bag screenshots matched the checkpoint pixel for pixel. Surf animation frames can differ by timing.
