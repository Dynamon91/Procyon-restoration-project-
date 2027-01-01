"""Normal controller-only training for Flabunny with native Exp.Share. No RAM writes.
Stop on any level increase, low HP, or unexpected UI to handle it explicitly.
"""
import harness as h,battle as b,struct,sys,itertools
from walk import pos,overland,ram
from pathlib import Path
out=Path('test18');h.load(sys.argv[1]);h.run(1);limit=int(sys.argv[2]);x0,y0,g,n=pos();count=0
def party():
 a=ram(0x02000000);out=[]
 for j in range(6):
  q=a[0x241e4+j*100:0x241e4+(j+1)*100];pid,ot=struct.unpack_from('<II',q);order=list(itertools.permutations('GAEM'))[pid%24];d=struct.pack('<12I',*[x^(pid^ot) for x in struct.unpack_from('<12I',q,32)])
  sid,item,exp=struct.unpack_from('<HHI',d,order.index('G')*12);mm=struct.unpack_from('<4H4B',d,order.index('A')*12);stats=struct.unpack_from('<7H',q,86);out.append((sid,q[84],exp,stats[0],stats[1],mm[4:]))
 return out
def record(msg):
 h.state(str(out/'73-train-latest.state'));h.screenshot(str(out/'73-train-latest.png'));h.dump();print(msg,party(),flush=True)
prev=party();levels=[x[1] for x in prev]
def advance_safe():
 for q in range(70):
  if [x[1] for x in party()]!=levels:return 'level'
  if overland() or b.menu() in ('fight','moves'):return 'ok'
  if b.battle()[0]['hp']==0 and party()[0][3]==0:return 'faint'
  h.press('B' if b.battle()[1]['hp']==0 else 'A' if q%4!=3 else 'B',60)
 return 'unknown'
def choose(a,e):
 if a['sp']==387:return 0
 if a['sp']==34:
  # Calculate conservative normal damage, favor reliable low-cost attacks.
  t=e['types'];tf=2 if 5 in t or 0 in t or 8 in t else 1
  if 2 in t or 6 in t or 3 in t or 14 in t or 9 in t:tf*=.5
  tr=2 if 6 in t or 8 in t or 12 in t or 15 in t else 1
  if 5 in t or 10 in t or 11 in t or 16 in t:tr*=.5
  mult=[tf,tr,tr,tr];pw=[100 if a['moves'][0]==238 else 50,85,75,50]
  est=[((2*a['level']/5+2)*a['stats'][0]*pw[i]*mult[i]/max(1,e['stats'][1])/50+2)*1.5*.85*(1.2 if i else 1) for i in range(4)]
  can=[i for i in [3,2,1,0] if a['pp'][i] and est[i]>=e['hp']]
  return can[0] if can else max([i for i in range(4) if a['pp'][i]],key=lambda i:est[i]*(.8 if i==0 and a['moves'][0]==238 else .9 if i==1 else 1))
 if a['sp']==102:return 3 if e['sp'] in (20,21) else 1
 raise RuntimeError(a)
print('start',pos(),prev,flush=True)
for j in range(3000):
 if not overland():
  result=advance_safe()
  if result=='level':record('LEVEL UP — handle native prompt');break
  if result!='ok':record('STOP '+result);break
  if overland():continue
  if b.menu() not in ('fight','moves'):record('STOP unexpected UI');break
  a,e=b.battle();typ=struct.unpack_from('<I',ram(0x02000000),0x22aac)[0]
  if typ&8 or a['hp']<55 or e['hp']==0 or a['sp'] not in (34,102,387):record('STOP battle '+str((a,e)));break
  if a['sp']==387 and e['sp'] in (20,21):
   h.run(90)
   if b.menu()!='fight':record('STOP switch menu');break
   b.cursor(2);h.press('A',90);h.press('R',20);h.press('A',60);h.press('A',180)
   result=advance_safe()
   if result!='ok' or b.battle()[0]['sp']!=102:record('STOP native switch '+result);break
   h.run(90);continue
  m=choose(a,e)
  try:
   h.run(90)
   if b.menu()=='fight':
    b.cursor(0);h.press('A',100)
    if b.menu()=='fight':h.press('A',100)
   if b.menu()!='moves':record('STOP move menu');break
   b.choose_move(m)
   result=advance_safe()
   if result=='level':record('LEVEL UP — handle native prompt');break
   if result!='ok':record('STOP '+result);break
   if overland():
    now=party()
    if now[4][2]>prev[4][2]:
     count+=1;record(f'WIN {count}')
     if count>=limit or now[0][3]<85 or now[1][3]<65 or sum(now[0][5])<6:break
    prev=now
  except AssertionError as ex:record('STOP assertion '+str(ex));break
  continue
 now=party()
 if now[4][2]>prev[4][2]:
  count+=1;record(f'WIN {count}')
  if count>=limit or now[0][3]<85 or now[1][3]<65 or sum(now[0][5])<6:break
  prev=now
 x,y,gg,nn=pos();assert (g,n)==(gg,nn)
 h.run(16,'R' if x<=x0 else 'L');h.run(8)
else:record('END loop')
print('TOTAL',count,flush=True)
