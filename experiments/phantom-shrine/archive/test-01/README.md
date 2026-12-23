# Superseded Test 01 — historical preservation only

Do not use as the current build. Test 01 was the first isolated Japanese
2018-04-01 Shrine geometry patch, with two native rooms and three
provisional warps. Its source apply and static binary layout were verified.
A real mGBA 0.10.5 run subsequently reached the Shrine but exposed a cave
darkness setting inherited from the earlier mansion placeholders.

Test 02 fixes the darkness, verifies movement, both room warps, town exit,
and cold save/reload. Use [Test 02](../../native-stage/rom-test-02/README.txt)
for testing. Test 01 has been preserved byte-for-byte, not rebuilt or
silently modified. Its original manifest records the state of verification
at the time of publication; the later emulator finding is documented here.

* Source: Japanese Procyon 2018-04-01 CRC32 `5DF0FDD0`.
* Target CRC32: `08334B5F`.
* BPS SHA256: `035517f0d84c4dcad5511cefd866a348ff263fa0fd7fbf1791ebc8ed329966ed`.
* ZIP SHA256: `b6bb22f043019882b1117f91736b46073fa3e071e89dae414bfdac2d93e9e937`.

No original ROM, original distribution patch or save included.
