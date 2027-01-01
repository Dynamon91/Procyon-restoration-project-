"""Final native visual pass: continuous panel edges, original Higan wainscot,
staggered plank details and soft native clustered texture within fog.
No geometry, behavior, events, scripts, rosters, audio or savedata edits."""
from pathlib import Path
import struct as S,sys,hashlib,importlib.util,collections
from PIL import Image,ImageChops
src,p=[Path(x).read_bytes() for x in sys.argv[1:3]];r=bytearray(p)
sha=lambda b:hashlib.sha256(b).hexdigest()
assert hashlib.sha1(src).hexdigest()=='9245bb00cdea9b963910a3e1d4b9ae1a98c53921'
assert sha(p)=='67d567f81c7423f81868c8bc0fed6f80bbdd387f45dc1195597679db34c5a69d'
def model(path,key):
 spec=importlib.util.spec_from_file_location(key,Path(__file__).parent.parent/'test19final/source/audit_render.py')
 mod=importlib.util.module_from_spec(spec);saved=sys.argv;sys.argv=['audit_render',path];spec.loader.exec_module(mod);sys.argv=saved;return mod
d=model(sys.argv[1],'donor');c=model(sys.argv[2],'target')
_,facility,_=d.render(95,1);_,wood,_=d.render(1,4);_,mansion,_=d.render(61,1);_,cave,_=d.render(2,1)
def indexed(im,cmap):
 out=Image.new('P',im.size);out.putdata([cmap[px] for px in im.convert('RGB').get_flattened_data()]);return out
# Reassemble native 32-pixel tall panels using the original uninterrupted
# inner strip 0x2a2 instead of joining inside edges of two corner metatiles.
def joined(top):
 left,right=[facility(k).convert('RGB') for k in ((0x281,0x282)if top else(0x289,0x28a))]
 strip=facility(0x2a2).convert('RGB')
 mid=Image.new('RGB',(16,16));mid.paste(strip.crop((0,0,16,8)),(0,0)) if top else mid.paste(strip.crop((0,8,16,16)),(0,8))
 # Exact center material, no invented lines and no rivets at an interior join.
 if top:mid.paste(strip.crop((0,4,16,12)),(0,8))
 else:mid.paste(strip.crop((0,4,16,12)),(0,0))
 # Remove tiny notches facing a nonexistent internal corner using same
 # source interior pixels. Keep four outer-corner rivets and outer trim.
 y0=14 if top else 0
 left.paste(strip.crop((0,6,2,8)),(14,y0))
 right.paste(strip.crop((0,6,2,8)),(0,y0))
 return left,mid,right
allowed=[]
for group,n,metaids,pi,cmap,protected in [
 (1,76,((0x2c1,0x2c2,0x2c3),(0x2c5,0x2c6,0x2c7)),10,
 {(205,197,189):13,(230,222,197):14,(82,82,106):3,(123,123,139):15,(164,156,164):14},{0x28e,0x293,0x296}),
 (11,3,((0x3e0,0x3df,0x3de),(0x3dd,0x3dc,0x3db)),8,
 {(205,197,189):7,(230,222,197):6,(82,82,106):8,(123,123,139):8,(164,156,164):6},{0x2c3,0x2d0})]:
 h,l,w,ht,grid=c.room(n,group);po=c.po;ts=po(l+20);m=po(ts+12);g=po(ts+4);attr=po(ts+20);pal=po(ts+8)
 assert all(p.count(S.pack('<I',i+0x8000000))==1 for i in (ts,m,g,pal))
 sz=int.from_bytes(p[g+1:g+4],'little');assert p[g]==16 and sz in (10880,0x3000)
 assert all(p[g+4+i]==0 for i in range(0,sz+sz//8,9))
 gfx=bytearray(b''.join(p[g+5+i:g+13+i]for i in range(0,sz+sz//8,9)))
 used={v&1023 for v in grid if v&1023>=640}|protected
 def refs(mid):return list(S.unpack_from('<8H',p,m+(mid-640)*16))
 usedtiles={v&1023 for mid in used for v in refs(mid) if v&1023>=640}
 free=iter(i for i in range(640,640+len(gfx)//32)if i not in usedtiles)
 cache={}
 def tile(im):
  z=bytes(im.getpixel((x,y))|(im.getpixel((x+1,y))<<4)for y in range(8)for x in range(0,8,2))
  if z not in cache:
   t=next(free);gfx[(t-640)*32:(t-639)*32]=z;cache[z]=t
  return cache[z]
 for top,ids in zip((True,False),metaids):
  for mid,img in zip(ids,joined(top)):
   assert mid in used and mid not in protected and refs(mid)[4:]==[0]*4
   img=indexed(img,cmap)
   rr=[(pi<<12)|tile(img.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)))for q in range(4)]
   S.pack_into('<8H',r,m+(mid-640)*16,*rr,*([0]*4))
 new=b'\x10'+sz.to_bytes(3,'little')+b''.join(b'\0'+gfx[i:i+8]for i in range(0,sz,8));r[g:g+len(new)]=new
 assert r[attr:attr+1536]==p[attr:attr+1536] and r[l:l+28]==p[l:l+28] and r[h:h+28]==p[h:h+28]
 for mid in protected:
  assert r[m+(mid-640)*16:m+(mid-639)*16]==p[m+(mid-640)*16:m+(mid-639)*16]
  for v in refs(mid):
   if v&1023>=640:
    k=(v&1023)-640;assert r[g+4+k*36:g+4+(k+1)*36]==p[g+4+k*36:g+4+(k+1)*36]
 allowed.extend([(g,g+len(new)),(m,m+384*16)])
 print('panel',group,n,'new tiles',len(cache))
# Higan native wood wainscot + subdued plank grain.
h,l,w,ht,grid=c.room(10,34);po=c.po;ts=po(l+16);m=po(ts+12);g=po(ts+4);attr=po(ts+20);pal=po(ts+8)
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
def plane(mid,pi):
 im=Image.new('P',(16,16));rr=refs(mid);assert rr[4:]==[0]*4
 for q,v in enumerate(rr[:4]):
  assert v>>12==pi and v&1023<640
  t=v&1023;raw=p[g+t*32:g+(t+1)*32];z=Image.new('P',(8,8));z.putdata([x for b in raw for x in (b&15,b>>4)])
  if v&0x400:z=z.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
  if v&0x800:z=z.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
  im.paste(z,(q%2*8,q//2*8))
 return im
def replace(mid,img,pi=0):
 rr=[(pi<<12)|tile(img.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)))for q in range(4)]
 S.pack_into('<8H',r,m+mid*16,*rr,*([0]*4))
# Native carved wood panels in the lower wall frame while ornamental rope,
# shoji paper and floor edge stay intact. Retain all vertical frame pieces.
base=indexed(mansion(0x2b2),{(82,82,106):7,(139,82,57):7,(164,98,74):8,(222,148,123):9,(255,238,189):10})
for mid,xlo,xhi in ((0x50,3,16),(0x51,0,13)):
 im=plane(mid,0)
 im.paste(base.crop((xlo,4,xhi,15)),(xlo,0))
 replace(mid,im)
# Two native planks from the room 4:1 floor. Use broad boards created by
# extending the original flat grain and keeping one native join per board,
# alternating knot positions without drawing fake grain lines.
nail=indexed(wood(0x9b),{(197,180,74):9,(164,148,49):8,(131,115,16):7})
plain=indexed(wood(0xa3),{(164,148,49):9,(131,115,16):8})
for mid in (0x5a,0x5b):
 im=Image.new('P',(16,16))
 # True native flat rows from 0xa3; original detailed seam from 0x09b,
 # shifted horizontally only at the join so not all nail pairs repeat.
 for y in range(16):
  seam=(y%8==7)
  srcrow=nail.crop((0,3,16,4)) if seam and (mid+y//8)%2==0 else plain.crop((0,3 if seam else 0,16,4 if seam else 1))
  if seam:srcrow=ImageChops.offset(srcrow,3 if mid==0x5b else 0,0)
  im.paste(srcrow,(0,y))
 replace(mid,im)
# Preserve the existing wave shape (not actual source art) but remove the
# synthetic diagonal hatching within bright fog. Use exact native clustered
# surface detail 1:2 cave 281/282/288/289 as a low-contrast mask at existing
# highlight positions only; blend no new color and do not change edge lips.
void={0x18,0x1c,0x1d,0x1e,0x21,0x23,0x24,0x25,0x26,0x29,0x2a,0x2d,0x2e,0x2f,0x35,0x38}
for i,mid in enumerate(sorted(void)):
 im=plane(mid,1);grain=cave((0x281,0x282,0x288,0x289)[i%4]).convert('RGB')
 if i%2:grain=grain.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
 if i%3==0:grain=grain.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
 for y in range(16):
  for x in range(16):
   v=im.getpixel((x,y))
   if v in (4,5):im.putpixel((x,y),4 if grain.getpixel((x,y)) in ((123,106,106),(131,123,123)) else 5)
 replace(mid,im,1)
assert r[attr:attr+2560]==p[attr:attr+2560] and r[l:l+28]==p[l:l+28] and r[h:h+28]==p[h:h+28]
allowed.extend([(g,g+640*32),(m,m+640*16)])
assert all(any(lo<=i<hi for lo,hi in allowed) for i,(a,b) in enumerate(zip(p,r)) if a!=b)
Path(sys.argv[3]).write_bytes(r);print('target',sha(r),'Higan new tiles',len(cache))
