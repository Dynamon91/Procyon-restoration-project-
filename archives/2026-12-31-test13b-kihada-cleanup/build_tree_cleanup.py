"""Test13b: only Kihada landscaping and its native forest border.
Cumulative BPS relative to supplied pristine source; exact Test13 parent required.
No new battle/gameplay/script/map-event changes."""
from pathlib import Path
import struct as S,sys,zlib,hashlib,json,collections
source=Path(sys.argv[1]).read_bytes();parent=Path(sys.argv[2]).read_bytes();out=Path(sys.argv[3]).resolve()
sha=lambda b:hashlib.sha256(b).hexdigest();crc=lambda b:zlib.crc32(b)&0xffffffff
assert hashlib.sha1(source).hexdigest()=='9245bb00cdea9b963910a3e1d4b9ae1a98c53921'
assert sha(parent)=='7be594a92db6a47c39c6e788794f134ef9087a3a126d4dfd154c52eaea690bee'
u=lambda a:S.unpack_from('<I',parent,a)[0];po=lambda a:u(a)-0x8000000
def mapinfo(g,n):
 h=po(po(0x316758+g*4)+n*4);l=po(h);w,hg=S.unpack_from('<II',parent,l);a=list(S.unpack_from('<%dH'%(w*hg),parent,po(l+12)));return h,l,w,hg,a
h,l,W,H,old=mapinfo(3,15);_,kl,kw,kh,k=mapinfo(3,5);_,fl,fw,fh,f=mapinfo(3,14)
assert(W,H)==(48,40) and u(l+16)==u(kl+16) and u(l+20)==u(kl+20)==u(fl+20)
tree=tuple(k[(15+yy)*kw+34+xx]for yy in range(3)for xx in range(2))
assert tree==(0x31c5,0x31bf,0x5c6,0x5c7,0x5f7,0x5ff)
a=old[:];grass=0x3001;hedge=0x0702
oldtrees=set(tree)
removed=[]
for y in range(H):
 for x in range(W):
  if a[y*W+x] in oldtrees:a[y*W+x]=grass;removed.append((x,y))
# Exact original connector bands retained including first two cells inward.
protected={(x,y)for x in (0,1)for y in range(17,21)}|{(x,y)for x in (46,47)for y in range(13,17)}|{(x,y)for x in range(22,26)for y in (37,38,39)}
edge={(x,y)for y in range(H)for x in range(W)if x in (0,1,46,47) or y in (0,1,2,37,38,39)}
# Existing perimeter has only grass and unfinished cliff stubs. Replace them with contiguous forest perimeter.
old_cliff={0x41c,0x41d,0x414,0x415,0x425,0x424}
for x,y in edge-protected:
 v=a[y*W+x]
 assert v==grass or v in old_cliff,(x,y,hex(v))
 a[y*W+x]=grass
used=set();trees=[]
def place(x,y,role):
 cells=[(x+xx,y+yy)for yy in range(3)for xx in range(2)]
 assert all(0<=xx<W and 0<=yy<H for xx,yy in cells)
 assert not any(c in protected or c in used for c in cells),(role,x,y)
 assert all(a[yy*W+xx]==grass for xx,yy in cells),(role,x,y,[hex(a[yy*W+xx])for xx,yy in cells])
 for i,(xx,yy)in enumerate(cells):
  v=tree[i]
  # Retain collision at outside boundary even on upper canopy (native foreground top walkable only inside).
  if xx in (0,47)or yy in(0,39):v|=0x400
  a[yy*W+xx]=v
 used.update(cells);trees.append((x,y,role))
# Complete footprints on top and bottom; exact southern opening left clear.
for x in range(0,48,2):place(x,0,'north')
for x in range(0,48,2):
 if x not in (22,24):place(x,37,'south')
for y in [3,6,9,12,21,24,27,30,33]:place(0,y,'west')
for y in [3,6,9,17,20,23,26,29,32]:place(46,y,'east')
# Fill only leftover two-cell boundary slivers with real native small shrubs, never chopped tree parts.
shrubs=[]
for x,y in sorted(edge-protected-used):
 if x in (0,1,46,47):
  assert a[y*W+x]==grass
  a[y*W+x]=hedge;shrubs.append((x,y))
# Interior plantings irregularly spaced as on Futaai/Kokutan, ensuring all cells grass.
# Keep houses, pavement, pond, signs, flowers and NPCs untouched.
positions=[(3,5),(3,10),(5,23),(8,24),(3,29),(15,32),(18,33),(15,5),
 (23,4),(25,5),(38,4),(42,6),(44,9),(42,19),(40,23),(43,27),(39,32),(35,32),(31,33),(28,31)]
# no conflict with five native residents and sign.
npc={(11,15),(28,17),(30,31),(16,29),(37,11),(5,19)}
for x,y in positions:
 cells={(x+xx,y+yy)for xx in range(2)for yy in range(3)}
 if not (cells&used or cells&protected or cells&npc) and all(0<=xx<W and 0<=yy<H and a[yy*W+xx]==grass for xx,yy in cells):place(x,y,'garden')
# Add several native shrub clusters on grass; do not obstruct existing paths or sprites.
for x,y in [(5,4),(8,4),(12,4),(20,4),(27,4),(37,4),(40,4),(2,23),(4,27),(14,35),(19,35),(28,35),(30,35),(37,35),(40,35),(43,31),(42,32),(41,19)]:
 if (x,y)not in used|protected|npc and a[y*W+x]==grass:a[y*W+x]=hedge;shrubs.append((x,y))
# Verify all doors, NPCs, connection bands, and every non-tree/non-placeholder existing cell preserved.
doors=[(9,9),(19,9),(32,9),(12,24),(35,24),(17,23)]
assert all(a[y*W+x]==old[y*W+x]and a[(y+1)*W+x]==old[(y+1)*W+x]for x,y in doors)
assert all(a[y*W+x]==old[y*W+x]for x,y in protected)
for i,(before,after)in enumerate(zip(old,a)):
 if before!=after:assert before in oldtrees|old_cliff|{grass},(i,hex(before),hex(after))
# Remove two visible remnants of placeholder cliff corners on exits: use ordinary native bottom pavement.
for x,y,v in [(0,20,0x31bd),(47,16,0x31be)]:
 assert a[y*W+x]==v and not v&0xc00
 a[y*W+x]=0x31c9
assert all((a[y*W+x]&0xc00)==(old[y*W+x]&0xc00) for x,y in protected)
# Static traversability including required door approaches and all connectors.
def walk(x,y):return not a[y*W+x]&0xc00
targets=set([(9,10),(19,10),(32,10),(12,25),(35,25),(17,24),(0,18),(47,14),(23,39)])
q=collections.deque([(47,14)]);seen={(47,14)}
while q:
 x,y=q.popleft()
 for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
  xx,yy=x+dx,y+dy
  if 0<=xx<W and 0<=yy<H and (xx,yy)not in seen|npc and walk(xx,yy):seen.add((xx,yy));q.append((xx,yy))
assert targets<=seen,targets-seen
for x,y in {(x,0)for x in range(W)}|{(x,39)for x in range(W)}|{(0,y)for y in range(H)}|{(47,y)for y in range(H)}:
 if (x,y)not in protected:assert not walk(x,y),(x,y)
# Only existing new Test13 map layout and metatiles changed: native Futaai border pointer, matching tilesets.
r=bytearray(parent);metaat=po(l+12);S.pack_into('<1920H',r,metaat,*a);S.pack_into('<I',r,l+8,u(fl+8));assert r[h:h+28]==parent[h:h+28]
# Match the visible seam into the three unfinished neighbouring routes. Their old cliff
# strips were still visible one screen beyond Kihada's edge. Clone their layouts;
# keep all original route data and all other boundaries/events untouched.
lo,hi=0x1AF017C,0x1AFF828;cursor=lo
assert parent[lo:hi]==source[lo:hi]==b'\xff'*(hi-lo)
assert not any(0x8000000+lo<=v<0x8000000+hi for v, in S.iter_unpack('<I',parent))
def alloc(b):
 global cursor
 cursor=(cursor+3)&~3;z=cursor;cursor+=len(b);assert cursor<=hi;r[z:cursor]=b;return 0x8000000+z
seams=[];allowed=[(l+8,l+12),(metaat,metaat+3840)]
for rn in (27,34,30):
 hh,ll,ww,hhg,base=mapinfo(3,rn);arr=base[:];assert u(ll+16)==u(kl+16)
 if rn==27:
  strip={(xx,yy) for xx in (ww-2,ww-1) for yy in range(1,hhg) if yy not in range(11,15)}
  starts=[(ww-2,yy) for yy in (1,4,7,15)]
  street=(ww-1,14,0x31be)
 elif rn==34:
  strip={(xx,yy) for xx in (0,1) for yy in range(1,hhg) if yy not in range(9,13)}
  starts=[(0,yy)for yy in (1,4,13,16,19)]
  street=(0,12,0x31bd)
 else:
  strip={(xx,yy)for xx in range(ww)for yy in range(3)if xx not in range(10,14)}
  starts=[(xx,0)for xx in range(0,ww,2)if xx not in (10,12)]
  street=None
 occupied=set()
 for xx,yy in strip:
  assert arr[yy*ww+xx] in old_cliff|{grass},(rn,xx,yy,hex(arr[yy*ww+xx]))
 for xx,yy in starts:
  cells=[(xx+dx,yy+dy)for dy in range(3)for dx in range(2)]
  assert set(cells)<=strip and not set(cells)&occupied
  for i,(cx,cy)in enumerate(cells):
   v=tree[i]
   if cx in (0,ww-1)or cy in (0,hhg-1):v|=0x400
   arr[cy*ww+cx]=v
  occupied.update(cells)
 for xx,yy in strip-occupied:arr[yy*ww+xx]=hedge
 if street:
  xx,yy,v=street;assert arr[yy*ww+xx]==v;arr[yy*ww+xx]=0x31c9
  strip.add((xx,yy))
 for i,(v,z) in enumerate(zip(base,arr)):
  if v!=z:assert (i%ww,i//ww)in strip
 # Same connection band; collision exactly preserved throughout legal crossing.
 if rn==27:cross={(xx,yy)for xx in (ww-2,ww-1)for yy in range(11,15)}
 elif rn==34:cross={(xx,yy)for xx in (0,1)for yy in range(9,13)}
 else:cross={(xx,yy)for xx in range(10,14)for yy in range(3)}
 assert all((arr[y*ww+x]&0xc00)==(base[y*ww+x]&0xc00)for x,y in cross)
 np=bytearray(parent[ll:ll+28]);S.pack_into('<I',np,12,alloc(S.pack('<%dH'%(ww*hhg),*arr)))
 newl=alloc(np);lid=S.unpack_from('<H',parent,hh+18)[0];lt=0x312c38+4*lid;assert u(lt)==ll+0x8000000
 S.pack_into('<I',r,hh,newl);S.pack_into('<I',r,lt,newl)
 allowed.extend([(hh,hh+4),(lt,lt+4)])
 seams.append({'map':[3,rn],'tiles_changed':sum(v!=z for v,z in zip(base,arr)),'full_trees':len(starts),'connection_collision':'unchanged','layout_id':lid})
allowed.append((lo,cursor))
changed=[i for i,(b,c)in enumerate(zip(parent,r))if b!=c];assert all(any(lo0<=i<hi0 for lo0,hi0 in allowed)for i in changed)
def num(n):
 b=bytearray()
 while True:
  v=n&127;n>>=7
  if not n:b.append(v|128);return bytes(b)
  b.append(v);n-=1
edits=[];start=None;last=None
for i,(b,c)in enumerate(zip(source,r)):
 if b!=c:
  if start is None:start=i
  elif i-last>64:edits.append((start,last+1));start=i
  last=i
if start is not None:edits.append((start,last+1))
meta=b'Isolated Test13b: coherent native Kihada forest border and complete route connector treelines; Test13 gameplay unchanged.'
patch=bytearray(b'BPS1'+num(len(source))+num(len(r))+num(len(meta))+meta);pos=0;changes=[]
for a0,b in edits:
 if a0>pos:patch+=num((a0-pos-1)<<2)
 patch+=num(((b-a0-1)<<2)|1)+r[a0:b];pos=b
 changes.append(dict(offset=a0,length=b-a0,old_sha256=sha(source[a0:b]),new_sha256=sha(r[a0:b])))
if pos<len(r):patch+=num((len(r)-pos-1)<<2)
patch+=S.pack('<II',crc(source),crc(r));patch+=S.pack('<I',crc(patch))
m=dict(source_size=len(source),source_sha1=hashlib.sha1(source).hexdigest(),source_crc32=f'{crc(source):08X}',target_sha256=sha(r),target_crc32=f'{crc(r):08X}',patch_sha256=sha(patch),parent_test13_sha256=sha(parent),changes=changes,scope='Kihada landscaping and three visible route connector strips; all native exit connections and six building approaches preserved; old cliff-corner pavement tiles cleaned',seams=seams,tree_footprints=trees,shrubs=shrubs,changed_bytes_from_test13=len(changed),verification={'static_connectivity':'PASS','tree_overlap':'PASS','existing_gameplay_bytes':'PASS; only map layouts, border pointer, and metatiles modified'})
for f,b in [('Procyon_Kihada_Tree_Fix_Test_13b.bps',patch),('patch-manifest.json',json.dumps(m,indent=2).encode()),('Test_13b.private.gba',r)]:(out/f).write_bytes(b)
print('target',sha(r),'trees',len(trees),'old tree cells removed',len(removed),'shrubs',len(shrubs),'changed bytes',len(changed))
