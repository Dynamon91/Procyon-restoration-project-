# Test 06 native map and event audit
Core: official unmodified mGBA 0.10.5. Final SHA256 1735b7671b18e91fb362ec5db225c1d4e532ef117fd6d0ce93c75b473e817781.

## Evidence-backed map
Original Japanese region name フタアイタウン, map 3:14 header 0x314850,
original layout 30x30. 11 source footage frames from 0 to 9 seconds register
against native map render at integer camera offsets (64,56), (64,40),
(48,40), (112,40), (64,24). Terrain, gold entrance, sign, flowers, path and
buildings match structurally; video compression prevents a raw pixel equality
claim. Original map layout and all 900 native block values unchanged.
Original native door metatile 0x383 has behavior 0x60; the two door cells
(10,6),(11,6) were already walkable. Two dummy warp slots 4/5 redirected to
Shrine. Native return to (10,7) tested. Original other doors, map script,
coordinate triggers, signs and connection records unchanged. All original
event data retained; a cloned event table replaces only 2 blocker objects
for isolated staging and appends the explicit temporary return helper.

## Observed guards
Exterior guard positions x9/y7, x14/y8 and the two video dialogues tested
in native textboxes. Lower roaming/other native guard NPC records preserved.
The original native 2018 doorway blockers had different dialogue and no
working Shrine destination. Those original records are preserved in ROM.
Main hallway first guard corrected from staged x8/y26 to registered x8/y23.
The 2019 post-victory text at 90s reproduced, separate from battle defeat text.
Second visible guard at x24/y5; compared all four native directions against
source frame and chose left. Original female sprite, not generated. No footage
dialogue/battle for her; idle only. Cell stood on in footage changed from
blocked to walkable. No fabricated roster or dialogue.

## Original geography
Futaai east connection at 0x316a18 direction4 offset6 -> map group3 map31
(region ID0x70, 612ばんどうろ). Route612 reciprocal west direction3 offset-6
-> Futaai (native bytes unchanged); actual player crossed via x29/y19 to
Route612 x0/y13 and back, both verified native. Route612 also east -> map3:8,
リョクオウシティ (Ryokuou City). Original campaign/story gate remains unverified.

## QA
Native fresh new game via staged entrance, both exterior dialogues, entrance,
empty-party rejection, exit, explicitly test-only helper warp and ordinary
lab starter acquire, normal native Meadoa escape, second guard/cell, original
Ataranine pickup and 131072-byte cold save verified. Bag before/after cold
SHA256 7d368a65bfaeeee9f0d2ba393f3dbeae0739a1ba44c91a8bb5d99af03d4e7386;
item no respawn. Private controlled Lv100 party QA first guard defeated with
native 1480 reward; source postbattle dialogue verified after Futaai reentry
and cold battery boot. The final proofread revision changes only its earlier
staged right-dialogue text pointer/data after identical route QA; exact final
dialogue (サボってても), native entrance and both normal and QA cold batteries
replayed on final binary. No fixture or save in distribution.
