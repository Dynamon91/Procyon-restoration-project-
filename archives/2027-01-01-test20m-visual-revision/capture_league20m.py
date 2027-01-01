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
walkto(12,9,13,0);screenshot('test20/lobby-center20m.png');walkto(12,3,13,0);screenshot('test20/lobby-portal20m.png');run(8,'U');run(8);run(8,'A');run(180);run(8,'A');run(180)
for n in (75,76,77):
 assert pos()[2:]==(1,n),pos()
 run(16,'U');run(8);screenshot(f'test20/entry{n}-20e.png')
 walkto(6,6,1,n);assert pos()==(6,6,1,n);screenshot(f'test20/center{n}-20e.png')
 walkto(6,3,1,n);screenshot(f'test20/league-wall{n}-20m.png');run(8,'U');run(8);run(8,'A');run(180)
 assert pos()[2:]==(1,n+1),pos();screenshot(f'test20/exit{n}-20e.png')
print('PASS: independent cold Continue, reception portal, central areas 75,76,77 and native exit 78')
# Normal walk from the 4th chamber's right-side entrance around the corridor.
assert pos()[2:]==(1,78),pos()
run(16,'U');run(8)
print('fire entry',pos())
walkto(17,19,1,78);screenshot('test20/fire-corridor20e.png')
walkto(7,19,1,78);screenshot('test20/fire-statues20e.png')
walkto(6,9,1,78);screenshot('test20/center78-20e.png')
print('fire center',pos())
walkto(6,6,1,78);screenshot('test20/league-wall78-20m.png');run(8,'U');run(8);run(8,'A');run(180)
assert pos()[2:]==(1,79),pos();screenshot('test20/exit78-20e.png')
print('PASS: fourth chamber corridor, restored statue bases, arena and exit to Champion')
run(16,'U');run(8)
walkto(6,7,1,79);screenshot('test20/center79-20e.png')
print('PASS: Champion entrance, corridor and center',pos())

walkto(6,4,1,79);screenshot('test20/league-wall79-20m.png')
