from map_render import *
from collections import deque
import sys
v,*_=read_map(12,0)
cells={(x,y) for y,row in enumerate(v) for x,z in enumerate(row) if not z&0xc00}
flags=int(sys.argv[1])
if flags&1:
 for y in [23,24,25,26]:cells.add((11,y))
if flags&2:
 for y in [16,17,18]:cells.add((29,y))
if flags&4:
 for y in [14,15,16,17]:cells.add((25,y))
px,py,bx,by,tx,ty=map(int,sys.argv[2:8]);start=((px,py),(bx,by));target=(tx,ty)
dirs=[(1,0,'R'),(-1,0,'L'),(0,1,'D'),(0,-1,'U')]
def reachable(start,block):
 q=deque([start]);seen={start:None}
 while q:
  x,y=q.popleft()
  for dx,dy,k in dirs:
   p=(x+dx,y+dy)
   if p in cells and p!=block and p not in seen:seen[p]=((x,y),k);q.append(p)
 return seen
def walk(seen,start,end):
 p=end;path=[]
 while p!=start:p,k=seen[p];path.append(k)
 return path[::-1]
q=deque([start]);seen={start:None};finish=None
while q:
 player,b=q.popleft()
 if b==target:finish=(player,b);break
 reach=reachable(player,b)
 for dx,dy,k in dirs:
  stand=(b[0]-dx,b[1]-dy);dest=(b[0]+dx,b[1]+dy)
  if stand in reach and dest in cells and (b,dest) not in seen:
   seen[(b,dest)]=((player,b),walk(reach,player,stand),k)
   q.append((b,dest))
if not finish:raise SystemExit('not found')
path=[];p=finish
while p!=start:
 prev,steps,k=seen[p];path.append((prev,p,steps,k));p=prev
from itertools import groupby
for prev,p,steps,k in path[::-1]:print(prev,'walk',[(d,len(list(g))) for d,g in groupby(steps)],'push',k,'->',p)
