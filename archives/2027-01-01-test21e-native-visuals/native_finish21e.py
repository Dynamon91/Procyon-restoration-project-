"""Voltage: native industrial floor, coherent stage plates and console props.
No audio, flags, switches, gym progression, trainer or geometry changes."""
from pathlib import Path
import struct as S,sys,hashlib,importlib.util
from PIL import Image
src,p=[Path(x).read_bytes() for x in sys.argv[1:3]];r=bytearray(p)
sha=lambda b:hashlib.sha256(b).hexdigest()
assert hashlib.sha1(src).hexdigest()=='9245bb00cdea9b963910a3e1d4b9ae1a98c53921'
assert sha(p)=='92cf48e2f53780bf77cf2b328330c1b3e7a134e2e6dc41ada1f9a32b23bb26f8'
def model(path,key):
 spec=importlib.util.spec_from_file_location(key,Path(__file__).parent.parent/'test19final/source/audit_render.py')
 mod=importlib.util.module_from_spec(spec);saved=sys.argv;sys.argv=['audit_render',path];spec.loader.exec_module(mod);sys.argv=saved;return mod
d=model(sys.argv[1],'donor');c=model(sys.argv[2],'target')
_,facility,_=d.render(95,1);_,factory,_=d.render(45,1)
h,l,w,ht,grid=c.room(3,11);old=list(grid);grid=old[:];po=c.po;at=po(l+12)
ts=po(l+20);m=po(ts+12);g=po(ts+4);attr=po(ts+20);pal=po(ts+8)
assert all(p.count(S.pack('<I',i+0x8000000))==1 for i in (ts,m,g,attr,pal,at))
sz=int.from_bytes(p[g+1:g+4],'little');assert p[g]==16 and sz==0x3000
assert all(p[g+4+i]==0 for i in range(0,sz+sz//8,9))
gfx=bytearray(b''.join(p[g+5+i:g+13+i]for i in range(0,sz+sz//8,9)))
used={v&1023 for v in grid if v&1023>=640}|{0x2c3,0x2d0}
def refs(mid):return list(S.unpack_from('<8H',p,m+(mid-640)*16))
def atr(mid):return p[attr+4*(mid-640):attr+4*(mid-639)]
usedtiles={v&1023 for mid in used for v in refs(mid) if v&1023>=640}
free=iter(i for i in range(640,640+len(gfx)//32)if i not in usedtiles)
free_meta=iter(i for i in range(0x3e0,640,-1) if i not in used)
cache={};meta_cache={}
def tile(im):
 z=bytes(im.getpixel((x,y))|(im.getpixel((x+1,y))<<4)for y in range(8)for x in range(0,8,2))
 if z not in cache:
  t=next(free);gfx[(t-640)*32:(t-639)*32]=z;cache[z]=t
 return cache[z]
def indexed(im,cmap):
 out=Image.new('P',im.size);out.putdata([cmap[px] for px in im.convert('RGB').get_flattened_data()]);return out
def rr(im,pi):
 return [(pi<<12)|tile(im.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)))for q in range(4)]
def replace(mid,img,pi):
 a=refs(mid);S.pack_into('<8H',r,m+(mid-640)*16,*rr(img,pi),*a[4:])
def put(x,y,img,pi):
 i=y*w+x;mid=grid[i]&1023;key=tuple(rr(img,pi))+tuple(refs(mid)[4:])+tuple(atr(mid))
 if key not in meta_cache:
  t=next(free_meta);meta_cache[key]=t;S.pack_into('<8H',r,m+(t-640)*16,*key[:8]);r[attr+4*(t-640):attr+4*(t-639)]=atr(mid)
 grid[i]=(grid[i]&~1023)|meta_cache[key]
# Original embossed steel tread for movement floor. Neutral slate has
# matching palette to the existing hazard strips so edges remain coherent.
tm={(148,164,180):7,(131,148,156):8}
replace(0x280,indexed(factory(0x281),tm),8)
# Main stage: 3- and 4-wide authentic continuous native rivet-fitted plate
# spans, rather than a duplicated 16x16 square at every cell.
panel={(205,197,189):7,(230,222,197):6,(82,82,106):8,(123,123,139):8,(164,156,164):6}
for y,ids in [(4,(0x281,0x282)),(5,(0x289,0x28a))]:
 a,b=[facility(i) for i in ids];center=Image.new('RGBA',(16,16));center.paste(a.crop((8,0,16,16)),(0,0));center.paste(b.crop((0,0,8,16)),(8,0))
 for x0,x1 in ((5,8),(10,14)):
  for x,img in zip(range(x0,x1),[a]+[center]*(x1-x0-2)+[b]):
   assert old[y*w+x]&1023==0x3e5;put(x,y,indexed(img,panel),8)
# Native monitor and keypad on either side of stage, replacing artificially
# drawn generic speaker cabinets; central equalizer still represents Voltage.
cm={(57,57,74):1,(82,82,106):3,(180,189,180):14,(197,189,213):15,
 (255,255,255):11,(230,238,246):11,(106,197,106):10,(156,156,148):15,
 (90,123,197):9,(255,115,74):13,(98,106,123):4,(213,205,172):15,
 (164,156,164):14,(123,123,139):3}
# Cabinet on both sides: native sound-control-style panels, not interactive.
for x in (3,15):
 for y,don in ((4,0x310),(5,0x318)):
  mid=old[y*w+x]&1023;assert mid in (0x3e1,0x3e2,0x3e3,0x3e4);replace(mid,indexed(facility(don),cm),11)
S.pack_into('<%dH'%len(grid),r,at,*grid)
new=b'\x10'+sz.to_bytes(3,'little')+b''.join(b'\0'+gfx[i:i+8]for i in range(0,sz,8));r[g:g+len(new)]=new
for a,b in zip(old,grid):
 assert a>>10==b>>10
 if a&1023<640:assert a==b
 else:assert atr(a&1023)==r[attr+4*((b&1023)-640):attr+4*((b&1023)-639)]
for mid in (0x2c3,0x2d0):
 assert r[m+(mid-640)*16:m+(mid-639)*16]==p[m+(mid-640)*16:m+(mid-639)*16] and r[attr+(mid-640)*4:attr+(mid-639)*4]==atr(mid)
 assert all(r[g+4+((v&1023)-640)*36:g+4+((v&1023)-639)*36]==p[g+4+((v&1023)-640)*36:g+4+((v&1023)-639)*36] for v in refs(mid) if v&1023>=640)
allowed=[(g,g+len(new)),(m,m+384*16),(attr,attr+384*4),(at,at+2*len(grid))]
assert all(any(lo<=i<hi for lo,hi in allowed)for i,(a,b) in enumerate(zip(p,r))if a!=b)
Path(sys.argv[3]).write_bytes(r);print('target',sha(r),'new tiles',len(cache),'changed cells',sum(a!=b for a,b in zip(old,grid)))
