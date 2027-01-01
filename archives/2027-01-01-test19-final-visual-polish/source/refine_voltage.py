"""Kamukamu Voltage stage: private native factory tileset variant, cosmetic flooring and electrical stage inlays only."""
from pathlib import Path
import struct as S,sys,hashlib,json
from PIL import Image,ImageDraw
source=Path(sys.argv[1]).read_bytes();p=Path(sys.argv[2]).read_bytes();out=Path(sys.argv[3])
sha=lambda b:hashlib.sha256(b).hexdigest();assert hashlib.sha1(source).hexdigest()=='9245bb00cdea9b963910a3e1d4b9ae1a98c53921'
assert sha(p)=='079479009fe5c8ffa54a0bb28a0fec17b160578b818400e16e8421e977bd952d'
r=bytearray(p);u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
h=po(po(0x316758+11*4)+3*4);l=po(h);w,ht=S.unpack_from('<II',p,l);at=po(l+12);assert(w,ht)==(19,19)
a=list(S.unpack_from('<361H',p,at));old=a[:]
ts=po(l+20);m=po(ts+12);attr=po(ts+20);pal=po(ts+8);g=po(ts+4);assert ts==0x298f94 and p[ts]==1
def lz(o):
 n=int.from_bytes(p[o+1:o+4],'little');i=o+4;b=bytearray()
 while len(b)<n:
  f=p[i];i+=1
  for k in range(8):
   if len(b)>=n:break
   if f&(128>>k):
    aa,bb=p[i:i+2];i+=2;d=((aa&15)<<8|bb)+1
    for _ in range((aa>>4)+3):b.append(b[-d])
   else:b.append(p[i]);i+=1
 return b[:n]
gfx=lz(g);assert len(gfx)==0x3000
meta=bytearray(p[m:m+384*16]);attrs=bytearray(p[attr:attr+384*4]);palette=bytearray(p[pal:pal+416])
def refs(mid):return list(S.unpack_from('<8H',p,m+(mid-640)*16))
def color(rgb):return (rgb[0]>>3)|((rgb[1]>>3)<<5)|((rgb[2]>>3)<<10)
# Replace only the private map's three green factory floor colors with a concert-stage slate/violet palette.
for i,clr in ((6,(132,148,174)),(7,(78,90,116)),(8,(53,63,88))):
 S.pack_into('<H',palette,8*32+i*2,color(clr))
usedmid={v&1023 for v in a if v&1023>=640}|{0x2c3,0x2d0}
usedgfx={v&1023 for mid in usedmid for v in refs(mid)if v&1023>=640}
free=iter(i for i in range(0x3c0,0x400)if i not in usedgfx);newids=iter(i for i in range(0x3c0,0x400)if i not in usedmid);cache={}
def raw8(im):return bytes(im.getpixel((x,y))|(im.getpixel((x+1,y))<<4)for y in range(8)for x in range(0,8,2))
def tile(im):
 z=raw8(im)
 if z in cache:return cache[z]
 t=next(free);gfx[(t-640)*32:(t-639)*32]=z;cache[z]=t;return t
def add(mid,src,im):
 rr=refs(src)
 for q in range(4):rr[q]=0x8000|tile(im.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)))
 S.pack_into('<8H',meta,(mid-640)*16,*rr)
 attrs[(mid-640)*4:(mid-639)*4]=p[attr+(src-640)*4:attr+(src-639)*4]
# Flat factory floor becomes a restrained tiled stage surface.
floor=Image.new('P',(16,16),7);d=ImageDraw.Draw(floor);d.line((0,0,15,0),fill=8);d.line((0,0,0,15),fill=8);d.line((1,1,15,1),fill=6);d.point((13,13),fill=8)
add(0x280,0x280,floor)
# Main stage: two-by-two golden lightning inlay, no change to battle position.
bolt=Image.new('P',(32,32),7);d=ImageDraw.Draw(bolt)
d.rectangle((0,0,31,31),fill=8);d.rectangle((1,1,30,30),outline=6);d.polygon([(18,3),(8,17),(15,17),(12,29),(25,13),(18,13)],fill=9,outline=8);d.line((18,3,9,16,16,16,13,28),fill=15)
for dy in range(2):
 for dx in range(2):
  x=8+dx;y=4+dy;v=a[y*w+x];assert v&1023==0x282
  mid=next(newids);add(mid,0x282,bolt.crop((dx*16,dy*16,dx*16+16,dy*16+16)));a[y*w+x]=(v&~1023)|mid
# Practice floor symbols below the existing trainer stations, not switch tiles.
for x in (4,14):
 y=14;v=a[y*w+x];assert (v&1023)==0x280
 im=floor.copy();d=ImageDraw.Draw(im);d.polygon([(9,3),(4,9),(8,9),(7,13),(12,6),(8,6)],fill=9,outline=8)
 mid=next(newids);add(mid,0x280,im);a[y*w+x]=(v&~1023)|mid
# Guarded private allocations available in both pristine and exact candidate.
lo,hi=0xbc5b94,0xbcb954
assert p[lo:hi]==source[lo:hi]==b'\xff'*(hi-lo)
assert not any(0x8000000+lo<=v<0x8000000+hi for v, in S.iter_unpack('<I',p))
cursor=lo
def alloc(b):
 global cursor
 start=(cursor+3)&~3;cursor=start+len(b);assert cursor<=hi;r[start:cursor]=b;return start+0x8000000
newg=b'\x10'+len(gfx).to_bytes(3,'little')+b''.join(b'\0'+gfx[i:i+8]for i in range(0,len(gfx),8))
nsec=bytearray(p[ts:ts+24]);S.pack_into('<IIII',nsec,4,alloc(newg),alloc(palette),alloc(meta),u(ts+16));S.pack_into('<I',nsec,20,alloc(attrs));tsp=alloc(nsec)
nl=bytearray(p[l:l+28]);S.pack_into('<I',nl,12,alloc(S.pack('<361H',*a)));S.pack_into('<I',nl,20,tsp);lp=alloc(nl)
lid=S.unpack_from('<H',p,h+18)[0];lt=0x312c38+4*lid;assert u(lt)==l+0x8000000
S.pack_into('<I',r,h,lp);S.pack_into('<I',r,lt,lp)
for v,z in zip(old,a):
 if v!=z:
  assert (v&~1023)==(z&~1023)
  assert attrs[((z&1023)-640)*4:((z&1023)-640)*4+4]==p[attr+((v&1023)-640)*4:attr+((v&1023)-640)*4+4]
for mid in (0x2c3,0x2d0):
 assert meta[(mid-640)*16:(mid-639)*16]==p[m+(mid-640)*16:m+(mid-639)*16] and attrs[(mid-640)*4:(mid-639)*4]==p[attr+(mid-640)*4:attr+(mid-639)*4]
assert r[h+4:h+28]==p[h+4:h+28]
allowed=[(lo,cursor),(h,h+4),(lt,lt+4)]
assert all(any(lo0<=i<hi0 for lo0,hi0 in allowed)for i,(v,z)in enumerate(zip(p,r))if v!=z)
out.mkdir(parents=True,exist_ok=True);(out/'Test_19l.private.gba').write_bytes(r)
(out/'voltage-proof.json').write_text(json.dumps({'parent_sha256':sha(p),'target_sha256':sha(r),'map':[11,3],'new_tiles':len(cache),'changed_cosmetic_cells':sum(v!=z for v,z in zip(old,a)),'private_factory_tileset':True,'native_switch_metatiles_preserved':True,'collision_attributes_layout_events_rosters_preserved':True},indent=2));print('target',sha(r),'bytes',cursor-lo)
