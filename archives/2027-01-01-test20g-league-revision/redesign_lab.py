"""Test20b: room 1:76 laboratory refurbishment; private tiles only.
Physical geometry, door scripts, movement, event objects and trainer team unchanged.
"""
from pathlib import Path
import struct as S,sys,hashlib,json
from PIL import Image,ImageDraw
p=Path(sys.argv[1]).read_bytes();r=bytearray(p)
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(p)=='318acc811c114de1c3ef7062a7259e6e1283d228de5ed48ab923e2cbbc1b0ccc'
u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
h=po(po(0x316758+4)+76*4);l=po(h);w,ht=S.unpack_from('<II',p,l);assert(w,ht)==(13,13)
at=po(l+12);grid=list(S.unpack_from('<169H',p,at));old=grid[:]
ts=po(l+20);m=po(ts+12);g=po(ts+4);attr=po(ts+20)
sz=int.from_bytes(p[g+1:g+4],'little');assert p[g]==16 and sz==10880
assert all(p[g+4+i]==0 for i in range(0,sz+sz//8,9))
gfx=bytearray(b''.join(p[g+5+i:g+13+i]for i in range(0,sz+sz//8,9)))
def refs(mid):return list(S.unpack_from('<8H',p,m+(mid-640)*16))
def raw8(im):return bytes(im.getpixel((x,y))|(im.getpixel((x+1,y))<<4)for y in range(8)for x in range(0,8,2))
used={v&1023 for v in grid}|{0x28e,0x293,0x296}
usedtiles={v&1023 for mid in used for v in refs(mid) if v&1023>=640}
free=iter(i for i in range(640,640+len(gfx)//32)if i not in usedtiles)
freemetas=[i for i in range(640,1024)if i not in used]
cache={};metacache={}
def tile(im):
 z=raw8(im)
 if z not in cache:
  t=next(free);gfx[(t-640)*32:(t-639)*32]=z;cache[z]=t
 return cache[z]
def remap(x,y,im,pi,overlay=True,prop=None,proppi=None):
 k=y*w+x;src=old[k]&1023;rr=refs(src)
 for q in range(4):rr[q]=pi<<12|tile(im.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)))
 if not overlay:rr[4:]=[0]*4
 if prop is not None:
  for q in range(4):rr[q+4]=(pi if proppi is None else proppi)<<12|tile(prop.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)))
 aa=p[attr+(src-640)*4:attr+(src-639)*4]
 key=(tuple(rr),aa)
 if key not in metacache:
  mid=next(i for i in freemetas if p[attr+(i-640)*4:attr+(i-639)*4]==aa);freemetas.remove(mid);metacache[key]=mid
  S.pack_into('<8H',r,m+(mid-640)*16,*rr)
  assert r[attr+(mid-640)*4:attr+(mid-639)*4]==aa
 grid[k]=(old[k]&~1023)|metacache[key]
# Full floor rebuilt as industrial purple/gray concrete, with irregular plates and
# recessed drainage channels. Center uses a low-contrast metal examination deck.
canvas=Image.new('P',(208,112),15);d=ImageDraw.Draw(canvas)
for row in range(7):
 for col in range(13):
  x=col*16;y=row*16
  z=[14,13,14,15][(row*5+col*3)%4]
  d.rectangle((x+1,y+1,x+15,y+15),fill=z)
  d.line((x+1,y+1,x+14,y+1),fill=13)
  d.line((x+1,y+15,x+15,y+15),fill=3)
  d.point((x+2,y+2),fill=2);d.point((x+13,y+13),fill=3)
  if (row+col)%5==0:
   d.line((x+6,y+9,x+9,y+9),fill=15);d.point((x+5,y+10),fill=15)
  if (row*3+col)%11==0:
   d.line((x+2,y+12,x+6,y+12),fill=10)
# Equipment service aisle: flat metal panels, darker edge and bolt caps, not sports lines.
x0,x1=64,143
d.rectangle((x0,0,x1,95),fill=3)
d.rectangle((x0+2,0,x1-2,93),fill=14)
for yy in range(0,94,16):
 for left,right in ((x0+3,x0+16),(x0+17,x1-17),(x1-16,x1-3)):
  d.rectangle((left,yy+1,right,min(92,yy+15)),fill=13 if (yy//16+left)%3 else 14)
  d.line((left+1,yy+1,right-1,yy+1),fill=2)
  d.line((left+1,min(92,yy+15),right-1,min(92,yy+15)),fill=15)
  if right-left>16:
   seam=left+((right-left)//2)+(5 if yy%32 else -5)
   d.line((seam,yy+3,seam,min(92,yy+13)),fill=14);d.point((seam+1,yy+3),fill=2)
   if yy%32==0:d.line((left+5,yy+8,left+11,yy+8),fill=14);d.point((left+12,yy+9),fill=14)
  if right-left<16:
   d.point((left+2,yy+3),fill=3);d.point((right-2,min(91,yy+13)),fill=3)
# Distinct machine floor grates at edges, matching original passability.
for xx in (52,148):
 for yy in (17,65):
  d.rectangle((xx,yy,xx+7,yy+12),fill=3,outline=14)
  for q in range(yy+2,yy+11,3):d.line((xx+1,q,xx+6,q),fill=13)
# Two-sided luminous cylinders: solid dark outline, segmented caps, glass with
# highlights and alternating gas bubbles. Match previous equipment collision.
tank=Image.new('P',(16,36),0);td=ImageDraw.Draw(tank)
td.ellipse((1,29,14,35),fill=3);td.rectangle((2,6,13,28),fill=3)
td.rectangle((3,7,12,27),fill=8);td.rectangle((4,8,11,26),fill=5)
td.rectangle((5,9,10,26),fill=11);td.line((5,10,5,24),fill=7)
td.line((10,10,10,24),fill=6);td.line((6,11,6,21),fill=4)
for x,y in [(8,12),(7,17),(9,20),(6,24)]:td.point((x,y),fill=1)
td.ellipse((1,0,14,9),fill=14,outline=3);td.ellipse((3,1,12,6),fill=2,outline=13)
td.line((4,2,11,2),fill=1);td.line((3,8,12,8),fill=13)
td.rectangle((2,26,13,30),fill=15,outline=3);td.line((3,27,12,27),fill=2)
td.rectangle((5,30,10,32),fill=14,outline=3)
# The rear pair are pumps: hoses, pressure meter, vents. Not six identical cylinders.
pump=Image.new('P',(16,32),0);pd=ImageDraw.Draw(pump)
pd.ellipse((1,24,14,30),fill=3)
pd.rounded_rectangle((1,3,14,27),radius=2,fill=15,outline=3)
pd.rectangle((3,5,12,19),fill=13,outline=14)
pd.ellipse((4,6,11,13),fill=3,outline=2);pd.line((7,10,9,8),fill=4);pd.point((7,10),fill=1)
for y in (16,18,20):pd.line((4,y,11,y),fill=3)
pd.rectangle((3,23,12,25),fill=10);pd.point((5,24),fill=7)
# Upper wall has copper-like pipe bends and couplings, using existing palette 7.
# Preserve native door at x5..7 and side hard boundaries.
wall=Image.new('P',(208,48),7);wd=ImageDraw.Draw(wall)
for x in range(0,208,32):
 wd.rectangle((x+1,1,x+30,46),fill=6)
 wd.line((x+1,1,x+30,1),fill=5)
 wd.line((x+30,2,x+30,46),fill=1)
 for yy in (4,43):wd.point((x+4,yy),fill=4);wd.point((x+27,yy),fill=1)
def pipe(points,width):
 wd.line(points,fill=1,width=width+4,joint='curve');wd.line(points,fill=10,width=width,joint='curve')
 wd.line([(x,y-1) for x,y in points],fill=5,width=max(1,width-3),joint='curve')
pipe([(0,13),(43,13),(43,31),(80,31)],5)
pipe([(128,31),(164,31),(164,13),(208,13)],5)
pipe([(0,5),(21,5),(21,22),(80,22)],4)
pipe([(128,22),(186,22),(186,5),(208,5)],4)
for x,y in [(15,13),(57,31),(149,31),(192,13)]:
 wd.rectangle((x-2,y-5,x+2,y+5),fill=7,outline=1);wd.line((x-1,y-4,x-1,y+4),fill=4)
for x in (4,8):
 wd.rectangle((x*16+3,33,x*16+12,44),fill=1,outline=13)
 for q in range(x*16+5,x*16+12,3):wd.line((q,35,q,42),fill=5)
for y in range(3):
 for x in range(13):
  if 5<=x<=7 or x in (0,12):continue
  # Preserve original tank-top cells if carrying door-facing layer.
  im=wall.crop((x*16,y*16,x*16+16,y*16+16))
  remap(x,y,im,7,overlay=False)
for y in range(3,10):
 for x in range(1,12):
  im=canvas.crop((x*16,(y-3)*16,x*16+16,(y-2)*16))
  if x in (2,10):
   if y in (3,4):
    # First machine fits two metatiles; foot only on the originally walkable y4.
    art=pump.crop((0,(y-3)*16,16,(y-2)*16))
   elif y in (5,6,7):
    art=tank.crop((0,(y-5)*16,16,(y-4)*16))
   else:
    art=tank.resize((16,32),Image.Resampling.NEAREST).crop((0,(y-8)*16,16,(y-7)*16))
   remap(x,y,im,10,overlay=False,prop=art)
  else:remap(x,y,im,10,overlay=False)
S.pack_into('<169H',r,at,*grid)
new=b'\x10'+sz.to_bytes(3,'little')+b''.join(b'\0'+gfx[i:i+8]for i in range(0,sz,8))
r[g:g+len(new)]=new
for a,b in zip(old,grid):
 assert a>>10==b>>10
 assert p[attr+((a&1023)-640)*4:attr+((a&1023)-639)*4]==r[attr+((b&1023)-640)*4:attr+((b&1023)-639)*4]
assert r[h:h+28]==p[h:h+28] and r[l:l+28]==p[l:l+28]
allowed=[(at,at+338),(g,g+len(new)),(m,m+384*16)]
assert all(any(lo<=i<hi for lo,hi in allowed) for i,(a,b) in enumerate(zip(p,r)) if a!=b)
out=Path(sys.argv[2]);out.write_bytes(r)
print('target',sha(r),'new tiles',len(cache),'metatiles',len(metacache))
out.with_suffix('.json').write_text(json.dumps({'room':'1:76','parent_sha256':sha(p),'target_sha256':sha(r),'new_8px_tiles':len(cache),'new_metatiles':len(metacache),'geometry_and_per_cell_attributes':'identical','changed_cells':sum(a!=b for a,b in zip(old,grid))},indent=2))
