"""Test20c: room 1:77 foundry refurbishment; private tiles only.
Physical geometry, door scripts, movement, event objects and trainer team unchanged.
"""
from pathlib import Path
import struct as S,sys,hashlib,json
from PIL import Image,ImageDraw
p=Path(sys.argv[1]).read_bytes();r=bytearray(p)
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(p)=='ee9e624a2278f5f404ae0a86396e2d5e384498fe42ea240520877b12dfe8ae4b'
u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
h=po(po(0x316758+4)+77*4);l=po(h);w,ht=S.unpack_from('<II',p,l);assert(w,ht)==(13,13)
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
# The foundry uses large, muted steel panels and a broad bolted copper frame.
# No circular arena logo or sports outline; all floor remains flush and passable.
canvas=Image.new('P',(208,112),7);d=ImageDraw.Draw(canvas)
for row in range(7):
 for col in range(13):
  x=col*16;y=row*16
  d.rectangle((x+1,y+1,x+15,y+15),fill=5 if (row+col)%3 else 14)
  d.line((x+1,y+1,x+14,y+1),fill=6);d.line((x+1,y+15,x+15,y+15),fill=3)
  for xx,yy in ((2,2),(13,2),(2,13),(13,13)):
   d.point((x+xx,y+yy),fill=2);d.point((x+xx,y+yy+1),fill=7)
# Deck has a copper frame along the old central aisle but not a raised collision.
# A trapezoid effect is avoided: aligned 8px tile frame, plain central steel.
x0,x1=64,143
d.rectangle((x0,0,x1,95),fill=3)
d.rectangle((x0+2,0,x1-2,93),fill=10)
d.rectangle((x0+5,2,x1-5,90),fill=9)
d.rectangle((x0+7,4,x1-7,88),fill=14)
for yy in range(8,89,16):
 d.line((x0+7,yy,x1-7,yy),fill=7)
 d.line((x0+7,yy+1,x1-7,yy+1),fill=5)
 for x in (x0+3,x1-3):
  d.point((x,yy),fill=2);d.point((x,yy+1),fill=3)
 for xx in (x0+13,x1-13):d.point((xx,yy+4),fill=6);d.point((xx,yy+5),fill=7)
# Middle field uses broad alternating panel seams rather than repeated rings.
for y in range(9,89,16):
 x=98 if y%32==9 else 110
 d.line((x,y+1,x,min(y+14,88)),fill=7);d.line((x+1,y+1,x+1,min(y+14,88)),fill=5)
# Wall steel panels and large gear motifs. Pixel-crafted tooth profiles, not generic dots.
wall=Image.new('P',(208,48),7);wd=ImageDraw.Draw(wall)
for x in range(0,208,32):
 wd.rectangle((x+1,1,x+30,46),fill=6)
 wd.line((x+2,2,x+29,2),fill=5);wd.line((x+30,2,x+30,46),fill=1)
 for yy in (5,43):
  wd.point((x+4,yy),fill=12);wd.point((x+5,yy+1),fill=1)
  wd.point((x+27,yy),fill=12);wd.point((x+28,yy+1),fill=1)
import math
def gear(draw,cx,cy,R,root,face,edge,highlight,hub):
 pts=[]
 for j in range(40):
  angle=(j/40)*math.tau
  rr=R if j%4 in (1,2) else R-3
  pts.append((round(cx+math.cos(angle)*rr),round(cy+math.sin(angle)*rr)))
 draw.polygon(pts,fill=root,outline=edge)
 draw.ellipse((cx-R+5,cy-R+5,cx+R-5,cy+R-5),fill=face,outline=edge)
 for ang in (0,math.pi/2,math.pi,3*math.pi/2):
  ex=round(cx+math.cos(ang)*(R-7));ey=round(cy+math.sin(ang)*(R-7))
  draw.line((cx,cy,ex,ey),fill=highlight,width=3)
 q=max(2,R//3)
 draw.ellipse((cx-q,cy-q,cx+q,cy+q),fill=hub,outline=edge)
 draw.line((cx-q+1,cy-q+1,cx+q-1,cy-q+1),fill=highlight)
gear(wd,42,19,15,2,6,1,12,7);gear(wd,166,19,15,2,6,1,12,7)
# Thick hanging chains clipped inside safe pre-existing wall.
for x in (21,186):
 for y in range(-2,43,8):
  wd.rounded_rectangle((x-3,y,x+3,y+10),radius=2,outline=1,width=2)
  wd.line((x-1,y+2,x-1,y+5),fill=12)
  wd.line((x+2,y+5,x+2,y+8),fill=2)
for x in (63,144):
 wd.rectangle((x-5,34,x+5,45),fill=1,outline=2)
 wd.rectangle((x-3,36,x+3,42),fill=7);wd.line((x-2,37,x+2,37),fill=5)
# Foreground equipment: anvils and a compact gear press. Preserve blocked footprints.
anvil=Image.new('P',(16,32),0);ad=ImageDraw.Draw(anvil)
ad.ellipse((1,25,14,30),fill=3);ad.rectangle((4,22,12,26),fill=7,outline=3)
ad.polygon([(6,13),(11,13),(10,22),(6,22)],fill=5,outline=3)
ad.polygon([(0,8),(3,6),(15,6),(15,9),(12,11),(12,15),(5,15),(5,12),(1,11)],fill=6,outline=3)
ad.line((3,7,13,7),fill=2);ad.line((6,12,11,12),fill=7)
ad.rectangle((4,26,12,27),fill=5)
press=Image.new('P',(16,32),0);pd=ImageDraw.Draw(press)
pd.ellipse((1,26,14,30),fill=3)
pd.rectangle((2,6,13,26),fill=7,outline=3)
pd.rectangle((4,8,11,23),fill=5,outline=3)
pd.rectangle((3,3,12,8),fill=10,outline=3);pd.line((4,4,11,4),fill=9)
# Small cog on the press front (full wall gears carry larger tooth silhouettes).
pd.ellipse((2,10,13,21),fill=3,outline=2);pd.ellipse((4,12,11,19),fill=7,outline=6)
pd.ellipse((6,14,9,17),fill=2,outline=3)
pd.rectangle((3,24,12,26),fill=10)
for y in range(3):
 for x in range(13):
  if 5<=x<=7 or x in (0,12):continue
  remap(x,y,wall.crop((x*16,y*16,x*16+16,y*16+16)),7,overlay=False)
for y in range(3,10):
 for x in range(1,12):
  im=canvas.crop((x*16,(y-3)*16,x*16+16,(y-2)*16))
  if x in (2,10):
   if y in (3,4):prop=press.crop((0,(y-3)*16,16,(y-2)*16))
   elif y in (5,6):prop=anvil.crop((0,(y-5)*16,16,(y-4)*16))
   elif y==7:prop=None
   else:prop=press.crop((0,(y-8)*16,16,(y-7)*16))
   remap(x,y,im,11,overlay=False,prop=prop)
  else:remap(x,y,im,11,overlay=False)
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
out.with_suffix('.json').write_text(json.dumps({'room':'1:77','parent_sha256':sha(p),'target_sha256':sha(r),'new_8px_tiles':len(cache),'new_metatiles':len(metacache),'geometry_and_per_cell_attributes':'identical','changed_cells':sum(a!=b for a,b in zip(old,grid))},indent=2))
