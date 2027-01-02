# Pokémon Procyon Restoration

## Project goal

Restore as much of the unfinished Pokémon Procyon as the surviving game data and original Japanese references support. Recover unused areas, events, features, and Pokémon where there is evidence for them, and make the game playable from **New Game through a complete ending**.

Keep the restoration as close to the original as possible. Use surviving sprites, tiles, and music, with no AI-generated graphics. Where original material is missing, clearly label any fan-made additions so players can tell what was recovered and what was created to finish the game.

## Project on hold (January 2, 2027)

The latest Japanese restoration is **Test21g**, preserved on [the restoration checkpoint branch](https://github.com/Dynamon91/Procyon-restoration-project-/tree/checkpoint/phantom-shrine-test-02). The English v0.20 checkpoint below is a separate, older baseline. No English merge has been made. To resume, follow [AGENTS.md](AGENTS.md) and [Copilot instructions](.github/copilot-instructions.md), obtain the exact private inputs from the owner, and review the [Test21g handoff](https://github.com/Dynamon91/Procyon-restoration-project-/blob/checkpoint/phantom-shrine-test-02/archives/2027-01-01-test21g-native-visuals/README_ITALIANO.txt). Do not apply a Japanese patch to English.

## English v0.20 checkpoint

On December 22, 2026, the v0.20 test campaign reached [“Champion of Rokusho / THE END”](docs/the-end.png) in one continuous run from New Game. The Records Room still recognized the win after restarting mGBA, and the guide returned the player to the lobby. This verifies the existing fan-made ending, not a recovered original ending or a new patch release. No ROM, emulator state, emulator binary, credentials, or personal emulator saves are included.

## Rebuild and resume
1. Keep the existing ROM and saves unchanged. Supply the **exact Raizen English Procyon ROM** (CRC32 `6D6CDFAD`) separately.
2. Run `python tools/build.py /path/to/raizen.gba /path/to/new/procyon-v020.gba`, or apply `release/Procyon-v0.20.bps` with a BPS patcher. Apply it only to Raizen English, **not** to the Japanese beta, clean FireRed, or a previous continuation release. Alternatively, `tools/build.py` accepts a separate clean FireRed English Rev0 ROM with `--raizen /path/to/original-raizen.bps`.
3. With the emulator closed, copy `campaign/fresh-v020-main-rokusho-finale-cleared.sav` to the emulator’s save folder and give it the same basename as your rebuilt ROM. Choose Continue, then speak to the attendant in the Records Room to confirm the Champion title. To replay the final battle, use `campaign/fresh-v020-main-rokusho-dragon-cleared.sav` instead.
4. To reproduce the cold check with Python 3, Pillow, and a compatible Linux x86-64 mGBA libretro core: `python tools/verify_checkpoint.py procyon-v020.gba /path/to/mgba_libretro.so cold.png`. The output is a screenshot and the source save remains untouched.

## What is here
- Byte-exact v0.20 cumulative release, the archived source for the v0.20 trade change, and earlier editable v0.5/v0.6 scripts for reference.
- Known-good save checkpoints before leaving the original six-badge story, after the Ground Trial, after the Shrine gift, and after the Frost, Steel, and Dragon Trials, and after the ending. These are separate stages, not patches to apply over each other.
- Source/evidence notes in `docs/RESTORATION.md`; `docs/checkpoint-verified.png` is an emulator capture, not generated art.
- The archived v0.20 incremental trade builder is preserved as written and needs the preceding v0.19 build and its original build-tree dependencies. The reproducible **current build** is the cumulative BPS path above; earlier intermediate releases are not required to resume or build on v0.20.

For a new change, derive another ROM/patch from a copy, preserve this baseline and the clean campaign, keep original graphics, label fan-made content, and use in-game saves across releases.

## Separate Japanese Phantom Shrine experiment (Test 02)

The [Phantom Shrine test checkpoint](experiments/phantom-shrine/README.md) preserves the evidence-guided 2019 room reconstruction, exact Test 02 BPS, source/assets, gameplay screenshots and verified mGBA replay. The test targets **Japanese Procyon 2018-04-01 only**. It is not a continuation of v0.20 and has not been merged into the English campaign. Original ROMs, original private media, saves and state files are excluded.

## Historical patch archive

[Preservation index](archives/README.md): original February and March 2018 Procyon/Deneb patch packages and the verified Raizen English base are retained privately (original developer readme prohibits redistribution). The superseded Shrine Test 01 is archived here alongside Test 02; existing English v0.20 and preview patches remain unchanged. Exact checksums and base compatibility are recorded.

### Phantom Shrine Test 03 (latest experiment)

[Verified native Ataranine pickup](experiments/phantom-shrine/native-stage/rom-test-03/README.txt): item ID 62, original item ball/art/message, exactly one copy in the bag, no respawn across room returns or cold saves. Fresh Test 03 save required. Test 02 remains archived. The v0.20 English campaign is not changed.
