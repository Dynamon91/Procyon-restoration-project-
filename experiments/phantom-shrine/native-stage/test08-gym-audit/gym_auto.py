"""Private native-input boulder route planner; no memory writes."""
from pathlib import Path
import sys,ctypes as C,struct
from collections import deque
exec(Path("harness.py").read_text().split("# command form:")[0])
from map_render import read_map
def ram():
 p,n=memory[0x02000000];return C.string_at(p,n)
def player():
 r=ram();p,n=memory[0x03000000];i=C.string_at(p,n);a=struct.unpack_from('<I',i,0x5048)[0]-0x02000000;return struct.unpack_from('<hh',r,a)
def objects():
 r=ram();found={}
 for a in range(0x36d90,0x36d90+36*16,36):
  b=r[a:a+36]
  if b[0]&1 and b[9:11]==bytes([0,12]) and b[5] not in (0,255) and b[8] not in (0,255):
   found[b[8]]=(b[5],tuple(x-7 for x in struct.unpack_from('<hh',b,16)))
 return found
def mapcells(flags):
 v,*_=read_map(12,0);cells={(x,y) for y,row in enumerate(v) for x,z in enumerate(row) if not z&0xc00}
 if flags&1:
  for y in [23,24,25,26]:cells.add((11,y))
 if flags&2:
  for y in [16,17,18]:cells.add((29,y))
 if flags&4:
  for y in [14,15,16,17]:cells.add((25,y))
 return cells
dirs=[(1,0,'R'),(-1,0,'L'),(0,1,'D'),(0,-1,'U')]
def reach(p,b,cells):
 q=deque([p]);seen={p:None}
 while q:
  x,y=q.popleft()
  for dx,dy,k in dirs:
   z=(x+dx,y+dy)
   if z in cells and z!=b and z not in seen:seen[z]=((x,y),k);q.append(z)
 return seen
def walk(seen,start,end):
 p=end;res=[]
 while p!=start:p,k=seen[p];res.append(k)
 return res[::-1]
def plan(player,b,target,cells):
 start=(player,b);q=deque([start]);seen={start:None};finish=None
 while q:
  p,b=q.popleft()
  if b==target:finish=(p,b);break
  reachable=reach(p,b,cells)
  for dx,dy,k in dirs:
   stand=(b[0]-dx,b[1]-dy);dest=(b[0]+dx,b[1]+dy);state=(b,dest)
   if stand in reachable and dest in cells and state not in seen:
    seen[state]=((p,b),walk(reachable,p,stand),k,dest);q.append(state)
 if finish is None:return None
 cur=finish;steps=[]
 while cur!=start:
  prev,w,k,dest=seen[cur];steps.append((w,k,dest));cur=prev
 return steps[::-1]
load(sys.argv[1]);lid=int(sys.argv[2]);flags=int(sys.argv[3]);target=tuple(map(int,sys.argv[4:6]));out=sys.argv[6];run(1)
base=mapcells(flags)
for attempt in range(100):
 objs=objects();p=player();rec=objs.get(lid)
 print('step',attempt,p,objs,flush=True)
 if rec is None or rec[1]==target:break
 b=rec[1]
 # Keep geometric collisions and visible NPCs, with no modification to game RAM.
 cells=base-{x[1] for l,x in objs.items() if l!=lid};cells.add(p);cells.add(b)
 steps=plan(p,b,target,cells)
 if not steps:
  print('no route',flush=True);break
 w,k,dest=steps[0]
 mismatch=False
 for button in w:
  old=player();dx,dy=next((x,y) for x,y,z in dirs if z==button)
  run(16,button);run(20)
  if player()!=(old[0]+dx,old[1]+dy):
   print('walk stopped',old,button,player(),flush=True);mismatch=True;break
 if mismatch:break
 run(32,k);run(30)
 obj=objects().get(lid)
 if obj is None:break
 if obj[1]!=dest:
  print('push stopped',b,k,dest,obj,flush=True);break
run(120)
screenshot(out+'.png');state(out+'.state');dump();print('final',player(),objects(),flush=True)
lib.retro_unload_game();lib.retro_deinit()
