"""Route618: coherent surf pond edges using native shore graphic references.
Preserve all 37 water cells, surf behavior, encounter/layer attributes and elevation.
The private secondary tileset copies existing tables; no new tile pixels or shared asset edits.
"""
from pathlib import Path
import struct as S,sys,hashlib,json
source=Path(sys.argv[1]).read_bytes();p=Path(sys.argv[2]).read_bytes();out=Path(sys.argv[3])
sha=lambda b:hashlib.sha256(b).hexdigest();assert hashlib.sha1(source).hexdigest()=='9245bb00cdea9b963910a3e1d4b9ae1a98c53921'
assert sha(p)=='f29a2d40d0217c1df4d58fdd7215e11a777b004ead0902f213a4213690a564ff'
r=bytearray(p);u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
h=po(po(0x316758+3*4)+36*4);l=po(h);w,ht=S.unpack_from('<II',p,l);at=po(l+12);a=list(S.unpack_from('<%dH'%(w*ht),p,at));old=a[:]
assert (w,ht)==(30,90) and p.count(S.pack('<I',u(l+12)))==1
prim,sec=po(l+16),po(l+20);pm,pa=po(prim+12),po(prim+20);sm,sa=po(sec+12),po(sec+20)
meta=bytearray(p[sm:sm+384*16]);attr=bytearray(p[sa:sa+384*4]);water={(i%w,i//w)for i,x in enumerate(a)if x==0x112b};assert len(water)==37
origattr=p[pa+0x12b*4:pa+0x12b*4+4];assert origattr==bytes.fromhex('15040022')
used={v&1023 for v in a};available=iter(i for i in range(640,1024)if i not in used);newids={}
# Top edge native rocky shore (all existing water attributes identical), bottom reflects the tile rows.
def clone(mid,flip):
 k=(mid,flip)
 if k in newids:return newids[k]
 assert p[pa+mid*4:pa+mid*4+4]==origattr,hex(mid)
 rr=list(S.unpack_from('<8H',p,pm+mid*16));assert all(v&1023<640 for v in rr)
 if flip:rr=[rr[i]^0x800 for i in (2,3,0,1,6,7,4,5)]
 t=next(available);S.pack_into('<8H',meta,(t-640)*16,*rr);attr[(t-640)*4:(t-639)*4]=origattr;newids[k]=t;return t
for x,y in water:
 U=(x,y-1)in water;D=(x,y+1)in water;L=(x-1,y)in water;R=(x+1,y)in water
 mid=0x12b;flip=False
 if not U:mid=0x120 if not L else 0x121 if not R else 0x123
 elif not D:mid=0x120 if not L else 0x121 if not R else 0x123;flip=True
 elif not L:mid=0x129
 elif not R:mid=0x12c
 else:
  for dx,dy,t,f in [(-1,-1,0x131,False),(1,-1,0x130,False),(-1,1,0x131,True),(1,1,0x130,True)]:
   if (x+dx,y+dy)not in water:mid=t;flip=f;break
 if mid!=0x12b:a[y*w+x]=0x1000|clone(mid,flip)
# Safe unused range in both exact pristine and latest candidate, no aligned GBA pointers reference it.
lo,hi=0x9c9130,0x9cb458
assert p[lo:hi]==source[lo:hi]==b'\xff'*(hi-lo)
assert not any(0x8000000+lo<=v<0x8000000+hi for v, in S.iter_unpack('<I',p))
cursor=lo
def alloc(b):
 global cursor
 start=(cursor+3)&~3;cursor=start+len(b);assert cursor<=hi;r[start:cursor]=b;return start+0x8000000
newsec=bytearray(p[sec:sec+24]);S.pack_into('<I',newsec,12,alloc(meta));S.pack_into('<I',newsec,20,alloc(attr));ptr=alloc(newsec)
# layout pointer unique to this map and its indexed lookup; clone header to avoid original modifications.
newl=bytearray(p[l:l+28]);S.pack_into('<I',newl,20,ptr);lp=alloc(newl)
lid=S.unpack_from('<H',p,h+18)[0];lt=0x312c38+4*lid;assert u(lt)==l+0x8000000
S.pack_into('<I',r,h,lp);S.pack_into('<I',r,lt,lp);S.pack_into('<%dH'%(w*ht),r,at,*a)
assert all((v&~1023)==(z&~1023) for v,z in zip(old,a))
assert all((i%w,i//w)in water for i,(v,z) in enumerate(zip(old,a))if v!=z)
assert r[h+4:h+28]==p[h+4:h+28]
allowed=[(lo,cursor),(h,h+4),(lt,lt+4),(at,at+2*w*ht)]
assert all(any(lo0<=i<hi0 for lo0,hi0 in allowed)for i,(v,z)in enumerate(zip(p,r))if v!=z)
out.mkdir(parents=True,exist_ok=True);(out/'Test_19f.private.gba').write_bytes(r)
(out/'pond-proof.json').write_text(json.dumps({'parent_sha256':sha(p),'target_sha256':sha(r),'map':[3,36],'water_cells':len(water),'changed_cosmetic_water_cells':sum(v!=z for v,z in zip(old,a)),'same_attributes':origattr.hex(),'new_meta_ids':{str(k):v for k,v in newids.items()},'native_primary_graphics_only':True},indent=2))
print('target',sha(r),'new metas',newids)
