# December 26, 2026: original-data preservation leads

This is a read-only evidence audit, not a new game release or playable patch. Test08 and the unmodified Japanese ROM remain unchanged.

## New sources
- [December 7 2026 Japanese competitive PKM patch](https://xdpoke.hatenablog.com/entry/2026/12/07/054807): the community author's patch enables already-present but unobtainable Pokémon, items and moves, and includes bug fixes. This is **not** a new original developer build. The patch itself was not executed or merged.
- [Reverse move index](https://pit-true.github.io/gyakubikiPD/) and [source](https://github.com/pit-true/gyakubikiPD): a public community database describes 313 Pokémon and 654 move IDs; it derives its move access lists from modified ROM tables. Those move lists are not automatically authoritative original level-up / TM / egg tables.
- [Original game acquisition guide](https://w.atwiki.jp/altair1/pages/967.html): Shoubuna, Zebattle, Hantama and Voltef explicitly lack an acquisition method in the 2018 guide. Old guide coverage is not proof of final intended locations.
- [Original wiki archived discussion (2014-12-11, 20:33)](https://w.atwiki.jp/altair0/pages/16.html): a self-described recruited artist reported that staff test IPS files, front/back/party sprites, trainer/monster concept art and map tiles remained at the time. This is historical testimony, not a verified surviving download; the staff wiki was restricted. We did not attempt to access private archives.
- [2023 fan documentation of unused data/maps](https://www.youtube.com/watch?v=d_PY8pePYMQ): located the video listing; scenes not independently verified. Not an original developer teaser.
- Existing official 2019 developer report and Phantom Shrine footage remain our verified later sources. No accessible authentic post-April-2018 complete ROM or Shunpu graphic has been located on this pass.

## Native ROM verification
Original source SHA256: f7165eb62287e21ec8b7fd3bc54dedb6cdff7c08782567b0ff5597ac63de7ef1.
Community JSON SHA256: 734a22451e10bbef34cefc196407a7fc7a36da10bb9dbdfe74a0e1ec8fbe9e39.
Of the 411 internal species records checked, 313 have six nonzero base stats; all 313 match the community database by unique six-stat vector AND exact encoded native Japanese name (native name table 0x1060BA0, stride 8; stats table 0x21118C, stride 28).
311 of those 313 have front/back 64x64 and 16-color palette records which decode using the standard fixed-size LZ77 checks. Neither side in those 311 matches the question-mark asset used by Shunpu and Meadoa. Exceptions: species 154 Reetail's front record references output before the start of a strict LZ stream; do not conclude an emulator crash without testing. ID385 has larger graphics/palette blocks and needs a form-aware parser. Those two were not counted as standard sprite successes.
Shunpu (ID164) and Meadoa (ID210) retain native zero stat records and the same original placeholder front/back art. The separate 2019 Meadoa front restoration is still our only confirmed later art for Meadoa.
Private contact sheet shows original art for 16 selected species with two blank controls. Some are returning species from earlier games; the results establish native art/data, not that every species is unreleased or that a native encounter script exists. The first four are explicitly unavailable per acquisition guide.
Original ROM graphics are retained privately. The public repo only stores this audit, a reproduction script, and summary results. No ROM, extracted raw graphics, third-party data file, or private save uploaded.

Next: validate original learnset and evolution records for candidates and compare map/trainer encounter evidence. Only restore placement when supported by real development material, or explicitly label supplemental content. Continue clean campaign in parallel.

## Reproduction
Use an authorized local copy of the exact Japanese April 2018 ROM, the named community JSON file from the source repository, and the Japanese character mapping from [pret/pokefirered](https://github.com/pret/pokefirered/blob/master/charmap.txt). Run:
`python audit_original_species.py LOCAL.gba all_pokemon_data.json --charmap charmap.txt --out private_audit`
The audit reads the ROM but never writes it. It generates hashes/stat/name verification and, with Pillow, a local contact sheet from the authorized ROM. The reference JSON is not included in this repository.
