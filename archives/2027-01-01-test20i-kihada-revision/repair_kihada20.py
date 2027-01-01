"""Test20i: Kihada's decorative pond and PC roof background.
Clone private map tileset tables, no changes to shared tiles, collision or scripts."""
from pathlib import Path
import struct as S,sys,hashlib,json
source=Path(sys.argv[1]).read_bytes();p=Path(sys.argv[2]).read_bytes();out=Path(sys.argv[3])
sha=lambda b:hashlib.sha256(b).hexdigest()
assert hashlib.sha1(source).hexdigest()=='9245bb00cdea9b963910a3e1d4b9ae1a98c53921'
assert sha(p)=='34de5afc0de96b24d7a2562d604880416c728b15b941eb9b8190228db8fcb778'
r=bytearray(p);u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
h=po(po(0x316758+3*4)+15*4);l=po(h);w,ht=S.unpack_from('<II',p,l);at=po(l+12)
assert(w,ht)==(48,40) and p.count(S.pack('<I',u(l+12)))==1
old=list(S.unpack_from('<1920H',p,at));grid=old[:]
prim,sec=po(l+16),po(l+20);pm,pa=po(prim+12),po(prim+20);sm,sa=po(sec+12),po(sec+20)
meta=bytearray(p[sm:sm+384*16]);attr=bytearray(p[sa:sa+384*4])
water={(i%w,i//w)for i,x in enumerate(grid)if x&1023 in [0x1a0,0x1a1,0x1a2,0x1a8,0x1a9,0x1aa,0x1b0,0x1b1,0x1b2]}
assert len(water)==28
used={v&1023 for v in grid};available=iter(i for i in range(640,1024)if i not in used);newids={}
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
  t=next(available);S.pack_into('<8H',meta,(t-640)*16,*rr);attr[(t-640)*4:(t-639)*4]=aa;newids[k]=t
 grid[y*w+x]=(old[y*w+x]&~1023)|newids[k]
# The roof-top tile row used a pale paving base although the PC is standing on
# grass. Preserve original roof foreground references, remove only background seam.
grass=S.unpack_from('<8H',p,pm+0x001*16)[:4]
roofids={0x378,0x379,0x37a,0x319,0x31a}
roofchanges=[]
for mid in roofids:
 coords=[(i%w,i//w)for i,v in enumerate(old) if v&1023==mid];assert coords
 assert all(7<=x<=11 and 5<=y<=6 for x,y in coords),coords
 rr=list(S.unpack_from('<8H',meta,(mid-640)*16))
 rr[:4]=grass
 S.pack_into('<8H',meta,(mid-640)*16,*rr);roofchanges+=coords
# Unreferenced, exact blank 8KiB block, both originals. Protect all other maps'
# existing secondary header by copying to a new header/layout and lookup.
lo,hi=0x81a7f4,0x81c7f4
assert p[lo:hi]==source[lo:hi]==b'\xff'*(hi-lo)
assert not any(0x8000000+lo<=v<0x8000000+hi for v, in S.iter_unpack('<I',p))
cursor=lo
def alloc(b):
 global cursor
 start=(cursor+3)&~3;cursor=start+len(b);assert cursor<=hi;r[start:cursor]=b;return start+0x8000000
newsec=bytearray(p[sec:sec+24]);S.pack_into('<I',newsec,12,alloc(meta));S.pack_into('<I',newsec,20,alloc(attr));ptr=alloc(newsec)
newl=bytearray(p[l:l+28]);S.pack_into('<I',newl,20,ptr);lp=alloc(newl)
lid=S.unpack_from('<H',p,h+18)[0];lt=0x312c38+4*lid;assert u(lt)==l+0x8000000
S.pack_into('<I',r,h,lp);S.pack_into('<I',r,lt,lp);S.pack_into('<1920H',r,at,*grid)
assert all((a&~1023)==(b&~1023) for a,b in zip(old,grid))
for a,b in zip(old,grid):
 if a!=b:assert p[pa+(a&1023)*4:pa+(a&1023)*4+4]==attr[((b&1023)-640)*4:((b&1023)-639)*4]
assert r[h+4:h+28]==p[h+4:h+28]
allowed=[(lo,cursor),(h,h+4),(lt,lt+4),(at,at+3840)]
assert all(any(lo0<=i<hi0 for lo0,hi0 in allowed)for i,(a,b) in enumerate(zip(p,r))if a!=b)
out.write_bytes(r)
out.with_suffix('.json').write_text(json.dumps({'room':'3:15','parent_sha256':sha(p),'target_sha256':sha(r),'decorative_pond_cells':len(water),'roof_background_fixed':roofchanges,'original_attributes_collision_routes_unchanged':True},indent=2))
print('target',sha(r),'pond',len(water),'roof',roofchanges)
