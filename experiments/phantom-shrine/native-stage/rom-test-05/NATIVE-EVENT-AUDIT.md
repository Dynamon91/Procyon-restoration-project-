# Test 05 native event audit
Core: official unmodified mGBA 0.10.5. Final SHA256 bd392fd0089b1fb40718a86e269c4a1200ee925d8545b1074528e001e35da42d.

## Normal new game
A complete fresh-game controller replay from Test04 reached the Shrine with
a native starter. The new stage guard started the original engine's wave,
blend and shrink transition, using only video-derived logo tiles for ID743.
The actual stable native frame matches 16,289/16,289 opaque derived RGB555 pixels.
Original footage is lossy; this is not a claim of exact historical raw art.
Native female grunt portrait and battle entry verified.

## Original behavior control
From the same intro state, a private QA fixture selected native trainer 224
and cave map type 4, forcing the original big Pokeball transition. Test04 and
Test05 10/10 captured PNG frames identical. No code change to original trainer
records or wild table. The selector and asset hooks fall through to original
instructions unless staged trainer ID743 is selected; graphics hooks also
check trainer battle type. The original wave timing is retained.

## Native reward and persistence
Test04 private QA victory yielded 1440. Original source code and native result
demonstrate reward is based on final stored party slot. Test05 moves only
Dampire Lv37 to final slot; Kazeconco Lv36 and Nera Lv36 remain unchanged.
Native AI sent Kazeconco, Nera, Dampire against Bajiru. All three native
opponents fainted. Exact reward 1480 displayed. Dialogue after victory,
map exit/reentry (guard does not restart), native 131072-byte battery import
and cold-boot defeated guard talk verified. This is a controlled QA victory
with an enhanced private party fixture, not a naturally trained starter run.
No such party or save is included in release.

## Normal regression
Separate new-game branch: Meadoa male Lv34, 1273/1273 visible archival source
RGB555 pixels, two native escapes, native Ataranine pickup x1, 131072-byte
save, cold Continue plus identical bag PNG and no respawn on room reentry.
Bag SHA256 7d368a65bfaeeee9f0d2ba393f3dbeae0739a1ba44c91a8bb5d99af03d4e7386.

## Missing artwork investigation
Four original Feb 23 and Mar 9, 2018 BPS variants (Procyon/Deneb) examined
without reconstructing an unauthorized base. Sparse target-read/target-copy
analysis found partial records but unresolved SourceRead/SourceCopy bytes at
native Meadoa picture tables. No back or shiny art established. April 2018
front/back are question-mark placeholders; Test04's restored visible front
and provisional normal color fallback retained. No invented back added.
