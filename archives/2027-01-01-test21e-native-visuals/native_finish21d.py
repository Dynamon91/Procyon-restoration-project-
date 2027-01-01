"""Higan: original irregular mansion stone and authentic plank donor textures.
Maintain native bridge orientation and all pre-existing edge lips and events."""
from pathlib import Path
import struct as S,sys,hashlib,importlib.util,collections
from PIL import Image
src,p=[Path(x).read_bytes() for x in sys.argv[1:3]];r=bytearray(p)
sha=lambda b:hashlib.sha256(b).hexdigest()
assert hashlib.sha1(src).hexdigest()=='9245bb00cdea9b963910a3e1d4b9ae1a98c53921'
assert sha(p)=='92339678fd9f815884baf78cebe728173d9de6b697da24048288b732c9264bb5'
def model(path,key):
 spec=importlib.util.spec_from_file_location(key,Path(__file__).parent.parent/'test19final/source/audit_render.py')
 mod=importlib.util.module_from_spec(spec);saved=sys.argv;sys.argv=['audit_render',path];spec.loader.exec_module(mod);sys.argv=saved;return mod
d=model(sys.argv[1],'donor');c=model(sys.argv[2],'target')
_,mansion,_=d.render(61,1);_,wood,_=d.render(1,4)
h,l,w,ht,grid=c.room(10,34);po=c.po
ts=po(l+16);m=po(ts+12);g=po(ts+4);attr=po(ts+20);pal=po(ts+8)
assert p[ts]==0 and all(p.count(S.pack('<I',i+0x8000000))==1 for i in (ts,m,g,attr))
def refs(mid):return list(S.unpack_from('<8H',p,m+mid*16))
used={v&1023 for v in grid};usedtiles={v&1023 for mid in used for v in refs(mid)}
free=iter(i for i in range(0x61,640)if i not in usedtiles)
cache={}
def tile(im):
 z=bytes(im.getpixel((x,y))|(im.getpixel((x+1,y))<<4)for y in range(8)for x in range(0,8,2))
 if z not in cache:
  t=next(free);r[g+t*32:g+(t+1)*32]=z;cache[z]=t
 return cache[z]
def indexed(im,cmap):
 out=Image.new('P',im.size);out.putdata([cmap[px] for px in im.convert('RGB').get_flattened_data()]);return out
def plane(mid):
 im=Image.new('P',(16,16));rr=refs(mid);assert rr[4:]==[0]*4
 for q,v in enumerate(rr[:4]):
  assert v>>12==0 and v&1023<640
  t=v&1023;raw=p[g+t*32:g+(t+1)*32];z=Image.new('P',(8,8));z.putdata([x for b in raw for x in (b&15,b>>4)])
  if v&0x400:z=z.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
  if v&0x800:z=z.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
  im.paste(z,(q%2*8,q//2*8))
 return im
def replace(mid,img):
 rr=[tile(img.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)))for q in range(4)]
 S.pack_into('<8H',r,m+mid*16,*rr,*([0]*4))
edges={0x19:'W',0x1a:'',0x1b:'E',0x1f:'W',0x20:'',0x28:'E',0x2b:'N',0x2c:'EN',0x30:'WS',0x33:'ES',0x34:'N',0x3e:'WN',0x42:'S',0x43:'S',0x44:'ES',0x45:'WS'}
void={0x18,0x1c,0x1d,0x1e,0x21,0x23,0x24,0x25,0x26,0x29,0x2a,0x2d,0x2e,0x2f,0x35,0x38}
for i,v in enumerate(grid):
 mid=v&1023
 if mid not in edges:continue
 x,y=i%w,i//w
 e=''.join(k for dx,dy,k in [(1,0,'E'),(-1,0,'W'),(0,1,'S'),(0,-1,'N')]if 0<=x+dx<w and 0<=y+dy<ht and grid[(y+dy)*w+x+dx]&1023 in void)
 assert e==edges[mid],(mid,e)
# Native mansion stones share interlocking grout lines. Two exact donor
# variants adapted to cool muted purple. Preserve old platform lips.
cm1={(255,238,189):4,(222,205,156):4,(189,164,115):3,(156,131,90):3}
cm2={(222,205,156):4,(189,164,115):4,(156,131,90):3,(139,115,49):3}
for mid,e in edges.items():
 alt=mid in {0x1a,0x1f,0x28,0x30,0x33,0x34,0x42,0x45}
 img=indexed(mansion(0x285 if alt else 0x284),cm2 if alt else cm1);old=plane(mid)
 for y in range(16):
  for x in range(16):
   if ('W'in e and x<3)or('E'in e and x>=13)or('N'in e and y<3)or('S'in e and y>=13):img.putpixel((x,y),old.getpixel((x,y)))
 replace(mid,img)
# Authentic wood floor from native 4:1. Alternate original plank variants
# on stage; transverse boards on bridges retain the preexisting edge rails.
woodmap={(197,180,74):9,(164,148,49):8,(131,115,16):7}
stage=indexed(wood(0x09b),woodmap)
replace(0x5a,stage)
replace(0x5b,stage.transpose(Image.Transpose.FLIP_LEFT_RIGHT))
for mid in (0x31,0x32,0x36,0x37,0x39,0x3a,0x3b,0x3c,0x3d,0x3f,0x40,0x41):
 old=plane(mid);vertical=mid>=0x3b
 img=stage.transpose(Image.Transpose.ROTATE_90) if vertical else stage.copy()
 if mid%2:img=img.transpose(Image.Transpose.FLIP_TOP_BOTTOM if vertical else Image.Transpose.FLIP_LEFT_RIGHT)
 # keep 2-pixel edge trim (including dark rails) on each side of the span
 for y in range(16):
  for x in range(16):
   if (vertical and (y<2 or y>=13))or(not vertical and(x<2 or x>=13)):img.putpixel((x,y),old.getpixel((x,y)))
 replace(mid,img)
assert r[attr:attr+2560]==p[attr:attr+2560] and r[h:h+28]==p[h:h+28] and r[l:l+28]==p[l:l+28]
allowed=[(g,g+640*32),(m,m+640*16)]
assert all(any(lo<=i<hi for lo,hi in allowed)for i,(a,b) in enumerate(zip(p,r))if a!=b)
Path(sys.argv[3]).write_bytes(r);print('target',sha(r),'new tiles',len(cache))
