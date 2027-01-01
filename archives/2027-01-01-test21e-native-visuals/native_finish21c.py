"""Laboratory: coherent full-size native panels and restrained industrial flooring.
Original 1:95 plate corners and 1:45 tread. Geometry and behavior untouched."""
from pathlib import Path
import struct as S,sys,hashlib,importlib.util,json
from PIL import Image
src,p=[Path(x).read_bytes() for x in sys.argv[1:3]];r=bytearray(p)
sha=lambda b:hashlib.sha256(b).hexdigest()
assert hashlib.sha1(src).hexdigest()=='9245bb00cdea9b963910a3e1d4b9ae1a98c53921'
assert sha(p)=='8d04ad090c46ebe6546e678d2f516372962c1c4f4d6bd34577b0bd98d9830780'
def model(path,key):
 spec=importlib.util.spec_from_file_location(key,Path(__file__).parent.parent/'test19final/source/audit_render.py')
 mod=importlib.util.module_from_spec(spec);saved=sys.argv;sys.argv=['audit_render',path];spec.loader.exec_module(mod);sys.argv=saved;return mod
d=model(sys.argv[1],'donor');c=model(sys.argv[2],'target')
_,facility,_=d.render(95,1);_,factory,_=d.render(45,1)
h,l,w,ht,grid=c.room(76);old=list(grid);grid=old[:];po=c.po
ts=po(l+20);m=po(ts+12);g=po(ts+4);attr=po(ts+20);pal=po(ts+8)
assert all(p.count(S.pack('<I',i+0x8000000))==1 for i in (ts,m,g,pal))
sz=int.from_bytes(p[g+1:g+4],'little');assert p[g]==16 and sz==10880
assert all(p[g+4+i]==0 for i in range(0,sz+sz//8,9))
gfx=bytearray(b''.join(p[g+5+i:g+13+i]for i in range(0,sz+sz//8,9)))
used={v&1023 for v in grid if v&1023>=640}|{0x28e,0x293,0x296}
def refs(mid):return list(S.unpack_from('<8H',p,m+(mid-640)*16))
def atr(mid):return p[attr+4*(mid-640):attr+4*(mid-639)]
usedtiles={v&1023 for mid in used for v in refs(mid) if v&1023>=640}
free=iter(i for i in range(640,640+len(gfx)//32)if i not in usedtiles)
free_meta=iter(i for i in range(0x2c0,0x2f4) if i not in used and atr(i)==bytes.fromhex('00000020'))
cache={};meta_cache={}
def tile(im):
 z=bytes(im.getpixel((x,y))|(im.getpixel((x+1,y))<<4)for y in range(8)for x in range(0,8,2))
 if z not in cache:
  t=next(free);gfx[(t-640)*32:(t-639)*32]=z;cache[z]=t
 return cache[z]
def indexed(im,cmap):
 out=Image.new('P',im.size);out.putdata([cmap[px] for px in im.convert('RGB').get_flattened_data()]);return out
# subdued native trim: same material with subtle readable edge and native rivets
panel={(205,197,189):13,(230,222,197):14,(82,82,106):3,(123,123,139):15,(164,156,164):14}
tread={(148,164,180):14,(131,148,156):15,(131,131,139):3}
def put(x,y,img):
 i=y*w+x;mid=grid[i]&1023;assert atr(mid)==bytes.fromhex('00000020')
 rr=tuple((10<<12)|tile(img.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)))for q in range(4))
 if rr not in meta_cache:
  t=next(free_meta);meta_cache[rr]=t;S.pack_into('<8H',r,m+(t-640)*16,*rr,*([0]*4))
 grid[i]=(grid[i]&~1023)|meta_cache[rr]
# Plate corners remain as published, not as tiny repeated scaled boxes.
tops=[facility(0x281),facility(0x282)];bottoms=[facility(0x289),facility(0x28a)]
def row(parts):
 mid=Image.new('RGBA',(16,16));mid.paste(parts[0].crop((8,0,16,16)),(0,0));mid.paste(parts[1].crop((0,0,8,16)),(8,0));return [parts[0],mid,parts[1]]
for y in range(3,9):
 for x in (4,8):put(x,y,indexed(factory(0x281 if y%2 else 0x282),tread))
 for x,img in zip(range(5,8),row(tops if y%2 else bottoms)):
  put(x,y,indexed(img,panel))
# preserve consoles, vats, wall pipes, side plinths and bottom grating
new=b'\x10'+sz.to_bytes(3,'little')+b''.join(b'\0'+gfx[i:i+8]for i in range(0,sz,8));r[g:g+len(new)]=new
# Original grid has an inactive-layout alias. Private active layout is referenced
# only by its native header and native layout lookup; use verified blank storage.
assert p.count(S.pack('<I',l+0x8000000))==2 and po(h)==l
lo,hi=0x9ce000,0x9ce200;assert p[lo:hi]==src[lo:hi]==b'\xff'*(hi-lo)
assert not any(lo+0x8000000<=v<hi+0x8000000 for v, in S.iter_unpack('<I',p))
assert lo+len(grid)*2<=hi
S.pack_into('<%dH'%len(grid),r,lo,*grid);S.pack_into('<I',r,l+12,lo+0x8000000)
assert all(a>>10==b>>10 and atr(a&1023)==atr(b&1023) for a,b in zip(old,grid))
allowed=[(g,g+len(new)),(m,m+384*16),(lo,lo+len(grid)*2),(l+12,l+16)]
assert all(any(lo<=i<hi for lo,hi in allowed)for i,(a,b) in enumerate(zip(p,r))if a!=b)
out=Path(sys.argv[3]);out.write_bytes(r)
print('target',sha(r),'changed',sum(a!=b for a,b in zip(old,grid)),'cells; new meta',len(meta_cache),'tiles',len(cache))
