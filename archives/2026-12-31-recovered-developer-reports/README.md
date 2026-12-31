# Recovered developer reports and late-campaign evidence — 2026-12-31

Five original-era ZIP archives supplied by the project owner were inspected read-only. All five ZIP CRC checks passed. Their titles and contents match the historical [development log](https://w.atwiki.jp/altair1/pages/180.html); this is corroboration, not an independently signed provenance certificate. Original ZIPs remain privately preserved; no raw assets or ROMs are included here.

| Report | Contents | SHA-256 |
|---|---|---|
| 20150505 PD screenshots | 5 PNGs | 092d12f0daeefc36aadfeda07cc849b1aa6f25adf2ccf06268d2092bfa97f220 |
| 20151104 progress (uploader 171) | 10 PNGs, Japanese note | 3973783d995cdcca9015f990e95e7ce56d26781f5022d0fb25866e3d3b14ae5b |
| 20160307 progress | 2 screenshots, 2 BMP interior design samples, note | d68f49463b55fd23046bb20ccf4bcad4e769e9add5d3f4483a7e40cc6afd61de |
| 20161016 progress (179) | 720×640 screenshot montage, note | 090c0faa62f64f93664a35c6e71117a6067f9a1bccbdeb8dd6b52206e66cd614 |
| 20170129 interim report (181) | 5 PNGs, note | fc77f06fd842996c863d711d002d188b83db3e551df11267a18cbaa17af0df44 |

Key evidence: May 2015 shows George's Route 601 event and Fairy-type mechanics. November 2015 names Komashishi's revised design and credits Angel; move list and repel behavior are dated references. March 2016 interiors are expressly proposals, not finalized assets. October 2016 shows the Route 606 event (bottom-right panel, corroborated by the development log), battle effects, Parakka version-specific Pokédex text and nature indicators. Its note explicitly warns that old patches' saves and trading cannot be assumed compatible after flag/memory changes. January 2017 confirms 23-box storage screen, six-character nicknames, item and UI changes and ongoing script work. It also explicitly says spoilers were withheld. None shows a finished eighth gym, legendary battle or Setoguni League.

## Clean April 2018 ROM read-only audit

Source SHA-1 9245bb00cdea9b963910a3e1d4b9ae1a98c53921. Offsets below are ROM file offsets. Map group table 0x316758; region-name pointer table for section 94 at 0x3b884c, 4-byte entries. No patches, save-state changes, or gameplay verification made in this audit.

### Hashibami Gym — strong original Setoguni evidence
- City map 3:6: sign at (33,33), script 0x682748, text beginning 0x5439cd, identifies leader カムカム (Kamukamu, romanization provisional), the electrifying superstar.
- Map 10:18: NPC scripts 0x379bc6, 0x379bcf; text 0x544cad and 0x544cfc identify Voltage (ボルテージ) as the idol group responsible for the gym. Its fan dialogue at 0x544d36 explicitly identifies Kamukamu's electric specialization; 0x544d6b anticipates victory.
- City warp (29,33) targets 11:3; that interior has swimming/water Pokémon trainer dialogue and old event scaffolding, not verified Kamukamu battle. Do not activate inherited encounter data as the intended leader.
- Kihada City 3:15, section 100, is a 48×40 map without event table or warps. Connections to Routes 616, 617 and 619; native text 0xbf390f mentions Waterfall facilitating the journey, and text 0xbf379a mentions its airfield. An eighth leader is not established.

### Legendary and Team Cosmo plot — direct authentic lead
- Futaai Town NPC (11,12), map 3:14 object script 0x37c445, text 0xbf6808: the grunt anticipates their boss capturing a legendary Pokémon and the League meeting its end. This is Setoguni's genuine story setup, not an invented plot.
- Nearby Shrine guards (10,7 and 11,7), script 0x37c4d3/0x37c4dc, tell visitors to wait or leave; text 0xbf6a40 states a Pokémon once rampaged in Setoguni, was sealed, and the cave became a shrine to avoid renewed rampage. Exact legendary species/boss roster/ending are still unknown.
- Additional native myth texts at 0x5485ff and 0x548633 mention a battle deity and a Pokémon said to have split the northern and southern continents. Do not conflate these myths without further evidence.

### League and Victory Road — distinguish inherited content
- Named section 132 Champion Road: map 1:39, 1:40, 1:41, 1:62, 2:55, 3:64 and 3:65 are eventless; no proven complete route.
- Named section 137 League: rooms 1:75–1:80 have warps and scripts, and 13:0 has the League entrance connection. NPC script 0x6a5760 has a reference to eight badges (text 0x6a58d2).
- However, Elite Four scripts 0x1694b7, 0x16976e, 0x169a66, 0x169db7 explicitly identify the Tohoku League and names Hoonoki, Miyama, Yachiyo, Kanzo; champion script text 0x7fea65 explicitly identifies Ginno as Tohoku Champion. Battle IDs 410–413, 438 and rematches 735–739 therefore cannot be certified as Setoguni's intended roster. These are legacy references, not recovered Setoguni endings.
- A native Hashibami NPC 0x379b62 mentions four Elite Four members before the Champion. Generic structure is corroborated, final Setoguni names and rooms remain unknown.

## Next milestone
Finish the two remaining original badges and shrine interior on the native campaign checkpoint; map Hashibami gym's actual entry and event flags, find first/last late-city story scripts and roster data, compare authentic reports, and keep inherited scaffolding separate from genuine content. Recovery watch: entries 171, 179 and 181 now privately recovered; still seek 172 and the unreleased staff build through authorized public references only. English main and Test08 unchanged.
