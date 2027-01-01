from walk import *
from pathlib import Path
importbattery(Path('test18/83-fourth-win-healed.sav'))
run(180);run(8,'START');run(90);run(8,'A');run(250);run(8,'START');run(90);run(8,'A');run(250);run(8,'A');run(250)
assert pos()==(5,10,13,0);screenshot('test20/lobby20g-cold.png')
run(8,'U');run(8);run(8,'A');run(120)
screenshot('test20/lobby20g-nurse.png')
for _ in range(7):run(8,'A');run(100)
run(200);screenshot('test20/lobby20g-healed.png')
for _ in range(5):run(8,'B');run(80)
def walkto(tx,ty,g,n):
 for _ in range(150):
  x,y,gg,nn=pos()
  if (gg,nn)!=(g,n) or (x,y)==(tx,ty):return
  s=route(g,n,x,y,tx,ty,set());assert s,(pos(),tx,ty,dynamic(g,n))
  run(16,s[0]);run(8)
 raise Exception(pos())
walkto(19,10,13,0)
run(8,'U');run(8);run(8,'A');run(100);screenshot('test20/lobby20g-shop.png')
run(8,'A');run(140);screenshot('test20/lobby20g-stock.png')
for _ in range(5):run(8,'B');run(100)
walkto(12,16,13,0);run(16,'D');run(120);assert pos()[2:]==(3,9)
screenshot('test20/pond-exterior1.png');run(120);screenshot('test20/pond-exterior2.png')
walkto(8,9,3,9);screenshot('test20/pond-left.png')
walkto(15,9,3,9);screenshot('test20/pond-right.png')
walkto(18,16,3,9);assert pos()==(18,16,3,9)
walkto(11,7,3,9);run(16,'U');run(150);assert pos()[2:]==(13,0)
print('PASS: native cold lobby, nurse, shop stock, exterior two ponds, eastern cave approach and return')
