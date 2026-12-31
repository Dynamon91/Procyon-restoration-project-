from pathlib import Path
import struct as S, collections
from PIL import Image,ImageDraw
r=Path('procyon-2018-04-01.gba').read_bytes()
u=lambda a:S.unpack_from('<I',r,a)[0]-0x8000000
def lz(a):
 assert r[a]==16
 n=int.from_bytes(r[a+1:a+4],'little');i=a+4;b=bytearray()
 while len(b)<n:
  f=r[i];i+=1
  for j in range(8):
   if len(b)>=n:break
   if f&(128>>j):
    v=r[i]*256+r[i+1];i+=2
    for _ in range((v>>12)+3):b.append(b[-(v&4095)-1])
   else:b.append(r[i]);i+=1
 return b[:n]
def pal(a):
 b=lz(a);return [(v&31, (v>>5)&31,(v>>10)&31) for v, in S.iter_unpack('<H',b)]
def sprite(data,p,w=64,h=64):
 im=Image.new('RGBA',(w,h))
 for y in range(h):
  for x in range(w):
   t=(y//8*(w//8)+x//8)*32+y%8*4+x%8//2
   k=(data[t]>>(4*(x%2)))&15
   im.putpixel((x,y),tuple(c*255//31 for c in p[k])+(255 if k else 0,))
 return im
counts=collections.Counter();names=collections.defaultdict(list)
for i in range(743):
 a=0x1fdfd8+i*32
 if r[a+24]:
  counts[r[a+3]]+=1;names[r[a+3]].append(i)
im=Image.new('RGB',(12*88,13*86),'#25313d');d=ImageDraw.Draw(im)
for i in range(148):
 a=u(0x1f8b60+i*8);b=u(0x1f9000+i*8);data=lz(a);p=pal(b)
 pic=sprite(data,p);x=i%12*88;y=i//12*86
 im.paste(pic,(x+12,y+4),pic);d.text((x+3,y+69),f'{i:02X} {counts[i]} use',fill='#87ff87' if not counts[i] else 'white')
 if not counts[i]:print(f'{i:02X}',hex(a),hex(b),'unused among 743')
im.save('test10/portrait_audit.png')
def tileset(a):
 t=lz(u(a+4));pa=u(a+8);m=u(a+12);attr=u(a+20)
 p=[tuple(c*255//31 for c in (v&31,v>>5&31,v>>10&31)) for v, in S.iter_unpack('<H',r[pa:pa+512])]
 return t,p,m,attr
def metas(a,b):
 t1,p1,m1,att1=tileset(a);t2,p2,m2,att2=tileset(b)
 # 640 primary 384 secondary, primary 7 banks; secondary palette stored with initial banks.
 print('sizes',len(t1),len(t2),hex(m1),hex(m2),hex(att1),hex(att2))
 t=t1.ljust(640*32,b'\0')+t2
 p=p1[:112]+p2[112:]
 def meta(i):
  addr=(m1+i*16) if i<640 else (m2+(i-640)*16)
  im=Image.new('RGB',(16,16),'#252c3b')
  for l,v in enumerate(S.unpack_from('<8H',r,addr)):
   k=v&1023; pal=v>>12; dx=l%2*8;dy=l%4//2*8
   for y in range(8):
    for x in range(8):
     xx=7-x if v&0x400 else x;yy=7-y if v&0x800 else y
     j=k*32+yy*4+xx//2
     if j>=len(t):continue
     c=(t[j]>>(4*(xx%2)))&15
     if c or l<4:im.putpixel((dx+x,dy+y),p[pal*16+c])
  return im
 return meta
for label,b in [('factory',0x298f94),('arazome',0x298d54),('ryugan',0x298e2c)]:
 f=metas(0x298c64,b);im=Image.new('RGB',(16*50,24*44),'#27313a');d=ImageDraw.Draw(im)
 for i in range(640,1024):
  x=(i-640)%16*50;y=(i-640)//16*44
  im.paste(f(i).resize((32,32),Image.Resampling.NEAREST),(x+8,y));d.text((x+8,y+32),f'{i:03X}',fill='white')
 im.save('test10/'+label+'_tiles.png')
