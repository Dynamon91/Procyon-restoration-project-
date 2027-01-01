"""Normal controller navigation with native per-cell elevations (read-only map data)."""
import sys,collections,struct
import harness as h,battle as b
from walk import pos,cb,overland,ram,mapinfo,dynamic
h.load(sys.argv[1]);h.run(1);g,n,tx,ty=map(int,sys.argv[2:6]);W,H,A,warps=mapinfo(g,n)
x,y,_,_=pos();e=A[y*W+x]>>12;assert e not in (0,15),'Specify start on normal elevation'
steps={'U':(0,-1),'D':(0,1),'L':(-1,0),'R':(1,0)}
def route(x,y,e,blocked):
 Q=collections.deque([((x,y,e),'')]);seen={(x,y,e)};o=dynamic(g,n);o.discard((x,y))
 while Q:
  (x,y,e),s=Q.popleft()
  if (x,y)==(tx,ty):return s
  for d,(dx,dy) in steps.items():
   xx,yy=x+dx,y+dy
   if not (0<=xx<W and 0<=yy<H) or (xx,yy) in o or (xx,yy) in warps and (xx,yy)!=(tx,ty) or (x,y,xx,yy) in blocked:continue
   t=A[yy*W+xx];en=t>>12
   if t&0xc00 or (en not in (0,15,e) and e!=0) or (t&0x3ff)==0x12b:continue
   if en==15:en=e
   p=(xx,yy,en)
   if p not in seen:seen.add(p);Q.append((p,s+d))
 return ''
blocked=set()
for k in range(500):
 x,y,gg,nn=pos()
 if (gg,nn)!=(g,n):print('map changed',pos());break
 if not overland():
  h.run(160);b.advance()
  if overland():continue
  typ=struct.unpack_from('<I',ram(0x02000000),0x22aac)[0]
  if b.menu()!='fight' or typ&8:print('unexpected',pos(),b.menu());break
  print('wild',b.battle()[1]['sp'],pos(),flush=True)
  b.cursor(3);h.press('A',170)
  for _ in range(10):
   if overland():break
   h.press('B',80)
  if not overland():print('escape failed');break
  continue
 if (x,y)==(tx,ty):print('arrived',pos());break
 s=route(x,y,e,blocked)
 if not s:print('no route',pos(),e,blocked);break
 d=s[0];dx,dy=steps[d];h.run(16,d);h.run(8);xx,yy,gg,nn=pos()
 if (gg,nn)!=(g,n):print('warp',pos());break
 if (xx,yy)==(x,y):
  if overland():blocked.add((x,y,x+dx,y+dy))
 else:
  en=A[yy*W+xx]>>12
  if en!=15:e=en
 if k%10==0:print(k,x,y,e,d,pos(),flush=True)
h.state('test18/67-elevation-result.state');h.screenshot('test18/67-elevation-result.png');print('FINAL',pos(),cb(),b.menu())
