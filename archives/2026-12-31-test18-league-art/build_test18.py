"""Private, cumulative visual reconstruction C. Exact native geometry, attributes, events and rosters retained."""
from pathlib import Path
import struct as S,sys,hashlib,zlib,json,collections,re
from PIL import Image,ImageDraw
s=Path(sys.argv[1]).read_bytes();p=Path(sys.argv[2]).read_bytes();out=Path(sys.argv[3])
assert hashlib.sha1(s).hexdigest()=='9245bb00cdea9b963910a3e1d4b9ae1a98c53921'
assert hashlib.sha256(p).hexdigest()=='886aced71303ae906c17deff92bb5d3091d461402422647dacbbf9cce86f983a'
r=bytearray(p);pk=lambda fmt,*v:S.pack('<'+fmt,*v);u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
banks=[(0x1af2b60,0x1aff828),(0x1b01474,0x1b0d800),(0x1c2821c,0x1c342cc),(0xbc11ec,0xbcccc8),(0x1b248bc,0x1b301f0)]
for BANK,END in banks:assert p[BANK:END]==s[BANK:END]==b'\xff'*(END-BANK)
assert not any(any(0x8000000+lo<=v<0x8000000+hi for lo,hi in banks)for v, in S.iter_unpack('<I',p) if 0x8000000<=v<0xa000000)
cursor=banks[0][0];symbols={};ranges=[]
def alloc(name,b):
 global cursor
 cursor=(cursor+3)&~3;a=cursor;cursor+=len(b);assert cursor<=END
 r[a:cursor]=b;symbols[name]={'offset':a,'length':len(b)};return a+0x8000000
def patch(a,v):S.pack_into('<I',r,a,v)
def lz(o):
 n=int.from_bytes(p[o+1:o+4],'little');i=o+4;b=bytearray();assert p[o]==16
 while len(b)<n:
  f=p[i];i+=1
  for k in range(8):
   if len(b)>=n:break
   if f&(128>>k):
    aa,cc=p[i:i+2];i+=2;d=((aa&15)<<8|cc)+1
    for _ in range((aa>>4)+3):b.append(b[-d])
   else:b.append(p[i]);i+=1
 return bytes(b[:n])
def lzlit(b):return b'\x10'+len(b).to_bytes(3,'little')+b''.join(b'\0'+b[i:i+8] for i in range(0,len(b),8))
def rgb(hexval):
 q=tuple(bytes.fromhex(hexval));return (q[0]>>3)|((q[1]>>3)<<5)|((q[2]>>3)<<10)
def paldata(a):return pk('16H',*(rgb(x)for x in a.split()))
def room(n):
 h=po(po(0x316758+4)+n*4);l=po(h);w,ht=S.unpack_from('<II',p,l);a=S.unpack_from('<%dH'%(w*ht),p,po(l+12));return h,l,w,ht,a
# Palettes by native index: zero transparent, contour/shine, pillar shades, emblem, ground.
themes={
75:('Herb shrine',9,'000000 e6e2c7 b5b29a 394831 c4caa2 8d9c70 61784a 394f35 d1bd88 b6a87c 988d65 65914d 426835 9b9973 888b66 6e7854','000000 463d31 77644a 9c7146 e4d3a2 b49a71 886b45 624c38 eee3bc bcae81 503b29 819765 bbc59b 57684b 394e39 a08058'),
76:('Poison laboratory',10,'000000 e8d9ef b9a6c8 322c40 cba8f1 9e43d5 67249a dca8f3 5a297b 9e658e 754a76 9c69c2 6f499c 6b6278 534c62 40394e','000000 292632 574b60 88589e a9a0a8 716578 514253 3d313f e7b1fa 9874b5 63465f 312d39 68646d 4b6c71 8d9a95 bba8b5'),
77:('Steel foundry',11,'000000 e2e5df b4b8b8 353942 c2c7c7 858c90 9ca4a7 565e64 69747b d3a36b 886d52 9eb5b6 637d80 858d90 71797d 555d64','000000 33363a 686e72 a16e4b d0ccbc 9b9e9c 757b80 4b5155 e6b875 c38c5d 3e4346 8a9698 bdc6c4 657478 2d3335 9c7d60'),
78:('Ember citadel',8,'000000 f4e2bf bbaaa0 3c3230 e3d1bb e5a858 ba683d 7e4532 b6946f c5a061 93774f f7c16e b95d43 77635d 5d4b48 473838','000000 35282b 735045 cb6845 d7b899 b48779 85524b 573e3b ffda83 d59b65 4e3431 987b63 d0ad8e 74494a 4a302f a4674f'),
79:('Champion marble',12,'000000 36465b 7d8277 416982 e6dcc0 fff3d8 7b776d eae0c3 9f9275 657b8a d9b55b 766548 d6c298 f6df8d 6e6048 1f2c3c','000000 3b424d 776d51 a48948 e4d7b2 c1b18b 9d8964 6f624e f4dc8e d4b76d 5f5237 a5b5bc 8297a5 455e70 293e50 ddcda5')
}
def tile_image(b):
 im=Image.new('P',(8,8));im.putdata([v for x in b for v in (x&15,x>>4)]);return im
def raw(im):return bytes(im.getpixel((x,y))|im.getpixel((x+1,y))<<4 for y in range(8)for x in range(0,8,2))
def floor(n,x,y):
 # Distinct hand-built native 16px patterns. All indices <=15.
 if n==75:
  if y in (0,7,8,15) or (x+(4 if y>=8 else 0))%8==0:return 15
  if y in (1,9) or (x+(4 if y>=8 else 0))%8==1:return 13
  return 13 if (x*7+y*13)%31==0 else 14
 if n==76:
  if x in (0,15) or y in (0,15):return 15
  if x==1 or y==1:return 13
  return 15 if (x,y) in ((3,3),(12,3),(3,12),(12,12)) else 14
 if n==77:
  if x in (0,15) or y in (0,15):return 15
  if y==1 or x==1:return 13
  if (x,y) in ((3,3),(12,3),(3,12),(12,12)):return 3
  return 14
 if n==78:
  if y in (0,6,12) or (x+(5 if y//6%2 else 0))%10==0:return 15
  if y in (1,7,13):return 13
  return 14
 # blue geometric stone lattice; use original floor base index 3, 1 shaded, 2 lighter line
 if (x+y)%16==0 or (x-y)%16==0:return 1
 if (x+y)%16==1 or (x-y)%16==1:return 9
 return 3
def floorim(n):
 im=Image.new('P',(16,16));im.putdata([floor(n,x,y)for y in range(16)for x in range(16)]);return im
def motif(n):
 im=Image.new('P',(48,48));f=floorim(n)
 for y in (0,16,32):
  for x in (0,16,32):im.paste(f,(x,y))
 d=ImageDraw.Draw(im);d.ellipse((4,4,43,43),outline=3,width=2);d.ellipse((6,6,41,41),outline=1)
 if n==75:
  d.polygon([(24,34),(11,24),(12,13),(24,17),(36,9),(35,22),(25,30)],fill=12,outline=3);d.polygon([(24,30),(15,22),(14,16),(24,21),(34,13),(31,23)],fill=11);d.line((24,35,24,19),fill=1,width=2)
 elif n==76:
  d.ellipse((12,13,35,33),fill=6,outline=3);d.polygon([(23,8),(33,22),(30,28),(24,31),(15,27),(13,22)],fill=5);d.ellipse((19,15,28,25),fill=4);d.point((22,17),fill=1);d.rectangle((21,35,27,36),fill=7)
 elif n==77:
  for x,y in [(19,7),(19,35),(7,19),(35,19),(10,10),(32,10),(10,32),(32,32)]:d.rectangle((x,y,x+7,y+7),fill=5,outline=3)
  d.ellipse((12,12,35,35),fill=6,outline=3,width=2);d.ellipse((18,18,29,29),fill=14,outline=1,width=2)
 elif n==78:
  d.polygon([(24,7),(30,17),(35,16),(38,27),(31,37),(18,38),(11,28),(16,19),(19,24),(22,18)],fill=12,outline=3);d.polygon([(24,16),(30,28),(25,34),(19,30),(20,25)],fill=11);d.polygon([(24,25),(27,30),(24,33),(21,30)],fill=1)
 else:
  d.ellipse((8,8,39,39),fill=10,outline=13,width=2);d.ellipse((11,11,36,36),fill=3,outline=1,width=2);d.polygon([(24,12),(29,21),(37,24),(29,27),(24,36),(19,27),(11,24),(19,21)],fill=10,outline=13);d.ellipse((21,21,27,27),fill=5)
 return im
# Wall designs are individualized but occupy exactly existing 16x16 wall metatiles.
def wall(n,mid):
 im=Image.new('P',(16,16),6);d=ImageDraw.Draw(im)
 if n==75:
  d.rectangle((0,0,15,15),fill=6);d.line((0,0,15,0),fill=4);d.line((0,14,15,14),fill=7)
  for x in (0,8):d.line((x,1,x,13),fill=7);d.line((x+1,1,x+1,13),fill=5)
  if mid in (0x285,0x287):
   d.arc((0,-7,15,12),0,180,fill=8,width=2);d.line((7,6,7,12),fill=8);d.polygon([(5,11),(9,11),(8,15),(6,15)],fill=4)
 elif n==76:
  d.rectangle((0,0,15,15),fill=7);d.rectangle((1,1,14,14),fill=6);d.line((1,1,14,1),fill=5)
  d.line((2,0,2,8,12,8,12,15),fill=10,width=3);d.line((2,0,2,8,12,8,12,15),fill=2)
  if mid in (0x285,0x287):d.rectangle((5,8,9,13),fill=1);d.rectangle((6,9,8,12),fill=8)
 elif n==77:
  d.rectangle((0,0,15,15),fill=6);d.rectangle((1,1,14,14),fill=5);d.line((1,1,14,1),fill=4)
  for x,y in [(3,3),(12,3),(3,12),(12,12)]:d.point((x,y),fill=1)
  if mid in (0x285,0x287):
   d.ellipse((4,4,11,11),fill=7,outline=2);d.rectangle((6,6,9,9),fill=8)
 elif n==78:
  d.rectangle((0,0,15,15),fill=6)
  for y in (0,5,10,15):d.line((0,y,15,y),fill=7);d.line((3+(y%2)*5,y,3+(y%2)*5,min(15,y+4)),fill=7)
  if mid in (0x285,0x287):d.rectangle((5,9,10,14),fill=7);d.polygon([(7,2),(11,7),(8,10),(5,8)],fill=8);d.point((8,7),fill=9)
 return im
def ornament(n):
 im=Image.new('P',(16,32),0);d=ImageDraw.Draw(im)
 if n==75:
  # Tiered bonsai with foliage, twigs, stone pot, moss edge.
  d.rectangle((3,26,12,30),fill=7);d.polygon([(2,23),(13,23),(11,29),(4,29)],fill=10,outline=3);d.line((3,24,12,24),fill=8)
  d.line((8,23,8,11,5,7),fill=10,width=2);d.line((8,17,12,11),fill=10,width=2)
  for b in [(1,5,10,12),(6,2,14,9),(3,10,15,16),(0,14,9,20)]:
   d.ellipse(b,fill=12,outline=3);d.arc((b[0]+1,b[1]+1,b[2]-1,b[3]-1),180,300,fill=11)
  d.point((7,4),fill=4);d.point((3,15),fill=11)
 elif n==76:
  # Cylindrical glass vats, light purple fluid, bevelled caps.
  d.rounded_rectangle((1,1,14,30),radius=4,fill=3);d.rounded_rectangle((3,4,12,26),radius=3,fill=6)
  d.rectangle((4,9,11,21),fill=5);d.line((4,10,4,21),fill=4);d.line((10,10,10,21),fill=12)
  for x,y in [(7,12),(8,17),(6,20)]:d.point((x,y),fill=1)
  d.ellipse((2,0,13,7),fill=2,outline=3);d.ellipse((4,1,11,5),fill=4)
  d.ellipse((2,24,13,31),fill=2,outline=3);d.line((4,26,11,26),fill=1)
 elif n==77:
  d.rectangle((5,4,10,28),fill=7,outline=3);d.line((6,7,6,26),fill=4)
  d.rectangle((2,25,13,30),fill=5,outline=3);d.line((3,26,12,26),fill=2)
  for x,y in [(5,0),(0,5),(10,5),(5,10),(1,1),(9,1),(1,9),(9,9)]:d.rectangle((x,y,x+4,y+4),fill=5,outline=3)
  d.ellipse((2,2,13,13),fill=6,outline=3);d.ellipse((5,5,10,10),fill=7,outline=2)
  d.rectangle((4,17,11,21),fill=5,outline=3);d.line((5,18,10,18),fill=2)
 else:
  d.ellipse((2,25,13,31),fill=3);d.rectangle((4,17,11,27),fill=7,outline=3)
  d.line((5,18,5,25),fill=8);d.rectangle((2,15,13,18),fill=3);d.ellipse((2,11,13,17),fill=9,outline=3)
  d.polygon([(8,0),(11,6),(13,8),(12,12),(8,15),(4,14),(2,10),(5,5),(5,9)],fill=12,outline=3)
  d.polygon([(8,5),(11,10),(8,13),(5,11)],fill=11);d.point((8,11),fill=1)
 return im

proof=[]
for n,(name,pi,cols,wcols) in themes.items():
 BANK,END=banks[n-75];cursor=BANK
 h,l,w,ht,a=room(n);ts=po(l+20);assert ts==0x299174
 g=bytearray(lz(po(ts+4)));original_g=bytes(g);meta=bytearray(p[po(ts+12):po(ts+12)+384*16]);pal=bytearray(p[po(ts+8):po(ts+8)+416]);attr=p[po(ts+20):po(ts+20)+384*4]
 pal[pi*32:pi*32+32]=paldata(cols);pal[7*32:8*32]=paldata(wcols)
 if n==79:
  # Runner/stair use palette 1 primary palette: leave primary untouched; existing gold walkway is retained.
  pass
 mids=set(i&1023 for i in a if i&1023>=640)|{0x28e,0x293,0x296}
 def refs(mid):return list(S.unpack_from('<8H',meta,(mid-640)*16))
 used={v&1023 for mid in mids for v in refs(mid) if v&1023>=640}
 free=iter(i for i in range(640,len(g)//32+640)if i not in used);cache={}
 def newtile(im):
  z=raw(im)
  if z in cache:return cache[z]
  t=next(free);g[(t-640)*32:(t-639)*32]=z;cache[z]=t;return t
 def setrefs(mid,rr):S.pack_into('<8H',meta,(mid-640)*16,*rr)
 def art(mid,im,pidx):
  rr=refs(mid)
  for q in range(4):rr[q]=pidx<<12|newtile(im.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)))
  setrefs(mid,rr)
 # Replace original ground pixels in-place via private art references. Keep original outline, foreground layers, and attributes.
 for mid in sorted(mids):
  rr=refs(mid)
  for q,v in enumerate(rr[:4]):
   t=v&1023
   if t<640 or v>>12!=pi:continue
   z=original_g[(t-640)*32:(t-639)*32]
   if len(z)!=32:continue
   old=tile_image(z);flipx=bool(v&0x400);flipy=bool(v&0x800)
   if flipx:old=old.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
   if flipy:old=old.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
   # First four native arena graphics share original 13/14/15 ground. Champion floor uses index3.
   mask={3} if n==79 else {13,14,15}
   count=sum(c in mask for c in old.getdata())
   if count<12 or (n==79 and mid not in {0x38f,0x3e7,0x3ee,0x3ef,0x3fe,0x3f6,0x3f7,0x3ff,0x3e6}):continue
   for y in range(8):
    for x in range(8):
     if old.getpixel((x,y)) in mask:old.putpixel((x,y),floor(n,x+(q%2)*8,y+(q//2)*8))
   rr[q]=pi<<12|newtile(old)
  setrefs(mid,rr)
 if n<79:
  for mid in (0x284,0x285,0x286,0x287):art(mid,wall(n,mid),7)
  # Rebuild the six existing pillar positions as themed objects, without adding any blocked tile.
  # Each original ornament occupies a vertical 16x32 silhouette. Keep exact underlying collision/elevation/attributes.
  offset=3 if n==78 else 0
  canvas=Image.new('P',(16,128),0);orn=ornament(n)
  for yy in (8,40,88):canvas.paste(orn,(0,yy))
  fl={75:0x2d0,76:0x2f0,77:0x310,78:0x2a8}[n]
  for x in (2,10):
   for j in range(8):
    yy=2+offset+j;mid=a[yy*w+x]&1023
    # Preserve the original wall base for top graphic, restore equivalent native floor under vertical décor.
    base=refs(0x285 if j==0 else fl)[:4];rr=base+[0]*4
    im=canvas.crop((0,j*16,16,j*16+16))
    for q in range(4):
     ch=im.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8))
     if ch.getbbox():rr[q+4]=pi<<12|newtile(ch)
    setrefs(mid,rr)
 # Distinct 3x3 central mosaic, only original field markings. No collision or layer changes.
 cx,cy=6,8 if n in (78,79)else 5
 if n!=79:cy=9 if n==78 else 6
 else:cy=9
 im=Image.new('P',(48,64),0)
 for yy in range(0,64,16):
  for xx in range(0,48,16):im.paste(floorim(n),(xx,yy))
 im.paste(motif(n),(0,8))
 for yy in range(4):
  for xx in range(3):
   mid=a[(cy-1+yy)*w+cx-1+xx]&1023
   # Only replace unique, purely floor markings (champion central emblem included).
   if n!=79 and a.count(a[(cy-1+yy)*w+cx-1+xx])==1:
    art(mid,im.crop((xx*16,yy*16,(xx+1)*16,(yy+1)*16)),pi)
 if n==79:
  # Blue runner with gold edges on the actual native entrance stairs; original attr and warp preserved.
  strip=Image.new('P',(48,16),3);d=ImageDraw.Draw(strip)
  d.rectangle((0,0,47,15),fill=13);d.rectangle((5,0,42,15),fill=10)
  d.rectangle((7,0,40,15),fill=3);d.rectangle((7,0,40,2),fill=9);d.line((7,13,40,13),fill=1,width=2)
  for x in (4,43):d.line((x,0,x,15),fill=5);d.line((x+1,0,x+1,15),fill=8)
  for i,mid in enumerate((0x3cc,0x3cd,0x3ce)):art(mid,strip.crop((i*16,0,(i+1)*16,16)),pi)
 # Reuse original pillar contours, but convert shrine pillars to green stone; poison to luminous vats;
 # steel to cold steel; ember to basalt and warm flames. All foreground masks retained.
 # Source palette has distinct indices for every material. Make the native door trim match room walls.
 clone=bytearray(p[ts:ts+24]);S.pack_into('<I',clone,4,alloc(f'room{n}_gfx',lzlit(g)));S.pack_into('<I',clone,8,alloc(f'room{n}_palette',pal));S.pack_into('<I',clone,12,alloc(f'room{n}_meta',meta))
 assert S.unpack_from('<I',clone,20)[0]==u(ts+20)
 st=alloc(f'room{n}_tileset',clone);layout=bytearray(p[l:l+28]);S.pack_into('<I',layout,20,st);ll=alloc(f'room{n}_layout',layout);lid=S.unpack_from('<H',p,h+18)[0];assert u(0x312c38+4*lid)==l+0x8000000;patch(h,ll);patch(0x312c38+4*lid,ll)
 proof.append({'room':n,'name':name,'dimensions':[w,ht],'map_grid_sha256':hashlib.sha256(p[po(l+12):po(l+12)+2*w*ht]).hexdigest(),'attribute_sha256':hashlib.sha256(attr).hexdigest(),'new_8px_tiles':len(cache),'old_layout':l,'new_layout':ll-0x8000000})
 ranges.append((BANK,cursor))
 print(n,name,'tiles',len(cache),'unchanged dimensions/grid/attributes/warps')
# Exact byte range changes: only clones and ten pointer words. All events / original map arrays and all trainer data unchanged.
allowed={i for lo,hi in ranges for i in range(lo,hi)}
for n in range(75,80):
 h,l,w,ht,a=room(n);lid=S.unpack_from('<H',p,h+18)[0]
 allowed.update(range(h,h+4));allowed.update(range(0x312c38+4*lid,0x312c38+4*lid+4))
assert all(i in allowed for i,(x,y) in enumerate(zip(p,r))if x!=y)
# BPS, cumulative from pristine input.
def num(n):
 b=bytearray()
 while True:
  x=n&127;n>>=7
  if not n:b.append(x|128);return bytes(b)
  b.append(x);n-=1
edits=[];start=None;last=None
for i,(a,b) in enumerate(zip(s,r)):
 if a!=b:
  if start is None:start=i
  elif i-last>64:edits.append((start,last+1));start=i
  last=i
if start is not None:edits.append((start,last+1))
bps=bytearray(b'BPS1'+num(len(s))+num(len(r))+num(0));pos=0
for lo,hi in edits:
 if lo>pos:bps+=num((lo-pos-1)*4)
 bps+=num((hi-lo-1)*4+1)+r[lo:hi];pos=hi
if pos<len(r):bps+=num((len(r)-pos-1)*4)
crc=lambda b:zlib.crc32(b)&0xffffffff
bps+=pk('II',crc(s),crc(r));bps+=pk('I',crc(bps))
(out/'Test_18.private.gba').write_bytes(r);(out/'Procyon_League_Art_Test_18.bps').write_bytes(bps)
(out/'art_proof.json').write_text(json.dumps(proof,indent=2));(out/'patch-manifest.json').write_text(json.dumps({'base_sha1':hashlib.sha1(s).hexdigest(),'test17_sha256':hashlib.sha256(p).hexdigest(),'target_sha256':hashlib.sha256(r).hexdigest(),'target_crc32':f'{crc(r):08X}','symbols':symbols},indent=2))
print('target',hashlib.sha256(r).hexdigest(),len(bps))
