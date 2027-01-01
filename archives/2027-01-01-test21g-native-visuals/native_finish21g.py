"""Remove unfinished entry graphics from Higan and Voltage. Native carpet
and native factory base behind the pre-existing entrance door overlays.
All original warp high bits, attributes and event data untouched."""
from pathlib import Path
import struct as S,sys,hashlib,importlib.util
from PIL import Image
src,p=[Path(x).read_bytes() for x in sys.argv[1:3]];r=bytearray(p)
sha=lambda b:hashlib.sha256(b).hexdigest()
assert hashlib.sha1(src).hexdigest()=='9245bb00cdea9b963910a3e1d4b9ae1a98c53921'
assert sha(p)=='d9e0f4ee0caeedaf09733b30e48240777971cac34cf675597650089ac9d147c7'
def model(path,key):
 spec=importlib.util.spec_from_file_location(key,Path(__file__).parent.parent/'test19final/source/audit_render.py')
 mod=importlib.util.module_from_spec(spec);saved=sys.argv;sys.argv=['audit_render',path];spec.loader.exec_module(mod);sys.argv=saved;return mod
d=model(sys.argv[1],'donor');c=model(sys.argv[2],'target')
_,palace,_=d.render(5,7);_,factory,_=d.render(45,1)
def indexed(im,cmap):
 out=Image.new('P',im.size);out.putdata([cmap[px] for px in im.convert('RGB').get_flattened_data()]);return out
# Higan: the existing 4-cell solid cyan patch at the entrance was
# placeholder-colored. Use exactly the native ornamental carpet pixels,
# recolored to violet, as a complete left/middle/middle/right assembly.
h,l,w,ht,grid=c.room(10,34);po=c.po;ts=po(l+16);m=po(ts+12);g=po(ts+4);attr=po(ts+20);at=po(l+12)
assert p[ts]==0 and all(p.count(S.pack('<I',i+0x8000000))==1 for i in (ts,m,g,attr,at))
old=list(grid);grid=old[:];used={v&1023 for v in grid}
def refs(mid):return list(S.unpack_from('<8H',p,m+mid*16))
def atr(mid):return p[attr+4*mid:attr+4*(mid+1)]
usedtiles={v&1023 for mid in used for v in refs(mid)}
free=iter(i for i in range(0x61,640) if i not in usedtiles)
freemetas=iter(i for i in range(0x5c,640) if i not in used)
cache={};metas={}
def tile(im):
 z=bytes(im.getpixel((x,y))|(im.getpixel((x+1,y))<<4)for y in range(8)for x in range(0,8,2))
 if z not in cache:
  t=next(free);r[g+t*32:g+(t+1)*32]=z;cache[z]=t
 return cache[z]
cm={(222,98,74):3,(189,82,65):4,(213,197,106):5,(246,238,148):6,(98,57,41):1}
assert [grid[25*w+x]&1023 for x in range(14,18)]==[0xf]*4
assert all(i//w==25 and 14<=i%w<18 for i,v in enumerate(old)if v&1023==0xf)
for x,don in zip(range(14,18),(0x288,0x291,0x291,0x289)):
 if don not in metas:
  mid=next(freemetas);metas[don]=mid;img=indexed(palace(don),cm)
  rr=[tile(img.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)))for q in range(4)]
  S.pack_into('<8H',r,m+mid*16,*rr,*([0]*4));r[attr+4*mid:attr+4*(mid+1)]=atr(0xf)
 i=25*w+x;grid[i]=(grid[i]&~1023)|metas[don]
S.pack_into('<%dH'%len(grid),r,at,*grid)
assert all(a>>10==b>>10 and atr(a&1023)==r[attr+4*(b&1023):attr+4*((b&1023)+1)]for a,b in zip(old,grid))
allowed=[(g,g+640*32),(m,m+640*16),(attr,attr+640*4),(at,at+len(grid)*2)]
print('Higan threshold',metas)
# Voltage: original default entrance on primary tiles had an outdoor grass
# base even though the room is indoors. Copy the native door overlay refs
# exactly to three private secondary metatiles, replace only their base with
# the original factory floor and preserve behavior 0x65 at center.
h,l,w,ht,grid=c.room(3,11);ts=po(l+20);m=po(ts+12);g=po(ts+4);attr=po(ts+20);at=po(l+12);pal=po(ts+8)
assert all(p.count(S.pack('<I',i+0x8000000))==1 for i in (ts,m,g,attr,at,pal))
pri=po(l+16);pm=po(pri+12);pa=po(pri+20)
sz=int.from_bytes(p[g+1:g+4],'little');assert p[g]==16 and sz==0x3000
assert all(p[g+4+i]==0 for i in range(0,sz+sz//8,9))
gfx=bytearray(b''.join(p[g+5+i:g+13+i]for i in range(0,sz+sz//8,9)))
old=list(grid);grid=old[:];protected={0x2c3,0x2d0}
used={v&1023 for v in grid if v&1023>=640}|protected
def refs(mid):return list(S.unpack_from('<8H',p,(pm+mid*16) if mid<640 else(m+(mid-640)*16)))
def atr(mid):return p[(pa+mid*4):(pa+(mid+1)*4)]if mid<640 else p[attr+4*(mid-640):attr+4*(mid-639)]
usedtiles={v&1023 for mid in used for v in refs(mid) if v&1023>=640}
free=iter(i for i in range(640,640+len(gfx)//32)if i not in usedtiles)
freemeta=iter(i for i in range(0x3da,640,-1)if i not in used)
cache={}
def tile(im):
 z=bytes(im.getpixel((x,y))|(im.getpixel((x+1,y))<<4)for y in range(8)for x in range(0,8,2))
 if z not in cache:
  t=next(free);gfx[(t-640)*32:(t-639)*32]=z;cache[z]=t
 return cache[z]
# Native factory plain tile, same slate family as the room floor.
img=indexed(factory(0x282),{(131,148,156):7});base=[(8<<12)|tile(img.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)))for q in range(4)]
for x,mid in zip(range(8,11),(0x238,0x239,0x23a)):
 i=17*w+x;assert grid[i]&1023==mid;new=next(freemeta)
 rr=base+refs(mid)[4:];S.pack_into('<8H',r,m+(new-640)*16,*rr);r[attr+4*(new-640):attr+4*(new-639)]=atr(mid);grid[i]=(grid[i]&~1023)|new
 assert list(S.unpack_from('<8H',r,m+(new-640)*16))[4:]==refs(mid)[4:]
new=b'\x10'+sz.to_bytes(3,'little')+b''.join(b'\0'+gfx[i:i+8]for i in range(0,sz,8));r[g:g+len(new)]=new
S.pack_into('<%dH'%len(grid),r,at,*grid)
for a,b in zip(old,grid):
 assert a>>10==b>>10
 if b&1023<640:assert a==b
 else:assert atr(a&1023)==r[attr+4*((b&1023)-640):attr+4*((b&1023)-639)]
for mid in protected:
 assert r[m+(mid-640)*16:m+(mid-639)*16]==p[m+(mid-640)*16:m+(mid-639)*16]
 for v in refs(mid):
  if v&1023>=640:
   k=(v&1023)-640;assert r[g+4+k*36:g+4+(k+1)*36]==p[g+4+k*36:g+4+(k+1)*36]
allowed.extend([(g,g+len(new)),(m,m+384*16),(attr,attr+384*4),(at,at+len(grid)*2)])
assert all(any(lo<=i<hi for lo,hi in allowed) for i,(a,b) in enumerate(zip(p,r)) if a!=b)
Path(sys.argv[3]).write_bytes(r);print('target',sha(r),'Voltage threshold',[(hex(grid[17*w+x]&1023),hex(old[17*w+x]&1023))for x in range(8,11)])
