# Historical patch preservation index

Separate original releases, translation bases and restoration work. They must
not be stacked on one another.

## Original Japanese developer patches (private archive)

The original release readme explicitly prohibits patch redistribution. We
preserve the unmodified archives privately for the owner's preservation
work rather than mirroring them in this public repository. All ZIP members
pass archive CRC checks; the four BPS patches pass internal patch CRC checks.
The private backup copies were read back and matched the original SHA256.

| Archive | Version | Source CRC32 | Deneb target | Procyon target |
| --- | --- | --- | --- | --- |
| 180223PD.zip | 2018-02-23 | 3B2056E9 | 97327B86 | 417C4003 |
| 180309PD.zip | 2018-03-09 | 3B2056E9 | E312B872 | 0E9CD9B3 |

Each contains both original BPS patches, original readme and patch manual.
The Japanese April 1, 2018 ROM (CRC32 5DF0FDD0) is held privately, but its
original distribution patch package is not presently available; it is not
listed as preserved. Do not treat the later 2019 video as a released ROM.

## Raizen English port (private base archive)

The independently verified archived RAR is
`procyon_english_expansion_patch_firered.rar`. It includes the FireRed
BPS, readme and checksum file. Clean English FireRed Rev0 CRC32 DD88761C
→ Raizen English CRC32 6D6CDFAD. Its readme also describes a second
Japanese-base BPS, but that second file is **not** contained in this RAR.
Third-party archive not publicly redistributed.

[Complete original/private archive and member checksums](historical-patch-checksums.json).

## Restoration work retained in Git

- [v0.20 English cumulative patch](../release/Procyon-v0.20.bps): requires
  exact Raizen English base CRC32 6D6CDFAD.
- [Futaai hint experiment](../previews/futaai-hint/Futaai-hint-v020-preview.bps)
  and [Kokutan Rock Smash experiment](../previews/kokutan-hm06/Kokutan-Rock-Smash-v020-preview.bps):
  existing v0.20 previews, not standalone ROMs or cumulative releases.
- [Phantom Shrine Test 01 archive](../experiments/phantom-shrine/archive/test-01/README.md):
  original first reconstruction patch; known inherited darkness defect, superseded.
- [Phantom Shrine Test 02](../experiments/phantom-shrine/README.md):
  corrected Japanese-base development test, verified in mGBA.

The restoration's `main` branch remains unchanged. This archive index is
not an assertion that all historic official versions or earlier fan
translations have been recovered. No original ROM, original patch
archive, emulator state, or private save is committed.
