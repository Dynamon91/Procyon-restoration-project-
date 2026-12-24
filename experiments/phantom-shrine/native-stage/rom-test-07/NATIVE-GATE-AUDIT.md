# Supplemental campaign gate
Ryokuou City stage9 triggers George #398 and writes stage10, flag0x1176. Native
Route 612 stage10 then calls three Team Cosmo trainers 44/258/223 and writes
stage11, flag0x1177. Actual emulator save block flags are observed in byte
+0x110e bits 0x40/0x80; the native story variable is at +0x10e2. In tests these
showed 0x80 -> 0xc0 after George (the route bit was stale from the earlier
QA run). That stale bit was cleared in private RAM, producing 0x40; the
native Route 612 replay then set it back to 0xc0 at story value 11. The original April 2018 temple remains blocked
even after Route 612. No later Procyon-specific map reference proving a 2019
temple unlock was identified; several later stage-value writes exist in script
blocks whose dialogue concerns Pokémon Ranger / Secure Styler or other themes,
rather than the Phantom Shrine, and are not used as evidence for this gate.

The supplemental gate only reads those two native flags and minimum state11.
Before it opens, original guard records and source dialogue are preserved.
The original native Fly visit command is kept in the map transition script.
After it opens, use the observed 2019 staging and normal warp behavior.
This does not certify the unreleased original campaign progression, and should
remain separate from the English main branch until reviewed.
