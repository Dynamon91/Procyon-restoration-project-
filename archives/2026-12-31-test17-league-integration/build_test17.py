"""Private cumulative Test17, isolated League teams and event restoration.
Uses only user-provided exact source+Test12 and supplied reference crops.
Never edits originals. Source and existing records are preserved."""
from pathlib import Path
import struct as S,sys,zlib,hashlib,json,csv,collections
from PIL import Image
s=Path(sys.argv[1]).read_bytes();p=Path(sys.argv[2]).read_bytes();out=Path(sys.argv[3]).resolve()
sha=lambda b:hashlib.sha256(b).hexdigest();crc=lambda b:zlib.crc32(b)&0xffffffff
pk=lambda fmt,*v:S.pack('<'+fmt,*v);ptr=lambda a:a+0x8000000
u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
assert hashlib.sha1(s).hexdigest()=='9245bb00cdea9b963910a3e1d4b9ae1a98c53921'
assert sha(p)=='f11dbacdd1b833c8cfd50f671111bf3e2674c9b42166177c98936f3f63a9b206'
r=bytearray(p);banks=[(0x17a6000,0x17b0998)];BANK,END=banks[0];cursor=BANK;symbols={};bi=0
for lo,hi in banks:
 assert s[lo:hi]==p[lo:hi]==b'\xff'*(hi-lo)
assert not any(any(ptr(lo)<=v<ptr(hi) for lo,hi in banks) for v, in S.iter_unpack('<I',p))
def alloc(name,b):
 global cursor,bi,BANK,END
 cursor=(cursor+3)&~3
 if cursor+len(b)>END:
  bi+=1;BANK,END=banks[bi];cursor=BANK
 a=cursor;cursor+=len(b);assert cursor<=END
 r[a:cursor]=b;symbols[name]={'offset':a,'length':len(b)};return ptr(a)
def patchptr(a,t):S.pack_into('<I',r,a,t)
def ptrat(b,o,v):S.pack_into('<I',b,o,v)
kana='あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをんぁぃぅぇぉゃゅょがぎぐげござじずぜぞだぢづでどばびぶべぼぱぴぷぺぽっ'
kata='アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲンァィゥェォャュョガギグゲゴザジズゼゾダヂヅデドバビブベボパピプペポッ'
chars={c:i+1 for i,c in enumerate(kana)};chars.update({c:i+0x51 for i,c in enumerate(kata)});chars.update({' ':0,'　':0,'!':0xab,'?':0xac,'。':0xad,'…':0xb0,'\n':0xfe,'\r':0xfa,'\f':0xfb,'ー':0xae});chars.update({str(i):0xa1+i for i in range(10)})
def enc(t):return bytes(chars[c]for c in t)+b'\xff'
def txt(name,t):return alloc(name,enc(t))
def msg(t,mode=4):return b'\x0f\x00'+pk('I',t)+bytes([9,mode])
def chk(f,t,cond=0):return b'\x2b'+pk('H',f)+bytes([6,cond])+pk('I',t)
def setf(f):return b'\x29'+pk('H',f)
def notice(name,t):return alloc(name,msg(txt(name+'_text',t),6)+b'\x6c\x02')
def mapinfo(g,n):
 h=po(po(0x316758+g*4)+n*4);l=po(h);W,H=S.unpack_from('<II',p,l);a=list(S.unpack_from('<%dH'%(W*H),p,po(l+12)));return h,l,W,H,a,po(h+4)
def obj(gfx,lid,x,y,script,flag=0):
 z=bytearray(p[po(po(mapinfo(1,61)[0]+4)+4):po(po(mapinfo(1,61)[0]+4)+4)+24]);z[0]=lid;z[1]=gfx;S.pack_into('<hh',z,4,x,y);z[9:16]=bytes([8,0x11,0,0,0,0,0]);ptrat(z,16,script);S.pack_into('<H',z,20,flag);return bytes(z)
def make_events(name,objects,warps,bg=()):
 o=alloc(name+'_objects',b''.join(objects)) if objects else 0
 w=alloc(name+'_warps',b''.join(pk('hhBBBB',*v)for v in warps)) if warps else 0
 b=alloc(name+'_bg',b''.join(pk('hhBBBBI',x,y,0,0,0,0,t)for x,y,t in bg))if bg else 0
 return alloc(name+'_events',bytes([len(objects),len(warps),0,len(bg)])+pk('IIII',o,w,0,b))





import re
# Verify exact user/Gemini proposal against native dumped tables (no changes to any original species, move, item, or levelup data).
data=out.parent/'endgame-evidence'
def read(filename,key):return {int(x[key]):x for x in csv.DictReader((data/filename).open(encoding='utf-8-sig'))}
species=read('Native_Species.csv','ID');moves=read('Native_Moves.csv','Move_ID');items=read('Native_Items.csv','Item_ID')
lv=collections.defaultdict(list)
for z in csv.DictReader((data/'Native_Levelup.csv').open(encoding='utf-8-sig')):lv[int(z['Species_ID'])].append((int(z['Level']),int(z['Move_ID'])))
rosters=json.loads((out/'gemini_rosters.json').read_text());teams=collections.defaultdict(list);evidence=[]
assert len(rosters)==26 and len({z['species_id']for z in rosters})==26
for z in rosters:
 sid=z['species_id'];level=z['level'];item=z['item_id'];mm=z['move_ids'];assert sid in species and item in items and len(mm)==len(set(mm))==4
 st=species[sid];assert all(int(st[k])>0 for k in ('HP','Atk','Def','Speed','SpAtk','SpDef'))
 for mid in mm:
  ll=[l for l,m in lv[sid] if mid==m and l<=level];assert ll,(sid,level,mid);assert mid in moves
  evidence.append({'trainer_id':z['trainer_id'],'species_id':sid,'species_JP':st['Japanese_name'],'types':[st['Type1_JP'],st['Type2_JP']],'level':level,'item_id':item,'item_JP':items[item]['Japanese_name'],'move_id':mid,'move_JP':moves[mid]['Japanese_name'],'levelup_at':min(ll),'byte11_raw':int(moves[mid]['Raw_byte11_not_verified_category'])})
 teams[z['trainer_id']].append(z)
assert len(evidence)==104 and {k:len(v)for k,v in teams.items()}=={410:5,411:5,412:5,413:5,438:6}
(out/'roster_verification.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2))
# Clone existing active trainer table (Test14+) and keep EVERY other entry byte-identical.
# The only known trainerbattle instructions for these original IDs are the isolated inherited League scripts.
oldtrainer=0x1fdfd8;active=0x15e695c;refs=[i for i in range(0,len(s)-4,4) if s[i:i+4]==pk('I',ptr(oldtrainer))]
assert len(refs)==22 and all(u(i)==ptr(active)for i in refs)
table=bytearray(p[active:active+766*32]);assert len(table)==766*32
expected={410:[0x16952e],411:[0x1697e5],412:[0x169aea],413:[0x169e2e],438:[0x16a2e5,0x16a2f0,0x16a2fb]}
for tid,party in teams.items():
 hits=[]
 for mode in range(10):hits.extend(m.start() for m in re.finditer(re.escape(bytes([0x5c,mode])+pk('H',tid)),p))
 assert sorted(hits)==expected[tid],(tid,hits)
 off=tid*32;assert table[off]==3 and table[off+24]==len(party)
 # Preserve original IV raw=255 for all inherited E4 members; keep name, class, portrait, AI and count.
 oldparty=S.unpack_from('<I',table,off+28)[0]-0x8000000
 assert all(S.unpack_from('<H',p,oldparty+i*16)[0]==255 for i in range(len(party)))
 newparty=b''.join(pk('8H',255,z['level'],z['species_id'],z['item_id'],*z['move_ids'])for z in party)
 ptrat(table,off+28,alloc('league_party_'+str(tid),newparty))
tp=alloc('league_trainer_table',table)
for i in refs:patchptr(i,tp)
# Room geometry and all native warp records are immutable. Native door animation helpers are replicated exactly (runtime only).
def warp(g,n,x,y):return b'\x39'+bytes([g,n,0xff])+pk('HH',x,y)+b'\x02'
def metatile(x,y,mid,collision):return b'\xa2'+pk('4H',x,y,mid,collision)
def open_top(y):return metatile(6,y-1,0x28e,1)+metatile(6,y,0x296,0)
def checkwins(ids,deny):return b''.join(chk(i+0x500,deny)for i in ids)
def guard_warp(name,g,n,x,y,conditions=()):
 deny=notice(name+'_closed','まだ ここから さきへは すすめない。')
 return alloc(name,b'\x69'+checkwins(conditions,deny)+warp(g,n,x,y))
# Native lobby entrance: actual existing central portal at (12,2) is not collision-walkable until A.
# Add the reciprocal native lobby warp index 1 on clear approach (12,3) so backtracking remains safe, not inside a wall.
lh,lo,W,H,la,le=mapinfo(13,0);assert(W,H)==(25,18) and p[le+1]==1
oldw=p[po(le+8):po(le+8)+8];assert S.unpack_from('<hhBBBB',oldw)==(12,16,3,0,9,3)
deny=notice('lobby_denied','8この バッジと チャンピオンロードの\nクリアが ひつようだ。')
enter=alloc('lobby_enter_league',b'\x69'+b''.join(chk(f,deny)for f in [*range(0x820,0x828),0x7fd,0x36a,0x36b])+msg(txt('lobby_enter_text','してんのうへの ちょうせんだ!\nここから さきへ すすめ。'),6)+warp(1,75,6,12))
bg=bytearray(p[po(le+16):po(le+16)+12*p[le+3]])
assert S.unpack_from('<hh',bg,3*12)==(12,2);ptrat(bg,3*12+8,enter)
# Guard remains to one side with an accurate new message.
ob=bytearray(p[po(le+4):po(le+4)+24*p[le]])
assert S.unpack_from('<hh',ob,2*24+4)==(13,3)
ptrat(ob,2*24+16,notice('lobby_guard_ready','ひとつずつ へやを すすめ。\nしてんのうが まっている!'))
ev=bytearray(p[le:le+20]);ev[1]=2
ptrat(ev,4,alloc('lobby_active_objects',ob));ptrat(ev,8,alloc('lobby_warp_pair',oldw+pk('hhBBBB',12,3,3,0,75,1)));ptrat(ev,16,alloc('lobby_active_bg',bg));patchptr(lh+4,alloc('lobby_active_events',ev))
# Actual native chamber object records, coordinates and inherited portraits retained as operational labels only.
# Native top doors open at runtime using original setmetatile opcode and exact original open door tiles.
roomdata=[(75,410,6,12,6,2),(76,411,6,12,6,2),(77,412,6,12,6,2),(78,413,23,13,6,5),(79,438,6,19,6,2)]
ids=[410,411,412,413,438]
for idx,(n,tid,bx,by,fx,fy) in enumerate(roomdata):
 h,l,w,ht,arr,e=mapinfo(1,n)
 oldwarps=p[po(e+8):po(e+8)+8*p[e+1]];assert len(oldwarps)==16
 flag=tid+0x500
 # Keep original layout bytes and native warp list; no changes to any static metatile or collision in ROM.
 # The original first 3 rear gates are blocked even on arrival, so open their exact existing art at runtime.
 rear=b''
 if n in (75,76,77):rear=b''.join(metatile(6,y,arr[y*w+6]&1023,0)for y in (11,12))
 # room79 already has open forward warp in base geometry; close it at runtime until champion beaten.
 if n==79:
  # Keep Hall of Fame doorway shut until explicit earned interaction, even if champion beaten.
  # Preserves native layout and prevents entering the original Hall of Fame script without a proper session var.
  onload=alloc('room79_load',rear+metatile(6,2,0x293,1)+b'\x02')
 else:
  unlocked=alloc('room'+str(n)+'_open',rear+open_top(fy)+b'\x02')
  # If previously beaten, open native door after cold Continue/reentry. Otherwise preserve closed native gate.
  onload=alloc('room'+str(n)+'_load',chk(flag,unlocked,1)+rear+b'\x02')
 patchptr(h+8,alloc('room'+str(n)+'_mapscripts',b'\x01'+pk('I',onload)+b'\0'))
 # Supplemental battle uses mode0 exactly as prior proven Higan/Aran, keeping inherited names as labels only.
 past=ids[:idx];deny=notice('room'+str(n)+'_deny','さきの しょうぶを おえてから\nここへ もどってくるんだ。')
 done=notice('room'+str(n)+'_done','よく やった!\nさきの へやへ すすめ。')
 # Translate theme text without falsely claiming original names are official.
 intro=txt('room'+str(n)+'_intro',('してんのうの '+['ホオノキ','ミヤマ','ヤチヨ','カンゾウ','ギンノ'][idx]+'だ!\nさあ しょうぶだ!')if n!=79 else 'よくぞ ここまで きた!\nギンノと さいごの しょうぶだ!')
 loss=txt('room'+str(n)+'_loss','みごとな しょうぶだった!');post=txt('room'+str(n)+'_win','おめでとう!\nつぎへ すすむんだ。' if n!=79 else 'おめでとう!\nでんどういりの とびらへ すすめ。')
 # Mode0 trainerbattle with native IDs, engine sets actual trainer win flag.
 battle=b'\x6a\x5a'+checkwins(past,deny)+chk(flag,done,1)+b'\x5c\x00'+pk('HHII',tid,0,intro,loss)
 if n!=79:battle+=open_top(fy)+b'\x25\x8e\x00'
 battle+=msg(post,6)+b'\x6c\x02'
 bs=alloc('room'+str(n)+'_battle',battle)
 # First native object is the trainer; retain exact graphic, coords and local ID.
 objdata=bytearray(p[po(e+4):po(e+4)+24]);ptrat(objdata,16,bs)
 # Remove only the inherited non-scripted champion secondary object in this supplemental branch; native original bytes preserved.
 # Forward interaction fallback points to the exact original corresponding warp destination, no route skip.
 if n!=79:
  ng,nn,wid=1,n+1,0
  nh,nl,nw,nht,na,ne=mapinfo(ng,nn);nx,ny= S.unpack_from('<hh',p,po(ne+8)+8*wid)
  forward=guard_warp('room'+str(n)+'_forward',ng,nn,nx,ny,[*past,tid])
 else:
  # Original Hall of Fame script uses var4001==0 to start the ceremony. Keep its header and full original script unmodified.
  # This is isolated and must be real-victory tested before English merge.
  forward=alloc('champion_hof',b'\x69'+checkwins(ids,deny)+b'\x16'+pk('HH',0x4001,0)+warp(1,80,5,12))
 # Backward passage follows the original native warp record, preserving exact reciprocal destination.
 if n==75:back=alloc('room75_back',b'\x69'+warp(13,0,12,3))
 else:
  nh,nl,nw,nht,na,ne=mapinfo(1,n-1);nx,ny=S.unpack_from('<hh',p,po(ne+8)+8)
  back=alloc('room'+str(n)+'_back',b'\x69'+warp(1,n-1,nx,ny))
 bg=[(fx,fy,forward),(bx,by,back)]
 ev=bytearray(p[e:e+20]);ev[0]=1;ev[3]=len(bg);ptrat(ev,4,alloc('room'+str(n)+'_objects',objdata));ptrat(ev,16,alloc('room'+str(n)+'_bg',b''.join(pk('hhBBBBI',x,y,0,0,0,0,t)for x,y,t in bg)));patchptr(h+4,alloc('room'+str(n)+'_events',ev))
 # Original warp pointer and bytes are exactly unchanged.
 assert u(e+8)==S.unpack_from('<I',ev,8)[0] and p[po(e+8):po(e+8)+16]==oldwarps
# Audit static native layout pointers, dimensions, metatile bytes, metadata, primary/secondary pointers, and all warp lists.
for n in range(75,81):
 h,l,w,ht,arr,e=mapinfo(1,n)
 assert r[h:h+4]==p[h:h+4] and r[l:l+28]==p[l:l+28] and r[po(l+12):po(l+12)+2*w*ht]==p[po(l+12):po(l+12)+2*w*ht]
 assert r[po(e+8):po(e+8)+p[e+1]*8]==p[po(e+8):po(e+8)+p[e+1]*8]
print('Native legal roster:',len(rosters),len(evidence),'all 6 room layouts and warp arrays unchanged')
# Cumulative patch relative to exact pristine source.
def num(n):
 b=bytearray()
 while True:
  x=n&127;n>>=7
  if not n:b.append(x|128);return bytes(b)
  b.append(x);n-=1
edits=[];start=None;last=None
for i,(a,b)in enumerate(zip(s,r)):
 if a!=b:
  if start is None:start=i
  elif i-last>64:edits.append((start,last+1));start=i
  last=i
if start is not None:edits.append((start,last+1))
meta=b'Isolated Test17; five user-proposed verified native-level-up rosters; guarded sequential League events; original six map layouts and warp tables unchanged.'
patch=bytearray(b'BPS1'+num(len(s))+num(len(r))+num(len(meta))+meta);pos=0;changes=[]
for a,b in edits:
 if a>pos:patch+=num((a-pos-1)<<2)
 patch+=num(((b-a-1)<<2)|1)+r[a:b];pos=b
 changes.append(dict(offset=a,length=b-a,old_sha256=sha(s[a:b]),new_sha256=sha(r[a:b])))
if pos<len(r):patch+=num((len(r)-pos-1)<<2)
patch+=pk('II',crc(s),crc(r));patch+=pk('I',crc(patch))
manifest=dict(source_size=len(s),source_sha1=hashlib.sha1(s).hexdigest(),source_crc32=f'{crc(s):08X}',target_sha256=sha(r),target_crc32=f'{crc(r):08X}',patch_sha256=sha(patch),parent_test16_sha256=sha(p),symbols=symbols,changes=changes,scope='Five supplemental League rosters and guarded events only; original six native map layouts, dimensions, and warp tables preserved; Hall of Fame native script retained, QA pending',verification={})
for f,b in [('Procyon_League_Battles_Test_17.bps',patch),('patch-manifest.json',json.dumps(manifest,indent=2).encode()),('Test_17.private.gba',r)]: (out/f).write_bytes(b)
print('target',sha(r),'CRC',hex(crc(r)),'patch',len(patch),'allocated',sum(v['length'] for v in symbols.values()))
