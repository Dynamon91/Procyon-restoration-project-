# Test13b — Kihada tree / placeholder cleanup (2026-12-31)

This is a cumulative patch relative to exact pristine Japanese Procyon 2018-04-01 (SHA1 9245bb00cdea9b963910a3e1d4b9ae1a98c53921). Apply with Apply_Tree_Fix.bat or apply_guarded.py, never stack patches. The previous Test13 archive remains intact.

## Changes
- Removed overlapping tree footprints and repetitive unfinished red cliff strips of the empty base city.
- Installed 83 complete native two-by-three tree footprints, 29 native small shrubs, and native Futaai forest border. All six exterior buildings, routes, pavement, pond, flowers, signs, NPCs and door approaches preserved.
- Matched the visible road seams in 616, 617 and 619; native crossings and collision preserved. Only those strips changed, not the complete routes. Original neighbouring layouts cloned, retained unchanged in source.
- No changes to Higan, Kamukamu, teams, puzzles, battle, story or League gate. Existing 8/8 badge progress preserved.

## Checks
- Static flood-fill reaches all six building approaches and three exits. Every tree footprint is complete and non-overlapping; no new out-of-map crossings.
- Actual mGBA native traversal across all three entrances/exits; PC and gym entered, Higan's post-victory dialogue confirmed. All eight flags and puzzle/trainer flags persist after a genuine 128KiB Report save and fresh cold Continue.
- If migrating Test13's Route617 save, the initial view may cache the old layout; visit another map and return to load refreshed seam. The supplied new checkpoint saves on unchanged Route618; rename a copy to match the Test13b ROM. Never overwrite your only save.
- No ROM included. This is a supplemental map cleanup, not original recovered map content.

Next: remaining Cosmo/legendary/Victory Road/League restoration.
