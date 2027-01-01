"""Normal controller navigation with native per-cell elevations (read-only map data)."""
import sys,collections,struct
import harness as h,battle as b
from walk import pos,cb,overland,ram,mapinfo,dynamic
h.load(sys.argv[1]);h.run(1);g,n,tx,ty=map(int,sys.argv[2:6]);W,H,A,warps=mapinfo(g,n)
x,y,_,_=pos();e=A[y*W+x]>>12;assert e not in (0,15),'Specify start on normal elevation'
steps={'U':(0,-1),'D':(0,1),'L':(-1,0),'R':(1,0)}
rom=h.rombytes;u=lambda off:struct.unpack_from('<I',rom,off)[0];po=lambda off:u(off)-0x8000000
head=po(po(0x316758+g*4)+n*4);lay=po(head);tsets=[po(lay+16),po(lay+20)]
def beh(x,y):
 if not (0<=x<W and 0<=y<H):return -1
 m=A[y*W+x]&0x3ff;t=tsets[m>=640];return rom[po(t+20)+(m-(640 if m>=640 else 0))*4]
def valid(x,y):
 return 0<=x<W and 0<=y<H and not A[y*W+x]&0xc00 and beh(x,y)!=0x15
def route(x,y,e,blocked):
 Q=collections.deque([((x,y,e),'')]);seen={(x,y,e)};o=dynamic(g,n);o.discard((x,y))
 while Q:
  (x,y,e),s=Q.popleft()
  if (x,y)==(tx,ty):return s
  for d,(dx,dy) in steps.items():
   xx,yy=x+dx,y+dy; jump=False
   if beh(xx,yy)=={'U':0x3a,'D':0x3b,'L':0x39,'R':0x38}[d] and valid(xx+dx,yy+dy):xx+=dx;yy+=dy;jump=True
   if not valid(xx,yy) or (xx,yy) in o or (xx,yy) in warps and (xx,yy)!=(tx,ty) or (x,y,xx,yy) in blocked:continue
   t=A[yy*W+xx];en=t>>12
   if not jump and en not in (0,15,e) and e!=0:continue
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
  for attempt in range(6):
   if overland():break
   b.advance()
   if b.menu()!='fight':break
   b.cursor(3);h.press('A',170)
   for _ in range(10):
    if overland() or b.menu()=='fight':break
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
h.state('test19m/bridge-result.state');h.screenshot('test19m/bridge-result.png');print('FINAL',pos(),cb(),b.menu())
