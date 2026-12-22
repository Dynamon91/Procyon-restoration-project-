# Optional Kokutan Rock Smash access

This is a **fan-made HM06 handoff**, not a recovered developer event. The rock, encounter table, and Rubball itself are original. No new sprites, maps, music, or battle placements are added. The main v0.20 release and its saves remain unchanged.

## Play

1. Back up your game and its in-game `.sav`. Apply [the BPS preview](Kokutan-Rock-Smash-v020-preview.bps) to a **copy of exact Pokémon Procyon Restoration v0.20**, not Raizen alone and not another preview. Give the preview a separate filename, and place a copy of your `.sav` next to it with a matching basename. Start from the in-game save, not an emulator save state.
2. After earning the **Capella Badge** in Urumi, talk to the existing traveler in **northwest Kokutan**, just above the sports court. He is the person who says he came from Ryokuo City over Soul Mountain. He still says his original lines, then offers the spare HM06. Before Capella, he has only his original dialogue. You can say no and come back; he doesn't offer another while you have it.
3. Teach **Rock Smash** from the TM Case to a compatible Pokémon. Cocrogue works. Try the rock south of the item ball beside the building in Kokutan; stand below it and press A. Breaking a rock may start a wild battle. Rubball is not guaranteed. Re-enter the area to try the rock again.

**Story order:** Wait until the game takes you to Futaai before following [the west Route 614 shortcut into Sango](../../docs/ROUTE614-WEST.md). The optional HM06 can otherwise let you reach Sango and use its v0.20 ferry to Futaai early.

There are stock donor scripts among the engine's inherited data, including an unreferenced Rock Smash NPC, but no normal donor in Procyon's playable maps was verified. The optional handoff deliberately doesn't change the existing Timer Ball, Kokutan collector, or separately added v0.13 hiker encounter. See [the original encounter audit](../../docs/RUBBALL.md).

## Verified in mGBA

At three badges the traveler only gave his original dialogue; [the TM Case had no HM06](before-capella-tm-case.png). At five badges his [offer](five-badge-offer.png) appeared. Declining did not use up the offer, accepting gave HM06, and speaking again with it in the Bag did not grant another. On a five-badge save I taught Cocrogue Rock Smash and [caught a wild Lv. 16 Rubball](rubball-caught.png). [Rubball was still in the PC after restarting](rubball-after-restart.png). No debug setup, injected items, or mixed saves were used in this preview playthrough.

## Build

```sh
python previews/kokutan-hm06/build.py exact-v020.gba rebuilt-preview.bps
```

- Required input SHA-256: `4c32dc6dd86a82c46c9cc67a11d32543239235b87e95215af3d400d53b4deb27`
- Preview BPS SHA-256: `b5e7f33768163a27c43f9721392ac8be6ebb4c151d7441014e442090cb241ce5`
- Output ROM SHA-256: `68df7004c7eb418e6f9ff43ff5b1a046c1bec9f8ef5e354d5d8a52b721dc705d`

Only the traveler's script pointer and the new dialogue/offer logic differ. Uses the existing Capella flag, bag check, and standard item grant; doesn't set a new progress flag. No ROM or personal save is distributed.
