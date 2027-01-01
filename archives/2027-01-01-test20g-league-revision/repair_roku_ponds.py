"""Test20f: give two decorative Rokusho ponds native rocky shore art.
Preserve existing non-surf behavior, collision/elevation, objects, warps and geometry."""
from pathlib import Path
import struct as S,sys,hashlib,json
p=Path(sys.argv[1]).read_bytes();r=bytearray(p)
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(p)=='65da670dbc21614f028e107153983f43628bb33d3c212692b671594ec7339774'
u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
h=po(po(0x316758+3*4)+9*4);l=po(h);w,ht=S.unpack_from('<II',p,l);assert(w,ht)==(24,40)
at=po(l+12);grid=list(S.unpack_from('<960H',p,at));old=grid[:]
prim,sec=po(l+16),po(l+20);pm,pa=po(prim+12),po(prim+20);sm,sa=po(sec+12),po(sec+20)
assert all(p.count(S.pack('<I',i+0x8000000))==1 for i in (sm,sa,sec,at))
water={(i%w,i//w)for i,x in enumerate(grid)if x&1023 in [0x1a0,0x1a1,0x1a2,0x1a8,0x1a9,0x1aa,0x1b0,0x1b1,0x1b2]}
assert len(water)==24
used={v&1023 for v in grid}
free=iter(i for i in range(0x2d1,1024)if i not in used);newids={}
for x,y in sorted(water):
 src=old[y*w+x]&1023
 U=(x,y-1)in water;D=(x,y+1)in water;L=(x-1,y)in water;R=(x+1,y)in water
 mid=0x12b;flip=False
 if not U:mid=0x120 if not L else 0x121 if not R else 0x123
 elif not D:mid=0x120 if not L else 0x121 if not R else 0x123;flip=True
 elif not L:mid=0x129
 elif not R:mid=0x12c
 aa=p[pa+src*4:pa+src*4+4];assert aa==bytes.fromhex('16000020')
 k=(mid,flip,aa)
 if k not in newids:
  rr=list(S.unpack_from('<8H',p,pm+mid*16));assert all(v&1023<640 for v in rr)
  if flip:rr=[rr[i]^0x800 for i in (2,3,0,1,6,7,4,5)]
  t=next(free);S.pack_into('<8H',r,sm+(t-640)*16,*rr);r[sa+(t-640)*4:sa+(t-639)*4]=aa;newids[k]=t
 grid[y*w+x]=(old[y*w+x]&~1023)|newids[k]
S.pack_into('<960H',r,at,*grid)
assert all((a&~1023)==(b&~1023) for a,b in zip(old,grid))
for a,b in zip(old,grid):
 if a!=b:assert p[pa+(a&1023)*4:pa+(a&1023)*4+4]==r[sa+((b&1023)-640)*4:sa+((b&1023)-639)*4]
assert r[h:h+28]==p[h:h+28] and r[l:l+28]==p[l:l+28]
allowed=[(at,at+1920),(sm,sm+384*16),(sa,sa+384*4)]
assert all(any(lo<=i<hi for lo,hi in allowed) for i,(a,b) in enumerate(zip(p,r)) if a!=b)
out=Path(sys.argv[2]);out.write_bytes(r)
out.with_suffix('.json').write_text(json.dumps({'room':'3:9','parent_sha256':sha(p),'target_sha256':sha(r),'changed_pond_cells':len(water),'new_metatiles':len(newids),'original_decorative_water_behavior':'16000020','collision_elevation_and_attributes_identical':True},indent=2))
print('target',sha(r),'decorative pond cells',len(water),'new metas',len(newids))
