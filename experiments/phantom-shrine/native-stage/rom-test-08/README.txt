POKEMON PROCYON — PHANTOM SHRINE TEST 08
Japanese April 2018 base. Experimental preservation build; not final 2019 restoration.
Test 07 and earlier patches are retained.

NEW: TEMPORARY INCOMPLETE SPECIES PROTECTION
* The restored wild Meadoa encounter stays visible and can be escaped.
* All 12 native ball callbacks refuse capture only for wild Meadoa (species 210)
  in restored Shrine map 1:59, before the original handler consumes a ball.
  The original ball routine is untouched. Other encounters use it normally.
* The original southwest Futaai trade NPC now displays a clear test-version
  notice instead of exchanging Meadoa for the unfinished Shunpu. The original
  species records, trade entry, script and other actors are byte-preserved.
* No made-up stats, moves, abilities, back sprites or Shunpu graphics.
  The two safeguards are fan-authored test protections, not recovered dialogue.

APPLY
Apply the cumulative BPS to the exact clean Japanese April 2018 ROM (CRC32
5DF0FDD0; SHA1 9245bb00cdea9b963910a3e1d4b9ae1a98c53921), using a BPS patcher
or Apply_Shrine_Test.bat with Python 3. Do not patch Test07 or English v0.20.
Use a fresh save or a separate verified compatible checkpoint outside changed maps.
Do not reuse Test07 emulator save states in the changed trade house.
Existing incomplete captured/traded monsters are NOT deleted or modified.
For immediate visual access, Test06 remains the distinct staging build.

VERIFIED — actual mGBA 0.10.5
* ALL TWELVE ball types: refusal message and all quantities unchanged,
  checked from separate identical staged wild-battle states with stock in
  private QA RAM. Poké Ball x10 and Master Ball x1 remained after leaving
  the bag, escaping the fight, native saving, and independent cold Continue.
* Ordinary native Route encounter (species #10 Kapiba Lv4, native Lv5 starter):
  normal Poké Ball attempt and ordinary Master Ball capture both used the
  original callback, consumed the right item, and matched Test07 screenshots
  pixel-for-pixel. Master Ball stock was supplied in the disposable QA fork.
* Native trade NPC paused with both species explicitly named, even when a
  legitimately caught (in the previous disposable test) Meadoa is held;
  party record not transferred. Other NPCs in the same house preserved.
* Original Ryokuou snow errand, in the documented late campaign QA checkpoint:
  spoke to Ryugan and accepted his request; travelled the native Route612,
  spoke to the Fama owner next to the trade NPC, and returned to Ryokuou.
  Native flags 0x117f then 0x117e/0x1180/0x1181 were set by the original scripts.
  Snow cleared, Gym doorway opened, actual Gym map 12:0 entered; native
  128 KiB cold Continue returned to the Gym. No snow/quest scripts changed.
* Exact cumulative BPS application verified; rejects Test07 input. Only 342
  bytes differ from Test07, within 12 callback pointers, trade house event
  pointer and allocated bank. Original ball handler, original trade entry and
  script, and species records remain byte-identical to the clean ROM.

The late checkpoint has an enhanced QA starter and pre-established native
campaign gate; this is not a full unboosted campaign replay.
No original ROM, developer source archive, private saves or emulator included.
