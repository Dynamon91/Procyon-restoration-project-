# Route 612 / Ryokuou native story audit — 2026-12-24

This is a research checkpoint against the clean Japanese April 2018 release and the existing cumulative Shrine Test 06. It is not a new patch, an English localization merge, or recovered 2019 campaign code.

## Native findings

- Ryokuou City (3:8), coordinates (1,25–28), checks story variable 0x4071 == 9. Native script at 0x37bc34 (other tile variants converge) has George's dialogue: he warns the player about Team Cosmo activity on Route 612, then challenges the player to prove they are strong enough. On victory, the script writes story value 10 at 0x37bc7d.
- Route 612 (3:31), coordinates (15,9) and (15,10), checks 0x4071 == 10. Native scripts 0x37c268 and 0x37c2b9 move three grunts into position. Their native battle calls use trainer IDs 44, 258 and 223 (0x37c312, 0x37c354, 0x37c38f). The first grunt identifies the player as the person who foiled the bridge demolition plan.
- Both branches converge on 0x37cb30, remove objects 8–10, set flag 0x1177, and set story value 11.
- The original Futaai Town (3:14) temple door NPCs (10,7 and 11,7) have flag zero, not the Route 612 flag. The 2018 original has no confirmed corresponding Shrine entrance warp. The later footage does show access, but does not establish exactly which event unlocks it.
- A different native script also writes value 11; do not unlock solely using that variable. Any eventual supplemental gate must identify the actual native completion signal. Do not remove the two blockers or invent a campaign transition prematurely.

## Actual mGBA 0.10.5 verification

- Starting at Test 06's unchanged Route 612 map with a native starter and story value 1, the three existing guards are visible. Walking through the coordinate with that value does not activate the challenge.
- A private controlled fixture sets only the story variable to 10 to test the existing event; the original George battle is statically traced, not yet played. The native three-grunt event begins, and all three existing trainer fights are completed using a private enhanced starter fixture (level, experience, combat stats/HP and player-side battle stages; no opponent or ROM story edit).
- Native event itself advances 10 to 11 and removes the three guards. A native 128 KiB battery save and independent cold Continue retain value 11 and the cleared route.
- Moving west via the original reciprocal route connection reaches Futaai. A separate controlled replay from the same **unchanged Route 612** checkpoint with the clean April 2018 ROM enters original Futaai and confirms the genuine door guard still denies passage at story value 11. This proves Route 612 completion is not sufficient to certify an original Shrine door unlock.
- Test 06 and every previous patch remain unchanged. The preview is composed of actual emulator captures, not fabricated recovered art. Private test state/save files are excluded from this repository.

## Next milestone
Trace the rest of the original story and the genuine Ryokuou event on both sides. Confirm whether a later original signal changes the temple gate. If no original trigger exists in the preserved release, keep the 2019 restoration's eventual entry explicitly supplemental and guarded by verified original progression instead of presenting it as recovered code.

Run `python audit_native_gate.py <your exact Japanese April 2018 ROM>` to verify the relevant byte-level assertions, and compare the emitted JSON to native-gate.json.
