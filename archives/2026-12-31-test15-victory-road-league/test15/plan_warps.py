"""Plan missing native ladder events, preserving exact matches, avoiding static dead ends."""
import os,random,collections,struct,json,sys
os.environ['TEST_ROM']=sys.argv[1]
exec(open('33-mapgraph-jump.py').read().split('start=')[0])
maps=[(1,39),(1,40),(1,41),(1,62),(2,55),(3,64),(3,65)]
nodes=[];tiles={}
for g,n in maps:
 W,H,a,ws,cs=info(g,n)
 for y in range(H):
  for x in range(W):
   if behavior(g,n,x,y) in (0x61,0x65):
    v=(g,n,x,y);nodes.append(v);tiles[v]=a[y*W+x]
start=(1,39,7,17);exit=(1,39,40,11)
assert len(nodes)==42 and start in nodes and exit in nodes
# A native ladder is treated as an endpoint, not a transit tile, for route prediction.
reach={}
for v in nodes:
 g,n,x,y=v;W,H,a,*_=info(g,n);q=collections.deque([(x,y)]);seen={(x,y)};targets={}
 cand={(xx,yy):(g,n,xx,yy) for gg,nn,xx,yy in nodes if (gg,nn)==(g,n) and (xx,yy)!=(x,y)}
 dist={(x,y):0}
 while q:
  xx,yy=q.popleft()
  for dx,dy,bd in ((1,0,0x38),(-1,0,0x39),(0,-1,0x3a),(0,1,0x3b)):
   nx,ny=xx+dx,yy+dy;jump=False
   if behavior(g,n,nx,ny)==bd and valid(g,n,nx+dx,ny+dy):nx+=dx;ny+=dy;jump=True
   if not valid(g,n,nx,ny) or (nx,ny)in seen:continue
   e1=a[yy*W+xx]>>12;e2=a[ny*W+nx]>>12
   if not jump and e1!=e2 and e1 not in (0,15)and e2 not in (0,15):continue
   seen.add((nx,ny));dist[nx,ny]=dist[xx,yy]+1
   if (nx,ny)in cand:targets[cand[nx,ny]]=dist[nx,ny]
   else:q.append((nx,ny))
 if any(abs(xx-x)+abs(yy-y)==1 for xx,yy in seen):targets[v]=2
 reach[v]=targets
paired={}
for a in nodes:
 if a in (start,exit):continue
 for b in nodes:
  if a[:2]!=b[:2] and a[2:]==b[2:] and {tiles[a],tiles[b]}=={0x3285,0x3297}:
   paired[a]=b
assert len(paired)==18
remaining=[v for v in nodes if v not in paired and v not in (start,exit)]
print('unmatched',len(remaining),[(v,hex(tiles[v]))for v in remaining],file=sys.stderr)
o=[v for v in remaining if tiles[v]==0x3285];gray=[v for v in remaining if tiles[v]==0x3297]
assert len(o)==11 and len(gray)==11
rng=random.Random(314159)
def evaluate(pairs):
 # state = warp landing, every edge corresponds to walk then stepping through another warp.
 graph={a:[pairs[b]for b in reach[a] if b in pairs]for a in nodes}
 def flood(v,g):
  q=[v];seen={v}
  for a in q:
   for b in g[a]:
    if b not in seen:seen.add(b);q.append(b)
  return seen
 # not possible to traverse entry/exit as ordinary warp nodes, so permit reaching outside at either.
 reachable=flood(start,graph)
 if len(reachable)<41:return None
 back=collections.defaultdict(list)
 for a in nodes:
  for b in graph[a]:back[b].append(a)
 terminal={a for a in nodes if start in reach[a] or exit in reach[a]}
 q=list(terminal);free=set(q)
 for a in q:
  for b in back[a]:
   if b not in free:free.add(b);q.append(b)
 if len(free)<42:return None
 # Shortest route which visits all seven and then can step on exit tile.
 q=collections.deque([(start,1)]);prev={(start,1):None}
 goal=None
 while q:
  a,m=q.popleft()
  if m==127 and exit in reach[a]:goal=(a,m);break
  for b in graph[a]:
   new=(b,m|1<<maps.index(b[:2]))
   if new not in prev:prev[new]=(a,m);q.append(new)
 if goal is None:return None
 path=[];c=goal
 while c:path.append(c[0]);c=prev[c]
 path=path[::-1]
 # Prefer links between different maps and excellent physical travel lengths; avoid excessive loops.
 cross_pen=sum(a[:2]==b[:2] for a,b in pairs.items())//2
 steps=0
 for a,b in zip(path,path[1:]):steps+=reach[a][pairs[b]]
 steps+=reach[path[-1]][exit]
 return (cross_pen,abs(len(path)-10),steps),path
best=None
for _ in range(2500):
 gg=gray[:];rng.shuffle(gg)
 pp=dict(paired)
 for a,b in zip(o,gg):pp[a]=b;pp[b]=a

 score=evaluate(pp)
 if score is not None and (best is None or score[0]<best[0]):best=(score[0],pp,score[1])
 if best and best[0][:2]==(0,0):break
assert best is not None
score,pp,path=best
result={'maps':maps,'entry':start,'exit':exit,'exact_pairs':[[a,b]for a,b in paired.items()if a<b],'supplemental_pairs':[[a,b]for a,b in pp.items()if a<b and a not in paired],'route_to_test':path,'walk_steps':score[2],'all_ladder_landings_reachable_and_can_reach_an_exit_static':True}
print(json.dumps(result,indent=2))
