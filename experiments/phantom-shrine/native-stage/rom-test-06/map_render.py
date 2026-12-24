"""Decode native map layouts, GBA 4bpp tile, metatile, RGB555 palette data."""
import struct as S,numpy as np
from PIL import Image,ImageDraw
from pathlib import Path
from functools import lru_cache
r=Path('procyon-2018-04-01.gba').read_bytes()
def ptr(a):return S.unpack_from('<I',r,a)[0]-0x8000000
def decomp(a):
 if r[a]!=0x10:raise ValueError((hex(a),r[a]))
 n=int.from_bytes(r[a+1:a+4],'little');a+=4;out=bytearray()
 while len(out)<n:
  f=r[a];a+=1
  for i in range(8):
   if len(out)==n:break
   if f&(128>>i):
    v=(r[a]<<8)|r[a+1];a+=2
    for _ in range((v>>12)+3):out.append(out[-((v&4095)+1)])
   else:out.append(r[a]);a+=1
 return bytes(out)
def hdr(g,n):return ptr(ptr(0x316758+g*4)+n*4)
def colors(a):
 c=np.array(S.unpack_from('<16H',r,a))
 return np.stack([(c&31)<<3,((c>>5)&31)<<3,((c>>10)&31)<<3],axis=1).astype('uint8')
@lru_cache(None)
def tileset(a,b):
 # primary and secondary tileset (primary uses palettes 0..6, secondary 7..12)
 tile_blobs=[];metas=[];attrs=[];pals=[]
 for i,p in enumerate([a,b]):
  comp,secondary=r[p:p+2];t,pal,m,anim,attr=[ptr(p+o) for o in [4,8,12,16,20]]
  num=640 if i==0 else 384
  blob=decomp(t) if comp else r[t:t+num*32]
  tile_blobs.append(blob.ljust(num*32,b'\0')[:num*32])
  metas.append(r[m:m+num*16]);attrs.append(r[attr:attr+num*4])
  for j in (range(7) if i==0 else range(7,13)):pals.append(colors(pal+j*32))
 raw=np.frombuffer(b''.join(tile_blobs),dtype='uint8').reshape(-1,32)
 pix=np.empty((len(raw),8,8),dtype='uint8')
 pix[:,:,::2]=raw.reshape(-1,8,4)&15;pix[:,:,1::2]=raw.reshape(-1,8,4)>>4
 desc=np.frombuffer(b''.join(metas),dtype='<u2').reshape(-1,8);at=np.frombuffer(b''.join(attrs),dtype='<u4')
 pal=np.asarray(pals)
 result=[]
 for row in desc:
  im=np.zeros((16,16,3),dtype='uint8')
  for l in range(2):
   for j in range(4):
    v=int(row[l*4+j]);t=v&1023;pid=v>>12;f=v>>10&3
    if pid>=len(pal):continue
    tile=pix[t]
    if f&1:tile=tile[:,::-1]
    if f&2:tile=tile[::-1]
    y=j//2*8;x=j%2*8;rgb=pal[pid,tile]
    if l==0:im[y:y+8,x:x+8]=rgb
    else:im[y:y+8,x:x+8][tile!=0]=rgb[tile!=0]
  result.append(im)
 return np.asarray(result),desc,at
def read_map(g,n):
 h=hdr(g,n);lo=ptr(h);w,hh=S.unpack_from('<II',r,lo);assert 0<w<150 and 0<hh<150
 block=ptr(lo+12);a=ptr(lo+16);b=ptr(lo+20);vals=np.frombuffer(r[block:block+w*hh*2],dtype='<u2').reshape(hh,w)
 tiles,desc,at=tileset(a,b)
 return vals,tiles,h,desc,at
def render(g,n):
 vals,tiles,h,d,a=read_map(g,n);m=tiles[vals&1023];im=m.transpose(0,2,1,3,4).reshape(vals.shape[0]*16,vals.shape[1]*16,3)
 return Image.fromarray(im)
if __name__=='__main__':
 for g,n in [(3,0),(3,14),(1,59)]:
  try:render(g,n).save(f'native-map-{g}-{n}.png')
  except Exception as e:print(g,n,e)
