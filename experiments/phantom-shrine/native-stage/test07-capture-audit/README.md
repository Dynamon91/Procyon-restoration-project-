# Test 07 capture, trade and outdoor Continue regression audit

Build: exact Test 07 (CRC32 245E984A, SHA256 99af66424d4ee6caeb57ddaa706aff6416d3a9d0d1548db79a64b9efebda5a57).
Tested on mGBA 0.10.5, disposable QA save only. A native ball pocket was stocked in private emulator RAM (10 Poké Balls and one Master Ball); no ROM species/capture/trade data changed. The starter/campaign checkpoint was the previously documented boosted QA test, not normal campaign progress.

## Findings
- The original and Test 07 stats records for species 210 (Meadoa) and 164 (Shunpu) are all zero, including native catch-rate byte. Their original moves/abilities and Shunpu's art remain unrecovered. Do not invent a species design or assign unrelated art.
- A standard Poké Ball throw failed in the native battle. A separate throw of a Master Ball did catch the same wild Lv34 Meadoa. This is a real reachable edge case, not a theoretical concern.
- Captured Meadoa's visible front sprite is the preserved 2019 still, but its party icon is fallback art. Summary showed zero moves, blank ability, zero height/weight, and very low native IV-derived stats. Sending it out showed the original question-mark back sprite. Cold Continue preserved its party record and checksum.
- Native PC deposit and withdrawal were completed. The withdrawn Meadoa record matched its original PID, checksum and stats. No crash observed in those operations.
- Native Futaai trade in the southwest house (11:4) actually asked for Meadoa and offered Shunpu. On a disposable fork, the original trade animation completed and delivered species 164 at Lv34, with valid record checksum. Its original trade nickname is えびマヨ (Ebi Mayo); this is a label, NOT evidence of a design. The summary showed the question-mark front sprite and no moves. The trade is therefore technically reachable but the two species are not complete or playable as intended.
- Separately, a native 128 KiB save outdoors in Futaai, directly in front of the Pokémon Center, survived cold Continue at the same map/coordinates with Meadoa in its party. The supplemental Shrine gate stayed open and normal entry succeeded. This single controlled result does not override the 2019 developer's outdoor-saving caution or promise all older saves compatible.

## Implication
Keep Test 07 as an explicitly experimental, archived preview. Do not spend a Master Ball on Meadoa or trade it in a save you care about. The next restoration test should prevent incomplete species capture/trade from consuming valuable items or stranding players, while leaving original species records intact and the evidenced wild encounter/escape available. This is a temporary QA protection, not claimed 2019 game behavior. The full normal campaign and snow errand remain unverified.

No original ROM, developer archive, save file or captured footage is distributed here.
