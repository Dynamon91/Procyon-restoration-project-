"""Diversify two of the three reconstructed Kihada houses with complete native room layouts.
Use only native authentic furniture/surfaces without altering events, warp coordinates, or walkability.
"""
from pathlib import Path
import struct as S,sys,hashlib,json
p=Path(sys.argv[1]).read_bytes();out=Path(sys.argv[2]);sha=lambda b:hashlib.sha256(b).hexdigest();assert sha(p)=='1ae9843d26f592def299c9fc2214a3e0f256f5a6f8e2ec82d509c4b8a05ff9f3'
r=bytearray(p);u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
allowed=[];proof=[]
def layout(l):
 w,ht=S.unpack_from('<II',p,l);assert(w,ht)==(11,9);return list(S.unpack_from('<99H',p,po(l+12)))
def attr(l,mid):
 t=po(l+16 if mid<640 else l+20);off=po(t+20)+(mid if mid<640 else mid-640)*4;return p[off:off+4]
for n,lid in [(12,6),(13,7)]:
 h=po(po(0x316758+34*4)+n*4);l=po(h);origid=S.unpack_from('<H',p,h+18)[0];assert origid==11
 new=po(0x312c38+4*lid);a,b=layout(l),layout(new)
 assert all((v&0xc00)==(z&0xc00)for v,z in zip(a,b))
 # Doors, resident chair and adjacent floor, all stay walkable with native warp behavior.
 assert all((a[i]&0xfc00)==(b[i]&0xfc00) for i in [7*11+3,7*11+4,7*11+5,4*11+4])
 assert all(attr(l,a[i]&1023)==attr(new,b[i]&1023) for i in (80,81,82))
 e=po(h+4);assert p[e]==1 and p[e+1]==3
 S.pack_into('<I',r,h,new+0x8000000);S.pack_into('<H',r,h+18,lid)
 assert r[h+4:h+18]==p[h+4:h+18] and r[h+20:h+28]==p[h+20:h+28]
 allowed.extend([(h,h+4),(h+18,h+20)])
 proof.append({'map':[34,n],'native_layout_index':lid,'prior_layout_index':origid,'visibility_only':'existing entire native 11x9 household','collision_unchanged':True,'three_warp_tile_attributes_exact':True})
assert all(any(lo<=i<hi for lo,hi in allowed)for i,(v,z)in enumerate(zip(p,r))if v!=z)
out.mkdir(parents=True,exist_ok=True);(out/'Test_19k.private.gba').write_bytes(r)
(out/'house-proof.json').write_text(json.dumps({'parent_sha256':sha(p),'target_sha256':sha(r),'rooms':proof},indent=2));print('target',sha(r),proof)
