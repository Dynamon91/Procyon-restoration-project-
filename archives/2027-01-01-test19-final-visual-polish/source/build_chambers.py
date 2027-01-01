"""Refine four League chamber tilesets in place, private clones only.
Native geometry, map grids and attributes bytewise. No new events or gameplay changes.
"""
from pathlib import Path
import struct as S,sys,hashlib,json
from PIL import Image,ImageDraw
p=Path(sys.argv[1]).read_bytes();out=Path(sys.argv[2]);sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(p)=='274b3ac735423eb97477d0a6fedca97a649e019b6af7443d435d92d6b22193c1'
r=bytearray(p);u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
def mapinfo(n):
 h=po(po(0x316758+4)+n*4);l=po(h);w,ht=S.unpack_from('<II',p,l);a=list(S.unpack_from('<%dH'%(w*ht),p,po(l+12)));return h,l,w,ht,a
def raw8(im):return bytes(im.getpixel((x,y))|(im.getpixel((x+1,y))<<4)for y in range(8)for x in range(0,8,2))
def toptrim(n):
 im=Image.new('P',(16,16));d=ImageDraw.Draw(im)
 if n==75:
  d.rectangle((0,0,15,15),fill=7);d.rectangle((0,2,15,11),fill=6);d.line((0,2,15,2),fill=4);d.line((0,10,15,10),fill=2)
  d.rectangle((0,11,15,14),fill=5);d.line((0,11,15,11),fill=8);d.line((0,15,15,15),fill=10)
  d.line((0,4,15,4),fill=3);d.line((3,6,11,6),fill=3);d.line((8,8,15,8),fill=2)
 elif n==76:
  d.rectangle((0,0,15,15),fill=7);d.rectangle((0,2,15,11),fill=5);d.line((0,2,15,2),fill=4)
  d.rectangle((0,5,15,8),fill=1);d.line((0,5,15,5),fill=9);d.line((0,8,15,8),fill=10)
  d.rectangle((6,3,9,10),fill=6);d.line((6,3,6,10),fill=4);d.line((0,12,15,12),fill=2);d.line((0,15,15,15),fill=1)
 elif n==77:
  d.rectangle((0,0,15,15),fill=7);d.rectangle((0,2,15,6),fill=5);d.line((0,2,15,2),fill=4)
  d.rectangle((0,7,15,12),fill=2);d.line((0,7,15,7),fill=6)
  for x in (2,13):d.rectangle((x,4,x+1,5),fill=1);d.point((x,4),fill=12)
  d.line((0,13,15,13),fill=4);d.line((0,15,15,15),fill=1)
 else:
  d.rectangle((0,0,15,15),fill=10);d.rectangle((0,2,15,12),fill=6);d.line((0,2,15,2),fill=5)
  for y in (3,8):
   d.line((0,y,15,y),fill=7);d.line((4 if y==3 else 12,y,4 if y==3 else 12,y+4),fill=7)
  d.rectangle((0,13,15,14),fill=2);d.line((0,13,15,13),fill=9);d.line((0,15,15,15),fill=1)
 return im
def threshold(n):
 im=Image.new('P',(16,16));d=ImageDraw.Draw(im)
 if n==75:
  d.rectangle((0,0,15,15),fill=5);d.rectangle((0,2,15,12),fill=9);d.line((0,2,15,2),fill=8);d.line((0,12,15,12),fill=6)
  d.line((0,7,15,7),fill=6);d.line((7,3,7,6),fill=5);d.line((0,8,0,11),fill=5);d.point((11,5),fill=4);d.point((3,10),fill=4)
  d.line((0,15,15,15),fill=2)
 elif n==76:
  d.rectangle((0,0,15,15),fill=6);d.rectangle((0,2,15,13),fill=5);d.line((0,2,15,2),fill=4)
  d.rectangle((2,5,13,10),fill=1);d.line((2,5,13,5),fill=2)
  for x in (4,7,10):d.line((x,6,x,9),fill=9)
  d.point((2,3),fill=15);d.point((13,12),fill=15);d.line((0,14,15,14),fill=2)
 elif n==77:
  d.rectangle((0,0,15,15),fill=7);d.rectangle((0,2,15,13),fill=6);d.line((0,2,15,2),fill=4)
  for x in range(-4,16,8):
   d.polygon([(x,5),(x+3,5),(x+9,10),(x+6,10)],fill=9);d.line((x,5,x+6,10),fill=3)
  d.line((0,12,15,12),fill=2);d.line((0,15,15,15),fill=1)
 else:
  d.rectangle((0,0,15,15),fill=7);d.rectangle((0,2,15,13),fill=6);d.line((0,2,15,2),fill=5);d.line((0,13,15,13),fill=10)
  d.line((0,7,15,7),fill=10);d.line((6,3,6,6),fill=7);d.line((11,8,11,12),fill=7)
  d.point((2,4),fill=9);d.point((13,10),fill=5)
 return im
def upperwall(n,variant):
 im=Image.new('P',(16,16));d=ImageDraw.Draw(im)
 if n==75:
  d.rectangle((0,0,15,15),fill=6);d.rectangle((1,1,14,14),fill=9);d.rectangle((2,2,13,13),fill=4)
  d.line((7,2,7,13),fill=5);d.line((2,7,13,7),fill=5);d.line((0,0,15,0),fill=8);d.line((0,15,15,15),fill=7)
  if variant:d.line((2,12,13,12),fill=9)
 elif n==76:
  d.rectangle((0,0,15,15),fill=7);d.rectangle((1,1,14,14),fill=6);d.line((1,1,14,1),fill=5)
  d.line((0,4,15,4),fill=10,width=3);d.line((0,3,15,3),fill=9)
  d.line((0,11,15,11),fill=11,width=3);d.line((0,10,15,10),fill=5)
  if variant:d.rectangle((6,1,9,13),fill=2);d.line((6,2,6,12),fill=4)
  else:d.rectangle((4,7,11,9),fill=1);d.point((5,8),fill=13);d.point((7,8),fill=8);d.point((9,8),fill=14)
 elif n==77:
  d.rectangle((0,0,15,15),fill=7);d.rectangle((1,1,14,14),fill=6);d.line((1,1,14,1),fill=4)
  for x,y in [(2,2),(13,2),(2,13),(13,13)]:d.point((x,y),fill=12);d.point((x+1,y),fill=1)
  if variant:
   d.rectangle((6,2,9,13),fill=1)
   for y in (3,7,11):d.ellipse((6,y,9,y+3),outline=5)
  else:
   d.ellipse((4,4,11,11),fill=2,outline=1);d.ellipse((6,6,9,9),fill=7,outline=4)
 else:
  d.rectangle((0,0,15,15),fill=6);d.line((0,0,15,0),fill=9)
  for y in (1,7,13):
   d.line((0,y,15,y),fill=7);d.line((((4 if variant else 11)+(y//6)*5)%16,y,((4 if variant else 11)+(y//6)*5)%16,min(15,y+5)),fill=7)
   d.line((0,min(y+1,15),15,min(y+1,15)),fill=5)
  if variant:d.rectangle((5,2,10,11),fill=10);d.polygon([(8,3),(10,7),(8,9),(6,7)],fill=9)
 return im
def footer(n,im):
 # Retain ceremonial cords, indicators, lamps and all original object contours.
 # Add thin lower border where the old panel was flat; no new visible block on walkable paths.
 d=ImageDraw.Draw(im)
 if n==75:d.line((0,0,15,0),fill=5);d.line((0,15,15,15),fill=7)
 elif n==76:d.line((0,0,15,0),fill=9);d.line((0,15,15,15),fill=1)
 elif n==77:d.line((0,0,15,0),fill=4);d.line((0,15,15,15),fill=1)
 else:d.line((0,0,15,0),fill=5);d.line((0,15,15,15),fill=10)
 return im
proof=[];allowed=[]
for n in (75,76,77,78):
 h,l,w,ht,a=mapinfo(n);ts=po(l+20);m=po(ts+12);g=po(ts+4);attr=po(ts+20);sz=int.from_bytes(p[g+1:g+4],'little');assert p[g]==16 and sz==10880
 assert all(p[g+4+i]==0 for i in range(0,sz+sz//8,9))
 gfx=bytearray(b''.join(p[g+5+i:g+13+i]for i in range(0,sz+sz//8,9)));assert len(gfx)==sz
 def refs(mid):return list(S.unpack_from('<8H',p,m+(mid-640)*16))
 def img8(v):
  idx=(v&1023)-640;assert 0<=idx<len(gfx)//32
  b=gfx[idx*32:(idx+1)*32];im=Image.new('P',(8,8));im.putdata([i for byte in b for i in (byte&15,byte>>4)])
  if v&0x400:im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
  if v&0x800:im=im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
  return im
 def plane(mid,off):
  im=Image.new('P',(16,16));rr=refs(mid)[off:off+4]
  for q,v in enumerate(rr):im.paste(img8(v),(q%2*8,q//2*8))
  return im
 mids={v&1023 for v in a if v&1023>=640}|{0x28e,0x293,0x296}
 used={v&1023 for mid in mids for v in refs(mid) if v&1023>=640}
 free=iter(i for i in range(640,640+len(gfx)//32)if i not in used);cache={}
 def newtile(im):
  z=raw8(im)
  if z in cache:return cache[z]
  t=next(free);gfx[(t-640)*32:(t-639)*32]=z;cache[z]=t;return t
 changed=set()
 def replace(mid,im,pidx,off=0):
  rr=list(S.unpack_from('<8H',r,m+(mid-640)*16))
  for q in range(4):rr[q+off]=pidx<<12|newtile(im.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)))
  S.pack_into('<8H',r,m+(mid-640)*16,*rr);changed.add(mid)
 replace(0x283,toptrim(n),7,4);replace(0x290,threshold(n),7,4)
 replace(0x284,upperwall(n,False),7);replace(0x286,upperwall(n,True),7)
 ft=footer(n,plane(0x285,0));base=refs(0x285)[:4]
 for mid in sorted(mids):
  if refs(mid)[:4]==base:replace(mid,ft,7)
 # Enriched floor tiles: all selected shared base tiles get subtle native palette details.
 # Original motifs, warp art and overlay props untouched; only the 4 common floor 8px assets.
 fl={75:0x2d0,76:0x2f0,77:0x310,78:0x2a8}[n]
 for q,v in enumerate(dict.fromkeys(refs(fl)[:4])):
  t=(v&1023)-640;assert 0<=t<len(gfx)//32 and not v&0xc00
  im=img8(v)
  # Only change existing ground pixels, not grout/edge pixels.
  points=[(3,3),(5,5)] if n in (75,78) else [(4,4)]
  for x,y in points:
   if im.getpixel((x,y)) in (13,14):im.putpixel((x,y),13 if n in (75,78) else 15)
  gfx[t*32:(t+1)*32]=raw8(im)
 new=b'\x10'+sz.to_bytes(3,'little')+b''.join(b'\0'+gfx[i:i+8]for i in range(0,sz,8));assert len(new)==4+sz+sz//8
 r[g:g+len(new)]=new;assert r[attr:attr+384*4]==p[attr:attr+384*4]
 assert r[h:h+28]==p[h:h+28] and r[l:l+28]==p[l:l+28]
 allowed.extend([(g,g+len(new)),(m,m+384*16)])
 proof.append({'room':n,'new_8px_tiles':len(cache),'changed_metatiles':sorted(changed),'map_grid_sha256':sha(p[po(l+12):po(l+12)+w*ht*2]),'attribute_sha256':sha(p[attr:attr+384*4])})
assert all(any(lo<=i<hi for lo,hi in allowed) for i,(v,z) in enumerate(zip(p,r))if v!=z)
out.mkdir(parents=True,exist_ok=True);(out/'Test_19c.private.gba').write_bytes(r)
(out/'chambers-proof.json').write_text(json.dumps({'parent_sha256':sha(p),'target_sha256':sha(r),'rooms':proof},indent=2));print('target',sha(r),proof)
