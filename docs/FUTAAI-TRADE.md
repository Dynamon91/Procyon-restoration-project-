# Futaai's unfinished Pokémon trade

The original Futaai Pokémon exchange in the house southwest of the Pokémon Center was intended to request **Meadoa (メアドア, Japanese slot 210)** and offer **Shunpu (シュンプー, slot 164)**. The [Japanese route guide](https://w.atwiki.jp/altair1/pages/672.html) describes that exchange and says Meadoa was not obtainable in the version it documents. The April 2018 Japanese ROM retains both names and the two matching IDs in its trade record.

## What survives

| Record | Meadoa (210) | Shunpu (164) |
| --- | --- | --- |
| Internal species name | Present | Present |
| Species stats | Blank | Blank |
| Front, back and normal palette | Shared fallback | Shared fallback |

The art pointers are identical to the ones for unnamed slots 165 and 211. Rubball (slot 219) is a positive control: it has populated stats and different front, back and palette pointers. This verifies that no distinct battle sprites or stats are assigned to either Futaai species in this build. It does not rule out an independently preserved drawing or an earlier build. The [later availability table](https://w.atwiki.jp/altair1/pages/967.html) leaves both rows blank.

## What the English game actually shows

On untouched restoration v0.20 the NPC in the original house [asks for Ralts](futaai-trade-english-request.png) and [offers Seedot](futaai-trade-english-offer.png). [The same offer appears on the unmodified Raizen English base](futaai-trade-raizen-offer.png). The exchange was not accepted in either test. This is a different trade offer, not an English name for either intended species. This house is also separate from the elder's Big Mushroom exchange and the Pokémon Center's collector.

No patch, save change, substitute sprites, or claim of a completed original exchange. Restore the original exchange only if sufficient authentic species material turns up.

To repeat the read-only record check with your own exact April Japanese ROM:

```sh
python tools/audit_futaai_trade.py /path/to/original-japanese-procyon.gba
```

See the [sprite archive search and separate fan-design briefs](FUTAAI-SPRITES.md).

The [April package audit](APRIL-PACKAGE.md) confirms the same unfinished records in the supplied Deneb patch.
