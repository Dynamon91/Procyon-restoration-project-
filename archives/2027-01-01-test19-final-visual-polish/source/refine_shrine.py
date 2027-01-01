"""Phantom Shrine chamber: evidence-inspired carved seal floor inlay, no new legendary identity or event.
Overlay is reconstruction C based on the 2019 reference screenshot's pale circular motif.
"""
from pathlib import Path
import struct as S,sys,hashlib,json,math
from PIL import Image,ImageDraw
p=Path(sys.argv[1]).read_bytes();out=Path(sys.argv[2]);sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(p)=='96ddad2ffba221ffacf1ef055b6829e7d67cc1af67c3f0a3466fb8dc27791063'
r=bytearray(p);u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
def room(n):
 h=po(po(0x316758+4)+n*4);l=po(h);w,ht=S.unpack_from('<II',p,l);at=po(l+12);a=list(S.unpack_from('<%dH'%(w*ht),p,at));return h,l,w,ht,at,a
h,l,w,ht,at,a=room(61);old=a[:];ts=[po(l+16),po(l+20)];gs=[p[po(t+4):po(t+4)+(0x5000 if i==0 else 0x3000)]for i,t in enumerate(ts)]
assert ts==[0x16ad1a0,0x16ad1b8] and u(ts[0]+8)==u(ts[1]+8)
pal=po(ts[0]+8);m=po(ts[1]+12);attr=po(ts[1]+20);g=po(ts[1]+4)
usedgfx=set();p0=set();usedm=set()
for k,t in enumerate(ts):
 for mid in range(640 if k==0 else 384):
  rr=S.unpack_from('<8H',p,po(t+12)+mid*16)
  for v in rr:
   idx=v&1023;ti=idx>=640;tidx=idx-(640 if ti else 0);usedgfx.add(idx)
   if v>>12==0:p0.update(x for q in gs[ti][tidx*32:tidx*32+32] for x in (q&15,q>>4))
assert p0<={0,1,2,3,4}
for n in (59,60,61):usedm.update(v&1023 for v in room(n)[5])
# Pale oxidised blue-grey/ivory in unused slots of private palette 0. No pre-existing tile uses them.
for i,clr in ((5,(189,205,205)),(6,(230,238,230)),(7,(156,172,172))):
 S.pack_into('<H',r,pal+i*2,(clr[0]>>3)|((clr[1]>>3)<<5)|((clr[2]>>3)<<10))
def refs(mid):
 k=mid>=640;z=po(ts[k]+12)+(mid-(640 if k else 0))*16;return list(S.unpack_from('<8H',p,z))
def img8(v):
 assert v>>12==0
 idx=v&1023;k=idx>=640;t=idx-(640 if k else 0);im=Image.new('P',(8,8));im.putdata([c for b in gs[k][t*32:t*32+32]for c in (b&15,b>>4)])
 if v&0x400:im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
 if v&0x800:im=im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
 return im
def plane(mid):
 im=Image.new('P',(16,16));rr=refs(mid);assert not any(rr[4:])
 for i,v in enumerate(rr[:4]):im.paste(img8(v),(i%2*8,i//2*8))
 return im
def raw8(im):return bytes(im.getpixel((x,y))|(im.getpixel((x+1,y))<<4)for y in range(8)for x in range(0,8,2))
free=iter(i for i in range(0x3c0,0x400)if i not in usedgfx);newids=iter(i for i in range(0x3c0,0x400)if i not in usedm);cache={}
def tile(im):
 z=raw8(im)
 if z in cache:return cache[z]
 t=next(free);r[g+(t-640)*32:g+(t-639)*32]=z;cache[z]=t;return t
# Four-by-three motif in the existing open floor below Aran: preserve underlying
# authentic cracked tiles and every script/warp, Pale oval like screenshot, not an invented official legendary symbol.
im=Image.new('P',(64,48))
for yy in range(3):
 for xx in range(4):
  mid=a[(6+yy)*w+6+xx]&1023;assert mid in (0x2e,0xe1)
  im.paste(plane(mid),(xx*16,yy*16))
d=ImageDraw.Draw(im)
d.ellipse((3,4,60,43),outline=7,width=2);d.ellipse((5,5,58,42),outline=6,width=1)
d.ellipse((10,10,53,37),outline=5,width=1)
# Bands and small central medallion. Faded portions allow visible native cracks.
d.line((8,23,55,23),fill=5);d.ellipse((23,17,40,29),outline=6,width=1);d.ellipse((28,20,35,26),outline=7)
for x,y in [(15,10),(48,10),(15,37),(48,37),(4,24),(59,24)]:
 d.polygon([(x,y-2),(x+2,y),(x,y+2),(x-2,y)],outline=6)
# Weathered engraving: several tiny interruptions on original cracks, not floating sprites.
for x,y in ((7,19),(11,34),(50,11),(57,30),(32,5)):
 if im.getpixel((x,y))>=5:im.putpixel((x,y),3)
for yy in range(3):
 for xx in range(4):
  i=(6+yy)*w+6+xx;v=a[i];src=v&1023;mid=next(newids)
  z=im.crop((xx*16,yy*16,xx*16+16,yy*16+16))
  rr=[tile(z.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)))for q in range(4)]
  assert all(t>=640 for t in rr);S.pack_into('<8H',r,m+(mid-640)*16,*rr,0,0,0,0)
  rr0=po(ts[0]+20)+src*4;r[attr+(mid-640)*4:attr+(mid-639)*4]=p[rr0:rr0+4]
  a[i]=(v&~1023)|mid
for v,z in zip(old,a):
 if v!=z:
  assert (v&~1023)==(z&~1023)
  assert p[po(ts[0]+20)+(v&1023)*4:po(ts[0]+20)+(v&1023)*4+4]==r[attr+((z&1023)-640)*4:attr+((z&1023)-640)*4+4]
S.pack_into('<%dH'%(w*ht),r,at,*a)
assert r[h:h+28]==p[h:h+28] and r[l:l+28]==p[l:l+28]
allowed=[(pal+10,pal+16),(g,g+0x3000),(m,m+384*16),(attr,attr+384*4),(at,at+2*w*ht)]
assert all(any(lo<=i<hi for lo,hi in allowed)for i,(v,z)in enumerate(zip(p,r))if v!=z)
out.mkdir(parents=True,exist_ok=True);(out/'Test_19m.private.gba').write_bytes(r)
(out/'shrine-proof.json').write_text(json.dumps({'parent_sha256':sha(p),'target_sha256':sha(r),'map':[1,61],'seal_cells':12,'new_tiles':len(cache),'original_floor_tiles_preserved_under_engraving':True,'geometry_collision_attributes_warps_scripts_preserved':True,'reference':'2019 pale circular floor motif; supplemental interpretation, no legendary identity claimed'},indent=2));print('target',sha(r),'tiles',len(cache))
