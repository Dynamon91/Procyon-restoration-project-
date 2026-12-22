# Original Shoubuna encounter audit

The original April 2018 Japanese Procyon and the Raizen English base both contain Shoubuna in the **Arazome Surf encounter table** (levels 15–35), as well as Surf records on Route 609. The [Japanese availability guide](https://w.atwiki.jp/altair1/pages/967.html) lists Shoubuna and Zebatoru as unavailable in the original campaign. The existing Waterfall Survey encounter is a separate fan-made way to obtain a species with original art and data.

## Verified: the full original Shoubuna route works on v0.20

On one ordinary save, I continued from the legitimate Futaai trade below, raised the Safari Pikachu to **Lv. 40** in the Route 614 Day Care, then paid the existing Ryokuo tutor **one Balm Mushroom** to replace Slam with Surf. With the restoration's Voltage field permission, Pikachu surfed at Arazome and a [wild Lv. 15 female Shoubuna was caught](arazome-ordinary-catch.png). No ROM edits, debug warps, or save merging were used on this route.

After an in-game save and fresh mGBA boots, [Shoubuna was in Box 1](arazome-ordinary-cold.png) and [Lv. 40 Pikachu still knew Surf](arazome-pikachu-surf-cold.png). The checkpoint is `campaign/fresh-v020-native-shoubuna-surf-complete.sav`, at the Arazome Pokémon Center PC. The earlier completed campaign remains separate.

**Tutor menu quirk:** In the English build, Surf's row can look blank when the list scrolls. Starting at the first move, press Down eight times; the left pane shows the Water-type move with 90 power and 15 PP. Confirm only when the game explicitly asks **Teach Surf?**. No menu or art was changed for this test.

## Earlier diagnostic: the Arazome encounter itself

On a disposable copy only, the Ryokuo tutor was made to check for and spend one Tiny Mushroom instead of one Balm Mushroom, so the existing Surf move could be tested before finishing the mushroom trade. No move table, graphics, badge flags, map, or wild encounter data was changed. After teaching Surf and making an ordinary save at the pond, the test was **restarted on the byte-exact, unmodified v0.20 ROM**. At Arazome, facing north at (37,17), Pikachu used Surf with the restored Voltage field permission. A wild level 23 Shoubuna appeared, was [caught with a Great Ball](arazome-shoubuna-catch.png) and was [still in the PC after restarting mGBA](arazome-shoubuna-cold.png). The disposable setup and its saves are not distributed.

This verifies the encounter itself, **not** the complete intended route to the Surf tutor or Surf access in the original Japanese six-badge build.

## Separate checkpoints from ordinary play

- `campaign/fresh-v020-native-shoubuna-pikachu.sav`: level 21 Safari Pikachu, [cold-verified in Hisoku’s PC](hisoku-safari-pikachu.png).
- `campaign/fresh-v020-native-shoubuna-pikachu40.sav`: the same Pikachu, raised at the original Route 614 Day Care, withdrawn, and [cold-verified in the party at level 40](route614-pikachu40.png). The [original Japanese Pikachu data](https://w.atwiki.jp/altair1/pages/705.html) lists Surf at level 40.
- `campaign/fresh-v020-native-shoubuna-shretainer.sav`: a parallel test save, not merged into the level-40 run. The native Route 609 Shretainer was caught and [cold-verified in Kokutan’s PC holding a Big Mushroom](route609-big-mushroom.png). The [Japanese held-item list](https://w.atwiki.jp/altair1/pages/679.html) corroborates the species’ mushroom drop.

## Verified: the original Futaai trade works

Starting from the ordinary Shretainer checkpoint, I moved its Big Mushroom from the PC to the Bag. A Shivermin caught on Route 612 with **Compound Eyes** then led the party on Route 609. On this run a second Shretainer holding a Big Mushroom appeared after 42 encounters; that is one run, not a guaranteed count. The English build's wild held-item routine raises the rare slot from roughly 5% to 20% for a living Compound Eyes lead, conditional on encountering the right species. The original Japanese build also has the Compound Eyes branch.

The [original Futaai trader took two Big Mushrooms and gave one Balm Mushroom](futaai-balm-trade.png). It was [still in the Items pocket after restarting mGBA](futaai-balm-cold.png). The ordinary checkpoint is `campaign/fresh-v020-native-shoubuna-balm.sav`: leave the Futaai Pokémon Center to continue; Pikachu is still in the Route 614 Day Care on this checkpoint. No save data was merged or edited.

The v0.20 release and the finished playthrough remain unchanged. An optional [Futaai dialogue preview](../previews/futaai-hint/) corrects the trader’s obsolete species name without changing the trade, encounter tables, or graphics. It is unrelated to the temporary laboratory cost change.
