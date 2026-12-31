"""Experimental, explicitly supplemental Voltage return and gym.
Build only from exact original and verified Test09. No recovered leader roster is claimed.
"""
import pathlib as P,struct as S,hashlib,zlib,json,sys
s=P.Path(sys.argv[1]).read_bytes();p=P.Path(sys.argv[2]).read_bytes();out=P.Path(sys.argv[3]);out.mkdir(exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest();crc=lambda b:zlib.crc32(b)&0xffffffff
pk=lambda fmt,*v:S.pack('<'+fmt,*v);ptr=lambda a:a+0x8000000
u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
assert hashlib.sha1(s).hexdigest()=="9245bb00cdea9b963910a3e1d4b9ae1a98c53921"
assert sha(p)=="ce250f21b79fd40e0af459390efa5a61e2b9a8061625dcf0e28bec60ff7c5b56"
r=bytearray(p)
BANK=27525540;END=BANK+0xb000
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
GATE=0x7e9;TRAINER=744;A=746;B=747;WEST=0x7ef;EAST=0x7f4;OPEN=0x7f6
from kamukamu_portrait import PAL,gfx
def literal_lz(b):
 return b'\x10'+len(b).to_bytes(3,'little')+b''.join(b'\0'+b[i:i+8] for i in range(0,len(b),8))
def clone_extend(name,base,n,width,record,expected_refs):
 old=p[base:base+n*width];new=alloc(name,old+record)
 refs=[i*4 for i,(v,) in enumerate(S.iter_unpack('<I',p)) if v==ptr(base)]
 assert len(refs)==expected_refs,(name,refs)
 for a in refs:patchptr(a,new)
 return new
# New sprite stored in free bank. Original compressed graphics are retained; only an unused lookup slot is repointed.
portrait=alloc('new_kamukamu_gfx',literal_lz(gfx()))
pal=alloc('new_kamukamu_palette',literal_lz(pk('16H',*(red|(green<<5)|(blue<<10) for red,green,blue in PAL))))
portrait_id=0x5d # unused by all 744 native/previous trainers; keep original compressed portrait and palette intact.
assert all(p[0x1fdfd8+i*32+3]!=portrait_id for i in range(743))
assert p[0x9c8ffc+3]!=portrait_id
patchptr(0x1f8b60+portrait_id*8,portrait)
patchptr(0x1f9000+portrait_id*8,pal)
# Native roster move sets: Voltef from Hitotsuba (417), Voltock from trained player,
# Dolmain from 398, Kasoudan from 520. New composition and levels not historical.
roster=[(120,44,116,243,295,584,257,435),(145,45,102,0,128,588,86,669),(160,46,225,401,547,85,435,387),(170,48,396,179,136,360,339,157)]
party=alloc('refined_electric_team',b''.join(pk('8H',*m) for m in roster))
base=22940008
table=bytearray(p[base:base+745*32]);assert table[:744*32]==p[0x9c331c:0x9c331c+744*32]
table[744*32+3]=portrait_id;S.pack_into('<I',table,744*32+28,party)
# ID 745 reserved for opening flag 0x7e9, no new battle assigned.
table+=table[:32]
def trainer(name,portrait_id,mon,template):
 party=alloc('party_'+name,b''.join(pk('4H',iv,lv,sp,0) for iv,lv,sp in mon))
 e=bytearray(table[template*32:(template+1)*32]);e[0]=0;e[3]=portrait_id;e[4:12]=enc(name).ljust(8,b'\xff');e[12:20]=bytes(8);e[24]=len(mon);S.pack_into('<I',e,28,party);return e
# Use native level-up moves for two independent practice fights. Preserve all originals.
table+=trainer('リズム',0x11,[(100,40,175),(120,42,176)],417)
table+=trainer('ビート',0x65,[(110,40,121),(130,42,122)],417)
assert len(table)==748*32
newtable=alloc('expanded_trainer_table_10',table)
refs=[i*4 for i,(v,) in enumerate(S.iter_unpack('<I',p)) if v==ptr(base)]
assert len(refs)==22
for a in refs:patchptr(a,newtable)
def go(t):return b'\x05'+pk('I',t)
def callif(f,t):return b'\x2b'+pk('H',f)+b'\x07\x01'+pk('I',t)
def setmeta(x,y,t,imp=1):return b'\xa2'+pk('4H',x,y,t,imp)
def notice(name,t):return alloc(name,msg(txt(name+'_text',t),6)+b'\x6c\x02')
need=notice('need_power','ふたつの　そうちを\nオンに　してね。')
tooearly=notice('need_trainer','まず　トレーナーに\nかってから　スイッチを　おそう。')
already=notice('already_on','スイッチは　オンに　なっている。')
switch_w=txt('west_on','ひだりの　かいろに\nでんきが　ながれた!')
switch_e=txt('east_on','みぎの　かいろに\nでんきが　ながれた!')
clear=alloc('circuit_complete',setf(OPEN)+b'\x53'+pk('H',4)+msg(txt('open_text','ふたつの　かいろが　つながった!\nステージへ　どうぞ。'))+b'\x6c\x02')
end=alloc('switch_end',b'\x6c\x02')
def switch(name,x,flag,other,trainerflag,t):
 return alloc(name,b'\x69'+chk(flag,already,1)+chk(trainerflag,tooearly)+setf(flag)+setmeta(x,11,0x2d0)+b'\x25\x8e\x00'+msg(t)+chk(other,end)+go(clear))
sw= switch('west_switch',4,WEST,EAST,A+0x500,switch_w)
se= switch('east_switch',14,EAST,WEST,B+0x500,switch_e)
# Old seven-badge Test09 save can pass gate, but never acquire a second badge.
gate=alloc('stage_guide',b'\x6a\x5a'+chk(0x824,clear,1)+chk(WEST,need)+chk(EAST,need)+go(clear))
# Restore switches visually at every map load. Each call ends with return.
onw=alloc('west_light_restore',setmeta(4,11,0x2d0)+b'\x03')
one=alloc('east_light_restore',setmeta(14,11,0x2d0)+b'\x03')
ml=alloc('on_load',callif(WEST,onw)+callif(EAST,one)+b'\x02')
mapscript=alloc('map_scripts',b'\x01'+pk('I',ml)+b'\x00')
for nm,tid,greeting in [('rhythm',A,'リズムに　のって\nしょうぶ　しよう!'),('beat',B,'ビートを　きざんで\nかいろを　つなごう!')]:
 pre=txt(nm+'_pre',greeting);lose=txt(nm+'_lose','いいね!\nきみの　かちだ!');post=txt(nm+'_post','スイッチを　おしてね。')
 globals()[nm]=alloc(nm+'_script',b'\x5c\x00'+pk('HHII',tid,0,pre,lose)+msg(post,6)+b'\x02')
intro=txt('leader_intro_10','ボルテージの　カムカムだ!\nさいこうの　ステージに　しよう!')
lose=txt('leader_loss_10','すごい　パワーだ!\nきみの　しょうりだね!')
deny=ptr(22964020);post=ptr(22964008);finish=ptr(22963984)
leader=alloc('leader_script_10',b'\x6a\x5a'+b''.join(chk(f,deny) for f in BADGES)+chk(0x824,post,1)+chk(WEST,need)+chk(EAST,need)+b'\x5c\x01'+pk('HHIII',TRAINER,0,intro,lose,finish)+b'\x02')
# Stage as a purpose-built Electric gym on original factory tiles, artist-authored layout.
h=0x31551c;e=po(h+4);v=po(h);o=po(e+4)
assert v==22964496 or u(0x312c88)==ptr(v)
leaderobj=bytearray(p[o:o+24])
S.pack_into('<hh',leaderobj,4,9,4);S.pack_into('<I',leaderobj,16,leader)
def obj(lid,sprite,x,y,script,flag=0):
 z=bytearray(leaderobj);z[0]=lid;z[1]=sprite;S.pack_into('<hh',z,4,x,y);S.pack_into('<I',z,16,script);S.pack_into('<H',z,20,flag);return z
objs=alloc('stage_objects',leaderobj+obj(2,0x25,4,13,rhythm)+obj(3,0x2d,14,13,beat)+obj(4,0x5b,9,8,gate,OPEN))
# Background switches: exact native background event structure (x,y,elevation,kind,pad,script)
bg=alloc('stage_switch_events',pk('hhBBBBI',4,11,0,0,0,0,sw)+pk('hhBBBBI',14,11,0,0,0,0,se))
w,ht=19,19;tiles=[0x3280]*(w*ht)
def put(x,y,t):tiles[y*w+x]=t
# Native top and lateral walls
for x in range(w):
 for y,t in [(0,0x68a),(1,0x692),(2,0x69a)]:put(x,y,t)
for x,vals in [(0,[0x688,0x690,0x698]),(1,[0x689,0x691,0x699]),(17,[0x68d,0x695,0x69d]),(18,[0x68e,0x696,0x69e])]:
 for y,t in enumerate(vals):put(x,y,t)
for y in range(3,18):
 put(0,y,0x698);put(18,y,0x69e);put(1,y,0x3283);put(17,y,0x32ac)
# Stage frame in bright circuit strips; central aisle remains open.
for x in range(4,15):
 put(x,3,0x32e4)
 put(x,6,0x32e4)
for x in (4,14):
 for y in range(4,6):put(x,y,0x32e2)
for x in range(5,14):
 put(x,4,0x3282);put(x,5,0x3282)
for x in (3,15):
 for y in (4,5):put(x,y,0x36a6)
# Two symmetric power cabinets and grilles on either side of the stage.
for x,top,bottom in [(3,0x348,0x350),(15,0x349,0x351)]:
 put(x,4,0x3400|top);put(x,5,0x3400|bottom)
for x in (2,3,15,16):
 put(x,7,0x3344 if x in (2,16) else 0x3343)
# stage entry and all switch interaction cells remain passable.
# Physical barrier separates stage from practice room, central guide is sole entrance.
for x in range(1,18):
 if x!=9:put(x,8,0x36a9)
# Symmetric diagnostic circuits with numbered switches; floor graphics are native.
for c in (4,14):
 for x in range(c-2,c+3):put(x,10,0x32e4)
 for y in (11,12,13,14,15):put(c-2,y,0x32e2);put(c+2,y,0x32e2)
 for x in range(c-2,c+3):put(x,15,0x32e4)
 put(c,11,0x6c3)
# Highlight the central aisle, not blocked and no conveyor tiles.
for y in range(9,17):put(9,y,0x3282)
for x in range(w):put(x,17,0x335d);put(x,18,0x408)
for j,t in enumerate([0x3238,0x3239,0x323a]): # use *primary* standard warp art at row18; row17 normal walkable
 put(8+j,17,t);put(8+j,18,0x41a+j)
warps=alloc('stage_warps',b''.join(pk('hhBBBB',x,17,3,7,6,3) for x in (8,9,10)))
ne=bytearray(p[e:e+20]);ne[:4]=bytes([4,3,0,2]);S.pack_into('<IIII',ne,4,objs,warps,0,bg)
patchptr(h+4,alloc('stage_events',ne));patchptr(h+8,mapscript)
# Exact factory layout's native tilesets, border data. No changes to factory map itself.
layout=bytearray(p[0x2cb29c:0x2cb29c+28]);S.pack_into('<II',layout,0,w,ht);S.pack_into('<I',layout,12,alloc('stage_tiles',pk(f'{w*ht}H',*tiles)))
newlayout=alloc('stage_layout',layout);patchptr(h,newlayout);patchptr(0x312c88,newlayout)

# Replace Test09 placeholder copy with natural Japanese gameplay dialogue. Provenance remains in README.
ret=txt('polished_return','ツアーから　もどってきたよ!\nジムに　ちょうせん　できるよ。')
oldret=ptr(22938976);oldgate=22939012
needle=pk('I',oldret);q=p.index(needle,oldgate,oldgate+72);patchptr(q,ret)
wontxt=txt('polished_badge_award','みごとだよ!\nバッジを　うけとってね。')
q=p.index(pk('I',ptr(22963896)),22963984,22964007);patchptr(q,wontxt)
posttxt=txt('polished_post','きみの　ステージ　すてきだったよ!\nたびを　つづけてね。')
q=p.index(pk('I',ptr(22963924)),22964008,22964018);patchptr(q,posttxt)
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
meta=b'Isolated Test10 Voltage circuit gym; supplemental completion, not recovered original.'
patch=bytearray(b'BPS1'+num(len(s))+num(len(r))+num(len(meta))+meta);pos=0;changes=[]
for a,b in edits:
 if a>pos:patch+=num((a-pos-1)<<2)
 patch+=num(((b-a-1)<<2)|1)+r[a:b];pos=b
 changes.append(dict(offset=a,length=b-a,old_sha256=sha(s[a:b]),new_sha256=sha(r[a:b])))
if pos<len(r):patch+=num((len(r)-pos-1)<<2)
patch+=pk('II',crc(s),crc(r));patch+=pk('I',crc(patch))
manifest=dict(source_size=len(s),source_sha1=hashlib.sha1(s).hexdigest(),source_crc32=f'{crc(s):08X}',target_sha256=sha(r),target_crc32=f'{crc(r):08X}',patch_sha256=sha(patch),parent_test09_sha256=sha(p),symbols=symbols,changes=changes,gate_flag=hex(GATE),trainer_id=TRAINER,trainer_table_xrefs=refs,proposed_roster=roster,scope='Supplemental Voltage circuit gym, original trainer table and graphics preserved',verification={})
for f,b in [('Procyon_Voltage_Test_10.bps',patch),('patch-manifest.json',json.dumps(manifest,indent=2).encode()),('Test_10.private.gba',r)]:
 (out/f).write_bytes(b)
print('target',sha(r),'CRC',hex(crc(r)),'patch',len(patch),'allocated',cursor-BANK)
