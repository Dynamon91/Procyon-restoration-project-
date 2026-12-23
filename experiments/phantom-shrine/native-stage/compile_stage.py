from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,numpy as np,struct,collections
from sklearn.cluster import KMeans
BASE=Path('..')
out=Path('.')
data=json.loads((BASE/'Phantom_Shrine_Room_Geometry.json').read_text())
samples=np.array(Image.open(BASE/'Exact_2019_Still_Tile_Samples.png').convert('RGB')).astype(np.int16)
exact=[samples[:,i:i+16] for i in range(0,samples.shape[1],16)]
# Source images stay unmodified. Blueprint is padded to the two audited 2018 slot dimensions.
rooms=[('main-hall',38,35,'1:59','main',[(128,366,144,394),(48,240,64,264),(384,72,400,100)]),('item-room',38,38,'1:60','item_room',[(176,74,192,90)])]
roomdata=[]
for name,w,h,slot,rid,remove in rooms:
 a=np.array(Image.open(BASE/(name+'.png')).convert('RGB')).astype(np.int16)
 cov=np.array(Image.open(BASE/(name+'-coverage.png')).convert('L'))>0
 img=np.zeros((h*16,w*16,3),dtype=np.int16);coverage=np.zeros((h*16,w*16),bool)
 ih=min(h*16,a.shape[0]-8);iw=min(w*16,a.shape[1]);img[:ih,:iw]=a[8:8+ih,:iw];coverage[:ih,:iw]=cov[8:8+ih,:iw]
 img[~coverage]=0
 # Remove only source actor overlays; use exact source floor pattern behind these unrecoverable sprite pixels.
 reconstructed=np.zeros((h*16,w*16),bool)
 Y,X=np.indices((h*16,w*16));plain=exact[0][Y%16,X%16]
 for x0,y0,x1,y1 in remove:
  m=(X>=x0)&(X<x1)&(Y>=y0-8)&(Y<y1-8)&coverage
  img[m]=plain[m];reconstructed[m]=True
 # Where a stationary actor hides a repeated prop, copy the corresponding visible prop from a different source tile;
 # these estimated patches are separately tracked. Preserve the wall/ground border rather than painting over it.
 if rid=='main':
  img[240-8:264-8,48:64]=a[240:264,160:176]
  rock=np.asarray(Image.open(BASE/'item-room.png').convert('RGB')).astype(np.int16)
  img[72-8:88-8,384:400]=rock[40:56,48:64]
  img[96-8:100-8,384:400]=a[96:100,368:384]
 # Replace strongly matching complete floor cells with exact still-derived patterns.
 matched=[]
 for y in range(h):
  for x in range(w):
   sl=(slice(y*16,(y+1)*16),slice(x*16,(x+1)*16))
   if not coverage[sl].all() or reconstructed[sl].any():continue
   cell=img[sl]
   results=[]
   for i,pat in enumerate(exact):
    diff=np.abs(cell-pat)
    results.append((float(diff.mean()),float(np.quantile(diff,.95)),i))
   mae,p95,i=min(results)
   if mae<=6.5 and p95<=18:
    img[sl]=exact[i];matched.append([x,y,i,round(mae,2)])
 # collision: only known interior walking route + conservatively checked visually open floor rectangles.
 walk=np.zeros((h,w),np.uint8)
 for x,y in data['route'][rid]['sampled_cells']:walk[y,x]=1
 if rid=='main':
  for x0,y0,x1,y1 in [(6,21,8,31),(1,16,19,19),(18,5,20,19),(18,4,24,4),(20,4,23,5)]:walk[y0:y1+1,x0:x1+1]=1
  # Provisional door tile at floor immediately below original doorway; NOT native warp coordinates.
  warp=(21,3);walk[3,21]=1
 else:
  for x0,y0,x1,y1 in [(2,3,12,6),(7,7,7,7)]:walk[y0:y1+1,x0:x1+1]=1
  warp=(7,7)
 # Any cells with unknown coverage must be blocked. Known floor cells in 16px grid must have source.
 for y,x in np.argwhere(walk):
  if not coverage[y*16:(y+1)*16,x*16:(x+1)*16].all():
   if [int(x),int(y)] not in data['route'][rid]['sampled_cells']:walk[y,x]=0
 # check observed route retained
 for x,y in data['route'][rid]['sampled_cells']:assert walk[y,x],(name,x,y)
 roomdata.append(dict(name=name,w=w,h=h,img=img,coverage=coverage,reconstructed=reconstructed,walk=walk,matched=matched,slot=slot,warp=warp))
# Quantize to RGB555, with exact floor values pinned in bank 0. Black reserved as palette index 0.
def rgb5(rgb):return np.clip(np.rint(rgb/8),0,31).astype(np.int16)
alltiles=[];locs=[]
for ri,r in enumerate(roomdata):
 for y in range(0,r['h']*16,8):
  for x in range(0,r['w']*16,8):
   tile=rgb5(r['img'][y:y+8,x:x+8]);alltiles.append(tile);locs.append((ri,x,y))
tiles=np.array(alltiles);nonblack=(tiles.max((1,2,3))>0);indices=np.flatnonzero(nonblack)
# Group distinct tile color profiles into 11 flexible banks (12 total including exact-floor bank).
def features(t):
 a=t.reshape(-1,3)
 return np.concatenate([a.mean(0),a.std(0),np.quantile(a,[.20,.50,.80],axis=0).reshape(-1)])
featureset=np.array([features(tiles[i]) for i in indices])
k=KMeans(n_clusters=11,random_state=42,n_init=5).fit(featureset)
floor_colors=np.unique(rgb5(samples).reshape(-1,3),axis=0)
palettes=[np.vstack([np.zeros((1,3),dtype=np.int16),floor_colors,np.zeros((15-len(floor_colors),3),dtype=np.int16)])]
for c in range(11):
 vals=tiles[indices[k.labels_==c]].reshape(-1,3)
 uniq,counts=np.unique(vals,axis=0,return_counts=True)
 uniq=uniq[np.any(uniq,axis=1)];counts=np.unique(vals,axis=0,return_counts=True)[1][np.any(np.unique(vals,axis=0),axis=1)]
 if len(uniq)>15:
  model=KMeans(n_clusters=15,random_state=42,n_init=3).fit(uniq,sample_weight=counts)
  cols=np.rint(model.cluster_centers_).astype(np.int16)
 else: cols=uniq
 cols=np.unique(cols,axis=0)
 palettes.append(np.vstack([np.zeros((1,3),dtype=np.int16),cols,np.zeros((15-len(cols),3),dtype=np.int16)]))
pal=np.array(palettes)
# Choose lowest per-tile squared error bank, exact source RGB555 floor is represented with zero error.
flat=tiles.reshape(-1,64,3)
tilebytes=[];pixelkeys=[];indexmap={};records=[];totalerr=0; reused_near=0;near_error=[]
for t in flat:
 errs=((t[None,:,None,:].astype(np.int32)-pal[:,None,:,:])**2).sum(3)
 idx=errs.argmin(2);score=np.take_along_axis(errs,idx[...,None],axis=2).sum((1,2))
 bank=int(score.argmin());pix=idx[bank].astype(np.uint8)
 shapes=[]
 for flags in range(4):
  a=pix.reshape(8,8)
  if flags&1:a=a[:,::-1]
  if flags&2:a=a[::-1,:]
  q=a.flatten();shapes.append((bytes(q[::2]|(q[1::2]<<4)),flags))
 key,flags=min(shapes)
 lookup=(key,bank,bool(score[bank]==0))
 if lookup not in indexmap:
  raw=np.frombuffer(key,dtype=np.uint8);canon=np.empty(64,np.uint8);canon[::2]=raw&15;canon[1::2]=raw>>4
  match=tilebytes.index(key) if key in tilebytes else None
  if match is None and pixelkeys and score[bank]>0:
   colors=pal[bank]
   goal=colors[canon].astype(np.int32)
   prev=colors[np.asarray(pixelkeys)].astype(np.int32)
   delta=prev-goal
   mse=(delta**2).mean((1,2))
   best=int(mse.argmin())
   # Deduplicate near-identical compressed patterns only when change is small and bounded.
   if mse[best]<=0.85 and np.abs(delta[best]).max()<=4:
    match=best;reused_near+=1;near_error.append(float(mse[best]))
  if match is None:
   match=len(tilebytes);tilebytes.append(key);pixelkeys.append(canon)
  indexmap[lookup]=match
 records.append(indexmap[lookup]|(flags<<10)|(bank<<12));totalerr+=int(score[bank])
assert len(tilebytes)<=1024,len(tilebytes)
# Our stage has one visual layer. FireRed-native metatile descriptors are constructed separately (4 bottom + 4 blank top).
# Use transparent tile0 / black backdrop; this staging format is not a ROM-patched tileset structure.
assert tilebytes[0]==bytes(32)
(out/'tiles.4bpp').write_bytes(b''.join(tilebytes))
def pack16(vals):return struct.pack('<'+'H'*len(vals),*vals)
(out/'palettes.gbapal').write_bytes(pack16([int(r)|(int(g)<<5)|(int(b)<<10) for r,g,b in pal.reshape(-1,3)]))
meta_lookup={};metas=[]
report={'tiles':len(tilebytes),'palette_banks':len(palettes),'palette_error_rgb5_mse_before_near_dedup':totalerr/(len(flat)*64*3),'near_duplicate_reuses':reused_near,'near_duplicate_max_rgb5_mse':max(near_error,default=0),'rooms':[]}
pos=0
for r in roomdata:
 w,h=r['w'],r['h'];n=w*h*4
 records2=np.array(records[pos:pos+n],dtype=np.uint16).reshape(h*2,w*2);pos+=n
 mapids=np.zeros((h,w),np.uint16)
 for y in range(h):
  for x in range(w):
   quad=tuple(map(int,records2[y*2:y*2+2,x*2:x*2+2].flatten()))
   if quad not in meta_lookup:meta_lookup[quad]=len(metas);metas.append(quad+(0,0,0,0))
   mapids[y,x]=meta_lookup[quad]
 # Decode the actual written tile bytes and palette words back into RGB.
 render=np.zeros_like(r['img'])
 palette_words=np.frombuffer((out/'palettes.gbapal').read_bytes(),dtype='<u2').reshape(len(pal),16)
 tile_data=(out/'tiles.4bpp').read_bytes()
 for y in range(h*2):
  for x in range(w*2):
   entry=int(records2[y,x]);tid=entry&1023;bank=entry>>12;raw=np.frombuffer(tile_data[tid*32:tid*32+32],np.uint8)
   px=np.empty(64,np.uint8);px[::2]=raw&15;px[1::2]=raw>>4
   px=px.reshape(8,8)
   if entry&1024:px=px[:,::-1]
   if entry&2048:px=px[::-1,:]
   cw=palette_words[bank,px.flatten()]
   decoded=np.stack([cw&31,(cw>>5)&31,(cw>>10)&31],1).reshape(8,8,3)*8
   render[y*8:y*8+8,x*8:x*8+8]=decoded
 # Exact source floor match test after decoding. Black index is palette zero.
 for x,y,i,_ in r['matched']:assert np.array_equal(render[16*y:16*y+16,16*x:16*x+16],exact[i]),(r['name'],x,y,i)
 Image.fromarray(render.astype(np.uint8)).save(out/(r['name']+'-gba.png'))
 (out/(r['name']+'.map16')).write_bytes(mapids.astype('<u2').tobytes());(out/(r['name']+'.walk')).write_bytes(r['walk'].tobytes())
 # Map walkability overlay
 mask=np.zeros((h*16,w*16,4),np.uint8)
 for y,x in np.argwhere(r['walk']):
  mask[y*16:(y+1)*16,x*16:(x+1)*16]=[0,190,115,85]
 ov=Image.alpha_composite(Image.fromarray(render.astype(np.uint8)).convert('RGBA'),Image.fromarray(mask,'RGBA'))
 ov.save(out/(r['name']+'-walk.png'))
 report['rooms'].append(dict(name=r['name'],size=[w,h],slot_proposal=r['slot'],matched_source_floor_cells=len(r['matched']),floor_matches=r['matched'],walkable_cells=int(r['walk'].sum()),warp_proposal=list(r['warp']),actor_overlay_estimated_pixels=int(r['reconstructed'].sum()),unknown_pixels=int((~r['coverage']).sum())))
assert len(metas)<=1024,len(metas)
(out/'metatiles.bin').write_bytes(pack16([a for m in metas for a in m]))
report['metatiles']=len(metas)
# Stage-only reachability test. Explicit test reverse warp is not asserted original.
def bfs(walk,start):
 assert walk[start[1],start[0]],start
 q=collections.deque([start]);seen={start}
 while q:
  x,y=q.popleft()
  for a,b in [(x+1,y),(x-1,y),(x,y+1),(x,y-1)]:
   if 0<=b<walk.shape[0] and 0<=a<walk.shape[1] and walk[b,a] and (a,b) not in seen:seen.add((a,b));q.append((a,b))
 return seen
m,s=roomdata
first=bfs(m['walk'],(7,32));assert m['warp'] in first
second=bfs(s['walk'],s['warp']);assert (10,4) in second
assert (7,32) in bfs(m['walk'],m['warp'])
report['checks']={'main_entry_to_door':True,'item_entry_to_pickup_adjacent':True,'reverse_staging_route':True,'main_reachable_cells':len(first),'side_reachable_cells':len(second),'actual_emulator_test':False}
(out/'stage-report.json').write_text(json.dumps(report,indent=2))
print({k:v for k,v in report.items() if k!='rooms'},[(r['name'],r['matched_source_floor_cells'],r['walkable_cells']) for r in report['rooms']])
