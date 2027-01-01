"""Test20l: route landscape variation using native non-encounter terrain only.
No new collision, elevation, route crossings, scripts, buildings or encounters."""
from pathlib import Path
import struct as S,sys,hashlib,json
p=Path(sys.argv[1]).read_bytes();r=bytearray(p);sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(p)=='3e29e444f3f13e49052620e4e53677fdeff5b389a5814d1ee50b40e2f5e7c103'
u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
def info(n):
 h=po(po(0x316758+3*4)+n*4);l=po(h);w,ht=S.unpack_from('<II',p,l);at=po(l+12);a=list(S.unpack_from('<%dH'%(w*ht),p,at));return h,l,w,ht,at,a
roads=set(range(0x1b8,0x1bf))|{0x1c0,0x1c1,0x1c2,0x1c3,0x1c4,0x1c8,0x1c9,0x1ca}
grass=0x3001
# Each route gets distinct landscape clusters: park lawns, coastal sand, dry
# approach, forest clearings. Design targets are hand-picked for each map,
# then placed only on currently unoccupied ordinary passable grass cells.
design={
 1:[('light',15,11,5,4),('light',32,12,5,3),('light',14,26,4,3),('light',34,27,5,4),('flower',20,16,3,2),('flower',32,27,3,2)],
 25:[('sand',15,13,4,3),('sand',17,23,4,3),('light',4,22,3,3),('flower',14,29,3,2)],
 27:[('light',18,5,5,3),('light',36,4,5,3),('flower',25,15,3,2)],
 28:[('sand',16,5,5,3),('sand',32,17,4,3),('light',52,5,5,3),('sand',72,17,5,3),('flower',60,16,3,2)],
 30:[('light',4,13,4,4),('light',16,21,4,3),('light',14,37,4,4),('flower',13,45,3,2),('light',4,61,4,3),('light',18,83,4,4),('flower',5,87,3,2),('light',4,104,4,4),('light',16,112,4,3)],
 34:[('light',14,4,5,3),('flower',23,6,3,2),('light',35,17,5,4),('light',48,5,6,3),('flower',51,15,3,2)],
 36:[('light',8,8,4,3),('light',7,27,5,4),('light',24,33,3,3),('flower',17,38,3,2),('light',20,55,5,4),('light',4,64,3,3),('flower',16,77,3,2)],
 38:[('sand',5,8,5,4),('sand',18,15,4,3),('light',12,29,5,3),('flower',24,20,3,2)],
 43:[('light',13,5,5,4),('light',14,16,4,3),('flower',10,24,3,2),('light',11,35,4,3)]
}
T={
 'light':{'tl':0xbd,'t':0xbe,'tr':0xbf,'l':0xc5,'c':0xc6,'r':0xc7,'bl':0xcd,'b':0xce,'br':0xcf,
          'itl':0xc3,'itr':0xc4,'ibl':0xcb,'ibr':0xcc},
 'sand':{'tl':0xd3,'t':0xd4,'tr':0xd5,'l':0xdb,'c':0xdc,'r':0xdd,'bl':0xe3,'b':0xe4,'br':0xe5,
         'itl':0x102,'itr':0x103,'ibl':0x104,'ibr':0x105}}
def edge(x,y,mask,typ):
 U=(x,y-1)in mask;D=(x,y+1)in mask;L=(x-1,y)in mask;R=(x+1,y)in mask
 v=T[typ]
 if not U:return v['tl' if not L else 'tr' if not R else 't']
 if not D:return v['bl' if not L else 'br' if not R else 'b']
 if not L:return v['l']
 if not R:return v['r']
 for dx,dy,k in [(-1,-1,'itl'),(1,-1,'itr'),(-1,1,'ibl'),(1,1,'ibr')]:
  if (x+dx,y+dy)not in mask:return v[k]
 return v['c']
allowed=[];proof=[]
for n,items in design.items():
 h,l,w,ht,at,old=info(n);a=old[:];assert p.count(S.pack('<I',at+0x8000000))==(2 if n==36 else 1) and u(h+4)==0
 t=po(l+16);attr=po(t+20);assert p[attr+4:attr+8]==bytes(4)
 placements=[];used=set()
 def rect(x,y,ww,hh):return {(x+i,y+j)for i in range(ww)for j in range(hh)}
 for typ,tx,ty,ww,hh in items:
  if typ=='sand':continue # no isolated empty sandboxes; sand is connected to paths below
  # organic double-lobed shapes where room permits, ordinary rounded rectangles
  # otherwise. A one-cell separation from the native tree footprints prevents
  # mixing mismatched green backgrounds or producing partial trees.
  candidates=sorted(((abs(x-tx)+abs(y-ty),x,y)for x in range(2,w-ww-1)for y in range(2,ht-hh-1)))
  for dist,x,y in candidates:
   if dist>8:break
   mask=rect(x,y,ww,hh)
   if typ!='flower' and ww>=4 and hh>=3:
    mask-=rect(x,y,1,1)|rect(x+ww-1,y,1,1)|rect(x,y+hh-1,1,1)|rect(x+ww-1,y+hh-1,1,1)
   if any(a[yy*w+xx]!=grass or (xx,yy) in used for xx,yy in mask):continue
   if any((xx+dx,yy+dy)in used for xx,yy in mask for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))):continue
   vals={}
   for xx,yy in mask:
    if typ=='flower':
     v=0x02e if (xx+yy+n)%3 else 0x001
    else:v=edge(xx,yy,mask,typ)
    assert p[attr+v*4:attr+(v+1)*4]==p[attr+4:attr+8],(n,hex(v))
    vals[xx,yy]=v
   for (xx,yy),v in vals.items():a[yy*w+xx]=0x3000|v
   used.update(mask);placements.append({'type':typ,'at':[x,y],'size':[ww,hh],'cells':len(mask)});break
 # Design a dry approach from route 25 to the existing native two-cell sand stub.
 # Preserve the last four native tiles at actual boundary, and movement bits.
 if n==25:
  mask=rect(16,7,4,2)
  shoulder={(17,6),(18,6),(19,6)}
  assert all(old[y*w+x]==grass for x,y in shoulder)
  mask|=shoulder
  virtual=mask|rect(15,7,1,2)|rect(20,7,4,2)
  for x,y in mask:a[y*w+x]=0x3000|edge(x,y,virtual,'sand')
  for x in range(16,20):
   for y in (9,10):a[y*w+x]=grass
  for y,mid in ((9,0x1c2),(10,0x1ca)):a[y*w+15]=0x3000|mid
 # Coastward route 28: natural sandy stretches bordered by sculpted connected
 # shoulders in formerly open grass. Paved junction and native crossings intact.
 if n==28:
  for left,right,targets in [(10,39,[(15,-1),(27,1),(34,-1)]),(48,79,[(52,1),(64,-1),(73,1)])]:
   mask=rect(left,11,right-left+1,4)
   for x,side in targets:
    y=10 if side<0 else 15
    cells=rect(x,y,4,1)|rect(x+1,y+side,2,1)
    if all(3<=xx<w-3 and 3<=yy<ht-3 and a[yy*w+xx]==grass for xx,yy in cells):
     mask|=cells
   virtual=mask|rect(left-1,11,1,4)|rect(right+1,11,1,4)
   for x,y in mask:a[y*w+x]=0x3000|edge(x,y,virtual,'sand')
 # Every cell retains original gameplay attribute, collision, elevation.
 for i,(b,z) in enumerate(zip(old,a)):
  if b==z:continue
  assert b>>10==z>>10 and (b&1023)<640 and (z&1023)<640
  assert p[attr+(b&1023)*4:attr+((b&1023)+1)*4]==p[attr+(z&1023)*4:attr+((z&1023)+1)*4],(n,i,hex(b),hex(z))
  assert b==grass or b&1023 in roads,(n,i,hex(b))
  assert 0<i%w<w-1 and 0<i//w<ht-1
 if n==36:
  # Previous pond pass cloned a layout but shared its original grid. Keep
  # inactive layout and other references intact: clone only the active grid.
  source=Path(sys.argv[3] if len(sys.argv)>3 else '../procyon-2018-04-01.gba').read_bytes()
  lo,hi=0x9caf64,0x9cc564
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
 proof.append({'map':[3,n],'placements':placements,'changed_cells':sum(v!=z for v,z in zip(old,a))})
assert all(any(lo<=i<hi for lo,hi in allowed)for i,(v,z) in enumerate(zip(p,r))if v!=z)
out=Path(sys.argv[2]);out.write_bytes(r)
out.with_suffix('.json').write_text(json.dumps({'parent_sha256':sha(p),'target_sha256':sha(r),'maps':proof,'all_attributes_collision_elevation_event_connections_unchanged':True},indent=2))
print('target',sha(r),'changed',[(q['map'],q['changed_cells'],len(q['placements']))for q in proof])
