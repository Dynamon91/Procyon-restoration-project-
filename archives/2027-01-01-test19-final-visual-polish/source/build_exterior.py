"""Test19a: conservative Rokusho landscape pass, native complete tree metatiles.
Does not modify ROM input, saved games, building/cave access, scripts, NPCs or other maps.
"""
from pathlib import Path
import struct as S,sys,hashlib,zlib,collections,json
source=Path(sys.argv[1]).read_bytes();parent=Path(sys.argv[2]).read_bytes();out=Path(sys.argv[3])
sha=lambda b:hashlib.sha256(b).hexdigest()
assert hashlib.sha1(source).hexdigest()=='9245bb00cdea9b963910a3e1d4b9ae1a98c53921'
assert sha(parent)=='87137c8cb335c788d6c73619999645267017798d088239e38a4f900d9979a55d'
u=lambda a:S.unpack_from('<I',parent,a)[0];po=lambda a:u(a)-0x8000000
def mapinfo(g,n):
 h=po(po(0x316758+g*4)+n*4);l=po(h);w,ht=S.unpack_from('<II',parent,l);a=list(S.unpack_from('<%dH'%(w*ht),parent,po(l+12)));return h,l,w,ht,a
h,l,W,H,old=mapinfo(3,9);assert (W,H)==(24,40)
kh,kl,kw,kht,k=mapinfo(3,5)
assert u(l+16)==u(kl+16)
tree=tuple(k[(15+yy)*kw+34+xx]for yy in range(3)for xx in range(2))
assert tree==(0x31c5,0x31bf,0x5c6,0x5c7,0x5f7,0x5ff)
a=old[:];used=set();placed=[]
# The upper lawns have native blocked grass. The side gardens are currently empty.
# Exact tree foreground/metatile collision behavior from Kokutan, never object sprites.
positions=[(0,0),(2,0),(4,0),(17,0),(19,0),(21,0),
 (0,3),(3,3),(18,3),(22,3),
 (0,11),(0,15),(3,15),(6,12),(22,11),(22,16),
 (0,19),(3,20),(6,23),(17,20),(21,21),
 (0,24),(21,25),(17,26),(21,30),(15,30),
 (0,30),(2,33),(5,35),(18,34),(21,35),(0,36)]
for x,y in positions:
 cells=[(x+dx,y+dy) for dy in range(3) for dx in range(2)]
 assert all(0<=xx<W and 0<=yy<H for xx,yy in cells)
 if any(c in used or a[c[1]*W+c[0]] not in (0x3001,0x0401) for c in cells):continue
 # Preserve blocked upper grass; ensure map-edge canopy cannot expose out-of-map crossings.
 for i,(xx,yy) in enumerate(cells):
  v=tree[i]
  if old[yy*W+xx]&0xc00 or xx in (0,W-1) or yy in (0,H-1):v|=0x400
  a[yy*W+xx]=v
 used.update(cells);placed.append((x,y))
# Native paths and all warp/object targets, cave structures, ponds, flower patches remain bytewise.
ev=po(h+4);objs,warps=parent[ev:ev+2];o=po(ev+4);wo=po(ev+8)
op=[S.unpack_from('<hh',parent,o+i*24+4) for i in range(objs)]
wp=[S.unpack_from('<hh',parent,wo+i*8) for i in range(warps)]
assert all(a[y*W+x]==old[y*W+x] for x,y in op+wp)
targets={(11,8),(10,7),(12,7),(6,30),(18,16),(11,39),(12,39)}
assert all(a[y*W+x]==old[y*W+x] for x,y in targets)
def flood(grid):
 q=collections.deque([(12,39)]);seen={(12,39)}
 while q:
  x,y=q.popleft()
  for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
   xx,yy=x+dx,y+dy
   if 0<=xx<W and 0<=yy<H and (xx,yy) not in seen and (xx,yy) not in op and not grid[yy*W+xx]&0xc00:
    seen.add((xx,yy));q.append((xx,yy))
 return seen
before=flood(old);after=flood(a);assert targets<=after,(targets-after)
# No disconnected previously traversable area except within intentional tree footprints.
assert before-after<=used,(before-after)-used
assert all(x in used for x in {(i%W,i//W) for i,(v,z) in enumerate(zip(old,a)) if v!=z})
r=bytearray(parent);at=po(l+12);S.pack_into('<%dH'%(W*H),r,at,*a)
assert r[:at]==parent[:at] and r[at+W*H*2:]==parent[at+W*H*2:]
out.mkdir(exist_ok=True,parents=True)
(out/'Test_19a.private.gba').write_bytes(r)
report={'parent_sha256':sha(parent),'target_sha256':sha(r),'map':[3,9],'complete_native_trees':placed,'warps':wp,'objects':op,'reachable_critical_targets':sorted(targets),'before_reachable_tiles':len(before),'after_reachable_tiles':len(after),'newly_impassable_inside_tree_footprint':len(before-after),'changed_map_cells':sum(x!=y for x,y in zip(old,a))}
(out/'exterior-proof.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
