from walk import *
from pathlib import Path
importbattery(Path('test18/83-fourth-win-healed.sav'))
run(180);run(8,'START');run(90);run(8,'A');run(250);run(8,'START');run(90);run(8,'A');run(250);run(8,'A');run(250)
assert pos()==(5,10,13,0)
def walkto(tx,ty,g,n):
 for _ in range(100):
  x,y,gg,nn=pos()
  if (gg,nn)!=(g,n) or (x,y)==(tx,ty):return
  s=route(g,n,x,y,tx,ty,set());assert s,(pos(),tx,ty,dynamic(g,n))
  run(16,s[0]);run(8)
 raise Exception(pos())
walkto(12,3,13,0);run(8,'U');run(8);run(8,'A');run(180);run(8,'A');run(180)
assert pos()[2:]==(1,75),pos();run(16,'U');run(8);screenshot('test20/entry75.png')
walkto(6,6,1,75);assert pos()==(6,6,1,75);screenshot('test20/center75.png')
walkto(6,3,1,75);run(8,'U');run(8);run(8,'A');run(180)
assert pos()[2:]==(1,76);screenshot('test20/exit75.png')
print('PASS: independent cold Continue, reception portal, central area, native exit 1:76')
