"""Test20d: room 1:78 fire citadel and statue repair; private tiles only.
Physical geometry, door scripts, movement, event objects and trainer team unchanged.
"""
from pathlib import Path
import struct as S,sys,hashlib,json
from PIL import Image,ImageDraw
p=Path(sys.argv[1]).read_bytes();r=bytearray(p)
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(p)=='af3fc68434e0eea05567125735af3fdbe6368bead055aba9ce3ea961aeb16b6b'
u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
h=po(po(0x316758+4)+78*4);l=po(h);w,ht=S.unpack_from('<II',p,l);assert(w,ht)==(28,24)
at=po(l+12);grid=list(S.unpack_from('<672H',p,at));old=grid[:]
ts=po(l+20);m=po(ts+12);g=po(ts+4);attr=po(ts+20)
sz=int.from_bytes(p[g+1:g+4],'little');assert p[g]==16 and sz==10880
assert all(p[g+4+i]==0 for i in range(0,sz+sz//8,9))
gfx=bytearray(b''.join(p[g+5+i:g+13+i]for i in range(0,sz+sz//8,9)))
def refs(mid):return list(S.unpack_from('<8H',p,m+(mid-640)*16))
def raw8(im):return bytes(im.getpixel((x,y))|(im.getpixel((x+1,y))<<4)for y in range(8)for x in range(0,8,2))
used={v&1023 for v in grid if v&1023>=640}|{0x28e,0x293,0x296}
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
# Main hall stone slabs and a continuous ceremonial carpet from south to north.
canvas=Image.new('P',(208,112),15);d=ImageDraw.Draw(canvas)
for row in range(10):
 yy=row*12
 for col in range(-1,15):
  xx=col*16+(8 if row%2 else 0)
  shade=(14,13,14,15)[(row*5+col*3)%4]
  d.rectangle((xx+1,yy+1,xx+15,yy+11),fill=shade)
  d.line((xx+2,yy+1,xx+13,yy+1),fill=13);d.line((xx+2,yy+11,xx+14,yy+11),fill=3)
  if (row+col)%5==0:
   d.line((xx+5,yy+5,xx+9,yy+5),fill=15);d.point((xx+10,yy+6),fill=3)
# Warm carpet with subtle woven red diamonds and gold embroidered side borders.
d.rectangle((80,0,127,111),fill=3)
d.rectangle((81,0,126,111),fill=9);d.rectangle((83,0,124,111),fill=7)
d.rectangle((85,0,122,111),fill=12)
for y in range(0,112,12):
 for x in (86,121):
  d.polygon([(x,y),(x+2 if x<100 else x-2,y+3),(x,y+6)],fill=9)
 for x in (94,104,114):
  d.point((x,y+4),fill=6);d.point((x+1,y+5),fill=6)
# Main wall: dark stone bricks, framed column strips and banners.
wall=Image.new('P',(208,48),10);wd=ImageDraw.Draw(wall)
for row in range(6):
 yy=row*8
 for col in range(-1,15):
  xx=col*16+(8 if row%2 else 0)
  wd.rectangle((xx+1,yy+1,xx+15,yy+7),fill=7 if (row+col)%3 else 13)
  wd.line((xx+2,yy+1,xx+13,yy+1),fill=6)
wd.rectangle((0,0,207,4),fill=6);wd.line((0,0,207,0),fill=5);wd.line((0,4,207,4),fill=1)
wd.line((0,47,207,47),fill=1)
for x in (17,190):
 wd.rectangle((x-3,5,x+3,45),fill=2,outline=10)
 wd.line((x-2,7,x-2,44),fill=5)
for x in (43,164):
 wd.rectangle((x-12,7,x+12,9),fill=2,outline=1)
 wd.polygon([(x-9,10),(x+9,10),(x+9,36),(x,43),(x-9,36)],fill=6,outline=1)
 wd.line((x-7,12,x-7,35),fill=9);wd.line((x+7,12,x+7,35),fill=9)
 wd.polygon([(x,15),(x+5,23),(x+3,30),(x-3,30),(x-5,24)],fill=9)
 wd.polygon([(x,20),(x+2,25),(x,28),(x-2,25)],fill=8)
 wd.line((x-7,35,x,40),fill=9);wd.line((x,40,x+7,35),fill=9)
# Carved stone braziers with proper curved bowl, tall shafts and warm flames.
brazier=Image.new('P',(16,32),0);bd=ImageDraw.Draw(brazier)
bd.ellipse((1,27,14,31),fill=3)
bd.rectangle((3,26,12,29),fill=14,outline=3);bd.line((4,26,11,26),fill=2)
bd.polygon([(5,16),(10,16),(11,25),(4,25)],fill=13,outline=3)
bd.line((6,17,6,24),fill=2)
bd.ellipse((1,10,14,17),fill=14,outline=3);bd.rectangle((2,11,13,13),fill=13)
bd.line((3,14,12,14),fill=2)
bd.polygon([(2,10),(3,7),(6,4),(7,0),(10,5),(12,4),(13,9),(12,12),(4,12)],fill=12,outline=6)
bd.polygon([(4,10),(6,7),(7,3),(10,8),(12,8),(11,11),(5,11)],fill=5)
bd.polygon([(6,11),(7,7),(9,9),(10,11)],fill=1)
# Small near-door bowl on a shorter pedestal; never covers a walkable tile more
# than the native prop previously did.
small=brazier.resize((16,24),Image.Resampling.NEAREST)
for y in range(3,6):
 for x in range(13):
  if 5<=x<=7 or x in (0,12):continue
  remap(x,y,wall.crop((x*16,(y-3)*16,x*16+16,(y-2)*16)),7,overlay=False)
for y in range(6,13):
 for x in range(1,12):
  im=canvas.crop((x*16,(y-6)*16,x*16+16,(y-5)*16))
  if x in (2,10):
   if y in (6,7):prop=small.crop((0,(y-6)*16,16,(y-5)*16))
   elif y in (8,9):prop=brazier.crop((0,(y-8)*16,16,(y-7)*16))
   elif y==10:prop=None
   else:prop=brazier.crop((0,(y-11)*16,16,(y-10)*16))
   remap(x,y,im,8,overlay=False,prop=prop)
  else:remap(x,y,im,8,overlay=False)
# Passage walls change from repetitive yellow chips to solid stone and spaced,
# recognizable torch sconces. Preserve all doorway components and the upper trim.
def corridorwall(lower,torch):
 im=Image.new('P',(16,16),7);dd=ImageDraw.Draw(im)
 for yy in (0,8):
  dd.line((0,yy,15,yy),fill=10)
  dd.line((0,yy+1,15,yy+1),fill=6)
  x=4 if yy==0 else 12;dd.line((x,yy+1,x,yy+7),fill=10)
 if lower:
  dd.line((0,15,15,15),fill=1)
 if torch:
  dd.rectangle((6,6,9,13),fill=1)
  dd.polygon([(3,7),(5,5),(7,1),(9,4),(12,7),(10,9),(5,9)],fill=9,outline=14)
  dd.polygon([(6,7),(7,3),(9,7),(8,8)],fill=8)
  dd.line((5,10,10,10),fill=2)
 return im
for y,xs in [(7,range(15,27)),(8,range(15,27)),(14,range(0,15)),(15,range(0,15)),(22,range(0,20)),(23,range(0,20))]:
 for x in xs:
  mid=old[y*w+x]&1023
  if mid not in (0x284,0x286,0x285,0x287):continue
  lower=y in (8,15,23)
  remap(x,y,corridorwall(lower,lower and x%5==2),7,overlay=False)
# Corridor bottom: four clipped statues were visible only as head sprites, because
# the common threshold metatile replaced the base half at row21. Restore their
# native primary-tileset bottom halves over the existing threshold graphics,
# cloning a metatile whose existing attribute exactly matches the threshold.
for x in (1,4,8,11):
 k=21*w+x;src=old[k]&1023;assert src==0x290
 rr=refs(src)[4:]+refs(0x35d)[4:]
 aa=p[attr+(src-640)*4:attr+(src-639)*4]
 key=(tuple(rr),aa)
 if key not in metacache:
  mid=next(i for i in freemetas if p[attr+(i-640)*4:attr+(i-639)*4]==aa);freemetas.remove(mid);metacache[key]=mid
  S.pack_into('<8H',r,m+(mid-640)*16,*rr)
 grid[k]=(old[k]&~1023)|metacache[key]
S.pack_into('<672H',r,at,*grid)
new=b'\x10'+sz.to_bytes(3,'little')+b''.join(b'\0'+gfx[i:i+8]for i in range(0,sz,8))
r[g:g+len(new)]=new
for a,b in zip(old,grid):
 assert a>>10==b>>10
 if a&1023>=640:assert p[attr+((a&1023)-640)*4:attr+((a&1023)-639)*4]==r[attr+((b&1023)-640)*4:attr+((b&1023)-639)*4]
 else:assert a==b
assert r[h:h+28]==p[h:h+28] and r[l:l+28]==p[l:l+28]
allowed=[(at,at+1344),(g,g+len(new)),(m,m+384*16)]
assert all(any(lo<=i<hi for lo,hi in allowed) for i,(a,b) in enumerate(zip(p,r)) if a!=b)
out=Path(sys.argv[2]);out.write_bytes(r)
print('target',sha(r),'new tiles',len(cache),'metatiles',len(metacache))
out.with_suffix('.json').write_text(json.dumps({'room':'1:78','parent_sha256':sha(p),'target_sha256':sha(r),'new_8px_tiles':len(cache),'new_metatiles':len(metacache),'geometry_and_per_cell_attributes':'identical','changed_cells':sum(a!=b for a,b in zip(old,grid))},indent=2))
