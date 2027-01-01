"""Test20m: native paving corner/curb seam correction for Kihada and Rokusho.
Only existing paved cells, identical attributes/collision/warp access."""
from pathlib import Path
import struct as S,sys,hashlib,json
p=Path(sys.argv[1]).read_bytes();r=bytearray(p);sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(p)=='4a6d399cea1bfc94d9e3e1ca2d054409d6499f39fa8683084b235e5ac14108b3'
u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
roads={0x1b8,0x1b9,0x1ba,0x1bb,0x1bc,0x1c0,0x1c1,0x1c2,0x1c3,0x1c4,0x1c8,0x1c9,0x1ca}
allowed=[];proof=[]
for n in (9,15):
 h=po(po(0x316758+3*4)+n*4);l=po(h);w,ht=S.unpack_from('<II',p,l);at=po(l+12)
 assert p.count(S.pack('<I',at+0x8000000))==(2 if n==15 else 1)
 a=list(S.unpack_from('<%dH'%(w*ht),p,at));old=a[:]
 mask={(i%w,i//w)for i,v in enumerate(a)if v&1023 in roads}
 # The League doorway continues the path into the building. Don't render a
 # curb across the entrance itself, and do not touch any border or warp.
 if n==9:mask|={(10,6),(11,6),(12,6)}
 ev=po(h+4);wo=po(ev+8);wp={S.unpack_from('<hh',p,wo+i*8)for i in range(p[ev+1])}
 t=po(l+16);attr=po(t+20)
 def edge(x,y):
  U=(x,y-1)in mask;D=(x,y+1)in mask;L=(x-1,y)in mask;R=(x+1,y)in mask
  if not U:return 0x1b8 if not L else 0x1ba if not R else 0x1b9
  if not D:return 0x1c8 if not L else 0x1ca if not R else 0x1c9
  if not L:return 0x1c0
  if not R:return 0x1c2
  for dx,dy,t in [(-1,-1,0x1bb),(1,-1,0x1bc),(-1,1,0x1c3),(1,1,0x1c4)]:
   if (x+dx,y+dy)not in mask:return t
  return 0x1c1
 changed=[]
 for x,y in sorted(mask):
  if not(2<=x<w-2 and 2<=y<ht-2)or(x,y)in wp:continue
  i=y*w+x;src=old[i]&1023
  if src not in roads:continue
  mid=edge(x,y)
  if src==mid:continue
  assert p[attr+src*4:attr+(src+1)*4]==p[attr+mid*4:attr+(mid+1)*4]
  a[i]=(old[i]&~1023)|mid;changed.append([x,y,src,mid])
 if n==15:
  source=Path(sys.argv[3] if len(sys.argv)>3 else '../procyon-2018-04-01.gba').read_bytes()
  lo,hi=0x9c1fc0,0x9c2fc0
  assert p[lo:hi]==source[lo:hi]==b'\xff'*(hi-lo)
  assert not any(0x8000000+lo<=v<0x8000000+hi for v, in S.iter_unpack('<I',p))
  assert lo+2*w*ht<=hi
  S.pack_into('<%dH'%(w*ht),r,lo,*a);S.pack_into('<I',r,l+12,lo+0x8000000)
  allowed.extend([(lo,lo+2*w*ht),(l+12,l+16)])
  assert r[l:l+12]==p[l:l+12] and r[l+16:l+28]==p[l+16:l+28]
 else:
  S.pack_into('<%dH'%(w*ht),r,at,*a);allowed.append((at,at+2*w*ht))
  assert r[l:l+28]==p[l:l+28]
 assert r[h:h+28]==p[h:h+28]
 assert all(v>>10==z>>10 for v,z in zip(old,a))
 proof.append({'map':[3,n],'changed_curbs':changed})
assert all(any(lo<=i<hi for lo,hi in allowed)for i,(v,z) in enumerate(zip(p,r))if v!=z)
out=Path(sys.argv[2]);out.write_bytes(r)
out.with_suffix('.json').write_text(json.dumps({'parent_sha256':sha(p),'target_sha256':sha(r),'maps':proof,'geometry_attributes_native_warps_unchanged':True},indent=2))
print('target',sha(r),'curbs',[(q['map'],len(q['changed_curbs']))for q in proof])
