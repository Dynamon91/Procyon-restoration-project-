"""Normal controller movement and fleeing non-target wild encounters; no RAM writes."""
import harness as h,battle as b
from walk import pos,overland
import sys
h.load(sys.argv[1]);h.run(1);target={int(x)for x in sys.argv[2:]}
# Route within the native floor near entrance; alternate left/right along a safe row.
if pos()[:2]==(40,11):h.run(16,'U');h.run(20)
x0,y0,g,n=pos();print('start',pos(),flush=True)
for j in range(1200):
 if not overland():
  h.run(150);b.advance()
  if not overland():
   a,e=b.battle();print('encounter',j,e['sp'],e['level'],flush=True)
   if e['sp'] in target and b.menu()=='fight':
    h.state('test17/target-wild.state');h.screenshot('test17/target-wild.png');h.dump();print('FOUND',e);break
   if b.menu()!='fight':print('unexpected UI',b.menu());break
   b.cursor(3);h.press('A',170)
   for _ in range(10):
    if overland():break
    h.press('B',80)
   if not overland():print('escape not complete');break
  continue
 x,y,gg,nn=pos();assert (gg,nn)==(g,n)
 d='R' if x<=x0 else 'L';h.run(16,d);h.run(8)
else:print('NO TARGET')
