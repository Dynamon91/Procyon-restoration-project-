"""Experimental, explicitly supplemental Voltage return and gym.
Build only from exact original and verified Test08. No recovered leader roster is claimed.
"""
import pathlib as P,struct as S,hashlib,zlib,json,sys
s=P.Path(sys.argv[1]).read_bytes();p=P.Path(sys.argv[2]).read_bytes();out=P.Path(sys.argv[3]);out.mkdir(exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest();crc=lambda b:zlib.crc32(b)&0xffffffff
pk=lambda fmt,*v:S.pack('<'+fmt,*v);ptr=lambda a:a+0x8000000
u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
assert hashlib.sha1(s).hexdigest()=="9245bb00cdea9b963910a3e1d4b9ae1a98c53921"
assert sha(p)=="9687404fd21d231132505052f77801b04c1c694c1590da9846e566e01d1f6cda"
r=bytearray(p)
BANK=22938976;END=BANK+0x9000
assert s[BANK:END]==p[BANK:END]==b'\xff'*(END-BANK)
assert not any(ptr(BANK)<=v<ptr(END) for v, in S.iter_unpack('<I',p))
cursor=BANK;symbols={}
def alloc(name,b):
 global cursor
 cursor=(cursor+3)&~3;a=cursor;cursor+=len(b);assert cursor<=END
 r[a:cursor]=b;symbols[name]={"offset":a,"length":len(b)};return ptr(a)
kana='あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをんぁぃぅぇぉゃゅょがぎぐげござじずぜぞだぢづでどばびぶべぼぱぴぷぺぽっ'
kata='アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲンァィゥェォャュョガギグゲゴザジズゼゾダヂヅデドバビブベボパピプペポッ'
chars={c:i+1 for i,c in enumerate(kana)};chars.update({c:i+0x51 for i,c in enumerate(kata)})
chars.update({' ':0,'　':0,'!':0xab,'?':0xac,'。':0xad,'…':0xb0,'\n':0xfe,'\r':0xfa,'\f':0xfb,'ー':0xae})
def enc(t):return bytes(chars[c] for c in t)+b'\xff'
def txt(name,t):return alloc(name,enc(t))
def msg(t,mode=4):return b'\x0f\x00'+pk('I',t)+bytes([9,mode])
def chk(f,t,cond=0):return b'\x2b'+pk('H',f)+bytes([6,cond])+pk('I',t)
def setf(f):return b'\x29'+pk('H',f)
def patchptr(a,t):S.pack_into('<I',r,a,t)
BADGES=[0x820,0x821,0x822,0x823,0x825,0x826]
GATE=0x7e9 # reserved supplemental hide flag; trainer ID 745 is not allocated
TRAINER=744 # 0..743 preserved byte-for-byte, including Test08 added trainer
ret=txt('return_notice','ボルテージが　もどってきたよ!\nテストばんの　ジムを　ひらくよ。')
guide=alloc('gate_script',b''.join(chk(f,ptr(0x3797ce)) for f in BADGES)+b'\x6a\x5a'+msg(ret)+setf(GATE)+b'\x53'+pk('H',6)+b'\x6c\x02')
# Clone city object/event tables, retain all other NPCs, warps/coords/background.
ch=0x314770;ce=po(ch+4);co=po(ce+4)
assert ce==0x99e3f8 and u(co+5*24+16)==ptr(0x3797ce)
objs=bytearray(p[co:co+p[ce]*24]);S.pack_into('<I',objs,5*24+16,guide);S.pack_into('<H',objs,5*24+20,GATE)
cop=alloc('city_objects',objs);cev=bytearray(p[ce:ce+20]);S.pack_into('<I',cev,4,cop);patchptr(ch+4,alloc('city_events',cev))
# Native trainer engine: preserve entire active table, including prior shrine addition.
# 744 is new; preserve original tables too. Existing trainer data is reused unchanged.
base=0x9c331c;table=p[base:base+744*32];assert table[:743*32]==p[0x1fdfd8:0x1fdfd8+743*32]
assert table[-32:]==p[0x9c8ffc:0x9c901c]
# Supplemental roster: existing species and native move IDs; proposed levels, not recovered.
roster=[(120,44,163,179,625,382,375,86),(145,45,102,182,128,588,86,669),(160,46,129,243,586,539,231,470),(170,48,396,179,136,360,339,157)]
party=alloc('proposed_electric_team',b''.join(pk('8H',*m) for m in roster))
entry=bytearray(table[419*32:420*32]);entry[3]=0x19 # inherited placeholder trainer portrait
entry[4:12]=enc('カムカム').ljust(8,b'\xff');entry[12:16]=bytes(4);entry[24]=len(roster);S.pack_into('<I',entry,28,party)
newtable=alloc('expanded_trainer_table',table+entry)
refs=[i*4 for i,(v,) in enumerate(S.iter_unpack('<I',p)) if v==ptr(base)]
assert len(refs)==22
for a in refs:patchptr(a,newtable)
intro=txt('leader_intro','カムカムの　テストだよ!\nでんきポケモンで　しょうぶ!')
lose=txt('leader_loss','きみの　かちだ!\nすごい　パワーだね!')
won=txt('leader_award','でんきジムの　テストクリア!\nバッジを　どうぞ。')
after=txt('leader_after','テストばんの　ジムは　クリア!\nつぎの　ジムは　じゅんびちゅう。')
blocked=txt('leader_blocked','まずは　むっつの　バッジを\nあつめてね。')
finish=alloc('award_script',setf(0x824)+b'\x16\x08\x80\x05\x00\x04'+pk('I',ptr(0x1943e4))+msg(won)+b'\x6c\x02')
post=alloc('after_script',msg(after,6)+b'\x6c\x02')
deny=alloc('blocked_script',msg(blocked,6)+b'\x6c\x02')
leader=alloc('leader_script',b'\x6a\x5a'+b''.join(chk(f,deny) for f in BADGES)+chk(0x824,post,1)+b'\x5c\x01'+pk('HHIII',TRAINER,0,intro,lose,finish)+b'\x02')
# Replace only this isolated old Water gym with a simple experimental battle arena.
# Original graphics and warp data are reused; the final interior is not claimed authentic.
h=0x31551c;e=po(h+4);v=po(h);o=po(e+4);assert (e,v,o)==(0x70eac0,0x29aab4,0x70e810)
leaderobj=bytearray(p[o+6*24:o+7*24]);leaderobj[0]=1;leaderobj[1]=0x2a # native Voltage-associated NPC graphic, placeholder
S.pack_into('<hh',leaderobj,4,4,3);S.pack_into('<I',leaderobj,16,leader);S.pack_into('<H',leaderobj,20,0)
newobjs=alloc('arena_objects',leaderobj)
ne=bytearray(p[e:e+20]);ne[0]=1;ne[2]=ne[3]=0;S.pack_into('<I',ne,4,newobjs);S.pack_into('<II',ne,12,0,0)
# Use the known native Voltage fan-club visual substrate instead of the corrupted old water gym tileset.
club=0x299fe4;cw,ch=S.unpack_from('<II',p,club);assert(cw,ch)==(11,10)
clubtiles=list(S.unpack_from('<110H',p,po(club+12)))
w,ht=11,14
tiles=clubtiles[:33]
for y in range(3,12):
 for x in range(w):
  tiles.append(0x3158 if (x+y)%2==0 else 0x3159)
tiles+=clubtiles[88:110]
assert len(tiles)==w*ht
warps=alloc('arena_warps',b''.join(pk('hhBBBB',x,12,3,7,6,3) for x in (3,4,5)))
S.pack_into('<I',ne,8,warps)
patchptr(h+4,alloc('arena_events',ne));patchptr(h+8,alloc('arena_empty_map_script',b'\x00'))
layout=bytearray(p[club:club+28]);S.pack_into('<II',layout,0,w,ht)
S.pack_into('<I',layout,12,alloc('arena_tiles',pk(f'{w*ht}H',*tiles)))
newlayout=alloc('arena_layout',layout)
assert u(0x312c88)==ptr(v)
patchptr(h,newlayout);patchptr(0x312c88,newlayout)
# Cumulative BPS (exact source); separate from English patch.
def num(n):
 b=bytearray()
 while True:
  x=n&127;n>>=7
  if not n:b.append(x|128);return bytes(b)
  b.append(x);n-=1
edits=[];start=None;last=None
for i,(a,b) in enumerate(zip(s,r)):
 if a!=b:
  if start is None:start=i
  elif i-last>64:edits.append((start,last+1));start=i
  last=i
if start is not None:edits.append((start,last+1))
meta=b'Isolated Test09 Voltage return prototype; supplemental content, not recovered original. All prior Test08 original campaign data preserved.'
patch=bytearray(b'BPS1'+num(len(s))+num(len(r))+num(len(meta))+meta);pos=0;changes=[]
for a,b in edits:
 if a>pos:patch+=num((a-pos-1)<<2)
 patch+=num(((b-a-1)<<2)|1)+r[a:b];pos=b
 changes.append(dict(offset=a,length=b-a,old_sha256=sha(s[a:b]),new_sha256=sha(r[a:b])))
if pos<len(r):patch+=num((len(r)-pos-1)<<2)
patch+=pk('II',crc(s),crc(r));patch+=pk('I',crc(patch))
manifest=dict(source_size=len(s),source_sha1=hashlib.sha1(s).hexdigest(),source_crc32=f'{crc(s):08X}',target_sha256=sha(r),target_crc32=f'{crc(r):08X}',patch_sha256=sha(patch),parent_test08_sha256=sha(p),symbols=symbols,changes=changes,gate_flag=hex(GATE),trainer_id=TRAINER,trainer_table_xrefs=refs,proposed_roster=roster,scope='Supplemental return and arena prototype, not recovered content',verification={})
for f,b in [('Procyon_Voltage_Test_09.bps',patch),('patch-manifest.json',json.dumps(manifest,indent=2).encode()),('Test_09.private.gba',r)]:
 (out/f).write_bytes(b)
print('target',sha(r),'CRC',hex(crc(r)),'patch',len(patch),'allocated',cursor-BANK)
