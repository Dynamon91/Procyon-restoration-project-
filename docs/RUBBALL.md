# Original Rubball encounter audit

**Verified:** The existing Rock Smash encounter in Kokutan works. **Not verified:** Any ordinary way to obtain Rock Smash in this release. The v0.13 hiker encounter remains a separate, fan-made access route.

A separate [Kokutan HM06 preview](../previews/kokutan-hm06/) adds a clearly labeled fan-made handoff after Capella. It is not part of v0.20.

## Original encounter

The April 2018 Japanese beta and the Raizen English base contain Rubball in Rock Smash tables for Kokutan, Routes 613–614, and Soul Mountain. Kokutan includes levels 16–45 across its Rubball slots. The test used Kokutan's original rock at (24,17), approached from the south. The other Kokutan rock at (42,11) and the other maps are data findings, not gameplay tests.

- **Control:** On exact v0.20 with the ordinary Shoubuna save, [the rock did not offer to break](kokutan-rock-control.png).
- **Diagnostic setup:** On a disposable v0.20 copy only, the Ryokuo Timer Ball pickup was temporarily changed to HM06. I used the game's menu to teach Cocrogue Rock Smash and saved. No field permissions, rock scripts, graphics, or encounter tables were changed.
- **Test on exact v0.20:** After restarting on the byte-identical release ROM with that diagnostic save, [Cocrogue broke the original rock](kokutan-rock-smash.png). Repeating the normal interaction with different button timing produced a wild male **Lv. 21 Rubball**. I [caught it with a Great Ball](kokutan-rubball-catch.png), saved in the Kokutan Pokémon Center, and [confirmed Rubball in the PC after another restart](kokutan-rubball-cold.png).

The modified setup ROM and test saves are not distributed. The v0.20 release, ordinary Shoubuna checkpoint, and completed campaign save are unchanged. This test proves the encounter, not an original HM06 pickup.

## Kokutan's collector is not an acquisition route

The [2012 Japanese guide](https://w.atwiki.jp/altair0/pages/755.html) lists Rubball as the Pokémon to **show** to the Kokutan collector in Procyon. The [later guide](https://w.atwiki.jp/altair1/pages/672.html) lists Kachikon instead. Both exact April Japanese and English collector scripts compare against Kachikon (Japanese species 190, English 1722), not Rubball. This documents an early quest role but is not evidence that the final beta gave Rubball as a reward.

HM06 exists in the game's item data. No reachable original donor has been confirmed. A scan of the English level-up and egg-move lists found Rock Smash in some species records, but found no matching donor in the scanned native wild tables. TM/HM compatibility is not evidence of ordinary access. Gifts, trades, relearner and tutor routes are not ruled out.
