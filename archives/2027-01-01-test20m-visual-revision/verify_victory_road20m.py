"""Normal-controller traversal of all seven existing Victory Road maps."""
from walk import *
from pathlib import Path
import battle as b
from collections import deque
importbattery(Path('test18/83-fourth-win-healed.sav'))
run(180);run(8,'START');run(90);run(8,'A');run(250);run(8,'START');run(90);run(8,'A');run(250);run(8,'A');run(250)
assert pos()==(5,10,13,0)
# Normal party menu: faster Voltock is moved to the first slot to make
# ordinary escape attempts more reliable. No battle flags or save writes.
run(8,'START');run(80);run(8,'R');run(30);run(8,'A');run(100)
run(8,'R');run(20);run(8,'A');run(60);run(8,'D');run(20);run(8,'A');run(60);run(8,'L');run(20);run(8,'A');run(140)
screenshot('test20/vr-party-switched-20m.png')
for _ in range(3):run(8,'B');run(80)
assert pos()==(5,10,13,0) and overland()
def settle():
 if overland():return
 run(160);b.advance()
 if overland():return
 assert b.menu()=='fight'
 typ=struct.unpack_from('<I',ram(0x02000000),0x22aac)[0];assert not typ&8
 print('wild',b.battle()[1]['sp'],pos(),flush=True)
 for attempt in range(8):
  if overland():break
  b.advance()
  if b.menu()!='fight':break
  b.cursor(3);run(8,'A');run(170)
  for _ in range(10):
   if overland() or b.menu()=='fight':break
   run(8,'B');run(80)
 assert overland(),(pos(),b.menu(),b.battle())
def simple(tx,ty,g,n):
 for _ in range(150):
  x,y,gg,nn=pos()
  if (gg,nn)!=(g,n) or (x,y)==(tx,ty):return
  s=route(g,n,x,y,tx,ty,set());assert s,(pos(),tx,ty)
  run(16,s[0]);run(8);settle()
 raise Exception(pos())
simple(12,16,13,0);run(16,'D');run(120);assert pos()[2:]==(3,9)
simple(18,16,3,9);run(16,'U');run(400);assert pos()[2:]==(1,39),pos()
steps={'U':(0,-1),'D':(0,1),'L':(-1,0),'R':(1,0)}
def travel(g,n,tx,ty,dest):
 W,H,A,warps=mapinfo(g,n);x,y,gg,nn=pos();assert (gg,nn)==(g,n)
 e=A[y*W+x]>>12;assert e not in (0,15)
 head=u(u(0x316758+g*4)+n*4);lay=u(head);tsets=[u(lay+16),u(lay+20)]
 def beh(x,y):
  if not (0<=x<W and 0<=y<H):return -1
  m=A[y*W+x]&0x3ff;t=tsets[m>=640];return r[u(t+20)+(m-(640 if m>=640 else 0))*4]
 def valid(x,y):
  return 0<=x<W and 0<=y<H and not A[y*W+x]&0xc00 and beh(x,y)!=0x15
 def find(x,y,e,blocked):
  Q=deque([((x,y,e),'')]);seen={(x,y,e)};o=dynamic(g,n);o.discard((x,y))
  while Q:
   (x,y,e),s=Q.popleft()
   if (x,y)==(tx,ty):return s
   for d,(dx,dy) in steps.items():
    xx,yy=x+dx,y+dy;jump=False
    if beh(xx,yy)=={'U':0x3a,'D':0x3b,'L':0x39,'R':0x38}[d] and valid(xx+dx,yy+dy):xx+=dx;yy+=dy;jump=True
    if not valid(xx,yy) or (xx,yy) in o or (xx,yy) in warps and (xx,yy)!=(tx,ty) or (x,y,xx,yy) in blocked:continue
    en=A[yy*W+xx]>>12
    if not jump and en not in (0,15,e) and e!=0:continue
    if en==15:en=e
    q=(xx,yy,en)
    if q not in seen:seen.add(q);Q.append((q,s+d))
  return ''
 blocked=set()
 for _ in range(500):
  x,y,gg,nn=pos()
  if (gg,nn)!=(g,n):break
  settle()
  if (x,y)==(tx,ty):
   run(120)
   if pos()[2:]==(g,n):run(8,'A');run(120)
   break
  s=find(x,y,e,blocked);assert s,(pos(),e,tx,ty,blocked)
  d=s[0];dx,dy=steps[d];run(16,d);run(8);xx,yy,gg,nn=pos()
  if (gg,nn)!=(g,n):run(120);break
  if (xx,yy)==(x,y):
   if overland():blocked.add((x,y,x+dx,y+dy))
  else:
   en=A[yy*W+xx]>>12
   if en!=15:e=en
 else:raise Exception(pos())
 assert pos()[2:]==dest,(pos(),dest,tx,ty)
 run(240);screenshot(f'test20/vr{dest[0]}-{dest[1]}-from-{n}-20m.png')
 print('transition',g,n,'to',pos(),flush=True)
screenshot('test20/vr39-enter-20m.png')
travel(1,39,29,5,(1,40))
travel(1,40,39,13,(1,41))
travel(1,41,4,5,(1,62))
travel(1,62,27,7,(3,64))
travel(3,64,11,38,(2,55))
travel(2,55,15,83,(3,65))
travel(3,65,56,6,(1,62))
print('PASS: all seven native Victory Road map transitions by ordinary controller')
