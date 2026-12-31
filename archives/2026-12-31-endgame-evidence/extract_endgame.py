"""Read-only Japanese Procyon 2018 endgame audit; never modifies ROM."""
from pathlib import Path
import struct,hashlib,sys,csv,collections
r=Path(sys.argv[1]).read_bytes();out=Path(sys.argv[2]);out.mkdir(exist_ok=True)
assert len(r)==0x2000000 and hashlib.sha1(r).hexdigest()=="9245bb00cdea9b963910a3e1d4b9ae1a98c53921"
k='あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをんぁぃぅぇぉゃゅょがぎぐげござじずぜぞだぢづでどばびぶべぼぱぴぷぺぽっ'
K='アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲンァィゥェォャュョガギグゲゴザジズゼゾダヂヅデドバビブベボパピプペポッ'
d={i+1:c for i,c in enumerate(k)};d.update({i+0x51:c for i,c in enumerate(K)});d.update({0:' ',0xae:'ー',0xab:'!',0xac:'?',0xad:'。',0xb0:'…',0xfe:' / ',0xfa:' / ',0xfb:' // '});d.update({i+0xa1:str(i) for i in range(10)})
def dec(b):return ''.join(d.get(x,f'[{x:02X}]') for x in b.split(b'\xff')[0]).strip()
def tx(o,n=240):return dec(r[o:o+n])
def u(o):return struct.unpack_from('<I',r,o)[0]
def p(o):return u(o)-0x8000000
sn=lambda i:tx(0x1060ba0+8*i,8)
mn=lambda i:tx(0x1000000+16*i,16)
it=lambda i:tx(0x10b0000+40*i,9) if i else 'nessuno'
tn=lambda i:tx(0x411e1c+6*i,6)
sec=lambda i:tx(p(0x3b86d4+4*i),60)
def csvout(name,header,rows):
 with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(header);w.writerows(rows)
species=[];learn=[];moves=[];items=[];valid=set()
for i in range(1,440):
 o=0x21118c+28*i;b=r[o:o+28];n=sn(i)
 if not n or '[' in n or not all(1<=x<=255 for x in b[:6]) or max(b[6:8])>18 or b==b'\xff'*28:continue
 valid.add(i);lp=p(0x21a1bc+i*4);row=[i,n,*b[:6],b[6],tn(b[6]),b[7],tn(b[7]),b[22],b[23],f'0x{o:X}',f'0x{lp:X}'];species.append(row)
 if 0<=lp<len(r)-128:
  for j in range(32):
   lv,m=struct.unpack_from('<HH',r,lp+j*4)
   if lv==65535:break
   if lv%512 or not 1<=lv//512<=100 or m>699:break
   learn.append([i,n,lv//512,m,mn(m),f'0x{lp+j*4:X}'])
for i in range(1,700):
 o=0x1010000+12*i;b=r[o:o+12];n=mn(i)
 if n and '[' not in n and b!=b'\xff'*12 and b[2]<=18:moves.append([i,n,b[2],tn(b[2]),b[1],b[3],b[4],b[11],b.hex(),f'0x{o:X}'])
for i in range(1,440):
 o=0x10b0000+40*i;b=r[o:o+40];n=it(i)
 if n and '[' not in n and b!=b'\xff'*40 and struct.unpack_from('<H',b,10)[0]==i:items.append([i,n,f'0x{o:X}'])
csvout('Native_Species.csv',['ID','Japanese_name','HP','Atk','Def','Speed','SpAtk','SpDef','Type1_ID','Type1_JP','Type2_ID','Type2_JP','Ability1_ID','Ability2_ID','Stats_offset','Levelup_pointer'],species)
csvout('Native_Levelup.csv',['Species_ID','Japanese_name','Level','Move_ID','Japanese_move','ROM_offset'],learn)
csvout('Native_Moves.csv',['Move_ID','Japanese_name','Type_ID','Type_JP','Power','Accuracy','PP','Raw_byte11_not_verified_category','Raw_hex','ROM_offset'],moves)
csvout('Native_Items.csv',['Item_ID','Japanese_name','ROM_offset'],items)
# Exact native table has 743 32-byte records: next thing is species name array.
assert 0x1fdfd8+743*32==0x203cb8
lines=['Native trainer records (read-only; records may be inherited from Vega or dummy, not proof of an intended event).','IDs in battle commands 0x16952E, 0x1697E5, 0x169AEA, 0x169E2E: 410–413; rematch IDs 735–738.','Record fields: ID, name, class, portrait, flags, count, party pointer. Type 3 entries have IV, level, species, item, four moves.']
selected=[301,408,410,411,412,413,420,438,735,736,737,738,739]
for i in selected:
 o=0x1fdfd8+i*32;b=r[o:o+32];ptr=p(o+28);n=dec(b[4:16]);lines.append(f'\nTrainer {i}: {n}, class 0x{b[1]:02X}, portrait 0x{b[3]:02X}, party flags {b[0]}, count {b[24]}, record 0x{o:X}, party 0x{ptr:X}')
 if b[0]==3 and 0<=ptr<len(r)-16*b[24]:
  for j in range(b[24]):
   iv,lv,s,held,*ms=struct.unpack_from('<8H',r,ptr+16*j)
   lines.append(f'  Lv{lv} species {s} {sn(s) or "[blank]"} {"[usable stats]" if s in valid else "[incomplete/unvalidated]"}; IV raw {iv}; item {held} {it(held)}; moves '+', '.join(f'{m} {mn(m) if m else "(none)"}' for m in ms))
(out/'Native_Endgame_Trainer_Records.txt').write_text('\n'.join(lines)+'\n',encoding='utf8')
# Every native map with relevant region-name section: event table existence is not proof of completeness.
rows=[]
for g in range(43):
 st=p(0x316758+g*4);end=p(0x316758+(g+1)*4) if g<42 else 0x316758
 if not 0<=st<end<len(r):continue
 for n in range((end-st)//4):
  h=p(st+4*n)
  if not 0<=h<len(r)-28:continue
  s=r[h+20];l=p(h);e=p(h+4);c=p(h+12)
  if s not in (0x62,0x64,*range(0x72,0x7e),0x84,0x87,0x89,0x8a) or not 0<=l<len(r)-28:continue
  W,H=u(l),u(l+4)
  if not(1<=W<=500 and 1<=H<=500):continue
  ec=list(r[e:e+4]) if 0<=e<len(r)-20 else [0]*4
  con=[struct.unpack_from('<iiBBBB',r,p(c+4)+12*i)[:4] for i in range(u(c))] if 0<=c<len(r)-8 and u(c)<10 and 0<=p(c+4)<len(r)-120 else []
  warps=[struct.unpack_from('<hhBBBB',r,p(e+8)+8*i) for i in range(ec[1])] if ec[1] and 0<=p(e+8)<len(r)-8*ec[1] else []
  rows.append([g,n,sec(s),f'0x{s:02X}',W,H,f'0x{h:X}',f'0x{l:X}',f'0x{e:X}' if e>=0 else 'NULL',*ec,'; '.join(f'dir{a} off {b} -> {gg}:{nn}' for a,b,gg,nn in con),'; '.join(f'({x},{y}) -> {gg}:{nn} warp {idx}' for x,y,z,idx,nn,gg in warps)])
csvout('Native_Endgame_Map_Index.csv',['Group','Map','Japanese_section','Section_ID','Width_tiles','Height_tiles','Header','Layout','Events','Objects','Warps','Coord_events','BG_events','Native_connections','Native_warps'],rows)
print('Species',len(species),'learnset entries',len(learn),'moves',len(moves),'items',len(items),'maps',len(rows))
for a in [0xbf661f,0xbf6808,0xbf6a40,0xbf11d2]:print(hex(a),tx(a))
