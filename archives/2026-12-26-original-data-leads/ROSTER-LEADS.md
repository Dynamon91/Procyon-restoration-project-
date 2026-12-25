# Verified original evolution and trainer-party references

In the exact April 2018 binary:
- Native evolution record species 22 Shoubuna -> species 23 Zebattle at level 35 (method 4, native table at 0x21615C).
- All 743 native trainer records parsed with valid species and level ranges. In particular, Hantama (70) appears in a native trainer party with a real named-route script: trainer 222, Hisano, Route 612, (21,5), level 32. In-game travel/battle verification remains pending.
- Shunpu (164) does occur in a native party record, trainer 437, level 63. This trainer is literally named Dummy (ダミー), not a verified usable story opponent. Its placeholder species data remains zero; it supplies no visual evidence. The same dummy party contains Voltef 116. Do not enable the dummy battle or infer art.
- Other candidate party records are listed as raw native associations, including many level-100 dummy parties. They are NOT evidence of a complete postgame or final encounter design.
- Additional native evolution chains survive: Reetin (153) -> Reetail (154) at level 34; Aktashi (158) -> Rekuore (159) level 14 -> Tateboshi (160) level 36; Shamon (394) -> Dosamon (311) level 34.

No modifications to the ROM or clean save. Reproduce with `python audit_original_rosters.py LOCAL.gba charmap.txt`.

The direct object-script scan also located three level-100 roster references in map 1:121, named しるしのはやし (Pattern Bush, inherited FireRed location). Treat those as inherited/test-era references, not authentic new Setoguni postgame content, until their maps and scripts are independently identified. Trainer 450 likewise appears on a map named Route 25, not Setoguni Route 612. Only Hisano's Route 612 is the named Setoguni lead established here.
