"""Conservative pixel polish to the prior private Higan arena. Geometry/objects/puzzles untouched."""
from pathlib import Path
import struct as S,sys,hashlib,json,math
from PIL import Image,ImageDraw
p=Path(sys.argv[1]).read_bytes();out=Path(sys.argv[2]);sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(p)=='f87a1397aee3fb556ba2e2dbff866f4628668173ce4fca684a6a6766404c8d65'
r=bytearray(p);u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
h=po(po(0x316758+34*4)+10*4);l=po(h);w,ht=S.unpack_from('<II',p,l);at=po(l+12);assert(w,ht)==(32,28)
a=list(S.unpack_from('<896H',p,at));old=a[:]
ts=po(l+16);m=po(ts+12);g=po(ts+4);attr=po(ts+20)
assert (ts,m,g,attr)==(0x1b1f50c,0x1b1c30c,0x1b1716c,0x1b1eb0c)
assert p[ts]==0 and p.count(S.pack('<I',u(ts+4)))==1 and p.count(S.pack('<I',u(ts+12)))==1
def refs(mid):return list(S.unpack_from('<8H',p,m+mid*16))
def pix(t):
 b=p[g+t*32:g+(t+1)*32];im=Image.new('P',(8,8));im.putdata([v for x in b for v in (x&15,x>>4)]);return im
def plane(mid):
 im=Image.new('P',(16,16))
 for q,t in enumerate(refs(mid)[:4]):assert t<640;im.paste(pix(t),(q%2*8,q//2*8))
 return im
def raw8(im):return bytes(im.getpixel((x,y))|(im.getpixel((x+1,y))<<4)for y in range(8)for x in range(0,8,2))
def replace(mid,im):
 for q,t in enumerate(refs(mid)[:4]):
  z=raw8(im.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)));r[g+t*32:g+t*32+32]=z
# Existing wooden stage/bridge textures: preserve silhouette and add fine wood-grain and joinery.
for mid in (4,5):
 im=plane(mid);d=ImageDraw.Draw(im)
 if mid==4:
  # Narrow horizontal plank seams and staggered joins within the broad native platform.
  for y,x in ((3,5),(11,12)):
   d.line((x,y,x,min(15,y+3)),fill=8)
   d.line((x+1,y,x+1,min(15,y+3)),fill=9)
  for x,y in ((2,2),(11,6),(5,13)):d.point((x,y),fill=9)
 else:
  # Bridge rivets and understated woodgrain in existing plank widths.
  for x in (2,9):
   d.point((x,3),fill=7);d.point((x,12),fill=7);d.line((x+2,6,x+2,10),fill=8)
 replace(mid,im)
# New 4bpp mist tiles: 2-tone dark slate in the exact impassable void, no bright artificial glow.
# Each 16px pattern meets its edges with the original background color.
used={v&1023 for v in a};nids=[0x12,0x13,0x14,0x15,0x16,0x17]
tiles={t&1023 for mid in used for t in refs(mid)}
assert not any(mid in used for mid in nids)
# Reserve a previously unused private map palette (1) for the haze; one
# 5-bit RGB step brighter than base slate, not high-contrast black flecks.
assert all(v>>12==0 for mid in used for v in refs(mid))
pal=po(ts+8);assert p.count(S.pack('<I',u(ts+8)))==2
S.pack_into('<H',r,pal+32+2,5|(6<<5)|(7<<10))
free=iter(t for t in range(0x49,640)if t not in tiles)
for k,mid in enumerate(nids):
 im=Image.new('P',(16,16),2);d=ImageDraw.Draw(im)
 # Elongated, low-contrast shadow wisps, not isolated speckle or a bright repeat.
 for x in range(2,14):
  y0=4+int(2*math.sin((x+k*2)*0.34))
  thickness=1 if x in (2,13) else 2
  for yy in range(y0,y0+thickness):im.putpixel((x,yy),1)
 for x in range(4+(k%2),12):
  y0=11+int(math.sin((x+k)*0.49))
  im.putpixel((x,y0),1)
 rr=[]
 for q in range(4):
  t=next(free);rr.append(t|0x1000);r[g+t*32:g+(t+1)*32]=raw8(im.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)))
 S.pack_into('<8H',r,m+mid*16,*rr,0,0,0,0);r[attr+mid*4:attr+(mid+1)*4]=p[attr+4:attr+8]
# Alter only existing shadow cells. Keep collision/elevation (0x3400 high bits), original attributes and objects.
for i,b in enumerate(a):
 if b&1023==1:
  x,y=i%w,i//w
  if (x+y)%5!=0:a[i]=(b&~1023)|nids[(x*17+y*23+x*y)%len(nids)]
for b,z in zip(old,a):
 if b!=z:
  assert b&1023==1 and b&~1023==z&~1023
  assert p[attr+4:attr+8]==r[attr+(z&1023)*4:attr+(z&1023)*4+4]
S.pack_into('<896H',r,at,*a)
assert r[h:h+28]==p[h:h+28] and r[l:l+28]==p[l:l+28]
allowed=[(pal+34,pal+36),(g,g+0x5000),(m,m+640*16),(attr,attr+640*4),(at,at+1792)]
assert all(any(lo<=i<hi for lo,hi in allowed)for i,(b,z)in enumerate(zip(p,r))if b!=z)
out.mkdir(parents=True,exist_ok=True);(out/'Test_19j.private.gba').write_bytes(r)
(out/'higan-proof.json').write_text(json.dumps({'parent_sha256':sha(p),'target_sha256':sha(r),'map':[34,10],'void_cosmetic_cells':sum(b!=z for b,z in zip(old,a)),'fog_variants':len(nids),'wood_bridge_art':True,'floor_geometry_collision_attributes_events_rosters_unchanged':True},indent=2));print('target',sha(r),'mist tiles',sum(b!=z for b,z in zip(old,a)))
