from mapdata import *
import hashlib
src=Path('verified.gba').read_bytes()
dst=Path('hisokutrade/test.gba').read_bytes()
assert hashlib.sha1(src).hexdigest()=='c2d5197fd798acac68d221091cb53aa90955ad3c'
assert len(src)==len(dst)
def var(n):
 r=bytearray()
 while n>=128:
  r.append(n&127)
  n=(n>>7)-1
 r.append(n|128)
 return r
p=bytearray(b'BPS1')+var(len(src))+var(len(dst))+var(0)
i=0
while i<len(dst):
 if src[i]==dst[i]:
  j=i+1
  while j+65536<=len(dst) and src[j:j+65536]==dst[j:j+65536]:j+=65536
  while j<len(dst) and src[j]==dst[j]:j+=1
  p+=var((j-i-1)*4)
 else:
  j=i+1
  while j<len(dst) and (src[j]!=dst[j] or src[j:j+5]!=dst[j:j+5]):j+=1
  p+=var((j-i-1)*4+1)+dst[i:j]
 i=j
p+=s.pack('<II',zlib.crc32(src),zlib.crc32(dst))
p+=s.pack('<I',zlib.crc32(p))
assert unpack(p,src)==dst
out=Path('hisokutrade/Procyon-Hisoku-Dorfin-v0.20.bps')
out.write_bytes(p)
print(str(out),len(p),'CRC32 %08X'%zlib.crc32(dst),hashlib.sha1(dst).hexdigest(),hashlib.sha256(p).hexdigest())
