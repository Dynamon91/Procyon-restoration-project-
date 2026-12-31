from PIL import Image,ImageDraw
from pathlib import Path
import numpy as np, struct,sys,functools
r=Path(sys.argv[1]).read_bytes()
u=lambda o:struct.unpack_from('<I',r,o)[0];p=lambda o:u(o)-0x8000000
def lz(o):
 n=int.from_bytes(r[o+1:o+4],'little');i=o+4;b=bytearray()
 while len(b)<n:
  flag=r[i];i+=1
  for k in range(8):
   if len(b)>=n:break
   if flag&(128>>k):
    a,c=r[i:i+2];i+=2;d=((a&15)<<8|c)+1
    for _ in range((a>>4)+3):b.append(b[-d])
   else:b.append(r[i]);i+=1
 return bytes(b[:n])
@functools.lru_cache(None)
def tileset(o):
 t=p(o+4);b=lz(t) if r[o] else r[t:t+(0x5000 if not r[o+1] else 0x3000)]
 pal=struct.unpack_from('<208H',r,p(o+8))
 return b,pal,p(o+12),p(o+20)
def mapinfo(g,n):
 h=p(p(0x316758+g*4)+n*4);l=p(h);W,H=u(l),u(l+4);a=list(struct.unpack_from('<%dH'%(W*H),r,p(l+12)));return h,l,W,H,a,p(l+16),p(l+20)
def renderer(t1,t2):
 b1,p1,m1,a1=tileset(t1);b2,p2,m2,a2=tileset(t2)
 pal=(p1[:7*16]+p2[:6*16]) # FRLG primary palettes 0..6, secondary 7..12
 # Special custom Shrine uses a shared existing combined palette.
 if p(t1+8)==p(t2+8):pal=p1
 def tile(v):
  idx=v&0x3ff;pi=(v>>12)&15;b=b1 if idx<640 else b2;idx=idx if idx<640 else idx-640
  buf=b[32*idx:32*idx+32]
  if len(buf)<32:return np.zeros((8,8,4),dtype='uint8')
  a=np.zeros((8,8,4),dtype='uint8')
  for y in range(8):
   for x in range(8):
    k=(buf[y*4+x//2]>>(4*(x%2)))&15;color=pal[pi*16+k] if pi*16+k<len(pal) else 0
    a[y,x]=[(color&31)*255//31,((color>>5)&31)*255//31,((color>>10)&31)*255//31,255 if k else 0]
  if v&0x400:a=a[:,::-1]
  if v&0x800:a=a[::-1,:]
  return a
 @functools.lru_cache(None)
 def meta(num):
  ix=num&1023;m=m1 if ix<640 else m2;ix=ix if ix<640 else ix-640
  v=struct.unpack_from('<8H',r,m+16*ix);im=Image.new('RGBA',(16,16),(0,0,0,255))
  for j,tt in enumerate(v):
   z=Image.fromarray(tile(tt),'RGBA');im.alpha_composite(z,((j%4%2)*8,(j%4//2)*8))
  return im.convert('RGB')
 return meta
def render(g,n,filename):
 h,l,W,H,arr,t1,t2=mapinfo(g,n);meta=renderer(t1,t2);im=Image.new('RGB',(W*16,H*16))
 for y in range(H):
  for x in range(W):im.paste(meta(arr[y*W+x]),(x*16,y*16))
 im.save(filename);return im
if __name__=='__main__':
 render(3,5,'kokutan_native_render.png')
 render(3,15,'kihada_native_render.png')
 render(1,61,'shrine_native_render.png')
