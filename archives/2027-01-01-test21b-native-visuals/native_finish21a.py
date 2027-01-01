"""Test21a: re-use actual native Procyon palace carpet, floor and plant pixels.
Theme palette adaptations only; source is user's exact original ROM, not generated
texture or external asset. Preserve every collision, attribute and map event."""
from pathlib import Path
import struct as S,sys,hashlib,json,importlib.util,collections
from PIL import Image
src=Path(sys.argv[1]).read_bytes();p=Path(sys.argv[2]).read_bytes();r=bytearray(p)
sha=lambda b:hashlib.sha256(b).hexdigest()
assert hashlib.sha1(src).hexdigest()=='9245bb00cdea9b963910a3e1d4b9ae1a98c53921'
assert sha(p)=='931e958b9d79f6e0a5875390098de997cfb5b1707d5da0241582de194235952b'
def model(path,key):
 spec=importlib.util.spec_from_file_location(key,Path(__file__).parent.parent/'test19final/source/audit_render.py')
 mod=importlib.util.module_from_spec(spec);saved=sys.argv;sys.argv=['audit_render',path]
 spec.loader.exec_module(mod);sys.argv=saved;return mod
d=model(sys.argv[1],'donor');cur=model(sys.argv[2],'target')
_,palace,_=d.render(5,7);_,lobbydonor,_=d.render(0,6);_,targetlobby,_=cur.render(0,13)
u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
def rgb15(rgb):return (rgb[0]>>3)|((rgb[1]>>3)<<5)|((rgb[2]>>3)<<10)
def indexed(im,cmap):
 im=im.convert('RGB');out=Image.new('P',im.size)
 out.putdata([cmap[px] for px in im.get_flattened_data()]);return out
# Explicit color mapping of actual 7:5 palace carpet and diamond stone pixels.
# Native RGBs are retained structurally; theme color bands are deliberately mapped.
FIRE={(222,98,74):12,(189,82,65):7,(213,197,106):9,(246,238,148):1,(98,57,41):3}
CHAMP={(222,98,74):1,(189,82,65):15,(213,197,106):10,(246,238,148):13,(98,57,41):15}
LOBBY={(222,98,74):8,(189,82,65):13,(213,197,106):14,(246,238,148):6,(98,57,41):15}
MOSAIC={(246,238,148):3,(213,197,106):1,(255,255,255):9,(172,148,65):15}
STONE={(148,164,180):5,(123,123,131):3,(90,90,115):2}
def refs_donor(g,n,mid):
 h,l,*_=d.room(n,g);ts=[d.po(l+16),d.po(l+20)];t=ts[mid>=640];m=d.po(t+12)
 return list(S.unpack_from('<8H',src,m+(mid-(640 if mid>=640 else 0))*16))
# These native plant foreground refs use the common interior primary bank
# palette 0. Transfer the exact original foreground references, not redraw.
plant_top=refs_donor(6,0,0x2ca)[4:];plant_bottom=refs_donor(6,0,0x2cb)[4:]
assert all(v&1023<640 and v>>12==0 for v in plant_top+plant_bottom)
allowed=[];proof=[]
for group,n in [(1,78),(1,79),(13,0)]:
 h,l,w,ht,grid=cur.room(n,group);grid=list(grid);old=grid[:];at=po(l+12)
 ts=po(l+20);m=po(ts+12);g=po(ts+4);attr=po(ts+20);pal=po(ts+8)
 assert all(p.count(S.pack('<I',i+0x8000000))==1 for i in (ts,m,g,pal)) and p.count(S.pack('<I',at+0x8000000))==(1 if n==0 else 2)
 # Some E4 maps share the original attr table. Never write into those banks.
 sz=int.from_bytes(p[g+1:g+4],'little');assert p[g]==16 and sz==10880
 assert all(p[g+4+i]==0 for i in range(0,sz+sz//8,9))
 gfx=bytearray(b''.join(p[g+5+i:g+13+i]for i in range(0,sz+sz//8,9)))
 def refs(mid):return list(S.unpack_from('<8H',p,m+(mid-640)*16))
 def current(mid):return list(S.unpack_from('<8H',r,m+(mid-640)*16))
 def raw8(im):return bytes(im.getpixel((x,y))|(im.getpixel((x+1,y))<<4)for y in range(8)for x in range(0,8,2))
 used={v&1023 for v in grid if v&1023>=640}|{0x28e,0x293,0x296}
 usedtiles={v&1023 for mid in used for v in refs(mid) if v&1023>=640}
 free=iter(i for i in range(640,640+len(gfx)//32)if i not in usedtiles)
 freemetas=[i for i in range(640,1024)if i not in used]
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
 def basepaint(mid,img,pi):
  rr=current(mid);rr[:4]=newrefs(img,pi);write(mid,rr)
 def replace_position(x,y,rr):
  j=y*w+x;srcid=old[j]&1023;aa=p[attr+(srcid-640)*4:attr+(srcid-639)*4]
  mid=next(i for i in freemetas if p[attr+(i-640)*4:attr+(i-639)*4]==aa);freemetas.remove(mid)
  write(mid,rr);grid[j]=(old[j]&~1023)|mid
 if n in (78,79):
  # Assign the genuine native palace carpet's ornamented gold side borders.
  # Preserve existing rectangular runner width, every metatile ID and its attr.
  cmap=FIRE if n==78 else CHAMP;pi=8 if n==78 else 12
  ys=range(6,13)if n==78 else range(5,20)
  role={}
  for y in ys:
   for x in (5,6,7):
    mid=old[y*w+x]&1023
    k=0x288 if x==5 else 0x289 if x==7 else 0x291 if (n==78 and y%3==1)or(n==79 and y in (8,9))else 0x287
    assert mid not in role or role[mid]==k,(mid,role.get(mid),k)
    role[mid]=k
  # Ensure we do not inadvertently repaint a reused metatile outside the rug.
  mask={(x,y)for y in ys for x in (5,6,7)}
  assert all((i%w,i//w)in mask for i,v in enumerate(old)if v&1023 in role)
  for mid,k in role.items():basepaint(mid,indexed(palace(k),cmap),pi)
  if n==79:
   # Exact source ornate stone lattice re-tinted dark blue. It replaces the
   # geometric hand-drawn diamond panels at either side of the main carpet.
   mids={old[y*w+x]&1023 for y in range(7,11) for x in (3,4,8,9)}
   assert all((i%w in (3,4,8,9) and 7<=i//w<=10) for i,v in enumerate(old)if v&1023 in mids)
   for mid in mids:basepaint(mid,indexed(palace(0x280),MOSAIC),12)
 else:
  # Transfer both actual native octagonal floor variants of 6:0 in blue-grey.
  bases=[refs(0x280)[:4],refs(0x281)[:4]]
  for mid in sorted(used):
   rr=refs(mid)
   if rr[:4] in bases:
    basepaint(mid,indexed(lobbydonor(0x281 if rr[:4]==bases[0] else 0x282),STONE),8)
  for mid,k in ((0x296,0x288),(0x297,0x287),(0x298,0x289)):
   basepaint(mid,indexed(palace(k),LOBBY),10)
  # Six complete authentic two-tile potted plants on existing blocked pot
  # footprints; upper leaves overlap genuinely rendered column base or floor.
  # Source and target have byte-identical common primary tileset.
  _,dl,*_=d.room(0,6);assert d.po(dl+16)==po(l+16)==0x298c64
  base=targetlobby(0x293).convert('RGB');colors=sorted(set(base.get_flattened_data()));assert len(colors)<=16
  # Palette 9 unused by all current tile refs. Keep the existing pillar art
  # exactly in BG under the leaves, use primary native leaves in FG.
  assert all(v>>12!=9 for mid in used for v in refs(mid))
  for i,c in enumerate(colors):S.pack_into('<H',r,pal+9*32+i*2,rgb15(c))
  cl={v:i for i,v in enumerate(colors)};colrefs=newrefs(indexed(base,cl),9)
  potrr=current(0x2a9);potrr[4:]=plant_bottom;write(0x2a9,potrr)
  for x in (2,22):
   for y in (3,10,13):
    mid=old[y*w+x]&1023
    rr=colrefs+plant_top if y==3 else current(mid)[:4]+plant_top
    replace_position(x,y,rr)
 new=b'\x10'+sz.to_bytes(3,'little')+b''.join(b'\0'+gfx[i:i+8]for i in range(0,sz,8));r[g:g+len(new)]=new
 if n==0:S.pack_into('<%dH'%(w*ht),r,at,*grid)
 else:assert grid==old
 for a,b in zip(old,grid):
  assert a>>10==b>>10
  if a&1023<640:assert a==b
  else:assert p[attr+((a&1023)-640)*4:attr+((a&1023)-639)*4]==r[attr+((b&1023)-640)*4:attr+((b&1023)-639)*4]
 assert r[attr:attr+1536]==p[attr:attr+1536] and r[h:h+28]==p[h:h+28] and r[l:l+28]==p[l:l+28]
 allowed.extend([(g,g+len(new)),(m,m+384*16),(at,at+2*w*ht)])
 if n==0:allowed.append((pal+9*32,pal+10*32))
 proof.append({'map':[group,n],'new_tiles':len(cache),'changed_metas':len(changed),'changed_grid':sum(a!=b for a,b in zip(old,grid))})
assert all(any(lo<=i<hi for lo,hi in allowed)for i,(a,b) in enumerate(zip(p,r))if a!=b)
out=Path(sys.argv[3]);out.write_bytes(r)
out.with_suffix('.json').write_text(json.dumps({'parent_sha256':sha(p),'target_sha256':sha(r),'donors':['original 7:5 palace carpet/mosaic','original 6:0 stone/potted plant'], 'maps':proof,'geometry_events_attributes_preserved':True},indent=2))
print('target',sha(r),proof)
