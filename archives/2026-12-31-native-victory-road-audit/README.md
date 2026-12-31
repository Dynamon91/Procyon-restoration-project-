# Native Victory Road audit — April 2018 ROM
Read-only audit after verified supplemental Aran climax. No new patch or warp has been written.

All seven slot headers share Japanese Victory Road section 0x84, native cave tilesets 0x8298b44 and 0x8298cac, zero events and connections. Original clean ROM and Test14 exact layout tile arrays match byte-for-byte, per native-victory-road.json. Four slots reuse old FireRed dimensions but actual tiles depict redesigned cave formations; do not identify their current layouts solely by dimensions. Three large slots are especially notable: 2:55 (30×100), 3:64 (24×80), 3:65 (144×20).

Nine exact reciprocal ladder-coordinate matches in the original data strongly support a partial floor graph:
- 1:39 -> 1:40: (29,5), (13,6), (9,11), (31,15)
- 1:40 -> 1:41: (16,6), (3,13), (39,13), (22,15)
- 1:41 -> 1:62: (4,5)
Each is native warp metatile behavior 0x61 with complementary graphics 0x3285 and 0x3297, same exact coordinate across floors. These are strong inferred links, not recovered event records because all event tables are NULL. Original 1:39 has two exit-arrow tiles (40,11 and 7,17, behavior 0x65) and one 0x84 tile (38,9); actual destinations not confirmed. Remaining large-map links must be researched and checked for reachability; do not arbitrarily claim floor order. Native 2:55 has three disconnected groups in static graph, each with three ladders. 3:64 has seven ladders, including a one-way section; 3:65 has two with one-way reachability. Engine/runtime traversal and event links remain unverified.

League lobby 13:0 uses same tileset pointers as working native PC 11:5, but existing layout map displays corrupt tile artwork and invalid/odd behavior. Repair by identifying correct compatible tile mapping or rebuilding with native indoor assets, preserving facade and a safe exit. Do not expose battle rooms before Victory Road gate is tested.

The evidence supports retaining the original cave maps rather than replacing them with generic new caves. Use the same approach as Kihada cleanup: preserve coherent native art, assess seams and actual mGBA traversal. No original legendary identity established.
