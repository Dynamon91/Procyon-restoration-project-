# Optional Futaai mushroom hint preview

Futaai's native mushroom trader calls the source Pokémon “MERICO.” In the Raizen English ROM that same species is named **Shretainer**. This optional, tested dialogue patch corrects that name; the trader still asks for two Big Mushrooms and offers one Balm Mushroom. It changes no maps, sprites, battle data, items, or progression.

**Not a replacement for the cumulative release.** Apply `Futaai-hint-v020-preview.bps` only to a separate copy of the exact rebuilt v0.20 ROM, not to the Raizen base, the Japanese beta, or any other version. Continue to use the unchanged v0.20 ROM for the completed playthrough.

- Exact input SHA-256: `4c32dc6dd86a82c46c9cc67a11d32543239235b87e95215af3d400d53b4deb27`
- Preview output SHA-256: `504ca1afb83ce82c3b7250b29d29865b7b79c40fb7cdc5cada806f6cd27edeeb`
- Verification: the output differs only within the hint text; [the corrected second page renders in mGBA](mgba-dialogue.png) when the native trader is asked to trade before the player has two mushrooms.
