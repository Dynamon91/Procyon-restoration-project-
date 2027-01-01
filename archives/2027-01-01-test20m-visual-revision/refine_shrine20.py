"""Test20k: refine the evidence-inspired floor seal, preserve all native temple art.
Supplemental C interpretation, not a recovered developer asset."""
from pathlib import Path
import struct as S,sys,hashlib,math,json
from PIL import Image,ImageDraw
p=Path(sys.argv[1]).read_bytes();base=Path(sys.argv[2]).read_bytes();r=bytearray(p)
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(p)=='9b1584bbc7d8fabf9c680997577ed4aef093d5a77cc4dae76713dad4200ed96b' and sha(base)=='87137c8cb335c788d6c73619999645267017798d088239e38a4f900d9979a55d'
def ptr(b,a):return S.unpack_from('<I',b,a)[0]-0x8000000
def room(b,n):
 h=ptr(b,ptr(b,0x316758+4)+n*4);l=ptr(b,h);w,ht=S.unpack_from('<II',b,l);at=ptr(b,l+12);a=list(S.unpack_from('<%dH'%(w*ht),b,at));return h,l,w,ht,at,a
h,l,w,ht,at,a=room(p,61);old=room(base,61)[5];ts=[ptr(p,l+16),ptr(p,l+20)]
assert ts==[0x16ad1a0,0x16ad1b8]
pal=ptr(p,ts[0]+8);m=ptr(p,ts[1]+12);attr=ptr(p,ts[1]+20);g=ptr(p,ts[1]+4)
gs=[p[ptr(p,t+4):ptr(p,t+4)+(0x5000 if i==0 else 0x3000)]for i,t in enumerate(ts)]
def refs(mid):
 k=mid>=640;z=ptr(p,ts[k]+12)+(mid-(640 if k else 0))*16;return list(S.unpack_from('<8H',p,z))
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
cells=[(6+yy)*w+6+xx for yy in range(3) for xx in range(4)]
sealids={a[i]&1023 for i in cells};assert len(sealids)==12 and min(sealids)>=0x3c0
assert all(v&1023 not in sealids for n in (59,60)for v in room(p,n)[5])
assert all(v&1023 not in sealids for i,v in enumerate(a)if i not in cells)
usedgfx=set()
for k,t in enumerate(ts):
 for mid in range(640 if k==0 else 384):
  mid2=mid+(640 if k else 0)
  if mid2 in sealids:continue
  usedgfx.update(v&1023 for v in refs(mid2))
free=iter(i for i in range(0x3c0,0x400)if i not in usedgfx);cache={}
def tile(im):
 z=raw8(im)
 if z not in cache:
  t=next(free);r[g+(t-640)*32:g+(t-639)*32]=z;cache[z]=t
 return cache[z]
# Reconstruct the original underlying floor from Test18's intact native tiles.
im=Image.new('P',(64,48))
for yy in range(3):
 for xx in range(4):
  i=(6+yy)*w+6+xx;mid=old[i]&1023;assert mid in (0x2e,0xe1)
  im.paste(plane(mid),(xx*16,yy*16))
under=im.copy();d=ImageDraw.Draw(im)
# Thin doubled pale ellipse and ring of small sectional marks, closely inspired
# by the visible cyan-white circular motif in user-supplied 2019 screenshot.
cx,cy=31.5,23.5
d.ellipse((2,7,61,40),outline=7,width=2)
d.ellipse((3,8,60,39),outline=6,width=1)
d.ellipse((8,11,55,36),outline=5,width=1)
for k in range(16):
 t=k*math.tau/16
 x1=round(cx+24*math.cos(t));y1=round(cy+13*math.sin(t))
 x2=round(cx+27*math.cos(t));y2=round(cy+15*math.sin(t))
 d.line((x1,y1,x2,y2),fill=6)
# Eight small ornaments on the outer band (no new script or identity claim).
for k in range(8):
 t=k*math.tau/8
 x=round(cx+26*math.cos(t));y=round(cy+14*math.sin(t))
 d.polygon([(x,y-1),(x+1,y),(x,y+1),(x-1,y)],outline=6)
d.line((9,23,22,23),fill=5);d.line((41,23,54,23),fill=5)
d.ellipse((22,17,41,30),outline=6,width=1);d.ellipse((27,20,36,27),outline=5)
d.line((31,12,31,16),fill=5);d.line((31,31,31,35),fill=5)
# Let authentic underlying grout and wear remain visible rather than flat neon.
for x,y in ((7,19),(11,34),(50,11),(57,30),(32,8),(20,38),(46,10)):
 if im.getpixel((x,y))>=5:im.putpixel((x,y),under.getpixel((x,y)))
for yy in range(3):
 for xx in range(4):
  i=(6+yy)*w+6+xx;mid=a[i]&1023
  z=im.crop((xx*16,yy*16,xx*16+16,yy*16+16))
  rr=[tile(z.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)))for q in range(4)]
  S.pack_into('<8H',r,m+(mid-640)*16,*rr,0,0,0,0)
assert r[h:h+28]==p[h:h+28] and r[l:l+28]==p[l:l+28] and r[at:at+w*ht*2]==p[at:at+w*ht*2] and r[attr:attr+1536]==p[attr:attr+1536]
allowed=[(g,g+0x3000),(m,m+384*16)]
assert all(any(lo<=i<hi for lo,hi in allowed)for i,(v,z) in enumerate(zip(p,r))if v!=z)
out=Path(sys.argv[3]);out.write_bytes(r)
out.with_suffix('.json').write_text(json.dumps({'room':'1:61','parent_sha256':sha(p),'target_sha256':sha(r),'floor_reconstruction_cells':12,'new_tiles':len(cache),'all_native_grid_attr_scripts_warps_unchanged':True,'reference':'visible 2019 pale circular floor motif, supplemental interpretation'},indent=2))
print('target',sha(r),'new tiles',len(cache))
