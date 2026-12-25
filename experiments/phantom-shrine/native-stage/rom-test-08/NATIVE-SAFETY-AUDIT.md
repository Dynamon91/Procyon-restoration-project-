# Temporary capture and trade protection
The original April 2018 stats table at 0x21118c has zero-filled 28-byte
records for Meadoa (#210) and Shunpu (#164); the surviving trade at 0x22d334
requests #210 and offers #164. These and the native script at 0x513160 remain
byte-identical. Test07 demonstrated the catch/trade regression on disposable
saves. Test08 blocks resource-consuming entry points without filling any missing
species data and keeps the original recorded encounter visible.

The 12 native ball entries reference the same Thumb item-use callback
(0x080a30dd), which normally removes a ball before entering the battle throw.
The wrapper checks trainer bit, the exact Shrine map, and enemy slot species
before using the existing native bag error display 0x08109969 and its original
return-to-bag callback 0x0810acf5. All other calls go directly to the untouched
handler. The native bag UI is not reimplemented. All 12 slots were tested from
the same wild battle with stock supplied in a private QA fork. The ordinary
Route species #10 positive controls were run in both Test07 and Test08, and
frame hashes and consumed quantities matched. The return and cold-save path also
retained both ball counts.

The trade house map 11:4 object template is cloned. Only NPC local ID1 gets
the test notice; original native script, trade data, NPCs 2–4, warps, map scripts
and tiles untouched. The held Meadoa was not transferred. Native Fama errand in
the same room was successfully completed by talking to the unchanged owner.
The native request set 0x117f, Fama event set 0x117e/1180/1181, and the original
city map transition cleared the gym snow; the player entered map 12:0 at
(25,33), saved, and cold-continued inside. The test used the previously
verified late QA checkpoint, not a fully normally earned campaign.

Safeguards are intentional temporary test changes, not claims about the 2019
developer code. Remove/revisit only when authentic complete species data exists.
