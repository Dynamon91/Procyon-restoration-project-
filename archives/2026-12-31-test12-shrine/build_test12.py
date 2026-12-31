"""Cumulative isolated Test12. Supplemental shrine chapter; exact Test11 parent.
Original trainer records and species remain unchanged; new chapter is labeled supplemental.
"""
import pathlib as P,struct as S,hashlib,zlib,json,sys
s=P.Path(sys.argv[1]).read_bytes();p=P.Path(sys.argv[2]).read_bytes();out=P.Path(sys.argv[3]);out.mkdir(exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest();crc=lambda b:zlib.crc32(b)&0xffffffff
pk=lambda fmt,*v:S.pack('<'+fmt,*v);ptr=lambda a:a+0x8000000
u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
assert hashlib.sha1(s).hexdigest()=="9245bb00cdea9b963910a3e1d4b9ae1a98c53921"
assert sha(p)=="f028ad8b38a5265d4eb588ed8638e7fa34e4b0c4485f418bb5cbcd9308ed042e"
r=bytearray(p)
BANK=26149424;END=BANK+0xa000
assert s[BANK:END]==p[BANK:END]==b'\xff'*(END-BANK)
assert not any(ptr(BANK)<=v<ptr(END) for v, in S.iter_unpack('<I',p))
cursor=BANK;symbols={}
def alloc(name,b):
 global cursor
 cursor=(cursor+3)&~3;a=cursor;cursor+=len(b);assert cursor<=END
 r[a:cursor]=b;symbols[name]={"offset":a,"length":len(b)};return ptr(a)
def patchptr(a,t):S.pack_into('<I',r,a,t)
kana='あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをんぁぃぅぇぉゃゅょがぎぐげござじずぜぞだぢづでどばびぶべぼぱぴぷぺぽっ'
kata='アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲンァィゥェォャュョガギグゲゴザジズゼゾダヂヅデドバビブベボパピプペポッ'
chars={c:i+1 for i,c in enumerate(kana)};chars.update({c:i+0x51 for i,c in enumerate(kata)})
chars.update({' ':0,'　':0,'!':0xab,'?':0xac,'。':0xad,'…':0xb0,'\n':0xfe,'\r':0xfa,'\f':0xfb,'ー':0xae})
def enc(t):return bytes(chars[c] for c in t)+b'\xff'
def txt(name,t):return alloc(name,enc(t))
def msg(t,mode=4):return b'\x0f\x00'+pk('I',t)+bytes([9,mode])
def chk(f,t,cond=0):return b'\x2b'+pk('H',f)+bytes([6,cond])+pk('I',t)
def setf(f):return b'\x29'+pk('H',f)
def go(t):return b'\x05'+pk('I',t)
BADGES=list(range(0x820,0x827));GUARD=0x7e7;GATE=0x1f1;REWARD=0x1f6;TRAINER=749;FIGHTFLAG=TRAINER+0x500
def notice(name,t):return alloc(name,msg(txt(name+'_text',t),6)+b'\x6c\x02')
need=notice('shrine_need_badges','これより さきは たちいり きんし!\nバッジを ななつ あつめてこい。')
# Door attendant is a supplemental event, not an original recovered character.
gate=alloc('inner_gate_script',b'\x6a\x5a'+b''.join(chk(f,need) for f in BADGES)+chk(GUARD,need)+msg(txt('gate_open_text','こんな ところまで きたのか!\nボスの じゃまは させないぞ!'))+setf(GATE)+b'\x53'+pk('H',2)+b'\x6c\x02')
# Native commander Shine (trainer301, portrait 0x0C, overworld sprite 0x4E used at factory)
# new encounter uses existing original four species, items and moves, levels tuned to position.
base=27527984;table=bytearray(p[base:base+748*32]);assert table[:744*32]==p[0x9c331c:0x9c331c+744*32]
entry=bytearray(table[301*32:302*32]);assert entry[3]==0x0c and entry[24]==4
oldparty=po(base+301*32+28)
roster=[]
for j,lv in enumerate((45,46,47,48)):
 q=list(S.unpack_from('<8H',p,oldparty+j*16));q[1]=lv;roster.append(q)
party=alloc('commander_native_roster_scaled',b''.join(pk('8H',*m) for m in roster))
S.pack_into('<I',entry,28,party)
table+=table[:32] # ID748 reserved, never battle
table+=entry
assert len(table)==750*32
newtable=alloc('trainer_table12',table);refs=[i*4 for i,(v,) in enumerate(S.iter_unpack('<I',p)) if v==ptr(base)];assert len(refs)==22
for a in refs:patchptr(a,newtable)
intro=txt('shine_intro','シャインよ! また あったわね。\nボスは たたかいのかみを\fねらっているの。\nリーグを おわらせるためにね!\fここから さきは とおさないわ!') 
loss=txt('shine_loss','また まける なんて…!\nでも まだ おわりじゃないわ!')
post=txt('shine_post','ボスの ことは おしえないわ。\nこの ひでんマシンは もう いらない!\f…おぼえて いなさいよ!')
shine=alloc('shine_rematch',b'\x5c\x00'+pk('HHII',TRAINER,0,intro,loss)+msg(post,6)+b'\x02')
# No invented species or legendary encounter. The story's next clue points toward late route.
altar=notice('seal_inscription','ふういんは まだ とけていない。\nポケモンは ねむっているようだ。\fコスモだんの もくてきは\nいまだ なぞの ままだ…')
reward_block=notice('loot_blocked','いまは ちかづけない!')
# Exact native field HM06 (item 344) with native pickup standard script; object flag prevents repeats.
reward=alloc('hm06_reward',chk(FIGHTFLAG,reward_block)+b'\x1a'+pk('HH',0x8000,344)+b'\x1a'+pk('HH',0x8001,1)+b'\x09\x01\x02')
# B1 doorway: reuse exact north archway tiles from the earlier supplemental Shrine map.
h0=0x313938;h1=0x313954;h2=0x313970
l0=po(h0);l1=po(h1);l2=po(h2);w,ht=S.unpack_from('<II',p,l1);assert(w,ht)==(38,38)
t0=list(S.unpack_from('<1330H',p,po(l0+12)));t1=list(S.unpack_from('<1444H',p,po(l1+12)));t1old=t1[:]
for y in range(4):
 for dx in range(-2,3):t1[y*w+7+dx]=t0[y*38+21+dx]
assert t1[3*w+7]==0x314b
layout=bytearray(p[l1:l1+28]);S.pack_into('<I',layout,12,alloc('b1_door_tiles',pk('1444H',*t1)))
lp=alloc('b1_layout12',layout);assert u(0x312e78)==ptr(l1);patchptr(h1,lp);patchptr(0x312e78,lp)
e1=po(h1+4);o1=po(e1+4);assert p[e1:e1+4]==bytes([1,1,0,0])
# Preserve original item object and warp, add guard on the door tile itself.
obj0=p[o1:o1+24];gateobj=bytearray(p[po(po(h0+4)+4):po(po(h0+4)+4)+24])
gateobj[0]=2;gateobj[1]=0x32;S.pack_into('<hh',gateobj,4,7,3);gateobj[9:16]=bytes([8,0x11,0,0,0,0,0]);S.pack_into('<I',gateobj,16,gate);S.pack_into('<H',gateobj,20,GATE)
objs=alloc('b1_objects12',obj0+gateobj)
warps=alloc('b1_warps12',p[po(e1+8):po(e1+8)+8]+pk('hhBBBB',7,3,3,0,61,1))
events=bytearray(p[e1:e1+20]);events[0]=2;events[1]=2;S.pack_into('<II',events,4,objs,warps);patchptr(h1+4,alloc('b1_events12',events))
# Map1:61 had an unused old mansion layout but no event table. New sealed chamber uses
# the *existing* reconstructed shrine tileset and old map slot; the original layout bytes remain unchanged.
w2,h2size=38,35;tiles=[0x3400]*(w2*h2size)
# Native/restored B1 top and side decorations, with five additional walkable floor rows.
for y in range(7):
 for x in range(15):tiles[y*w2+x]=t1old[y*38+x]
for y in range(7,12):
 for x in range(15):tiles[y*w2+x]=t1old[5*38+x]
for x in range(15):tiles[12*w2+x]=t1old[7*38+x]
# Use old room's exact native exit art, existing coordinates at (7,12).
assert tiles[12*w2+7]==0x314c
newl=bytearray(p[l1:l1+28]);S.pack_into('<II',newl,0,w2,h2size);S.pack_into('<I',newl,12,alloc('sealed_chamber_tiles',pk('1330H',*tiles)))
newlp=alloc('sealed_chamber_layout',newl);assert u(0x312e7c)==ptr(l2);patchptr(h2,newlp);patchptr(0x312e7c,newlp)
# Existing item-ball native graphics, copied from B1; commander gfx0x4E verified in native factory event.
bossobj=bytearray(gateobj);bossobj[0]=1;bossobj[1]=0x4e;S.pack_into('<hh',bossobj,4,7,5);S.pack_into('<I',bossobj,16,shine);S.pack_into('<H',bossobj,20,0)
itemobj=bytearray(obj0);itemobj[0]=2;S.pack_into('<hh',itemobj,4,11,4);S.pack_into('<I',itemobj,16,reward);S.pack_into('<H',itemobj,20,REWARD)
op=alloc('sealed_objects',bossobj+itemobj)
wp=alloc('sealed_warp',pk('hhBBBB',7,12,3,1,60,1))
bg=alloc('sealed_altar_event',pk('hhBBBBI',7,2,0,0,0,0,altar))
ep=alloc('sealed_events',bytes([2,1,0,1])+pk('IIII',op,wp,0,bg))
patchptr(h2+4,ep);patchptr(h2+8,u(h1+8));r[h2+21]=p[h1+21] # same native map lighting state; no dark old mansion script

# Cumulative patch relative to exact pristine source.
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
meta=b'Isolated Test12; supplemental Phantom Shrine sealed chamber and Cosmo commander rematch, native HM06 field progression. Not recovered original.'
patch=bytearray(b'BPS1'+num(len(s))+num(len(r))+num(len(meta))+meta);pos=0;changes=[]
for a,b in edits:
 if a>pos:patch+=num((a-pos-1)<<2)
 patch+=num(((b-a-1)<<2)|1)+r[a:b];pos=b
 changes.append(dict(offset=a,length=b-a,old_sha256=sha(s[a:b]),new_sha256=sha(r[a:b])))
if pos<len(r):patch+=num((len(r)-pos-1)<<2)
patch+=pk('II',crc(s),crc(r));patch+=pk('I',crc(patch))
manifest=dict(source_size=len(s),source_sha1=hashlib.sha1(s).hexdigest(),source_crc32=f'{crc(s):08X}',target_sha256=sha(r),target_crc32=f'{crc(r):08X}',patch_sha256=sha(patch),parent_test11_sha256=sha(p),symbols=symbols,changes=changes,trainer_id=TRAINER,roster=roster,scope='Supplemental shrine chamber and HM06, native campaign unchanged',verification={})
for f,b in [('Procyon_Phantom_Shrine_Test_12.bps',patch),('patch-manifest.json',json.dumps(manifest,indent=2).encode()),('Test_12.private.gba',r)]: (out/f).write_bytes(b)
print('target',sha(r),'CRC',hex(crc(r)),'patch',len(patch),'allocated',cursor-BANK)
