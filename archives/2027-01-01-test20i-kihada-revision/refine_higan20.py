"""Test20h: Higan's shrine gym. Layered fog and stone edges, shoji, wooden bridges.
Art only: preserve every cell's high bits and attributes, events/warps/roster."""
from pathlib import Path
import struct as S,sys,hashlib,json,math,collections
from PIL import Image,ImageDraw
p=Path(sys.argv[1]).read_bytes();r=bytearray(p)
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(p)=='b9967d65487243ec54e7ab298db5fd47fbe96200f9166f1e08798ed50bfad00d'
u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
h=po(po(0x316758+34*4)+10*4);l=po(h);w,ht=S.unpack_from('<II',p,l);at=po(l+12);assert(w,ht)==(32,28)
old=list(S.unpack_from('<896H',p,at));grid=old[:]
ts=po(l+16);m=po(ts+12);g=po(ts+4);attr=po(ts+20);pal=po(ts+8)
assert p[ts]==0 and all(p.count(S.pack('<I',i+0x8000000))==1 for i in (ts,m,g,attr,at))
assert po(po(l+20)+8)==pal and p.count(S.pack('<I',pal+0x8000000))==2
def refs(mid):return list(S.unpack_from('<8H',p,m+mid*16))
def raw8(im):return bytes(im.getpixel((x,y))|(im.getpixel((x+1,y))<<4)for y in range(8)for x in range(0,8,2))
used={v&1023 for v in grid};usedtiles={v&1023 for mid in used for v in refs(mid)}
free=iter(i for i in range(0x61,640)if i not in usedtiles)
freemetas=iter(i for i in range(0x18,640)if i not in used)
cache={};metas={}
def tile(im):
 z=raw8(im)
 if z not in cache:
  t=next(free);r[g+t*32:g+(t+1)*32]=z;cache[z]=t
 return cache[z]
def remap(x,y,im,pi=0):
 k=y*w+x;src=old[k]&1023;aa=p[attr+src*4:attr+(src+1)*4]
 rr=[(pi<<12)|tile(im.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8))) for q in range(4)]+[0]*4
 key=(tuple(rr),aa)
 if key not in metas:
  mid=next(freemetas);metas[key]=mid;S.pack_into('<8H',r,m+mid*16,*rr);r[attr+mid*4:attr+(mid+1)*4]=aa
 grid[k]=(old[k]&~1023)|metas[key]
def replace(mid,im,pi=0):
 rr=[(pi<<12)|tile(im.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8))) for q in range(4)]+[0]*4
 S.pack_into('<8H',r,m+mid*16,*rr)
# Palette 1 is the existing private fog palette only. Add deep shadow and two
# low-contrast gray-blue tones, retaining the native background and purple floor.
for idx,(red,green,blue) in {3:(3,4,5),4:(6,7,8),5:(5,6,7)}.items():
 S.pack_into('<H',r,pal+32+idx*2,red|(green<<5)|(blue<<10))
void={1,*range(0x12,0x18)}
# A periodic 64x64 fog pattern spans metatile boundaries, instead of isolated wisps.
# Slightly turbulent horizontally, several gray-blue tones, subtle dithering.
fog=Image.new('P',(64,64),2)
for y in range(64):
 for x in range(64):
  f=math.sin(y*math.tau/32 + .75*math.sin(x*math.tau/64))+.50*math.sin(y*math.tau/16-x*math.tau/64)+.30*math.cos(x*math.tau/32+y*math.tau/64)
  c=3 if f<-.9 else 2 if f<.0 else 1 if f<.65 else 5 if f<1.30 else 4
  if c==4 and (x+y)%3==0:c=5
  fog.putpixel((x,y),c)
# Stone platform edges use actual adjacency to blocked void, not new collision.
def get(x,y):return old[y*w+x]&1023 if 0<=x<w and 0<=y<ht else -1
def flagstone(x,y):
 im=Image.new('P',(16,16),3);d=ImageDraw.Draw(im)
 # Octagonal slabs with chamfered corners and understated carved flower four-point.
 fill=4 if (x+y)%3 else 3
 d.polygon([(3,1),(12,1),(14,3),(14,12),(12,14),(3,14),(1,12),(1,3)],fill=fill,outline=3)
 d.line((3,1,12,1),fill=5);d.line((1,3,1,12),fill=5)
 d.line((3,14,12,14),fill=3);d.line((14,3,14,12),fill=3)
 for xx,yy in ((0,0),(15,0),(0,15),(15,15)):d.point((xx,yy),fill=5)
 if (x+y)%3==0:
  d.polygon([(7,5),(10,8),(7,11),(4,8)],outline=4);d.point((7,8),fill=5)
 for dx,dy,edge in ((0,-1,'N'),(0,1,'S'),(-1,0,'W'),(1,0,'E')):
  if get(x+dx,y+dy) not in void:continue
  if edge=='N':d.rectangle((0,0,15,2),fill=5);d.line((0,2,15,2),fill=3)
  elif edge=='S':d.rectangle((0,13,15,15),fill=3);d.line((0,13,15,13),fill=6);d.line((0,15,15,15),fill=1)
  elif edge=='W':d.rectangle((0,0,2,15),fill=5);d.line((2,0,2,15),fill=3)
  else:d.rectangle((13,0,15,15),fill=3);d.line((13,0,13,15),fill=5);d.line((15,0,15,15),fill=1)
 return im
# Bridge components automatically determine direction; planks cross the route.
bridges={(i%w,i//w)for i,v in enumerate(old) if v&1023==5};orient={}
while bridges:
 a=bridges.pop();stack=[a];group=[a]
 while stack:
  x,y=stack.pop()
  for nb in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
   if nb in bridges:bridges.remove(nb);group.append(nb);stack.append(nb)
 horizontal=max(x for x,y in group)-min(x for x,y in group)>=max(y for x,y in group)-min(y for x,y in group)
 # 2x2 short spans: infer from adjacent side platforms if needed.
 if max(x for x,y in group)-min(x for x,y in group)==max(y for x,y in group)-min(y for x,y in group):
  horizontal=sum(get(x-1,y)==2 or get(x+1,y)==2 for x,y in group)>=sum(get(x,y-1)==2 or get(x,y+1)==2 for x,y in group)
 for c in group:orient[c]=horizontal
def plank(x,y,horizontal):
 im=Image.new('P',(16,16),8);d=ImageDraw.Draw(im)
 for xx in range(0,15,5):
  d.rectangle((xx+1,0,min(xx+4,15),15),fill=9 if (xx+x+y)%2 else 8)
  d.line((xx+1,1,xx+1,14),fill=10);d.line((xx,0,xx,15),fill=7)
 for xx in (2,12):
  for yy in (2,13):d.point((xx,yy),fill=7)
 if not horizontal:im=im.transpose(Image.Transpose.ROTATE_90);d=ImageDraw.Draw(im)
 if horizontal:
  if get(x,y-1) in void:d.line((0,0,15,0),fill=7);d.line((0,1,15,1),fill=10)
  if get(x,y+1) in void:d.line((0,13,15,13),fill=10);d.line((0,15,15,15),fill=7)
 else:
  if get(x-1,y) in void:d.line((0,0,0,15),fill=7);d.line((1,0,1,15),fill=10)
  if get(x+1,y) in void:d.line((13,0,13,15),fill=10);d.line((15,0,15,15),fill=7)
 return im
# Shrine wall across three existing blocked rows, with dark wood framing, shoji,
# traditional hanging paper talismans, and a central sacred rope design.
wall=Image.new('P',(w*16,48),7);wd=ImageDraw.Draw(wall)
for x in range(0,w*16,32):
 wd.rectangle((x+1,5,x+30,40),fill=8)
 wd.rectangle((x+4,9,x+27,29),fill=10,outline=7)
 for j in (x+10,x+16,x+22):wd.line((j,10,j,28),fill=8)
 for yy in (15,22):wd.line((x+4,yy,x+27,yy),fill=8)
 wd.rectangle((x,4,x+2,43),fill=7);wd.line((x+2,6,x+2,41),fill=9)
 wd.rectangle((x+3,31,x+29,42),fill=8);wd.line((x+4,32,x+28,32),fill=9)
wd.rectangle((0,0,w*16-1,4),fill=3);wd.line((0,1,w*16-1,1),fill=5)
wd.rectangle((0,43,w*16-1,47),fill=7);wd.line((0,43,w*16-1,43),fill=10)
# Paper talismans alternate safely within the wood band; no text invented.
for x in (4*16+8,8*16+8,23*16+8,27*16+8):
 wd.polygon([(x-4,14),(x+3,13),(x+4,26),(x-3,27)],fill=15,outline=9)
 wd.line((x,16,x,23),fill=8);wd.point((x-2,19),fill=7);wd.point((x+2,21),fill=7)
# Center is a decorative shimenawa-style rope, not a portal.
for x in range(12*16,20*16):
 y=31+int(3*math.sin((x-12*16)*math.pi/(8*16)))
 wd.point((x,y),fill=10);wd.point((x,y+1),fill=9)
for x in range(12*16+8,20*16,24):
 y=31+int(3*math.sin((x-12*16)*math.pi/(8*16)))
 wd.polygon([(x,y+1),(x+4,y+1),(x+2,y+5),(x+5,y+5),(x+1,y+10),(x-1,y+7),(x+1,y+4)],fill=15)
# Side pillars are tall wooden supports with cap/base (same original footprint).
pillar=Image.new('P',(16,32),3);pd=ImageDraw.Draw(pillar)
pd.rectangle((0,0,15,31),fill=4)
pd.ellipse((2,27,13,31),fill=3)
pd.rectangle((4,5,11,26),fill=8,outline=7);pd.line((5,7,5,24),fill=10);pd.line((9,8,9,24),fill=9)
pd.ellipse((1,1,14,9),fill=10,outline=7);pd.ellipse((3,2,12,6),fill=9,outline=8)
pd.rectangle((3,25,12,28),fill=9,outline=7)
for y in range(3,26):
 for x in range(1,31):
  mid=get(x,y)
  if mid in void:
   remap(x,y,fog.crop(((x%4)*16,(y%4)*16,(x%4+1)*16,(y%4+1)*16)),1)
  elif mid==2:remap(x,y,flagstone(x,y))
  elif mid==5:remap(x,y,plank(x,y,orient[(x,y)]))
  elif mid in (9,10):remap(x,y,pillar.crop((0,(mid-9)*16,16,(mid-8)*16)))
for y in range(3):
 for x in range(w):
  remap(x,y,wall.crop((x*16,y*16,x*16+16,y*16+16)))
# Keep native stairs, lanterns, stage rail, door, and statues. Stage planks
# receive a richer warm wood tone and staggered joinery without moving their edge.
for y in range(3,8):
 for x in range(8,24):
  if get(x,y)!=4:continue
  im=Image.new('P',(16,16),9);d=ImageDraw.Draw(im)
  for yy in (0,8):
   d.line((0,yy,15,yy),fill=7);d.line((0,yy+1,15,yy+1),fill=10)
   sx=(5 if (x+y+yy)%2 else 11)
   d.line((sx,yy+1,sx,yy+7),fill=8);d.point((sx+1,yy+3),fill=10)
   d.line((2,yy+5,4,yy+5),fill=8)
  remap(x,y,im)
S.pack_into('<896H',r,at,*grid)
for a,b in zip(old,grid):
 assert a>>10==b>>10 and p[attr+(a&1023)*4:attr+(a&1023)*4+4]==r[attr+(b&1023)*4:attr+(b&1023)*4+4]
assert r[h:h+28]==p[h:h+28] and r[l:l+28]==p[l:l+28]
allowed=[(g,g+0x5000),(m,m+640*16),(attr,attr+640*4),(at,at+1792),(pal+38,pal+44)]
assert all(any(lo<=i<hi for lo,hi in allowed) for i,(a,b) in enumerate(zip(p,r)) if a!=b)
out=Path(sys.argv[2]);out.write_bytes(r)
out.with_suffix('.json').write_text(json.dumps({'room':'34:10','parent_sha256':sha(p),'target_sha256':sha(r),'changed_cells':sum(a!=b for a,b in zip(old,grid)),'new_tiles':len(cache),'new_metatiles':len(metas),'geometry_attributes_events_unchanged':True},indent=2))
print('target',sha(r),'new tiles',len(cache),'metatiles',len(metas))
