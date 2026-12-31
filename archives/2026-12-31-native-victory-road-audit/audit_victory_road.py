"""Read-only native layout/warp audit. Does not connect any maps."""
from pathlib import Path
import struct,hashlib,collections,json,sys
source=Path(sys.argv[1]).read_bytes();current=Path(sys.argv[2]).read_bytes()
assert hashlib.sha1(source).hexdigest()=='9245bb00cdea9b963910a3e1d4b9ae1a98c53921'
u=lambda p,a:struct.unpack_from('<I',p,a)[0]
po=lambda p,a:u(p,a)-0x8000000
def read(p,g,n):
 h=po(p,po(p,0x316758+g*4)+n*4);l=po(p,h);w,ht=struct.unpack_from('<II',p,l);a=struct.unpack_from('<%dH'%(w*ht),p,po(p,l+12))
 attrs=[po(p,po(p,l+i)+20)for i in [16,20]]
 def beh(x,y):
  if not(0<=x<w and 0<=y<ht):return -1
  m=a[y*w+x]&0x3ff;i=int(m>=640);return u(p,attrs[i]+4*(m-640*i))&255
 return h,l,w,ht,a,beh
def audit(g,n):
 h,l,w,ht,a,beh=read(source,g,n);ch,cl,cw,cht,ca,cb=read(current,g,n)
 assert (w,ht,a)==(cw,cht,ca)
 assert not u(source,h+4) and not u(current,ch+4)
 def valid(x,y):
  return 0<=x<w and 0<=y<ht and not a[y*w+x]&0xc00
 def elevation(x,y):return a[y*w+x]>>12
 def edges(x,y):
  for dx,dy,ledge in ((0,-1,0x3a),(0,1,0x3b),(-1,0,0x39),(1,0,0x38)):
   xx,yy=x+dx,y+dy
   if beh(xx,yy)==ledge and valid(xx+dx,yy+dy):yield xx+dx,yy+dy;continue
   if valid(xx,yy) and (elevation(x,y)==elevation(xx,yy) or elevation(x,y) in (0,15) or elevation(xx,yy) in (0,15)):yield xx,yy
 warps=[(x,y,beh(x,y),a[y*w+x])for y in range(ht)for x in range(w)if beh(x,y)in (0x60,0x61,0x65,0x84)]
 # Directed static reachability per warp; no assumptions about missing events or runtime collisions.
 results=[]
 for x,y,b,t in warps:
  q=collections.deque([(x,y)]);seen={(x,y)}
  while q:
   xx,yy=q.popleft()
   for nx,ny in edges(xx,yy):
    if (nx,ny)not in seen:seen.add((nx,ny));q.append((nx,ny))
  results.append(dict(x=x,y=y,behavior=hex(b),tile=hex(t),reachable_cells=len(seen),reachable_warp_tiles=[(xx,yy)for xx,yy,_,_ in warps if (xx,yy)in seen and (xx,yy)!=(x,y)]))
 return dict(map=[g,n],size=[w,ht],header=hex(h),layout=hex(l),section=hex(source[h+20]),events='NULL',connections=hex(u(source,h+12)),tile_sha256=hashlib.sha256(struct.pack('<%dH'%len(a),*a)).hexdigest(),unchanged_in_test14=True,warp_candidates=results)
data=[audit(g,n)for g,n in [(1,39),(1,40),(1,41),(1,62),(2,55),(3,64),(3,65)]]
print(json.dumps(data,indent=2))
