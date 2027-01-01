"""Read-only QA for earned Test18 Hall of Fame archive; never modifies a ROM/save."""
import hashlib, struct, sys
from pathlib import Path
assert len(sys.argv)==4, "usage: verify_hof_record.py original.gba Test18.gba cleared.sav"
base,rom,sav=(Path(x).read_bytes() for x in sys.argv[1:])
assert hashlib.sha1(base).hexdigest()=="9245bb00cdea9b963910a3e1d4b9ae1a98c53921"
assert hashlib.sha256(rom).hexdigest()=="87137c8cb335c788d6c73619999645267017798d088239e38a4f900d9979a55d"
assert len(sav)==131072
assert hashlib.sha256(sav).hexdigest()=="f7f13bb1fdb6299d60dbeaa9b7319936fa12a68e8fe346dba932791a5a5ff512"
assert rom[0x16a873:0x16a9d8]==base[0x16a873:0x16a9d8]
assert rom[0x193de8:0x193e48]==base[0x193de8:0x193e48]
assert rom[0x193e2e:0x193e31]==bytes.fromhex("62 b6 01")
assert sav[0x1cff8:0x1cffc]==sav[0x1dff8:0x1dffc]==bytes.fromhex("25 20 01 08")
party=[(x&511,x>>9) for x in [struct.unpack_from("<H",sav,0x1c000+i*20+8)[0] for i in range(6)]]
assert party==[(21,53),(102,52),(34,57),(51,52),(36,47),(190,56)]
print("PASS: native HOF script unchanged, original rematch reset, exact earned record:",party)
