from walk import *
from pathlib import Path
import battle as b
importbattery(Path('test19e/49-cosmo-futaai-healed.sav'))
run(180);run(8,'START');run(90);run(8,'A');run(250);run(8,'START');run(90);run(8,'A');run(250);run(8,'A');run(250)
assert pos()==(15,17,3,14)
def settle():
 if overland():return
 run(160);b.advance()
 if overland():return
 assert b.menu()=='fight'
 typ=struct.unpack_from('<I',ram(0x02000000),0x22aac)[0];assert not typ&8
 print('native wild encounter',b.battle()[1]['sp'],pos(),flush=True)
 screenshot('test20/shrine-wild20k.png')
 for attempt in range(6):
  if overland():break
  b.advance()
  if b.menu()!='fight':break
  b.cursor(3);run(8,'A');run(170)
  for _ in range(10):
   if overland() or b.menu()=='fight':break
   run(8,'B');run(80)
 assert overland(),(pos(),b.menu())
def walkto(tx,ty,g,n):
 for _ in range(300):
  x,y,gg,nn=pos()
  if (gg,nn)!=(g,n) or (x,y)==(tx,ty):return
  s=route(g,n,x,y,tx,ty,set());assert s,(pos(),tx,ty,dynamic(g,n))
  run(16,s[0]);run(8);settle()
 raise Exception(pos())
walkto(10,7,3,14);run(16,'U');run(180);assert pos()[2:]==(1,59)
run(16,'U');run(8);walkto(21,4,1,59);screenshot('test20/shrine-door20k.png')
run(16,'U');run(180);run(16,'U');run(180);assert pos()[2:]==(1,60),pos()
run(16,'U');run(8);walkto(7,4,1,60);run(16,'U');run(180);run(16,'U');run(180);assert pos()[2:]==(1,61),pos()
run(16,'U');run(8);walkto(7,8,1,61);screenshot('test20/shrine-seal20k.png');print('seal',pos(),dynamic(1,61))
walkto(7,6,1,61);run(8,'U');run(8);run(8,'A');run(150);screenshot('test20/shrine-aran20k.png')
for _ in range(5):run(8,'B');run(80)
walkto(9,4,1,61);run(8,'U');run(8);run(8,'A');run(150);screenshot('test20/shrine-altar20k.png')
for _ in range(5):run(8,'B');run(80)
walkto(7,11,1,61);run(16,'D');run(180);run(16,'D');run(180);assert pos()[2:]==(1,60),pos()
print('PASS: native Shrine 59→60→61, normal wild encounter escape, post-battle Aran and altar dialogue, exit')
