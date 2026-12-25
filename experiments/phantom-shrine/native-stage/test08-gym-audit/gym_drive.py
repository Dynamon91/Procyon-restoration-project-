# Private emulator play controller using native inputs and read-only RAM.
# Usage: state, target local id, axis (=x/y), target value, direction, output prefix.
from pathlib import Path
import sys,ctypes as C,struct
exec(Path("harness.py").read_text().split("# command form:")[0])
def ram():
 p,n=memory[0x02000000];return C.string_at(p,n)
def objects():
 r=ram();found={}
 for a in range(0x36d00,0x37000,4):
  b=r[a:a+36]
  if b[5]==0x61 and b[8] in (13,14,15) and b[9:11]==bytes([0,12]):
   found[b[8]]=tuple(x-7 for x in struct.unpack_from('<hh',b,16))
 return found
def player():
 r=ram();p,n=memory[0x03000000];i=C.string_at(p,n);a=struct.unpack_from('<I',i,0x5048)[0]-0x02000000;return struct.unpack_from('<hh',r,a)
load(sys.argv[1]);lid=int(sys.argv[2]);axis=0 if sys.argv[3]=='x' else 1;target=int(sys.argv[4]);direction=sys.argv[5];out=sys.argv[6]
run(1);prev=objects().get(lid); print('initial',player(),objects())
for n in range(25):
 if prev is None or prev[axis]==target:break
 run(32,direction);run(20)
 cur=objects().get(lid);print(n,player(),objects())
 if cur==prev:break
 if cur is not None and (cur[axis]-target)*(prev[axis]-target)<0:raise ValueError("Overshoot")
 prev=cur
screenshot(out+'.png');state(out+'.state');dump()
print('final',player(),objects())
lib.retro_unload_game();lib.retro_deinit()
