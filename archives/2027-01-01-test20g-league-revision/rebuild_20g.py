"""Reproduce the exact Test20g candidate from the exact Test19 Final build,
without overwriting any previous ROM or save."""
from pathlib import Path
import sys,subprocess,hashlib
HERE=Path(__file__).resolve().parent
parent=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve()
assert hashlib.sha256(parent.read_bytes()).hexdigest()=='8d5e64c180510144702fa11ce8f6dabc3f8e2c75daad7e9a9ac531027051016b'
out.mkdir(parents=True,exist_ok=False)
for suffix,script in [('a','redesign_shrine_room.py'),('b','redesign_lab.py'),('c','redesign_foundry.py'),('d','redesign_fire.py'),('e','redesign_champion.py'),('f','repair_roku_ponds.py'),('g','refine_lobby20.py')]:
 dst=out/f'Test20{suffix}.private.gba'
 subprocess.run([sys.executable,str(HERE/script),str(parent),str(dst)],check=True)
 parent=dst
assert hashlib.sha256(parent.read_bytes()).hexdigest()=='b9967d65487243ec54e7ab298db5fd47fbe96200f9166f1e08798ed50bfad00d'
print('PASS: exact reconstructed Test20g.')
