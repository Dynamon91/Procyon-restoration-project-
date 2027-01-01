"""Test20e: room 1:79 Champion ceremonial hall; private tiles only.
Physical geometry, door scripts, movement, event objects and trainer team unchanged.
"""
from pathlib import Path
import struct as S,sys,hashlib,json
from PIL import Image,ImageDraw
p=Path(sys.argv[1]).read_bytes();r=bytearray(p)
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(p)=='260e5daa2ba96dc5d1a39e1ae2abacc8498812a43fec79d9fc13d635ea18a719'
u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
h=po(po(0x316758+4)+79*4);l=po(h);w,ht=S.unpack_from('<II',p,l);assert(w,ht)==(13,20)
at=po(l+12);grid=list(S.unpack_from('<260H',p,at));old=grid[:]
ts=po(l+20);m=po(ts+12);g=po(ts+4);attr=po(ts+20)
sz=int.from_bytes(p[g+1:g+4],'little');assert p[g]==16 and sz==10880
assert all(p[g+4+i]==0 for i in range(0,sz+sz//8,9))
gfx=bytearray(b''.join(p[g+5+i:g+13+i]for i in range(0,sz+sz//8,9)))
def refs(mid):return list(S.unpack_from('<8H',p,m+(mid-640)*16))
def raw8(im):return bytes(im.getpixel((x,y))|(im.getpixel((x+1,y))<<4)for y in range(8)for x in range(0,8,2))
used={v&1023 for v in grid if v&1023>=640}|{0x28e,0x293,0x296}
usedtiles={v&1023 for mid in used for v in refs(mid) if v&1023>=640}
free=iter(i for i in range(640,640+len(gfx)//32)if i not in usedtiles)
freemetas=[i for i in range(640,1024)if i not in used]
cache={};metacache={}
def tile(im):
 z=raw8(im)
 if z not in cache:
  t=next(free);gfx[(t-640)*32:(t-639)*32]=z;cache[z]=t
 return cache[z]
def remap(x,y,im,pi,overlay=True,prop=None,proppi=None):
 k=y*w+x;src=old[k]&1023;rr=refs(src)
 for q in range(4):rr[q]=pi<<12|tile(im.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)))
 if not overlay:rr[4:]=[0]*4
 if prop is not None:
  for q in range(4):rr[q+4]=(pi if proppi is None else proppi)<<12|tile(prop.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)))
 aa=p[attr+(src-640)*4:attr+(src-639)*4]
 key=(tuple(rr),aa)
 if key not in metacache:
  mid=next(i for i in freemetas if p[attr+(i-640)*4:attr+(i-639)*4]==aa);freemetas.remove(mid);metacache[key]=mid
  S.pack_into('<8H',r,m+(mid-640)*16,*rr)
  assert r[attr+(mid-640)*4:attr+(mid-639)*4]==aa
 grid[k]=(old[k]&~1023)|metacache[key]
# Preserve the original octagonal room silhouette and border geometry, stairs,
# doorway, all floor elevations and event tables. Only interior decorative art.
# Luxurious navy/blue tessellated mosaic flanks a single uninterrupted runner.
mosaic=Image.new('P',(16,16),3);md=ImageDraw.Draw(mosaic)
# Interlocking blue geometry: diamond lattice joins exactly across tile edges.
md.line((0,8,8,0,15,7,8,15,0,8),fill=1)
md.line((0,9,8,1,14,7),fill=9)
md.polygon([(8,4),(12,8),(8,12),(4,8)],outline=1)
md.line((8,5,11,8),fill=9)
md.point((8,8),fill=9)
md.line((0,0,3,3),fill=1);md.line((12,12,15,15),fill=1)
md.line((15,0,12,3),fill=1);md.line((3,12,0,15),fill=1)
for y in range(7,11):
 for x in (3,4,8,9):
  remap(x,y,mosaic,12,overlay=False)
# Runner connects the existing bridge to the north stairs. Thin gilt braid and
# muted repeating embroidered medallions instead of the giant arena Pokéball.
runner=Image.new('P',(48,15*16),1);dr=ImageDraw.Draw(runner)
dr.rectangle((0,0,47,239),fill=15);dr.rectangle((2,0,45,239),fill=10)
dr.rectangle((4,0,43,239),fill=3);dr.rectangle((6,0,41,239),fill=1)
for y in range(0,240,8):
 for x in (4,43):
  dr.point((x,y+1),fill=13);dr.point((x+(1 if x==4 else -1),y+2),fill=10)
  dr.point((x,y+3),fill=13)
for y in range(8,240,16):
 x=24
 dr.polygon([(x,y-3),(x+3,y),(x,y+3),(x-3,y)],outline=3)
 dr.point((x,y),fill=9)
 for x in (13,35):dr.point((x,y),fill=3)
for y in range(5,20):
 for x in (5,6,7):
  if x==6 and y>=14:continue
  remap(x,y,runner.crop(((x-5)*16,(y-5)*16,(x-4)*16,(y-4)*16)),12,overlay=False)
# 0x3cd has a special native warp-related attribute. It is shared only by the
# straight approach's six center cells: replace graphics in its own ID, not attrs.
assert all(i%13==6 and i//13>=14 for i,v in enumerate(old) if v&1023==0x3cd)
rr=refs(0x3cd);im=runner.crop((16,16,32,32))
for q in range(4):rr[q]=12<<12|tile(im.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)))
rr[4:]=[0]*4
S.pack_into('<8H',r,m+(0x3cd-640)*16,*rr)
# Stone urn/pedestal sprite replaces the green-lit capsule-shaped ornament.
# Original props are six 8px halves repeated four times; replace only those
# foreground refs, keeping angled wall/floor geometry and all other layers exact.
urn=Image.new('P',(16,24),0);ud=ImageDraw.Draw(urn)
ud.ellipse((1,19,14,23),fill=1)
ud.rectangle((3,18,12,21),fill=6,outline=2);ud.line((4,18,11,18),fill=4)
ud.polygon([(5,13),(10,13),(11,18),(4,18)],fill=5,outline=2)
ud.ellipse((1,1,14,15),fill=5,outline=2)
ud.ellipse((2,1,13,7),fill=4,outline=2)
ud.ellipse((4,2,11,5),fill=7,outline=5)
ud.line((3,8,4,11,6,13),fill=4);ud.line((11,8,10,12),fill=6)
ud.line((5,15,10,15),fill=8)
propids={0x33d:(0,0),0x33e:(8,0),0x34d:(0,8),0x34e:(8,8),0x35d:(0,16),0x35e:(8,16)}
for mid in sorted(used):
 rr=refs(mid);dirty=False
 for i in range(4,8):
  v=rr[i];ix=v&1023
  if ix not in propids:continue
  x,y=propids[ix];rr[i]=(7<<12)|(v&0xc00)|tile(urn.crop((x,y,x+8,y+8)));dirty=True
 if dirty:S.pack_into('<8H',r,m+(mid-640)*16,*rr)
S.pack_into('<260H',r,at,*grid)
new=b'\x10'+sz.to_bytes(3,'little')+b''.join(b'\0'+gfx[i:i+8]for i in range(0,sz,8))
r[g:g+len(new)]=new
for a,b in zip(old,grid):
 assert a>>10==b>>10
 if a&1023>=640:assert p[attr+((a&1023)-640)*4:attr+((a&1023)-639)*4]==r[attr+((b&1023)-640)*4:attr+((b&1023)-639)*4]
 else:assert a==b
assert r[h:h+28]==p[h:h+28] and r[l:l+28]==p[l:l+28]
allowed=[(at,at+520),(g,g+len(new)),(m,m+384*16)]
assert all(any(lo<=i<hi for lo,hi in allowed) for i,(a,b) in enumerate(zip(p,r)) if a!=b)
out=Path(sys.argv[2]);out.write_bytes(r)
print('target',sha(r),'new tiles',len(cache),'metatiles',len(metacache))
out.with_suffix('.json').write_text(json.dumps({'room':'1:79','parent_sha256':sha(p),'target_sha256':sha(r),'new_8px_tiles':len(cache),'new_metatiles':len(metacache),'geometry_and_per_cell_attributes':'identical','changed_cells':sum(a!=b for a,b in zip(old,grid))},indent=2))
