from pathlib import Path
import struct as s,zlib
def unpack(p,source=None,partial=False):
 assert p[:4]==b'BPS1';i=4
 def var():
  nonlocal i
  d=0;b=1
  while True:
   t=p[i];i+=1;d+=(t&127)*b
   if t&128:return d
   b*=128;d+=b
 def delta():
  n=var();return -(n>>1) if n&1 else n>>1
 n,m,meta=var(),var(),var();i+=meta
 target=bytearray();sr=tr=0
 if partial:source=bytes(n)
 assert len(source)==n
 while i<len(p)-12:
  spec=var(); q=(spec>>2)+1;t=spec&3;pos=len(target)
  if t==0:target+=source[pos:pos+q]
  elif t==1:target+=p[i:i+q];i+=q
  elif t==2:sr+=delta();target+=source[sr:sr+q];sr+=q
  else:
   tr+=delta()
   if tr+q<=pos:target+=target[tr:tr+q]
   else:
    block=target[tr:pos];assert block
    target+=(block*((q+len(block)-1)//len(block)))[:q]
   tr+=q
 assert len(target)==m
 if not partial:assert (zlib.crc32(source),zlib.crc32(target),zlib.crc32(p[:-4]))==s.unpack_from('<III',p,len(p)-12)
 return target
def ptr(b,a):return s.unpack_from('<I',b,a)[0]-0x8000000
def info(b,g,n,jp=False):
 q=ptr(b,(0x316758 if jp else 0x10193e8)+g*4)
 h=ptr(b,q+n*4)
 assert h>=0,(g,n,h)
 a,e,ms,c=(ptr(b,h+i) for i in [0,4,8,12])
 w,l=s.unpack_from('<II',b,a);p=ptr(b,a+12)
 assert 0<w<1024 and 0<l<1024,(g,n,h,a,w,l)
 v=s.unpack_from('<'+'H'*(w*l),b,p)
 return h,a,e,ms,c,w,l,p,v
if __name__=='__main__':
 import sys
 path=Path(sys.argv[1]) if len(sys.argv)>1 else None
 target=unpack(Path('translation.bps').read_bytes(),path.read_bytes() if path else None,not path)
 Path('verified.gba' if path else 'partial.gba').write_bytes(target)
