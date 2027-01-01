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
 if a['sp']==51:return 0 if a['pp'][0] else 3
 if a['sp']==36:return 1 if e['sp'] in (61,190) and a['pp'][1] else 3 if a['pp'][3] else 1
 if a['sp']==34:
  # Reliable move and native type match; avoid spending scarce PP on heavily resisted moves.
  if e['sp'] in (51,386):return 2 if a['pp'][2] else 1
  if e['sp'] in (62,63,68,69,190,294,295):return 0 if a['pp'][0] else 1
  return 2 if a['pp'][2] else 1 if a['pp'][1] else 0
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
  if typ&8 or a['hp']<55 or e['hp']==0 or a['sp'] not in (34,102,36,387,51):record('STOP battle '+str((a,e)));break
  if a['sp']==36 and (e['sp'] not in ((61,50,62) if a['level']>=39 else (61,50)) or a['hp']<90):
   if b.menu()!='fight':record('STOP switch menu');break
   h.run(90);b.cursor(2);h.press('A',90)
   # Party is Flabunny, Voltock, Melazard, Metageras, Arincess, Dampire.
   desired=102 if e['sp'] in (20,21) else 34 if e["sp"] in (294,295) else 51 if e["sp"] in (62,190) else 387
   if desired==102:h.press('R',20)
   else:h.press('D',20)
   if desired==387:h.press('D',20)
   if desired==51:h.press('R',20)
   h.press('A',60);h.press('A',180)
   result=advance_safe()
   if result!='ok' or b.battle()[0]['sp']!=desired:record('STOP native switch '+result);break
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
    if now[0][2]>prev[0][2]:
     count+=1;record(f'WIN {count}')
     if count>=limit or now[0][3]<85 or now[1][3]<70 or now[2][3]<80 or now[3][3]<90 or now[4][3]<80 or now[0][5][1]+now[0][5][3]<3 or now[3][5][0]+now[3][5][3]<3 or now[4][5][0]<3:break
    prev=now
  except AssertionError as ex:record('STOP assertion '+str(ex));break
  continue
 now=party()
 if now[0][2]>prev[0][2]:
  count+=1;record(f'WIN {count}')
  if count>=limit or now[0][3]<85 or now[1][3]<70 or now[2][3]<80 or now[3][3]<90 or now[4][3]<80 or now[0][5][1]+now[0][5][3]<3 or now[3][5][0]+now[3][5][3]<3 or now[4][5][0]<3:break
  prev=now
 x,y,gg,nn=pos();assert (g,n)==(gg,nn)
 h.run(16,'R' if x<=x0 else 'L');h.run(8)
else:record('END loop')
print('TOTAL',count,flush=True)
