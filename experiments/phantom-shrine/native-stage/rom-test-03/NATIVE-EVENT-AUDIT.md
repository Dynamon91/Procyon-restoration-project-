# Original 2018 native event-data audit (separate from recovered 2019 footage)

Ataranine is an existing, functional Japanese April 2018 item. The 2019
video pickup is therefore restored using the actual game record, not a
replacement item or fan translation. The item table begins at 0x10B0000,
40-byte entries; item ID 62 (0x003E) at 0x10B09B0. The native name is
アタラナイン. Its original description at 0x526DDB says it raises a
Pokémon's evasion in battle until withdrawn. Description and item effect
pointers are untouched. Native existing item ball object gfx 92 and
13-byte finditem script pattern are reused. The staged location (11,4 in
map 1:60) is the video-derived position. Object flag 0x1E8 is a test-only
candidate, absent from the scanned original map object flags and literal
set/clear/check flag patterns; it is not certified as an original 2019
or globally free campaign flag. First playback, return and cold reload
confirmed only one copy enters the bag. Start a fresh Test 03 save; older
Test 02 test saves can carry old map object templates and are not compatible.

## Wild Pokémon data — evidence, not enabled in Test 03

The native wild header table at 0x390B34 has 132 records and a terminator;
15 original references to its base. The three April 2018 Shrine entries
1:59/60/61 at 0x390C74/88/9C are land tables with rate 7. Their 12 slots
are ALL internal species 1 (Bajiru), level ranges respectively 8–12,
8–13 and 45–48. These are placeholder encounter tables (the original
mansion maps were inaccessible). They are not the 2019 habitat roster.

The 2019 footage confirms male level 34 Meadoa. Native species name
records start at 0x1060BA0, eight-byte names. Meadoa (メアドア), internal
ID 210, name record 0x1061230. Its original sprite/stats and full 2019
encounter roster/rate remain unverified. No encounters were enabled by
Test 03. A future test can use the observed species and level with a
clearly provisional encounter rate/slots; don't label a placeholder
table as original 2019 or overwrite other native encounter data.

## Team Cosmo guard — evidence, not enabled in Test 03

The original 2018 native trainer data table begins at 0x1FDFD8 (32-byte
records, 743 valid records including first empty sentinel, 22 exact
references to base). Original female Team Cosmo grunt templates use
class 0x55, battle portrait 0x89, gender/music byte e.g. 0x9A or 0x9B,
and native overworld object gfx 50 in verified trainer-event records
(e.g. trainer IDs 224/175/152/34). No complete exact three-member party
matching the 2019 clip was found among the scanned native Team Cosmo
grunt records. Important: internal species ID differs from Pokédex
number for Kazeconco. Native name records confirm:

- Kazeconco カゼコンコ: internal ID 363, observed level 36, female.
- Dampire ダンパイア: internal ID 21, observed level 37, female.
- Nera ネラー: internal ID 107, observed level 36, female.

Native creature IDs and female grunt templates exist, but this precise
2019 roster, trainer event/flag and unseen move sets are not recovered
from the older ROM. Do not overwrite an existing trainer's party or
claim the original 2019 event. A separate staged record is needed,
with reviewed table extension and trainer flag/story gating. The
temporary early entry before obtaining a starter also needs a party
check before enabling battles. All original battle data stays untouched
in Test 03.
