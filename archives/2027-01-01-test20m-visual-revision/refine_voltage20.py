"""Test20j: private Voltage concert-stage art, no gameplay/music edits.
Preserve existing native switch metatiles, scripts, collision and roster."""
from pathlib import Path
import struct as S,sys,hashlib,json
from PIL import Image,ImageDraw
p=Path(sys.argv[1]).read_bytes();r=bytearray(p);sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(p)=='41c7004045199d66f0e9f01c4559db1c8e72a5f6b2cc2c73adbaa20b7676faf8'
u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
h=po(po(0x316758+11*4)+3*4);l=po(h);w,ht=S.unpack_from('<II',p,l);at=po(l+12);assert(w,ht)==(19,19)
old=list(S.unpack_from('<361H',p,at));grid=old[:]
ts=po(l+20);m=po(ts+12);g=po(ts+4);attr=po(ts+20);pal=po(ts+8)
assert all(p.count(S.pack('<I',i+0x8000000))==1 for i in (ts,m,g,attr,pal,at))
sz=int.from_bytes(p[g+1:g+4],'little');assert p[g]==16 and sz==0x3000
assert all(p[g+4+i]==0 for i in range(0,sz+sz//8,9))
gfx=bytearray(b''.join(p[g+5+i:g+13+i]for i in range(0,sz+sz//8,9)))
def refs(mid):return list(S.unpack_from('<8H',p,m+(mid-640)*16))
def raw8(im):return bytes(im.getpixel((x,y))|(im.getpixel((x+1,y))<<4)for y in range(8)for x in range(0,8,2))
used={v&1023 for v in grid if v&1023>=640}|{0x2c3,0x2d0}
allrefs={v&1023 for v in S.unpack_from('<3072H',p,m)if v&1023>=640}
assert all(v>>12!=11 for mid in used for v in refs(mid))
# Private palette 11 was entirely unused. Sapphire and violet concert tones,
# restrained golden stage lights that echo the leader's existing lightning logo.
colors=[(0,0,0),(24,24,41),(41,41,65),(57,49,82),(82,65,123),(106,82,156),
 (156,115,205),(197,164,230),(41,74,106),(74,115,156),(131,189,213),
 (213,230,238),(213,172,49),(246,213,74),(148,156,172),(98,106,131)]
for i,(rr,gg,bb) in enumerate(colors):
 S.pack_into('<H',r,pal+11*32+i*2,(rr>>3)|((gg>>3)<<5)|((bb>>3)<<10))
free=iter(i for i in range(1023,639,-1)if i not in allrefs)
freemetas=iter(i for i in range(1023,639,-1)if i not in used)
cache={};metas={};changed=set()
def tile(im):
 z=raw8(im)
 if z not in cache:
  t=next(free);gfx[(t-640)*32:(t-639)*32]=z;cache[z]=t
 return cache[z]
def remap(x,y,im,pi=11):
 k=y*w+x;src=old[k]&1023;rr=[(pi<<12)|tile(im.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)))for q in range(4)]+[0]*4
 aa=p[attr+(src-640)*4:attr+(src-639)*4];key=(tuple(rr),aa)
 if key not in metas:
  mid=next(freemetas);metas[key]=mid;S.pack_into('<8H',r,m+(mid-640)*16,*rr)
  r[attr+(mid-640)*4:attr+(mid-639)*4]=aa
 grid[k]=(old[k]&~1023)|metas[key];changed.add(metas[key])
def replace(mid,im,pi=8):
 rr=refs(mid)
 for q in range(4):rr[q]=(pi<<12)|tile(im.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)))
 S.pack_into('<8H',r,m+(mid-640)*16,*rr);changed.add(mid)
# Stage backdrop: a continuous truss, four spotlight cans and a restrained
# equalizer-style LED panel. Existing wall art outside the inner span stays.
wall=Image.new('P',(19*16,32),2);wd=ImageDraw.Draw(wall)
for x in range(0,304,16):
 wd.rectangle((x+1,1,x+15,30),fill=3)
 wd.line((x+1,1,x+15,1),fill=4);wd.line((x+15,1,x+15,30),fill=1)
wd.rectangle((0,0,303,5),fill=15);wd.line((0,0,303,0),fill=14);wd.line((0,5,303,5),fill=1)
for x in range(0,304,8):
 wd.line((x,1,x+4,4,x+8,1),fill=2)
# Center LED panel with small bar clusters on the dark surface, not a second logo.
wd.rounded_rectangle((104,9,199,28),radius=2,fill=1,outline=14)
for i,x in enumerate(range(111,194,5)):
 hh=[4,8,12,8,5,10,14,9,5,8,13,9,5,11,14,8,4][i]
 wd.rectangle((x,25-hh,x+2,25),fill=5 if i%2 else 8)
 wd.rectangle((x,25-hh,x+2,25-hh+1),fill=6 if i%2 else 10)
# Four angled stage spotlights. They are visual fixtures, not interactables.
for x,clr in ((53,5),(85,9),(219,9),(251,5)):
 wd.rectangle((x-2,5,x+2,10),fill=1)
 wd.polygon([(x-5,10),(x+5,10),(x+6,17),(x-6,17)],fill=15,outline=1)
 wd.line((x-4,17,x+4,17),fill=13)
 wd.polygon([(x-3,18),(x+3,18),(x+8,30),(x-8,30)],fill=clr)
 wd.line((x-3,19,x-7,29),fill=6 if clr==5 else 10)
for y in (1,2):
 for x in range(2,17):
  remap(x,y,wall.crop((x*16,(y-1)*16,x*16+16,y*16)))
# Concert floor: dark slate metal with subtle rivets, richer than monotonous factory grid.
floor=Image.new('P',(16,16),7);d=ImageDraw.Draw(floor)
d.rectangle((0,0,15,15),fill=8);d.rectangle((1,1,14,14),fill=7)
d.line((1,1,14,1),fill=6);d.line((1,1,1,14),fill=6)
for x,y in ((2,2),(13,2),(2,13),(13,13)):d.point((x,y),fill=8)
d.line((4,8,8,8),fill=7);replace(0x280,floor)
# Main stage ordinary panels stay walkable and preserve bright surrounding strips.
stage=Image.new('P',(16,16),8);d=ImageDraw.Draw(stage)
d.rectangle((1,1,14,14),fill=7);d.line((1,1,14,1),fill=6);d.line((1,14,14,14),fill=8)
d.point((2,2),fill=8);d.point((13,13),fill=8)
for y in (4,5):
 for x in range(5,14):
  if old[y*w+x]&1023==0x282:remap(x,y,stage,8)
# Main path gets a muted central dark inlay (not a switch). Keep native ID.
runway=Image.new('P',(16,16),8);rd=ImageDraw.Draw(runway);rd.rectangle((1,0,14,15),fill=7)
rd.line((1,0,1,15),fill=6);rd.line((14,0,14,15),fill=6)
rd.polygon([(7,5),(10,8),(7,11),(4,8)],outline=8);replace(0x282,runway)
# Two recognizable speaker cabinets replace the barrel silhouettes. Existing
# cabinet footprints and collision are untouched; no music is added.
speaker=Image.new('P',(16,32),8);sd=ImageDraw.Draw(speaker)
sd.rectangle((1,1,14,30),fill=2,outline=1);sd.line((2,2,13,2),fill=14);sd.line((2,2,2,29),fill=15)
for yy in (4,17):
 sd.ellipse((3,yy,12,yy+9),fill=1,outline=15);sd.ellipse((5,yy+2,10,yy+7),fill=3,outline=4)
 sd.point((7,yy+4),fill=6)
sd.rectangle((4,28,11,29),fill=1);sd.point((5,28),fill=13);sd.point((10,28),fill=9)
for x in (3,15):
 for y in (4,5):
  # existing object graphic only; full replacement has enough dark floor margin
  remap(x,y,speaker.crop((0,(y-4)*16,16,(y-3)*16)))
S.pack_into('<361H',r,at,*grid)
new=b'\x10'+sz.to_bytes(3,'little')+b''.join(b'\0'+gfx[i:i+8]for i in range(0,sz,8));r[g:g+len(new)]=new
for a,b in zip(old,grid):
 assert a>>10==b>>10
 if a&1023<640:assert a==b
 else:assert p[attr+((a&1023)-640)*4:attr+((a&1023)-639)*4]==r[attr+((b&1023)-640)*4:attr+((b&1023)-639)*4]
for mid in (0x2c3,0x2d0):
 assert r[m+(mid-640)*16:m+(mid-639)*16]==p[m+(mid-640)*16:m+(mid-639)*16] and r[attr+(mid-640)*4:attr+(mid-639)*4]==p[attr+(mid-640)*4:attr+(mid-639)*4]
assert r[h:h+28]==p[h:h+28] and r[l:l+28]==p[l:l+28]
allowed=[(g,g+len(new)),(m,m+384*16),(attr,attr+384*4),(at,at+722),(pal+11*32,pal+12*32)]
assert all(any(lo<=i<hi for lo,hi in allowed)for i,(a,b) in enumerate(zip(p,r))if a!=b)
out=Path(sys.argv[2]);out.write_bytes(r)
out.with_suffix('.json').write_text(json.dumps({'room':'11:3','parent_sha256':sha(p),'target_sha256':sha(r),'changed_cells':sum(a!=b for a,b in zip(old,grid)),'new_tiles':len(cache),'changed_metas':len(changed),'geometry_attributes_events_and_switches_preserved':True},indent=2))
print('target',sha(r),'new tiles',len(cache),'metatiles',len(changed))
