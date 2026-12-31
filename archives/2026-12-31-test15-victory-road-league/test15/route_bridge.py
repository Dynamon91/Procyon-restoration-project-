"""Normal controller navigation with carried elevation on bridge metatiles."""
import sys,collections,struct,os
import harness as h,battle as b
from walk import pos,cb,overland,ram,dynamic
exec(__import__('re').sub(r'\bp\(','ptr(',open('33-mapgraph-jump.py').read().split('start=')[0]))
h.load(sys.argv[1]);h.run(1);g,n,tx,ty=map(int,sys.argv[2:6]);W,H,a,ws,cs=info(g,n)
def ev(x,y):return a[y*W+x]>>12
x,y,_,_=pos();z=int(sys.argv[6]) if len(sys.argv)>6 else ev(x,y);assert z!=15
blocked=set();recent=collections.Counter()
def path(x,y,z):
 objs=dynamic(g,n);objs.discard((x,y));warps={(v[0],v[1]) for v in ws}
 q=collections.deque([((x,y,z),'')]);seen={(x,y,z)}
 while q:
  (xx,yy,zz),s=q.popleft()
  if (xx,yy)==(tx,ty):return s
  for d,dx,dy,bd in [('U',0,-1,0x3a),('D',0,1,0x3b),('L',-1,0,0x39),('R',1,0,0x38)]:
   px,py=xx+dx,yy+dy;jump=False
   if behavior(g,n,px,py)==bd and valid(g,n,px+dx,py+dy):px+=dx;py+=dy;jump=True
   if not valid(g,n,px,py) or (px,py)in objs or ((px,py)in warps and (px,py)!=(tx,ty)) or (xx,yy,zz,d)in blocked:continue
   e=ev(px,py)
   if not jump and zz!=e and zz!=0 and e not in (0,15):continue
   nz=zz if e==15 else e
   if (px,py,nz)in seen:continue
   seen.add((px,py,nz));q.append(((px,py,nz),s+d))
 return ''
for j in range(600):
 x,y,gg,nn=pos()
 if (gg,nn)!=(g,n):print('map changed',pos());break
 if not overland():
  h.run(160);b.advance()
  if overland():continue
  typ=struct.unpack_from('<I',ram(0x02000000),0x22aac)[0]
  if b.menu()!='fight' or typ&8:print('unexpected UI',pos(),b.menu());break
  print('wild',b.battle()[1]['sp'],pos(),flush=True)
  b.cursor(3);h.press('A',170)
  for _ in range(10):
   if overland():break
   h.press('B',80)
  if not overland():break
  continue
 if (x,y)==(tx,ty):print('arrived',pos());break
 s=path(x,y,z)
 if not s:print('no path',pos(),z,'blocked',blocked);break
 d=s[0];h.run(16,d);h.run(8);nx,ny,gg,nn=pos()
 if (gg,nn)!=(g,n):break
 if (nx,ny)!=(x,y):
  if ev(nx,ny)!=15:z=ev(nx,ny)
  if j%10==0:print(j,(x,y),d,(nx,ny),z,flush=True)
 else:
  if overland():
   recent[x,y,z,d]+=1
   if recent[x,y,z,d]>=2:blocked.add((x,y,z,d));print('blocked',x,y,z,d,flush=True)
h.state('route-result.state');h.screenshot('route-result.png');h.dump();print('FINAL',pos(),z,cb(),b.menu())
