# Procyon Test13 — Kihada City and Higan (2026-12-31)

**Supplemental Japanese restoration, not original recovered content.** Includes prior Test12 changes; original source, English patch and previous checkpoints remain untouched. User-provided Gemini art is the design reference. Original native Kihada was blank; Rokusho's original League facade exists, but its interior is broken.

## Install
Apply the cumulative BPS only to exact original Japanese Procyon 2018-04-01 (SHA1 9245bb00cdea9b963910a3e1d4b9ae1a98c53921). Drag the clean ZIP/GBA onto Apply_Higan_Test.bat (Python 3), or run apply_guarded.py. Checks input and output checksums and every changed range. Does not overwrite an existing different target or any save. Do not stack over Test12 or English patches.

Use a COPY of the Test12 battery saved outside changed maps, or the supplied verified eight-badge Test13 checkpoint. Rename the copied .sav to the Test13 ROM basename. A save inside old Kihada must exit and re-enter to load the revised map. The provided checkpoint is deliberately on unchanged Route617. This package contains no complete ROM.

## New content and verification
- Kihada 48x40: six accessible buildings (PC, Mart, Gym, three inhabited houses), paths, pond, trees, NPCs. Existing native Kokutan/Futaai building graphics and terrain reused, new layout follows the Gemini concept and original three city connections.
- Higan (ヒガン): GBA 64x64 indexed portrait and 16x32 overworld frames converted from the user reference; native field palette and unique trainer portrait/object IDs. Five monsters and twenty moves verified from original native species and level-up data. Original trainer records and Kamukamu portrait/team unchanged.
- 32x28 gym arena: original user concept-derived 4bpp tiles, darkness, bridges, pillars, lanterns and wood stage; four persistent lantern switches and four trainer battles, then Higan. Switch visual state is currently constant, but interaction flags and battle prerequisites work. No official Higan name, badge name, roster or location is claimed.
- Actual mGBA campaign: all four trainers, four switches, five Higan Pokémon defeated using normal controls and learned moves; all eight badge flags verified from cold 128 KiB Report save on Route617. Nurse restores HP/PP. Three houses enter/exit; Mart menu tested. No difficulty changes or story skips while testing.
- Existing Rokusho facade reachable. A temporary guard prevents entering the broken League lobby; the interior is NOT repaired, and the legendary/Cosmo climax/League are not yet completed. This is intentionally a gated development checkpoint.

## Files
The BPS is cumulative relative to pristine ROM. Source builder requires original ROM and exact Test12 output plus the provided indexed art, and native CSV data under endgame-evidence; it independently validates both inputs. Source reference crops are preserved. No original ROM is included. User-provided concept images and battery remain private.

Next milestone: resolve Cosmo climax and legendary evidence, repair League interior and establish Via Vittoria and League gameplay without using inherited Vega records as if original.
