# Hashibami Gym and Futaai myth — native gate audit

31 December 2026. Test08 and the existing four-badge stage-11 SRAM checkpoint remain unchanged. The clean Japanese April 2018 ROM (SHA-1 9245bb00cdea9b963910a3e1d4b9ae1a98c53921) was examined read-only. Native mGBA 0.10.5 controller input from the cold Futaai save confirmed the sign and blockade; no memory writes, gate bypass, or fabricated battle.

## Physically verified
- Fly from Futaai to Hashibami via the normally acquired HM02. Walk to city 3:6 (33,34), face north and read the sign: leader Kamukamu (カムカム), electrifying superstar.
- Gym entrance is (29,33), with guide directly in front at (29,34), object 6. The guide says the leaders are away on a nationwide tour, asks the player to wait patiently, and mentions someone familiar passing by whom he saw on television. This is intentional unfinished-content dialogue, not an emulator crash.
- Clean ROM guide script 0x3797ce uses text 0x543ba8 (welcome/tour), then checks badge flag 0x823 and branches between 0x543c28 (advice when only three badges) and 0x543caf (popular group/TV visitor). Object flag 0; script contains no removal or returning-leader sequence. This does not yet rule out a separate state handler after all six badges.
- Return to the unmodified Futaai save and walk to (26,18), interact with sign: Futaai is the town where the deity of battle sleeps. Exact native text at 0xbf661f, sign script 0x37c3ad. Combined with nearby NPC 0xbf6a40 (sealed Pokémon) and grunt 0xbf6808 (boss seeks legendary to end the League), this is a strong direct story link. Species identity, capture event, boss identity and final outcome remain unknown.

## Trainer table and provenance
- Trainer table at 0x1fdfd8, 32-byte records, names +4, party count +24, party pointer +28. IDs 414–419 are the known six Setoguni gym leaders, verified by matching names. Earlier and rematch slots also exist.
- ID 420 is ハンザ (Hanza), explicitly identified by dialogue 0x18ae34 and 0x18aee4 as a **Hisui Gym** Normal specialist, not an eighth Setoguni leader. Do not silently repurpose that record.
- Direct scan of 743 aligned trainer records found no Kamukamu name; exact encoded string matches in the clean ROM were all five previously identified city dialogue references, with no standalone terminated trainer name. The seven/gym battle roster is therefore not recovered. Other named gym/Elite Four entries are inherited or need provenance before use. The gym entrance targets 11:3 whose extant trainer scripts describe Water Pokémon, conflicting with Kamukamu's confirmed Electric specialty.
- Native Rina/Natsuyuki post-rescue script text 0xbf327c, 0xbf32a0 and 0xbf3381 confirms several badges were stolen by Team Cosmo and Natsuyuki intends to investigate. This is a genuine loose plot thread; do not assume why the badges are needed before evidence is found.
- George's original warning 0xbf11d2 independently confirms Team Cosmo seeks a legendary Pokémon. Futaai sign supports the deity of battle link, but no original roster or species assignment is certified.

## Restoration boundary
A faithful completion can use authentic tour dialogue, the confirmed Electric idol group, the original badge-theft thread and the sealed-deity plot. Reconstruct only missing portions explicitly labeled supplemental; do not present invented trainer rosters, graphics or narrative as recovered material. No new ROM patch in this audit. Preserve original 6-badge campaign and checkpoints.

Next: defeat Rina and Ryugan natively, recheck gym after six badges, then design a reversible, separately tested returning-Voltage event and verify the actual Shrine depth before deciding which legendary encounter data may safely be restored.
