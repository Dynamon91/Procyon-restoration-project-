POKEMON PROCYON — PHANTOM SHRINE TEST 07
Experimental campaign-connected access (Japanese April 2018 base).
This is a supplemental fan-restoration entry, NOT recovered original 2019 campaign code.
Test 06 and every previous patch remain preserved separately.

NEW
* A fresh game exits the starting house to normal Shirahana Town, not to Futaai.
* The original Futaai door blockers retain original positions/dialogues until all
  three conditions hold: George completion flag 0x1176, Route 612 completion flag
  0x1177, and story variable 0x4071 >=11. Then they use the observed 2019 positions
  and dialogue and the native doorway leads to the previously restored Shrine.
* The test-only return helper and home shortcut are removed. Original route
  connections, campaign trainers, story writes, Futaai buildings and layout
  are unchanged. No new story flag or variable is written by the supplemental gate.
* No verified 2019 developer unlock script has been recovered. These conditions
  are an explicitly supplemental, conservative bridge to the video content.

HOW TO TEST
1. Apply the cumulative BPS to the exact clean Japanese April 2018 ROM:
   source CRC32 5DF0FDD0; SHA1 9245bb00cdea9b963910a3e1d4b9ae1a98c53921.
   Use your preferred BPS patcher, or drag the original ZIP/GBA onto Apply_Shrine_Test.bat.
   Do NOT apply this to Test 06, English v0.20, or another patched ROM.
2. Use a separate test save. A normal new game starts in Shirahana. The added
   entry is gated behind native campaign progress; there is no debug warp in this
   build. Avoid reusing save states or older test saves in changed maps.
3. Original campaign from beginning to this late-game checkpoint has not yet
   been replayed end-to-end. Use Test 06 if you want immediate Shrine access.

VERIFIED (mGBA 0.10.5, real emulator frames)
* Fresh game / original home exit.
* Original George battle (native trainer398) advances 9 to 10 and sets 0x1176.
* Native three-grunt event 44/258/223 advances 10 to 11 and sets 0x1177.
  Controlled QA used state9 checkpoint and enhanced starter; earlier run's
  already-set 0x1177 was reset only in private emulator RAM before replay.
  No enemy or campaign code was edited for the tests.
* Negative gate controls: early, only George, only Route 612, both flags with
  insufficient story value; original guard blocking dialogues shown.
* Positive case: verified native completion returns to Futaai through original
  route connection, both guards move to observed positions, both source dialogues.
* Both door cells, native Shrine exit and reentry after cold 128 KiB Continue.
* Meadoa observed wild Lv34 front sprite/escape; Ataranine pickup once,
  identical bag image before and after cold save and no item on floor.
* Interior trainer743 battle and original recovered repeat dialogue.
* BPS rebuild exact, rejects wrong base, only 499 bytes differ from Test06
  within Futaai header pointers, original home warp and reserved code bank.

Do not mistake boosted private QA saves for normal campaign progression.
No original ROM, developer download archive, save file or emulator is bundled.
