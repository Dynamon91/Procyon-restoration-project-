"""Test19b. Refine the private League lobby's visual assets only.
Preserve layout, doors, scripts, object records, collision/elevation, and every native behavior.
"""
from pathlib import Path
import struct as S,sys,hashlib,json
from PIL import Image,ImageDraw
p=Path(sys.argv[1]).read_bytes();out=Path(sys.argv[2]);sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(p)=='b66196dfbd0a619d1784ba18041736353f22c668e276a82fbbadbced95a8c467'
r=bytearray(p);u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
h=po(po(0x316758+13*4));l=po(h);w,ht=S.unpack_from('<II',p,l);assert(w,ht)==(25,18)
at=po(l+12);a=list(S.unpack_from('<450H',p,at));old=a[:]
ts=po(l+20);m=po(ts+12);g=po(ts+4);attr=po(ts+20)
assert (ts,m,g,attr)==(0x1b9ea54,0x1b9cc54,0x1b99ae0,0x1b9e454)
# Test16 uses literal-only LZ; decode exactly, then rewrite equal-length literal stream.
n=int.from_bytes(p[g+1:g+4],'little');assert p[g]==16 and n==10880
assert all(p[g+4+i]==0 for i in range(0,n+n//8,9))
gfx=bytearray(b''.join(p[g+5+i:g+13+i]for i in range(0,n+n//8,9)));assert len(gfx)==n
def raw8(im):return bytes(im.getpixel((x,y))|(im.getpixel((x+1,y))<<4)for y in range(8)for x in range(0,8,2))
def refs(mid):return list(S.unpack_from('<8H',p,m+(mid-640)*16))
def img8(v):
 t=(v&1023)-640;assert 0<=t<len(gfx)//32
 b=gfx[t*32:(t+1)*32];im=Image.new('P',(8,8));im.putdata([i for byte in b for i in (byte&15,byte>>4)])
 if v&0x400:im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
 if v&0x800:im=im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
 return im
def img16(mid):
 im=Image.new('P',(16,16));rr=refs(mid)
 for q,v in enumerate(rr[:4]):im.paste(img8(v),(q%2*8,q//2*8))
 return im
used={v&1023 for mid in {v&1023 for v in a} if mid>=640 for v in refs(mid) if v&1023>=640}
free=iter(i for i in range(640,640+len(gfx)//32)if i not in used);cache={}
def newtile(im):
 z=raw8(im)
 if z in cache:return cache[z]
 t=next(free);gfx[(t-640)*32:(t-639)*32]=z;cache[z]=t;return t
def setmeta(mid,im,pi,source):
 rr=refs(source)
 for q in range(4):rr[q]=pi<<12|newtile(im.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)))
 S.pack_into('<8H',r,m+(mid-640)*16,*rr)
 r[attr+(mid-640)*4:attr+(mid-639)*4]=p[attr+(source-640)*4:attr+(source-639)*4]
# Four emblems are carved into existing trophy medallions. No fake doors/warps.
names=['Leaf','Venom','Steel','Flame']
for j,x in enumerate((4,8,16,20)):
 im=Image.new('P',(16,32));im.paste(img16(0x287),(0,0));im.paste(img16(0x28a),(0,16))
 d=ImageDraw.Draw(im)
 # trophy outline in original art from x2..13/y11..22, use existing bronze and ivory palette.
 d.ellipse((3,12,12,21),fill=10,outline=12)
 if j==0:
  d.polygon([(5,18),(5,15),(10,13),(10,17),(7,19)],fill=12);d.line((5,20,9,15),fill=3)
 elif j==1:
  d.polygon([(8,13),(11,18),(10,20),(6,20),(5,18)],fill=12);d.point((7,17),fill=7)
 elif j==2:
  d.rectangle((6,13,9,20),fill=12);d.rectangle((4,15,11,18),fill=12);d.rectangle((6,16,9,17),fill=2)
 else:
  d.polygon([(8,13),(10,16),(11,17),(10,20),(6,20),(5,17),(7,18)],fill=12);d.point((8,19),fill=7)
 for y,src in ((1,0x287),(2,0x28a)):
  mid=0x2c0+j*2+(y-1);assert mid not in {v&1023 for v in old};setmeta(mid,im.crop((0,(y-1)*16,16,y*16)),7,src)
  assert a[y*w+x]&1023==src;a[y*w+x]=(a[y*w+x]&~1023)|mid
# Woven low-contrast motif in the central blue runner; retain gold edge tiles.
im=img16(0x297);d=ImageDraw.Draw(im)
d.polygon([(7,2),(12,7),(7,12),(2,7)],outline=9);d.polygon([(7,5),(9,7),(7,9),(5,7)],outline=8);d.point((7,7),fill=9);d.point((15,15),fill=9)
setmeta(0x297,im,10,0x297)
# Table surfaces now have a small open guide and tea cup on the cream tops.
# Keep base floor, existing chairs, collision, attrs and furnishing footprint.
for mid,kind in [(0x2bb,'guide'),(0x2bc,'cup')]:
 rr=refs(mid);fg=Image.new('P',(16,16))
 for q,v in enumerate(rr[4:]):fg.paste(img8(v),(q%2*8,q//2*8))
 d=ImageDraw.Draw(fg)
 if kind=='guide':
  d.rectangle((8,4,13,9),fill=2);d.rectangle((7,3,12,8),fill=10)
  d.rectangle((8,4,9,7),fill=7);d.rectangle((11,4,12,7),fill=7);d.line((10,4,10,7),fill=3)
 else:
  d.ellipse((4,4,10,9),fill=2);d.ellipse((5,3,9,7),fill=7);d.point((7,5),fill=5);d.point((10,5),fill=7)
 for q in range(4):rr[q+4]=10<<12|newtile(fg.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)))
 S.pack_into('<8H',r,m+(mid-640)*16,*rr)
# Existing service desks, statues, sign tiles and plants retained.
S.pack_into('<450H',r,at,*a)
new=b'\x10'+n.to_bytes(3,'little')+b''.join(b'\0'+gfx[i:i+8]for i in range(0,n,8));assert len(new)==4+n+n//8
r[g:g+len(new)]=new
assert all((v&~1023)==(z&~1023) for v,z in zip(old,a))
for v,z in zip(old,a):
 if v!=z:
  o=(v&1023)-640;t=(z&1023)-640
  assert p[attr+o*4:attr+o*4+4]==r[attr+t*4:attr+t*4+4]
allowed=[(g,g+len(new)),(m,m+384*16),(attr,attr+384*4),(at,at+900)]
assert all(any(lo<=i<hi for lo,hi in allowed) for i,(v,z) in enumerate(zip(p,r))if v!=z)
ev=po(h+4);assert r[h:h+28]==p[h:h+28] and r[l:l+28]==p[l:l+28] and r[ev:ev+20]==p[ev:ev+20]
out.mkdir(parents=True,exist_ok=True);(out/'Test_19b.private.gba').write_bytes(r)
(out/'lobby-proof.json').write_text(json.dumps({'map':[13,0],'parent_sha256':sha(p),'target_sha256':sha(r),'changed_grid_cells':sum(v!=z for v,z in zip(a,old)),'new_tiles':len(cache),'four_emblems':names,'collision_and_elevation':'identical','map_header_layout_events':'identical'},indent=2))
print('target',sha(r),'8 new ornament metatiles; 8 grid cells, unchanged collisions, warp and script')
