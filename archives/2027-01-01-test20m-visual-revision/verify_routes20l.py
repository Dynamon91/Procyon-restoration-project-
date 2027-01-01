from walk import *
from pathlib import Path
import battle as b
importbattery(Path('test19e/42-rocksmash-route614.sav'))
run(180);run(8,'START');run(90);run(8,'A');run(250);run(8,'START');run(90);run(8,'A');run(250);run(8,'A');run(250)
assert pos()==(17,9,3,33)
seen=[]
def settle():
 if overland():return
 run(160);b.advance()
 if overland():return
 assert b.menu()=='fight'
 typ=struct.unpack_from('<I',ram(0x02000000),0x22aac)[0];assert not typ&8
 for attempt in range(6):
  if overland():break
  b.advance()
  if b.menu()!='fight':break
  b.cursor(3);run(8,'A');run(170)
  for _ in range(10):
   if overland() or b.menu()=='fight':break
   run(8,'B');run(80)
 assert overland(),(pos(),b.menu())
def walkto(tx,ty,n):
 for _ in range(350):
  x,y,g,nn=pos();assert(g,nn)==(3,n),(pos(),n)
  if (x,y)==(tx,ty):return
  s=route(3,n,x,y,tx,ty,set());assert s,(pos(),tx,ty,dynamic(3,n))
  run(16,s[0]);run(8);settle()
 raise Exception(pos())
def cross(x,y,n,d,dest):
 walkto(x,y,n);screenshot(f'test20/route{n}-out-{dest}-20l.png')
 run(16,d);run(30);settle()
 assert pos()[2:]==(3,dest),(pos(),n,dest)
 screenshot(f'test20/route{dest}-in-{n}-20l.png');seen.append((n,dest));print('cross',n,dest,pos(),flush=True)
cross(0,9,33,'L',25)
walkto(15,8,25);screenshot('test20/route25-sand-20l.png')
cross(9,39,25,'D',38)
cross(0,24,38,'L',34)
cross(0,10,34,'L',15)
cross(23,39,15,'D',30)
walkto(11,58,30);screenshot('test20/route30-meadow-20l.png')
cross(11,119,30,'D',28)
walkto(25,12,28);screenshot('test20/route28-sand-20l.png')
cross(0,12,28,'L',43)
cross(5,0,43,'U',1)
walkto(25,25,1);screenshot('test20/route1-garden-20l.png')
cross(25,39,1,'D',43)
cross(23,30,43,'R',28)
cross(89,12,28,'R',26)
cross(0,11,26,'L',28)
cross(43,0,28,'U',30)
cross(11,0,30,'U',15)
cross(0,18,15,'L',27)
cross(7,0,27,'U',36)
walkto(20,15,36);walkto(20,12,36);screenshot('test20/route36-pond-20l.png')
cross(19,0,36,'U',9)
print('PASS: native crossings through all 8 restored routes and optional clearing',seen)
