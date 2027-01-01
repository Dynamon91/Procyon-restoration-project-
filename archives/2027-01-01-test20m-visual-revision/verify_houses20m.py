from walk import *
from pathlib import Path
importbattery(Path('test19e/47-eight-route618.sav'))
run(180);run(8,'START');run(90);run(8,'A');run(250);run(8,'START');run(90);run(8,'A');run(250);run(8,'A');run(250)
assert pos()==(11,89,3,36)
run(16,'D');run(16)
def walkto(tx,ty,g,n):
 for _ in range(250):
  x,y,gg,nn=pos()
  if (gg,nn)!=(g,n) or (x,y)==(tx,ty):return
  s=route(g,n,x,y,tx,ty,set());assert s,(pos(),tx,ty,dynamic(g,n))
  run(16,s[0]);run(8)
 raise Exception(pos())
walkto(49,12,3,27);run(16,'R');run(16);assert pos()[2:]==(3,15)
for x,y,n in [(12,24,11),(35,24,12),(17,23,13)]:
 walkto(x,y+1,3,15);run(16,'U');run(160);assert pos()[2:]==(34,n),pos()
 run(16,'U');run(8);walkto(4,5,34,n);run(8,'U');run(8);run(8,'A');run(120)
 screenshot(f'test20/house{n}-talk20m.png')
 for _ in range(5):run(8,'B');run(80)
 walkto(4,6,34,n);run(16,'D');run(100);run(16,'D');run(100);assert pos()[2:]==(3,15),pos()
 run(16,'D');run(8)
print('PASS: all three Kihada houses, resident dialogues and native exits')
