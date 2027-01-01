"""Refine the final Rokusho/Route618 boundary from placeholder cliff to native complete forest.
Only the southern garden edge changes; central pavement, actual League warps and objects untouched.
"""
from pathlib import Path
import struct as S,sys,hashlib,json,collections
p=Path(sys.argv[1]).read_bytes();base=Path(sys.argv[2]).read_bytes();out=Path(sys.argv[3])
sha=lambda b:hashlib.sha256(b).hexdigest();assert sha(p)=='5a72c4b330efc9990b91f366f35eb7381516bbde4996d68a863d30128326bf5a'
assert sha(base)=='87137c8cb335c788d6c73619999645267017798d088239e38a4f900d9979a55d'
r=bytearray(p);u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
h=po(po(0x316758+3*4)+9*4);l=po(h);w,ht=S.unpack_from('<II',p,l);at=po(l+12);a=list(S.unpack_from('<%dH'%(w*ht),p,at));old=a[:]
assert(w,ht)==(24,40);orig=list(S.unpack_from('<960H',base,at))
tree=(0x31c5,0x31bf,0x5c6,0x5c7,0x5f7,0x5ff)
# These three complete trees from Test19a overlap the final border row footprint;
# recover exact prior grass at all six cells, never leave chopped canopy/trunk.
removed=[]
for y in range(35,37):
 for x in range(w-1):
  cells=[(x+dx,y+dy)for dy in range(3)for dx in range(2)]
  if all((a[yy*w+xx]&1023)==(tree[j]&1023)for j,(xx,yy)in enumerate(cells)):
   assert all(orig[yy*w+xx]==0x3001 for xx,yy in cells)
   for xx,yy in cells:a[yy*w+xx]=orig[yy*w+xx]
   removed.append((x,y))
placed=[]
for x in [0,2,4,6,8,14,16,18,20,22]:
 cells=[(x+dx,37+dy)for dy in range(3)for dx in range(2)]
 assert all(a[yy*w+xx] in (0x3001,0x041c,0x041d)for xx,yy in cells),(x,[hex(a[yy*w+xx])for xx,yy in cells])
 for j,(xx,yy) in enumerate(cells):a[yy*w+xx]=tree[j]|(0x400 if yy==39 or xx in (0,w-1) else 0)
 placed.append((x,37))
assert all(a[y*w+x]==old[y*w+x]for y in range(40)for x in range(10,14))
assert all(i//w>=35 for i,(b,z)in enumerate(zip(old,a))if b!=z)
S.pack_into('<960H',r,at,*a);assert r[:at]==p[:at] and r[at+1920:]==p[at+1920:]
out.mkdir(parents=True,exist_ok=True);(out/'Test_19h.private.gba').write_bytes(r)
(out/'rokusho-seam-proof.json').write_text(json.dumps({'parent_sha256':sha(p),'target_sha256':sha(r),'removed_complete_trees':removed,'new_complete_trees':placed,'unchanged_central_path':True},indent=2));print('target',sha(r),'removed',removed,'new',len(placed))
