"""Reproduce the exact revised Test20 build from pristine JP ROM, exact prior
Test18 and Test19 Final binaries. Output is a new directory, never overwrite."""
from pathlib import Path
import sys,subprocess,hashlib
HERE=Path(__file__).resolve().parent
orig=Path(sys.argv[1]).resolve();test18=Path(sys.argv[2]).resolve();parent=Path(sys.argv[3]).resolve();out=Path(sys.argv[4]).resolve()
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert hashlib.sha1(orig.read_bytes()).hexdigest()=='9245bb00cdea9b963910a3e1d4b9ae1a98c53921'
assert sha(test18)=='87137c8cb335c788d6c73619999645267017798d088239e38a4f900d9979a55d'
assert sha(parent)=='8d5e64c180510144702fa11ce8f6dabc3f8e2c75daad7e9a9ac531027051016b'
out.mkdir(parents=True,exist_ok=False)
steps=[('a','redesign_shrine_room.py'),('b','redesign_lab.py'),('c','redesign_foundry.py'),('d','redesign_fire.py'),('e','redesign_champion.py'),('f','repair_roku_ponds.py'),('g','refine_lobby20.py'),('h','refine_higan20.py'),('i','repair_kihada20.py'),('j','refine_voltage20.py'),('k','refine_shrine20.py'),('l','refine_routes20.py'),('m','repair_paving20.py')]
for suffix,script in steps:
 dst=out/f'Test20{suffix}.private.gba'
 args=[str(parent),str(dst)]
 if suffix=='i':args=[str(orig),str(parent),str(dst)]
 if suffix=='k':args=[str(parent),str(test18),str(dst)]
 if suffix in ('l','m'):args.append(str(orig))
 subprocess.run([sys.executable,str(HERE/script),*args],check=True)
 parent=dst
assert sha(parent)=='931e958b9d79f6e0a5875390098de997cfb5b1707d5da0241582de194235952b'
print('PASS: all thirteen stages reproduced exact Test20m.')
