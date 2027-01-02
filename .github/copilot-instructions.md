# Pokémon Procyon restoration

Read the root [AGENTS.md](../AGENTS.md) before making any change. It is the full project handoff for both Codex and GitHub coding agents.

- Project paused by owner on 2027-01-02. Do not resume or merge without a new owner request.
- Latest Japanese baseline is Test21g on `checkpoint/phantom-shrine-test-02` (commit `8b97c9d03cca33a93f798d5138c8e712d59cb563`), not English v0.20 on main. Read the checkpoint archive and work from a new branch based on the correct baseline.
- Require the exact private inputs and verify hashes; do not commit ROMs, private archives, personal saves or credentials. Never stack cumulative patches or apply Japanese BPS to English.
- Use native tilesets and evidence; clearly label reconstruction C. Preserve League geometry, gameplay, original stats and scripts, and both gyms. Test against the recorded invariants and run actual mGBA normal-control QA, with cold 128 KiB save/reload.
- Maintain separate Japanese and English work. English port only after explicit visual acceptance; map engine data semantically, prove progression and save compatibility, and preserve existing releases.
- Record only real test results, archive reproducible changes, and wait for owner review before merging. See AGENTS.md for hashes, protected areas, checklists and pending integration steps.
