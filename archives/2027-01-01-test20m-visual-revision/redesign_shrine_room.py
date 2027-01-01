"""Test20a: room 1:75 shrine-inspired refurbishment; private tiles only.
Physical geometry, door scripts, movement, event objects and trainer team unchanged.
"""
from pathlib import Path
import struct as S,sys,hashlib,json
from PIL import Image,ImageDraw
p=Path(sys.argv[1]).read_bytes();r=bytearray(p)
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(p)=='8d5e64c180510144702fa11ce8f6dabc3f8e2c75daad7e9a9ac531027051016b'
u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
h=po(po(0x316758+4)+75*4);l=po(h);w,ht=S.unpack_from('<II',p,l);assert(w,ht)==(13,13)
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
def remap(x,y,im,pi,overlay=True,prop=None):
 k=y*w+x;src=old[k]&1023;rr=refs(src)
 for q in range(4):rr[q]=pi<<12|tile(im.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)))
 if not overlay:rr[4:]=[0]*4
 if prop is not None:
  for q in range(4):rr[q+4]=pi<<12|tile(prop.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)))
 aa=p[attr+(src-640)*4:attr+(src-639)*4]
 key=(tuple(rr),aa)
 if key not in metacache:
  mid=next(i for i in freemetas if p[attr+(i-640)*4:attr+(i-639)*4]==aa);freemetas.remove(mid);metacache[key]=mid
  S.pack_into('<8H',r,m+(mid-640)*16,*rr)
  assert r[attr+(mid-640)*4:attr+(mid-639)*4]==aa
 grid[k]=(old[k]&~1023)|metacache[key]
# Staggered natural stone paving, not recurring square board panels.
# A contiguous, flatter ceremonial platform is distinguished by its pale stone and thin,
# recessed carved edge; the native passable floor remains passable everywhere.
canvas=Image.new('P',(13*16,7*16),fill:=15);d=ImageDraw.Draw(canvas)
for row in range(14):
 yy=row*8
 for col in range(-1,15):
  xx=col*16+(8 if row%2 else 0)
  shade=(5,13,5,14)[(row*3+col*5)%4]
  d.rectangle((xx+1,yy+1,xx+15,yy+7),fill=shade)
  d.line((xx+2,yy+1,xx+13,yy+1),fill=4 if shade==5 else 2)
  d.line((xx+2,yy+7,xx+14,yy+7),fill=15)
  if (row+col)%5==0:
   d.line((xx+6,yy+4,xx+9,yy+4),fill=6);d.point((xx+10,yy+5),fill=6)
  if (row*3+col)%9==0:
   d.line((xx+1,yy+5,xx+4,yy+5),fill=11);d.point((xx+4,yy+6),fill=12)
# Shrine dais/inlaid paving stays completely flush and has no collision.
# Use warmer lighter slab tones in front of the north door; no sports-field outlines.
x0,y0,x1,y1=64,0,143,95
d.rectangle((x0,y0,x1,y1),fill=6)
d.rectangle((x0+2,y0,x1-2,y1-2),fill=9)
for row in range(8):
 yy=row*12
 for col in range(-1,5):
  xx=x0+col*24+(12 if row%2 else 0)
  left=max(x0+3,xx+1);right=min(x1-3,xx+23)
  if right<=left:continue
  d.rectangle((left,yy+1,right,yy+11),fill=(9,4,9,2)[(row+col*2)%4])
  d.line((left,yy+1,right,yy+1),fill=4)
  d.line((left,yy+11,right,yy+11),fill=13)
  if (row+col)%4==0 and right-left>8:
   d.point((left+5,yy+5),fill=13);d.line((left+6,yy+6,left+8,yy+6),fill=13)
d.line((x0+1,0,x0+1,y1-2),fill=2);d.line((x1-1,0,x1-1,y1-2),fill=15)
# Small traditional leaf engraving along sides; central standing area deliberately clean.
for x in (74,133):
 for y in (16,72):
  d.ellipse((x-3,y-4,x+3,y+4),outline=13)
  d.line((x,y-3,x,y+3),fill=13);d.line((x-2,y+1,x,y),fill=13)
d.line((x0+2,y1-2,x1-2,y1-2),fill=2);d.line((x0+2,y1-1,x1-2,y1-1),fill=15)
# Carved stone lanterns occupy the exact prior middle bonsai's blocked footprint.
lantern=Image.new('P',(16,32),0);ld=ImageDraw.Draw(lantern)
ld.ellipse((1,26,14,30),fill=3);ld.polygon([(3,24),(12,24),(14,27),(13,29),(2,29),(1,27)],fill=15,outline=3)
ld.rectangle((5,17,10,25),fill=5,outline=3);ld.line((6,18,6,24),fill=4)
ld.rectangle((4,13,11,18),fill=2,outline=3);ld.rectangle((5,14,10,16),fill=8)
ld.rectangle((3,8,12,13),fill=15,outline=3);ld.rectangle((6,9,9,12),fill=1);ld.point((7,10),fill=8)
ld.polygon([(1,8),(3,6),(7,3),(8,3),(12,6),(14,8),(13,10),(2,10)],fill=5,outline=3)
ld.line((4,7,10,7),fill=4);ld.rectangle((7,1,8,4),fill=2)
# Existing upper/lower trees remain; middle prop silhouette changes without geometry.

for y in range(3,10):
 for x in range(1,12):
  src=old[y*w+x]&1023
  im=canvas.crop((x*16,(y-3)*16,x*16+16,(y-2)*16))
  # Central floor overlays are part of the old repeated sports-court design.
  # Only remove overlay art within the existing unobstructed central 5x6 rectangle.
  if y in (6,7) and x in (1,2,3,9,10,11):
   prop=lantern.crop((0,(y-6)*16,16,(y-5)*16)) if x in (2,10) else None
   remap(x,y,im,9,overlay=False,prop=prop)
  else:remap(x,y,im,9,overlay=not (4<=x<=8 and 3<=y<=9))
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
out.with_suffix('.json').write_text(json.dumps({'room':'1:75','parent_sha256':sha(p),'target_sha256':sha(r),'new_8px_tiles':len(cache),'new_metatiles':len(metacache),'geometry_and_per_cell_attributes':'identical','changed_cells':sum(a!=b for a,b in zip(old,grid))},indent=2))
