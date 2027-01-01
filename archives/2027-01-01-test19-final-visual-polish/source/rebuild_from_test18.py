"""Rebuild all visual-only stages from exact pristine Japanese and verified Test18 ROM."""
import sys,hashlib,subprocess
from pathlib import Path
assert len(sys.argv)==4, 'usage: rebuild_from_test18.py clean_original.gba Test18.private.gba output_dir'
source,parent,out=map(lambda s:Path(s).resolve(),sys.argv[1:])
assert hashlib.sha1(source.read_bytes()).hexdigest()=='9245bb00cdea9b963910a3e1d4b9ae1a98c53921'
assert hashlib.sha256(parent.read_bytes()).hexdigest()=='87137c8cb335c788d6c73619999645267017798d088239e38a4f900d9979a55d'
here=Path(__file__).parent
stages=[
 ('a','build_exterior.py',(source,parent,out)),
 ('b','build_lobby.py',('a',out)),
 ('c','build_chambers.py',('b',out)),
 ('d','build_fire_champion.py',('c',out)),
 ('e','build_late_routes.py',('d',out)),
 ('f','build_pond.py',(source,'e',out)),
 ('g','fix_seam.py',('f',out)),
 ('h','fix_rokusho_south.py',('g',parent,out)),
 ('i','build_adjacent_routes.py',('h',out,source)),
 ('j','refine_higan.py',('i',out)),
 ('k','refine_houses.py',('j',out)),
 ('l','refine_voltage.py',(source,'k',out)),
 ('m','refine_shrine.py',('l',out)),
]
paths={};out.mkdir(parents=True,exist_ok=True)
for key,name,args in stages:
 p=out/f'Test_19{key}.private.gba'
 if p.exists():raise FileExistsError(p)
 subprocess.run([sys.executable,str(here/name),*[str(paths[x] if isinstance(x,str) and x in paths else x)for x in args]],check=True)
 assert p.is_file();paths[key]=p
assert hashlib.sha256(paths['m'].read_bytes()).hexdigest()=='8d5e64c180510144702fa11ce8f6dabc3f8e2c75daad7e9a9ac531027051016b'
subprocess.run([sys.executable,str(here/'verify_final_visual.py'),str(parent),str(paths['m']),str(out/'final-regression.json')],check=True)
subprocess.run([sys.executable,str(here/'make_cumulative_patch.py'),str(source),str(paths['m']),str(out)],check=True)
print('Verified exact final build and cumulative BPS.')
