"""Visual-only fire corridor runner and Champion marble banners.
Textile overlays are new reconstruction C. Native geometry and every behavior retained.
"""
from pathlib import Path
import struct as S,sys,hashlib,json
from PIL import Image,ImageDraw
p=Path(sys.argv[1]).read_bytes();out=Path(sys.argv[2]);sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(p)=='e530378ff7111367c7c3fbebace58028a0b0055ffbf0e9f956a837533d1689a5'
r=bytearray(p);u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
def raw8(im):return bytes(im.getpixel((x,y))|(im.getpixel((x+1,y))<<4)for y in range(8)for x in range(0,8,2))
allowed=[];proof=[]
for n in (78,79):
 h=po(po(0x316758+4)+n*4);l=po(h);w,ht=S.unpack_from('<II',p,l);at=po(l+12);a=list(S.unpack_from('<%dH'%(w*ht),p,at));old=a[:]
 ts=po(l+20);m=po(ts+12);g=po(ts+4);attr=po(ts+20);sz=int.from_bytes(p[g+1:g+4],'little');assert p[g]==16 and sz==10880
 assert all(p[g+4+i]==0 for i in range(0,sz+sz//8,9))
 gfx=bytearray(b''.join(p[g+5+i:g+13+i]for i in range(0,sz+sz//8,9)));assert len(gfx)==sz
 def refs(mid):return list(S.unpack_from('<8H',p,m+(mid-640)*16))
 def img8(v):
  idx=(v&1023)-640;assert 0<=idx<len(gfx)//32
  b=gfx[idx*32:(idx+1)*32];im=Image.new('P',(8,8));im.putdata([i for byte in b for i in (byte&15,byte>>4)])
  if v&0x400:im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
  if v&0x800:im=im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
  return im
 def plane(mid):
  im=Image.new('P',(16,16));rr=refs(mid)[:4]
  for q,v in enumerate(rr):im.paste(img8(v),(q%2*8,q//2*8))
  return im
 mids={v&1023 for v in a if v&1023>=640}|{0x28e,0x293,0x296}
 used={v&1023 for mid in mids for v in refs(mid) if v&1023>=640}
 free=iter(i for i in range(640,640+len(gfx)//32)if i not in used);newmid=iter(i for i in range(640,1024)if i not in mids);cache={};meta_cache={}
 def newtile(im):
  z=raw8(im)
  if z in cache:return cache[z]
  t=next(free);gfx[(t-640)*32:(t-639)*32]=z;cache[z]=t;return t
 def setmeta(target,src,im,pi):
  rr=refs(src)
  for q in range(4):rr[q]=pi<<12|newtile(im.crop((q%2*8,q//2*8,q%2*8+8,q//2*8+8)))
  S.pack_into('<8H',r,m+(target-640)*16,*rr)
  r[attr+(target-640)*4:attr+(target-639)*4]=p[attr+(src-640)*4:attr+(src-639)*4]
 def cell(x,y,im,pi):
  v=a[y*w+x];src=v&1023;key=(src,im.tobytes())
  if key not in meta_cache:
   t=next(newmid);setmeta(t,src,im,pi);meta_cache[key]=t
  a[y*w+x]=(v&~1023)|meta_cache[key]
 if n==78:
  # Runner links the real entrance between statues to the lower gateway around existing masonry.
  # All cells selected from plain existing floor; no changes to warp position/behavior, walls or obstacles.
  path={(23,y) for y in range(10,14)}|{(x,10)for x in range(17,24)}|{(17,y)for y in range(10,20)}|{(x,19)for x in range(6,18)}|{(6,y)for y in range(16,20)}
  for x,y in sorted(path):
   src=a[y*w+x]&1023;assert src in (0x2a8,0x2a9,0x2b1,0x2b2),(x,y,hex(src))
   assert not a[y*w+x]&0xc00
   im=plane(src);mask=Image.new('1',(16,16));d=ImageDraw.Draw(mask);d.rectangle((2,2,13,13),fill=1)
   for dx,dy,box in [(-1,0,(0,2,7,13)),(1,0,(8,2,15,13)),(0,-1,(2,0,13,7)),(0,1,(2,8,13,15))]:
    if (x+dx,y+dy) in path:d.rectangle(box,fill=1)
   for yy in range(16):
    for xx in range(16):
     if not mask.getpixel((xx,yy)):continue
     edge=any(0<=xx+dx<16 and 0<=yy+dy<16 and not mask.getpixel((xx+dx,yy+dy)) for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)])
     im.putpixel((xx,yy),9 if edge else (6 if (xx,yy) in ((4,4),(11,4),(4,11),(11,11)) else 7))
   d=ImageDraw.Draw(im);d.polygon([(7,5),(10,8),(7,10),(5,8)],outline=10)
   cell(x,y,im,8)
 else:
  # Light carved marble and gold trim in the four existing upper wall segments.
  for mid in (0x381,0x389,0x391,0x399):
   im=plane(mid);d=ImageDraw.Draw(im)
   # These are actual wall panels; texture only matching ivory/muted stone pixels.
   for yy in range(2,13):
    for xx in range(1,15):
     if im.getpixel((xx,yy)) in (4,7,8,12) and ((xx*3+yy*5)%41==0 or (xx+yy)%17==0):
      im.putpixel((xx,yy),8 if im.getpixel((xx,yy)) in (4,7) else 6)
   if mid in (0x389,0x391):d.line((0,0,15,0),fill=10);d.line((0,1,15,1),fill=13)
   setmeta(mid,mid,im,12)
  # Two royal blue and gilt banners. Exactly two cells each on the blocked upper wall, no impact on floor.
  for x in (3,9):
   art=Image.new('P',(16,32));art.paste(plane(0x389),(0,0));art.paste(plane(0x391),(0,16));d=ImageDraw.Draw(art)
   d.line((1,2,14,2),fill=11,width=2);d.point((1,1),fill=13);d.point((14,1),fill=13)
   d.polygon([(3,3),(12,3),(12,24),(8,29),(3,24)],fill=15,outline=10)
   d.polygon([(4,4),(11,4),(11,23),(8,27),(4,23)],fill=1)
   d.line((5,5,5,22),fill=9);d.line((10,5,10,22),fill=3)
   d.polygon([(8,8),(11,13),(8,18),(5,13)],fill=10,outline=13);d.point((8,13),fill=15)
   d.line((6,22,10,22),fill=10);d.point((8,25),fill=13)
   for y,src in [(1,0x389),(2,0x391)]:
    assert a[y*w+x]&1023==src and a[y*w+x]&0xc00
    cell(x,y,art.crop((0,16*(y-1),16,16*y)),12)
 # All modified grid cells use equal attributes and preserve all higher collision/elevation bits.
 for v,z in zip(old,a):
  if v!=z:
   assert (v&~1023)==(z&~1023)
   j=(v&1023)-640;k=(z&1023)-640
   assert p[attr+j*4:attr+j*4+4]==r[attr+k*4:attr+k*4+4]
 S.pack_into('<%dH'%(w*ht),r,at,*a)
 new=b'\x10'+sz.to_bytes(3,'little')+b''.join(b'\0'+gfx[i:i+8]for i in range(0,sz,8));assert len(new)==4+sz+sz//8
 r[g:g+len(new)]=new
 assert r[h:h+28]==p[h:h+28] and r[l:l+28]==p[l:l+28]
 allowed.extend([(g,g+len(new)),(m,m+384*16),(attr,attr+384*4),(at,at+2*w*ht)])
 proof.append({'room':n,'new_8px_tiles':len(cache),'changed_cosmetic_cells':sum(v!=z for v,z in zip(old,a)),'new_metatiles':len(meta_cache),'geometry_warps_events_unchanged':True})
assert all(any(lo<=i<hi for lo,hi in allowed) for i,(v,z) in enumerate(zip(p,r))if v!=z)
out.mkdir(parents=True,exist_ok=True);(out/'Test_19d.private.gba').write_bytes(r);(out/'fire-champion-proof.json').write_text(json.dumps({'parent_sha256':sha(p),'target_sha256':sha(r),'rooms':proof},indent=2));print('target',sha(r),proof)
