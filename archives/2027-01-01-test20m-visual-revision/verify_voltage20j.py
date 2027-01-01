from walk import *
from pathlib import Path
importbattery(Path('test19e/41-seven-hashibami.sav'))
run(180);run(8,'START');run(90);run(8,'A');run(250);run(8,'START');run(90);run(8,'A');run(250);run(8,'A');run(250)
assert pos()==(11,13,10,12)
def walkto(tx,ty,g,n):
 for _ in range(250):
  x,y,gg,nn=pos()
  if (gg,nn)!=(g,n) or (x,y)==(tx,ty):return
  s=route(g,n,x,y,tx,ty,set());assert s,(pos(),tx,ty,dynamic(g,n))
  run(16,s[0]);run(8)
 raise Exception(pos())
walkto(11,16,10,12);run(16,'D');run(100);run(16,'D');run(100);assert pos()[2:]==(3,6)
walkto(29,34,3,6);run(16,'U');run(120);assert pos()[2:]==(11,3);run(16,'U');run(8)
for x in (4,14):
 walkto(x,12,11,3);run(8,'U');run(8);run(8,'A');run(120);screenshot(f'test20/voltage-switch-{x}-20j.png')
 for _ in range(4):run(8,'B');run(80)
walkto(9,6,11,3);screenshot('test20/voltage-stage20j.png')
run(600);screenshot('test20/voltage-stage-stable20j.png')
walkto(9,5,11,3);run(8,'U');run(8);run(8,'A');run(100);screenshot('test20/voltage-talk20j.png')
for _ in range(5):run(8,'B');run(80)
walkto(9,16,11,3);run(16,'D');run(100);run(16,'D');run(100)
assert pos()[2:]==(3,6),pos()
print('PASS: native cold seven-badge, both switch interactions, stage stable 600 frames, leader talk and gym exit')
