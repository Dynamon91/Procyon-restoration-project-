# Original Shoubuna encounter audit

The original April 2018 Japanese Procyon and the Raizen English base both contain Shoubuna in the **Arazome Surf encounter table** (levels 15–35), as well as Surf records on Route 609. The [Japanese availability guide](https://w.atwiki.jp/altair1/pages/967.html) lists Shoubuna and Zebatoru as unavailable in the original campaign. The existing Waterfall Survey encounter is a separate fan-made way to obtain a species with original art and data.

## Verified: the original Arazome encounter works

On a disposable copy only, the Ryokuo tutor was made to check for and spend one Tiny Mushroom instead of one Balm Mushroom, so the existing Surf move could be tested before finishing the mushroom trade. No move table, graphics, badge flags, map, or wild encounter data was changed. After teaching Surf and making an ordinary save at the pond, the test was **restarted on the byte-exact, unmodified v0.20 ROM**. At Arazome, facing north at (37,17), Pikachu used Surf with the restored Voltage field permission. A wild level 23 Shoubuna appeared, was [caught with a Great Ball](arazome-shoubuna-catch.png) and was [still in the PC after restarting mGBA](arazome-shoubuna-cold.png). The disposable setup and its saves are not distributed.

This verifies the encounter itself, **not** the complete intended route to the Surf tutor or Surf access in the original Japanese six-badge build.

## Separate checkpoints from ordinary play

- `campaign/fresh-v020-native-shoubuna-pikachu.sav`: level 21 Safari Pikachu, [cold-verified in Hisoku’s PC](hisoku-safari-pikachu.png).
- `campaign/fresh-v020-native-shoubuna-pikachu40.sav`: the same Pikachu, raised at the original Route 614 Day Care, withdrawn, and [cold-verified in the party at level 40](route614-pikachu40.png). The [original Japanese Pikachu data](https://w.atwiki.jp/altair1/pages/705.html) lists Surf at level 40.
- `campaign/fresh-v020-native-shoubuna-shretainer.sav`: a parallel test save, not merged into the level-40 run. The native Route 609 Shretainer was caught and [cold-verified in Kokutan’s PC holding a Big Mushroom](route609-big-mushroom.png). The [Japanese held-item list](https://w.atwiki.jp/altair1/pages/679.html) corroborates the species’ mushroom drop.

## Still to verify through normal play

Bring two Big Mushrooms to the original Futaai trader, trade them for one Balm Mushroom, and have the native Ryokuo tutor teach the trained Pikachu Surf on the ordinary branch. Then repeat the Arazome catch without the temporary cost change. The existing audited saves are alternatives, not progression to apply over each other.

The v0.20 release and the finished playthrough remain unchanged. An optional [Futaai dialogue preview](../previews/futaai-hint/) corrects the trader’s obsolete species name without changing the trade, encounter tables, or graphics. It is unrelated to the temporary laboratory cost change.
