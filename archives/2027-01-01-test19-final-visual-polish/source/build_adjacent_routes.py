"""Restoration C: empty connector maps 3:25,28,38,43 and unfinished connected clearing 3:1. Native terrain only.
No new wild encounter records, trainers, stories, warps or map scripts. Keep route dimensions/connection records.
"""
from pathlib import Path
import struct as S,sys,hashlib,collections,json,random
p=Path(sys.argv[1]).read_bytes();out=Path(sys.argv[2]);source=Path(sys.argv[3]).read_bytes();assert hashlib.sha1(source).hexdigest()=='9245bb00cdea9b963910a3e1d4b9ae1a98c53921';sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(p)=='d5c0ee810d4e60f0211e95e5d2bf4570f5491160153af6a6d227947bbed6e5d8'
r=bytearray(p);u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
def mapinfo(n):
 h=po(po(0x316758+3*4)+n*4);l=po(h);w,ht=S.unpack_from('<II',p,l);at=po(l+12);a=list(S.unpack_from('<%dH'%(w*ht),p,at));return h,l,w,ht,at,a
_,kl,kw,kht,_,k=mapinfo(5)
tree=tuple(k[(15+yy)*kw+34+xx]for yy in range(3)for xx in range(2))
assert tree==(0x31c5,0x31bf,0x5c6,0x5c7,0x5f7,0x5ff)
grass=0x3001;cliffs={0x414,0x415,0x41c,0x41d,0x424,0x425,0x0401}
roads=set(range(0x1b8,0x1bf))|{0x1c0,0x1c1,0x1c2,0x1c3,0x1c4,0x1c8,0x1c9,0x1ca}
assert not (roads&{v&1023 for v in tree})
allowed=[];proof=[]
for n in (25,28,38,43,1):
 h,l,w,ht,at,old=mapinfo(n);a=old[:];assert u(l+16)==u(kl+16)
 assert p.count(S.pack('<I',u(l+12)))==(2 if n==38 else 1),(n,hex(at))
 assert u(h+4)==0 # native unfinished map has no events; don't invent any.
 def rect(x0,y0,x1,y1):return {(x,y)for x in range(x0,x1+1)for y in range(y0,y1+1)}
 # Preserve the exact existing connection stubs. The 25 east two-tile dirt
 # lane is native (before completed Route614), not a newly invented road.
 if n==25:
  path=rect(8,7,11,ht-1)|rect(8,7,19,10);virtual=rect(8,ht,11,ht)
  endpoints={(9,ht-1),(10,ht-1),(23,7),(23,8)}
  # The east forest is made from incomplete overlapping two-row / half-tree
  # fragments. Reset only these documented native placeholder fragments.
  partial={0x507,0x5c7,0x3106,0x31c6,0x31c7,0x31f7,0x31ff}
  for y in range(ht):
   for x in (w-2,w-1):
    if a[y*w+x]in partial:a[y*w+x]=grass
 elif n==28:
  path=rect(0,11,w-1,14)|rect(42,0,45,14);virtual=rect(-1,11,-1,14)|rect(w,11,w,14)|rect(42,-1,45,-1)
  endpoints={(0,12),(0,13),(w-1,12),(w-1,13),(43,0),(44,0)}
 elif n==38:
  path=rect(26,0,29,26)|rect(0,23,29,26);virtual=rect(-1,23,-1,26)|rect(26,-1,29,-1)
  endpoints={(0,24),(0,25),(27,0),(28,0)}
 elif n==43:
  path=rect(4,0,7,32)|rect(4,29,w-1,32);virtual=rect(4,-1,7,-1)|rect(w,29,w,32)
  endpoints={(5,0),(6,0),(w-1,30),(w-1,31)}
 else:
  assert (w,ht)==(48,40)
  # Native unfinished town clearing: only a garden approach and plaza, no
  # unsupported building, character, signage, warp, reward or story.
  path=(rect(24,22,27,ht-1)|rect(18,18,33,25))-rect(23,20,28,21);virtual=rect(24,ht,27,ht)
  endpoints={(25,ht-1),(26,ht-1)}
 ext=path|virtual
 def road(x,y):
  U=(x,y-1)in ext;D=(x,y+1)in ext;L=(x-1,y)in ext;R=(x+1,y)in ext
  if not U: return 0x1b8 if not L else 0x1ba if not R else 0x1b9
  if not D:return 0x1c8 if not L else 0x1ca if not R else 0x1c9
  if not L:return 0x1c0
  if not R:return 0x1c2
  for dx,dy,t in [(-1,-1,0x1bb),(1,-1,0x1bc),(-1,1,0x1c3),(1,1,0x1c4)]:
   if (x+dx,y+dy)not in ext:return t
  return 0x1c1
 for x,y in path:
  orig=a[y*w+x];assert orig==grass or orig&1023 in roads,(n,x,y,hex(orig))
  val=0x3000|road(x,y)
  # The first/last three paved cells at real crossings stay byte-identical.
  if orig&1023 in roads and (x<=3 or y<=2 or x>=w-4 or y>=ht-3):
   if val!=orig:
    assert orig in (0x31bd,0x31be) and val==0x31c9,(n,x,y,hex(orig),hex(val))
    attr=po(po(l+16)+20);assert p[attr+(orig&1023)*4:attr+(orig&1023)*4+4]==p[attr+0x1c9*4:attr+0x1ca*4]
  a[y*w+x]=val
 used=set();placed=[]
 if n==1:
  # Native shrub/flower island inside the proposed garden plaza (C only).
  for y in (20,21):
   for x in range(23,29):
    a[y*w+x]=0x3405 if x in (23,28) else (0x3004 if (x+y)%2 else 0x302e)
    used.add((x,y))
 def place(x,y,role):
  cells=[(x+dx,y+dy)for dy in range(3)for dx in range(2)]
  if any(not (0<=xx<w and 0<=yy<ht) for xx,yy in cells):return False
  if any(c in path or c in used or a[c[1]*w+c[0]] not in (grass,*cliffs) for c in cells):return False
  for i,(xx,yy) in enumerate(cells):
   val=tree[i]
   if xx in (0,w-1) or yy in (0,ht-1):val|=0x400
   a[yy*w+xx]=val
  used.update(cells);placed.append((x,y,role));return True
 # Complete treeline on the unpaved border. Existing native Test13b seam trees/hedges retained.
 for x in range(0,w-1,2):
  place(x,0,'north');place(x,ht-3,'south')
 for y in range(3,ht-3,3):
  place(0,y,'west');place(w-2,y,'east')
 # Landscape organically between edge forest and road: coherent clusters rather than repeating single tree sprites.
 rng=random.Random(3100+n)
 for y in range(4,ht-4,5):
  for x in range(3,w-3,5):
   xx=x+rng.choice((-1,0,1));yy=y+rng.choice((-1,0,1))
   cells={(xx+dx,yy+dy)for dy in range(3)for dx in range(2)}
   # One-tile verge beside pavement. Preserve existing water and allow open grass pockets.
   if any((cx+dx,cy+dy) in path for cx,cy in cells for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]):continue
   if rng.random()<0.76:
    place(xx,yy,'grove')
    if rng.random()<0.33:place(xx+2,yy+1,'grove')
 # Existing water stays exact. Native flowers on selected verge patches, no wild encounter tiles added.
 flowers=[]
 for x,y in sorted(path):
  if rng.random()>.032:continue
  for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
   xx,yy=x+dx,y+dy
   if 1<=xx<w-1 and 1<=yy<ht-1 and a[yy*w+xx]==grass:
    a[yy*w+xx]=rng.choice((0x3004,0x302e));flowers.append((xx,yy));break
 # Rendered audit found route 27's copied Kokutan 0x302 shrubs actually use different
 # secondary graphics here (visible jagged fragments). Replace with primary native complete shrub 0x005.
 # Remove remaining placeholder cliff fragments outside road at forest edge with the same full shrub.
 shrubfix=[]
 for i,b in enumerate(a):
  x,y=i%w,i//w
  if (b in cliffs and (x in (0,w-1) or y in (0,ht-1))):
   assert (x,y) not in path
   a[i]=(b&~1023)|0x005;shrubfix.append((x,y))
 # Native two/three-flower beds on a few unoccupied transition lawns.
 # Retain underlying normal terrain and existing paths; no signs with missing scripts.
 for k0 in range(8,ht-5,13):
  options=[(x,k0)for x in range(3,w-4)if a[k0*w+x]==grass and any((x+dx,k0+dy)in path for dx,dy in [(2,0),(-2,0),(0,2),(0,-2)])]
  if not options:continue
  x,y=rng.choice(options)
  for xx,yy in ((x,y),(x+1,y),(x,y+1)):
   if a[yy*w+xx]==grass:
    a[yy*w+xx]=rng.choice((0x3004,0x302e));flowers.append((xx,yy))
 # Validate exact intended connections and no change of existing nonplaceholder cells.
 for i,(b,z) in enumerate(zip(old,a)):
  if b!=z:assert b==grass or b in cliffs or b&1023 in roads or (n==25 and b in partial),(n,i,hex(b),hex(z))
 assert all(a[y*w+x]==old[y*w+x] for x,y in endpoints)
 def walk(x,y):return not a[y*w+x]&0xc00 and (a[y*w+x]&1023)!=0x12b
 start=next(iter(endpoints));q=collections.deque([start]);seen={start}
 while q:
  x,y=q.popleft()
  for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
   xx,yy=x+dx,y+dy
   if 0<=xx<w and 0<=yy<ht and (xx,yy)not in seen and walk(xx,yy):seen.add((xx,yy));q.append((xx,yy))
 assert endpoints<=seen and path<=seen,(n,endpoints-seen,path-seen)
 assert all(a[i]==old[i] for i,v in enumerate(old) if v==0x112b)
 if n==38:
  # Original 120x20 inactive layout also references this array: do not modify it.
  lo,hi=0x26e808,0x26f808
  assert p[lo:hi]==source[lo:hi]==b'\xff'*(hi-lo)
  assert not any(0x8000000+lo<=v<0x8000000+hi for v, in S.iter_unpack('<I',p))
  S.pack_into('<%dH'%(w*ht),r,lo,*a);newl=lo+w*ht*2;nl=bytearray(p[l:l+28]);S.pack_into('<I',nl,12,lo+0x8000000);r[newl:newl+28]=nl
  lid=S.unpack_from('<H',p,h+18)[0];lt=0x312c38+4*lid;assert u(lt)==l+0x8000000
  S.pack_into('<I',r,h,newl+0x8000000);S.pack_into('<I',r,lt,newl+0x8000000);allowed.extend([(lo,newl+28),(h,h+4),(lt,lt+4)])
  assert r[h+4:h+28]==p[h+4:h+28] and r[l:l+28]==p[l:l+28]
 else:
  S.pack_into('<%dH'%(w*ht),r,at,*a);allowed.append((at,at+2*w*ht))
  assert r[h:h+28]==p[h:h+28] and r[l:l+28]==p[l:l+28]
 proof.append({'map':[3,n],'dimensions':[w,ht],'path_cells':len(path),'full_native_trees':len(placed),'flowers':len(flowers),'placeholder_shrub_fixes':len(shrubfix),'critical_endpoints':sorted(endpoints),'reachable':len(seen),'all_connections_events_encounters_unchanged':True,'changed_cells':sum(x!=y for x,y in zip(old,a))})
assert all(any(lo<=i<hi for lo,hi in allowed) for i,(a,b)in enumerate(zip(p,r))if a!=b)
out.mkdir(parents=True,exist_ok=True);(out/'Test_19i.private.gba').write_bytes(r);(out/'adjacent-routes-proof.json').write_text(json.dumps({'parent_sha256':sha(p),'target_sha256':sha(r),'maps':proof},indent=2));print('target',sha(r),proof)
