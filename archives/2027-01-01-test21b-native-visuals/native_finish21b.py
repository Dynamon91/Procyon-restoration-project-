"""Test21b: authentic donor stonework, machine panels and metal texture.
Reuse pixel geometry from user's original 2018 ROM; palette adaptation only.
No map grid, collision/attributes, scripts, rosters or warps altered."""
from pathlib import Path
import struct as S,sys,hashlib,json,importlib.util,collections
from PIL import Image
src=Path(sys.argv[1]).read_bytes();p=Path(sys.argv[2]).read_bytes();r=bytearray(p)
sha=lambda b:hashlib.sha256(b).hexdigest()
assert hashlib.sha1(src).hexdigest()=='9245bb00cdea9b963910a3e1d4b9ae1a98c53921'
assert sha(p)=='88424c6cd4578e2f8c0954d980bb3b6c3c136cd52109388f109a8c373b5ba46b'
def model(path,key):
 spec=importlib.util.spec_from_file_location(key,Path(__file__).parent.parent/'test19final/source/audit_render.py')
 mod=importlib.util.module_from_spec(spec);saved=sys.argv;sys.argv=['audit_render',path];spec.loader.exec_module(mod);sys.argv=saved;return mod
d=model(sys.argv[1],'donor');cur=model(sys.argv[2],'target')
_,mansion,_=d.render(61,1);_,factory,_=d.render(45,1);_,facility,_=d.render(95,1)
u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
def indexed(im,cmap):
 im=im.convert('RGB');out=Image.new('P',im.size);out.putdata([cmap[px] for px in im.get_flattened_data()]);return out
# Explicit native donor color mappings by theme, never interpolate pixels.
SHRINE_IN={(255,238,189):4,(222,205,156):9,(189,164,115):13,(156,131,90):15,(139,115,49):6}
SHRINE_OUT={(255,238,189):5,(222,205,156):13,(189,164,115):14,(156,131,90):15,(139,115,49):6}
FIRE={(255,238,189):13,(222,205,156):14,(189,164,115):15,(156,131,90):3,(139,115,49):3}
LAB_PLATE={(205,197,189):14,(230,222,197):13,(82,82,106):3,(123,123,139):15,(164,156,164):2}
LAB_DECK={(205,197,189):13,(230,222,197):2,(82,82,106):3,(123,123,139):14,(164,156,164):15}
STEEL_TREAD={(148,164,180):5,(131,148,156):14,(131,131,139):7}
STEEL_PLATE={(205,197,189):14,(230,222,197):6,(82,82,106):3,(123,123,139):7,(164,156,164):2}
# Palette adapting authentic console pixels to poison laboratory colors.
CONSOLE={(57,57,74):3,(82,82,106):15,(180,189,180):2,(197,189,213):4,
 (255,255,255):1,(230,238,246):1,(106,197,106):5,(156,156,148):13,
 (90,123,197):11,(255,115,74):9,(98,106,123):14,(213,205,172):14,
 (164,156,164):13,(123,123,139):15}
# Native facility turbine/duct assembly colors; use nearest luminance/metal
# hue mapping to existing foundry palette, preserving source pixel edges.
def nearest(im,palette):
 cols=list(im.convert('RGB').get_flattened_data())
 out=Image.new('P',im.size)
 out.putdata([min(range(1,16),key=lambda j:sum((v-c)**2 for v,c in zip(px,palette[j])))for px in cols])
 return out
# Four native corner quadrants make a coherent 16x16 plate; not a resized or
# improvised image. Native rivet and border pixels remain crisp.
native_plate=Image.new('RGB',(16,16))
for q,mid in enumerate((0x281,0x282,0x289,0x28a)):
 x=(q%2)*8;y=(q//2)*8
 native_plate.paste(facility(mid).convert('RGB').crop((x,y,x+8,y+8)),(x,y))
allowed=[];proof=[]
for n in (75,76,77,78):
 h,l,w,ht,grid=cur.room(n,1);grid=list(grid);at=po(l+12)
 ts=po(l+20);m=po(ts+12);g=po(ts+4);attr=po(ts+20);pal=po(ts+8)
 assert all(p.count(S.pack('<I',i+0x8000000))==1 for i in (ts,m,g,pal))
 sz=int.from_bytes(p[g+1:g+4],'little');assert p[g]==16 and sz==10880
 assert all(p[g+4+i]==0 for i in range(0,sz+sz//8,9))
 gfx=bytearray(b''.join(p[g+5+i:g+13+i]for i in range(0,sz+sz//8,9)))
 def refs(mid):return list(S.unpack_from('<8H',p,m+(mid-640)*16))
 def current(mid):return list(S.unpack_from('<8H',r,m+(mid-640)*16))
 def raw8(im):return bytes(im.getpixel((x,y))|(im.getpixel((x+1,y))<<4)for y in range(8)for x in range(0,8,2))
 used={v&1023 for v in grid if v&1023>=640}|{0x28e,0x293,0x296}
 usedtiles={v&1023 for mid in used for v in refs(mid) if v&1023>=640}
 free=iter(i for i in range(640,640+len(gfx)//32)if i not in usedtiles)
 cache={};changed=set()
 def tile(im):
  z=raw8(im)
  if z not in cache:
   t=next(free);gfx[(t-640)*32:(t-639)*32]=z;cache[z]=t
  return cache[z]
 def newrefs(im,pi):
  return [(pi<<12)|tile(im.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)))for q in range(4)]
 def write(mid,rr):
  S.pack_into('<8H',r,m+(mid-640)*16,*rr);changed.add(mid)
 def basepaint(mid,img,pi,clear=False):
  rr=current(mid);rr[:4]=newrefs(img,pi)
  if clear:rr[4:]=[0]*4
  write(mid,rr)
 def baseplane(mid,pi):
  im=Image.new('P',(16,16));rr=refs(mid)
  for q,v in enumerate(rr[:4]):
   assert v>>12==pi and v&1023>=640,(n,hex(mid),hex(v))
   t=(v&1023)-640;raw=gfx[t*32:(t+1)*32];z=Image.new('P',(8,8));z.putdata([x for b in raw for x in (b&15,b>>4)])
   if v&0x400:z=z.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
   if v&0x800:z=z.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
   im.paste(z,(q%2*8,q//2*8))
  return im
 def roles_for(cells):
  roles={}
  for x,y,role in cells:
   mid=grid[y*w+x]&1023
   assert mid not in roles or roles[mid]==role,(n,hex(mid),roles.get(mid),role)
   roles[mid]=role
  mask={(x,y)for x,y,_ in cells}
  assert all((i%w,i//w)in mask for i,v in enumerate(grid)if v&1023 in roles),(n,[(i%w,i//w,hex(v&1023))for i,v in enumerate(grid)if v&1023 in roles and (i%w,i//w)not in mask][:10])
  return roles
 if n==75:
  roles=roles_for([(x,y,'in' if 4<=x<=8 and y<=8 else 'out')for y in range(3,10)for x in range(1,12)])
  for mid,role in roles.items():
   # The natural stone texture and grout are actual native mansion assets;
   # green/ochre palette adapts them to the conceptual shrine.
   img=indexed(mansion(0x284 if role=='in' or mid%3 else 0x285),SHRINE_IN if role=='in' else SHRINE_OUT)
   basepaint(mid,img,9)
 elif n==76:
  roles=roles_for([(x,y,'deck' if 4<=x<=8 and y<=8 else 'outer')for y in range(3,10)for x in range(1,12)])
  for mid,role in roles.items():
   img=indexed(native_plate,LAB_DECK if role=='deck' else LAB_PLATE)
   basepaint(mid,img,10)
  # Four original native control-panel half pieces occupy the previously
  # reconstructed pump footprint. Exact monitor wave and keypad pixels.
  for x in (2,10):
   for y,don in ((3,0x310),(4,0x318)):
    mid=grid[y*w+x]&1023
    assert all((i%w in (2,10) and i//w==y) for i,v in enumerate(grid)if v&1023==mid)
    basepaint(mid,indexed(facility(don),CONSOLE),10,clear=True)
 elif n==77:
  roles=roles_for([(x,y,'deck' if 4<=x<=8 and y<=8 else 'outer')for y in range(3,10)for x in range(1,12)])
  for mid,role in roles.items():
   # Steel tread pattern from original industrial facility; keep the exact
   # copper edge and rivet frame by adapting only the neutral steel pixels.
   if role=='deck':
    base=baseplane(mid,11);img=indexed(native_plate,STEEL_PLATE)
    for yy in range(16):
     for xx in range(16):
      if base.getpixel((xx,yy))in (14,5,7,8):base.putpixel((xx,yy),img.getpixel((xx,yy)))
    basepaint(mid,base,11)
   else:basepaint(mid,indexed(factory(0x281 if mid%3 else 0x282),STEEL_TREAD),11)
  # Native industrial fan assembly, all original gear fragments replaced.
  # Map original beige/blue facility metal to the foundry's steel tones.
  metal={(230,222,197):12,(213,205,172):6,(205,197,189):5,(123,123,139):2,
   (82,82,106):1,(197,197,148):7,(164,156,164):11,(255,255,255):4,
   (156,65,65):9,(164,189,213):12,(131,156,180):6}
  # Replace the top of the old gear panels with continuous native truss trim.
  for mid in {grid[x]&1023 for x in (1,2,3,4,8,9,10,11)}:
   assert all(i//w==0 for i,v in enumerate(grid)if v&1023==mid)
   basepaint(mid,indexed(facility(0x2d3),metal),7,clear=True)
  for x0 in (1,9):
   for dy,ids in [(0,(0x2f3,0x2f4,0x2f5)),(1,(0x2fb,0x2fc,0x2fd))]:
    for dx,don in enumerate(ids):
     x=x0+dx;y=1+dy;mid=grid[y*w+x]&1023
     peer=(9 if x0==1 else 1)+dx
     assert all((i%w in (x,peer) and i//w==y)for i,v in enumerate(grid)if v&1023==mid)
     basepaint(mid,indexed(facility(don),metal),7,clear=True)
 else:
  roles=roles_for([(x,y,'stone')for y in range(6,13)for x in range(1,12)if x not in (5,6,7)])
  for mid in roles:
   img=indexed(mansion(0x284 if mid%3 else 0x285),FIRE)
   basepaint(mid,img,8)
 new=b'\x10'+sz.to_bytes(3,'little')+b''.join(b'\0'+gfx[i:i+8]for i in range(0,sz,8));r[g:g+len(new)]=new
 assert r[attr:attr+1536]==p[attr:attr+1536] and r[h:h+28]==p[h:h+28] and r[l:l+28]==p[l:l+28]
 assert r[at:at+2*w*ht]==p[at:at+2*w*ht]
 allowed.extend([(g,g+len(new)),(m,m+384*16)])
 proof.append({'map':[1,n],'new_tiles':len(cache),'changed_metas':len(changed)})
assert all(any(lo<=i<hi for lo,hi in allowed)for i,(a,b) in enumerate(zip(p,r))if a!=b)
out=Path(sys.argv[3]);out.write_bytes(r)
out.with_suffix('.json').write_text(json.dumps({'parent_sha256':sha(p),'target_sha256':sha(r),'donors':['original 1:61 irregular native stone','original 1:45 metal tread','original 1:95 panel, control console and machinery'],'maps':proof,'geometry_attributes_events_preserved':True},indent=2))
print('target',sha(r),proof)
