# Original native encounter locations: further verification

The older acquisition guide describes Shoubuna and Zebattle as unavailable; the exact April 2018 binary nevertheless contains genuine named-route encounter entries. This is a more specific lead than the newer community database.

Native wild header table 0x390B34–0x391583: 132 records, terminating FF/FF; map labels cross-checked from the native map headers and region-name pointers. The audit decodes land, water, rock and fishing table slots without changing the ROM.

- Shoubuna (native species 22): fishing tables of Routes 606, 607 and 613 at levels 25–35; water tables of Route 609 at levels 20–30 on both named-map sections; water table of Arazome City at 15–25 and 25–35.
- Zebattle (native species 23): fishing tables of Routes 606, 607 and 613 at levels 30–35 and 35–40.
- Additional map 0:0 records contain data for multiple candidates, including Voltef, but are excluded as evidence of actual route access; map 0:0 is the Hashibami department store and the table contains many reused dummy-map entries.
- Hantama and the other selected species without named-route records have graphics but no verified natural encounter placement in this scan.
- Fifteen native species-zero placeholder slots in map 6:2 are separately reported; do not unlock them blind.

These findings are native stored data, not a restored encounter or a played capture. Field access, rod tier, scene gates, accurate spawn behavior and legitimate acquisition remain to be tested. No new encounter is added. Test08 remains unchanged.

`python audit_original_encounters.py LOCAL.gba charmap.txt`
