"""Test20g: League reception interior finish. Only private visual banks; native map grid unchanged."""
from pathlib import Path
import struct as S,sys,hashlib,json
from PIL import Image,ImageDraw
p=Path(sys.argv[1]).read_bytes();r=bytearray(p)
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(p)=='7046a6ca0984b2f7f5ae9353e4d07246d10796754788b415c76d814d0ab6937a'
u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
h=po(po(0x316758+13*4));l=po(h);w,ht=S.unpack_from('<II',p,l);assert(w,ht)==(25,18)
at=po(l+12);grid=list(S.unpack_from('<450H',p,at));ts=po(l+20);m=po(ts+12);g=po(ts+4);attr=po(ts+20)
sz=int.from_bytes(p[g+1:g+4],'little');assert p[g]==16 and sz==10880
assert all(p[g+4+i]==0 for i in range(0,sz+sz//8,9))
assert all(p.count(S.pack('<I',i+0x8000000))==1 for i in (m,g,attr,ts))
gfx=bytearray(b''.join(p[g+5+i:g+13+i]for i in range(0,sz+sz//8,9)))
def refs(mid):return list(S.unpack_from('<8H',p,m+(mid-640)*16))
def raw8(im):return bytes(im.getpixel((x,y))|(im.getpixel((x+1,y))<<4)for y in range(8)for x in range(0,8,2))
used={v&1023 for v in grid if v&1023>=640}|{0x28e,0x293,0x296}
usedtiles={v&1023 for mid in used for v in refs(mid) if v&1023>=640}
free=iter(i for i in range(640,640+len(gfx)//32)if i not in usedtiles)
cache={}
def tile(im):
 z=raw8(im)
 if z not in cache:
  t=next(free);gfx[(t-640)*32:(t-639)*32]=z;cache[z]=t
 return cache[z]
changed=set()
def paint(mid,im,pi,plane):
 rr=list(S.unpack_from('<8H',r,m+(mid-640)*16))
 for q in range(4):rr[q+plane]=pi<<12|tile(im.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)))
 S.pack_into('<8H',r,m+(mid-640)*16,*rr);changed.add(mid)
# Ashlar marble: 16px slabs, muted blue-gray, subtle corner chips and embossed
# corner diamonds. Replace the exact common floor base under existing props.
def slab(variant):
 im=Image.new('P',(16,16),3);dd=ImageDraw.Draw(im)
 # Octagonal stone and small shared corner inlay, no diagonal scratch repeated.
 dd.polygon([(3,1),(12,1),(14,3),(14,12),(12,14),(3,14),(1,12),(1,3)],fill=5 if variant else 4,outline=2)
 dd.line((3,1,12,1),fill=6);dd.line((1,3,1,12),fill=6)
 dd.line((3,14,12,14),fill=3);dd.line((14,3,14,12),fill=3)
 for x,y in ((0,0),(15,0),(0,15),(15,15)):dd.point((x,y),fill=6)
 if variant:dd.point((9,6),fill=6)
 return im
bases=[refs(0x280)[:4],refs(0x281)[:4]]
for mid in sorted(used):
 rr=refs(mid)
 if rr[:4] in bases:paint(mid,slab(rr[:4]==bases[1]),8,0)
# Deep blue central runner, woven gold chain on both edges consistent with Champion.
runner=Image.new('P',(48,16),8);dd=ImageDraw.Draw(runner)
dd.rectangle((0,0,47,15),fill=15);dd.rectangle((1,0,46,15),fill=14)
dd.rectangle((3,0,44,15),fill=13);dd.rectangle((5,0,42,15),fill=8)
for yy in (0,8):
 for x,dx in ((4,1),(43,-1)):
  dd.point((x,yy+1),fill=14);dd.point((x+dx,yy+2),fill=6);dd.point((x,yy+3),fill=14)
dd.polygon([(24,3),(29,8),(24,13),(19,8)],outline=9);dd.point((24,8),fill=10)
for x,mid in enumerate((0x296,0x297,0x298)):
 paint(mid,runner.crop((x*16,0,x*16+16,16)),10,0)
# Six formerly tiny flat foliage icons become legible potted plants. The
# footprint is the same 16x16 blocked cell; no tree objects or extra collision.
plant=Image.new('P',(16,16),0);pd=ImageDraw.Draw(plant)
pd.ellipse((2,12,13,15),fill=15)
pd.polygon([(4,10),(11,10),(10,15),(5,15)],fill=3,outline=15)
pd.line((5,11,10,11),fill=2)
pd.line((7,6,7,11),fill=10)
pd.ellipse((2,4,8,9),fill=10,outline=15);pd.ellipse((8,3,13,8),fill=10,outline=15)
pd.ellipse((3,1,10,6),fill=9,outline=10);pd.ellipse((6,0,12,5),fill=9,outline=10)
pd.point((6,2),fill=8);pd.point((10,2),fill=8);pd.point((4,5),fill=9)
paint(0x2a9,plant,11,4)
# Informational furniture: signs remain decorative, with readable map-like
# inset. Keep all existing service stations, nurse/shop objects and door art.
for mid in (0x2bd,0x2be,0x2bf):
 sign=Image.new('P',(16,16),0);sd=ImageDraw.Draw(sign)
 sd.ellipse((3,12,12,15),fill=1);sd.rectangle((7,9,8,13),fill=3)
 sd.rectangle((3,3,12,10),fill=2,outline=1);sd.rectangle((4,4,11,9),fill=5)
 sd.line((5,5,7,5,7,8,10,8),fill=9);sd.point((10,5),fill=11)
 sd.line((4,3,11,3),fill=6)
 paint(mid,sign,10,4)
new=b'\x10'+sz.to_bytes(3,'little')+b''.join(b'\0'+gfx[i:i+8]for i in range(0,sz,8))
r[g:g+len(new)]=new
assert r[h:h+28]==p[h:h+28] and r[l:l+28]==p[l:l+28] and r[at:at+900]==p[at:at+900] and r[attr:attr+1536]==p[attr:attr+1536]
allowed=[(g,g+len(new)),(m,m+384*16)]
assert all(any(lo<=i<hi for lo,hi in allowed) for i,(a,b) in enumerate(zip(p,r)) if a!=b)
out=Path(sys.argv[2]);out.write_bytes(r)
out.with_suffix('.json').write_text(json.dumps({'room':'13:0','parent_sha256':sha(p),'target_sha256':sha(r),'changed_metatiles':sorted(changed),'new_tiles':len(cache),'all_grid_and_attributes_unchanged':True},indent=2))
print('target',sha(r),'new tiles',len(cache),'metatiles',len(changed))
