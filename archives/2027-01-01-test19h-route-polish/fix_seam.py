"""Fix mismatched secondary shrub tiles visible across connected map seams.
Use verified native primary shrub 0x005, preserve exact higher collision/elevation bits.
"""
from pathlib import Path
import struct as S,sys,hashlib,json
p=Path(sys.argv[1]).read_bytes();out=Path(sys.argv[2]);sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(p)=='09836796a2803698d103e46d6f188151a3006761bd36a89be7282dff44b745b7'
r=bytearray(p);u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
allowed=[];proof=[]
for n in (15,34):
 h=po(po(0x316758+3*4)+n*4);l=po(h);w,ht=S.unpack_from('<II',p,l);at=po(l+12)
 assert u(l+16)==0x8298b44 and p.count(S.pack('<I',u(l+12)))==1
 a=list(S.unpack_from('<%dH'%(w*ht),p,at));old=a[:]
 # Kihada's original reconstructed 0x302 shrub is a secondary metatile:
 # adjacent Route617 uses a different secondary tileset, so streaming cross-map renders garbage.
 # The primary shrub exists in all four outdoor maps, with equal movement/collision intent.
 idx=[]
 for i,b in enumerate(a):
  if b==0x702:a[i]=(b&~1023)|0x005;idx.append((i%w,i//w))
 assert all((b&~1023)==(z&~1023)for b,z in zip(old,a))
 S.pack_into('<%dH'%(w*ht),r,at,*a);allowed.append((at,at+2*w*ht));proof.append({'map':[3,n],'fixed_shrubs':len(idx),'coordinates':idx})
assert all(any(lo<=i<hi for lo,hi in allowed)for i,(b,z)in enumerate(zip(p,r))if b!=z)
out.mkdir(parents=True,exist_ok=True);(out/'Test_19g.private.gba').write_bytes(r)
(out/'seam-proof.json').write_text(json.dumps({'parent_sha256':sha(p),'target_sha256':sha(r),'maps':proof},indent=2));print('target',sha(r),proof)
