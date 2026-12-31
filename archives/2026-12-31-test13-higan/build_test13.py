"""Private cumulative Test13, new Kihada/Higan supplemental restoration.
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
assert sha(p)=='4b93f606410e86c4fedcefe265d1e631afd064db9d5b17a2c2e3140e61bf5961'
r=bytearray(p);banks=[(0x1B14DC0,0x1B248B8),(0x18C900C,0x18D8774),(0x1AF017C,0x1AFF828)];BANK,END=banks[0];cursor=BANK;symbols={};bi=0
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
def literal_lz(b):return b'\x10'+len(b).to_bytes(3,'little')+b''.join(b'\0'+b[i:i+8]for i in range(0,len(b),8))
def loadimg(f,w,h):
 im=Image.open(out/f);assert im.mode=='P' and im.size==(w,h) and max(im.getdata())<=15;return im
def encode(im):
 w,h=im.size;b=bytearray()
 for ty in range(h//8):
  for tx in range(w//8):
   for y in range(8):
    for x in range(0,8,2):b.append(im.getpixel((8*tx+x,8*ty+y))|(im.getpixel((8*tx+x+1,8*ty+y))<<4))
 return bytes(b)
def palette(im):
 c=im.getpalette()
 return pk('16H',*[round(c[i*3]*31/255)|(round(c[i*3+1]*31/255)<<5)|(round(c[i*3+2]*31/255)<<10)for i in range(16)])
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
# --- Higan portrait and object graphics. Use dedicated unused indices, no existing trainer records changed.
base=0x18f031c;assert p[base+749*32+3]==0x0c
table=bytearray(p[base:base+750*32]);assert len(table)==750*32
portrait_id=0x6c;assert all(table[i*32+3]!=portrait_id for i in range(750))
b=loadimg('Higan_Battle_64x64.png',64,64);patchptr(0x1f8b60+portrait_id*8,alloc('higan_battle',literal_lz(encode(b))));patchptr(0x1f9000+portrait_id*8,alloc('higan_battle_palette',literal_lz(palette(b))))
gfxid=0xe1;gfx_table=0x4efda0;basegfx=po(gfx_table+0x2a*4);assert basegfx==0x4f05f8
for g in range(43):
 st=po(0x316758+g*4);end=po(0x316758+(g+1)*4)if g<42 else 0x316758
 for i in range((end-st)//4):
  h=po(st+4*i)
  if not 0<=h<len(p)-28:continue
  ev=po(h+4)
  if not 0<=ev<len(p)-20:continue
  o=po(ev+4);c=p[ev]
  if not 0<=o<len(p)-24*c:continue
  assert all(p[o+j*24+1]!=gfxid for j in range(c))
frames=[]
for i in range(10):
 z=loadimg(f'higan_ow_{i}.png',16,32);assert palette(z)==p[0x3318b0:0x3318d0]
 frames.append(pk('IHH',alloc(f'higan_ow_{i}',encode(z)),256,0))
info=bytearray(p[basegfx:basegfx+36]);ptrat(info,28,alloc('higan_frames',b''.join(frames)));patchptr(gfx_table+4*gfxid,alloc('higan_info',info))
# --- City map with native building crops. Existing Kihada boundary is byte-preserved.
ch,cl,W,H,city,_=mapinfo(3,15);assert(W,H)==(48,40)
_,kl,kw,kh,k,_=mapinfo(3,5);_,fl,fw,fh,f,_=mapinfo(3,14)
assert u(kl+20)==u(fl+20)
def write(x,y,v):city[y*W+x]=v
def crop(src,sw,x,y,w,h,dx,dy):
 for j in range(h):
  for i in range(w):write(dx+i,dy+j,src[(y+j)*sw+x+i])
# Native center/west/east/south connections; keep edges and build onto original paths.
path=set()
def rect(x,y,w,h):
 for j in range(y,y+h):
  for i in range(x,x+w):path.add((i,j))
rect(1,17,25,4);rect(22,13,25,4);rect(22,13,4,26);rect(6,10,32,4);rect(9,10,4,8);rect(18,10,4,8);rect(31,10,4,4);rect(9,27,30,3);rect(11,25,3,3);rect(16,24,3,4);rect(34,25,3,3);rect(25,27,4,3)
# 9-way pavement edges from city tile set. Corner concavities use flat middle.
for x,y in path:
 if not(1<=x<=46 and 1<=y<=38):continue
 left=(x-1,y)in path or x==1 and 17<=y<=20;right=(x+1,y)in path or x==46 and 13<=y<=16
 up=(x,y-1)in path;down=(x,y+1)in path or y==38 and 22<=x<=25
 tile=0x31c1
 if not up:tile=0x31b9 if left and right else 0x31b8 if not left else 0x31ba
 elif not down:tile=0x31c9 if left and right else 0x31c8 if not left else 0x31ca
 elif not left:tile=0x31c0
 elif not right:tile=0x31c2
 write(x,y,tile)
# Existing native artwork: PC, mart, gym, two houses. Exact original metatile squares kept.
crop(k,kw,24,23,5,5,7,5)  # PC door (9,9)
write(7,5,0x3001);write(11,5,0x3001)
crop(k,kw,8,14,4,4,17,6)   # mart door (19,9)
crop(k,kw,15,8,7,6,29,4)   # gym door (32,9)
crop(f,fw,4,12,5,5,10,20)   # native Futaai house (check exact door later)
crop(k,kw,28,7,6,5,32,20)    # Kokutan large wood house; door (35,24)
crop(k,kw,25,16,4,3,16,21) # red roof house; door (17,23)
# Native small pond sample from Futaai, landscaping with original trees and flower tiles.
for yy in range(4):
 for xx in range(7):
  basepond=0x1a0 if yy==0 else 0x1b0 if yy==3 else 0x1a8
  write(6+xx,31+yy,0x3000|basepond+(0 if xx==0 else 2 if xx==6 else 1))
for x in [3,5,13,15,21,23,25,27,37,39,41,43]:
 crop(k,kw,34,15,2,3,x,2)
for y in [4,7,10,24,27,30,33]:
 crop(k,kw,34,15,2,3,3,y)
 for x in [43]:crop(k,kw,34,15,2,3,x,y)
for x,y in [(15,32),(17,32),(32,32),(34,32),(37,32),(39,32),(5,24),(7,24),(40,22),(42,22)]:crop(k,kw,34,15,2,3,x,y)
# Native flowers and signs from same secondary tileset. Do not write over path.
for x,y in [(6,11),(12,11),(16,11),(22,11),(27,11),(38,10),(28,22),(30,22),(20,31),(21,31),(40,28),(6,28),(8,29),(14,30),(15,30),(21,7),(26,8),(39,7),(40,7),(39,25),(40,25),(6,5),(12,5)]:
 if (x,y)not in path:write(x,y,0x3004)
# Verify actual native door metatiles; house 1 is native door 0x43d. Exact coordinates deduced from footprints.
doors=[(9,9),(19,9),(32,9),(12,24),(35,24),(17,23)]
# house1 crop from Futaai source door (6,15) => exact desired (12,23).
doors[3]=(12,24)
# Preserve roofs and clear central paths; native flower decorations only on grass.
# preserve incoming border entrances and border metatiles.
_,_,_,_,orig,_=mapinfo(3,15)
for y in range(H):
 for x in range(W):
  if x==0 or x==47 or y==0 or y==39:assert city[y*W+x]==orig[y*W+x]
for x,y in doors:print('DOOR',x,y,hex(city[y*W+x]))
# new city layout selects native Kokutan secondary, leaving original bytes untouched.
l=bytearray(p[cl:cl+28]);ptrat(l,12,alloc('kihada_tiles',pk('1920H',*city)));ptrat(l,20,u(kl+20));newl=alloc('kihada_layout',l);assert u(0x312fdc)==ptr(cl);patchptr(ch,newl);patchptr(0x312fdc,newl)
# --- New maps: append 5 slots to existing group 34, original 8 pointers untouched.
group=bytearray(p[0x3166d8:0x3166f8]);assert po(0x3167e0)==0x3166d8
maps=[]
# PC, Mart, Gym, House A, House B. Standard native heal/mart scripts, no borrowed city-specific events.
def append_map(name,source,layout,layoutid,events,scripts=None):
 h,_,_,_,_,_=mapinfo(*source);b=bytearray(p[h:h+28]);ptrat(b,0,layout);ptrat(b,4,events);ptrat(b,8,alloc(name+'_empty_map_script',b'\x00')if scripts is None else scripts);ptrat(b,12,0);S.pack_into('<H',b,18,layoutid);b[20]=0x64
 np=alloc(name+'_header',b);maps.append(np)
# Clone native existing PC and mart rooms, direct native nurse/mart scripts verified; preserve exits.
pch,pcl,_,_,_,_=mapinfo(10,12)
pc=make_events('kihada_pc',[obj(0x40,1,11,11,0x8184f7e),obj(0x1e,2,7,16,notice('pc_guest','ここで ポケモンを やすませよう。'))],[(11,17,3,0,15,3)])
append_map('kihada_pc',(10,12),ptr(pcl),8,pc)
mh,ml,_,_,_,_=mapinfo(9,5);mart=make_events('kihada_mart',[obj(0x44,1,2,3,0x85248c0)],[(3,7,3,1,15,3),(4,7,3,1,15,3),(5,7,3,1,15,3)])
append_map('kihada_mart',(9,5),ptr(ml),10,mart)
# --- Gym: user concept-derived tile set, room 32x28; all pits/walls solid. 
names=['void','dark','floor','floor_decor','wood','bridge','railing','wall','wall_top','pillar_top','pillar','lamp_top','lamp_base','steps','door','entry','edge','statue']
metaid={name:i for i,name in enumerate(names)}
tiledata=bytearray(0x5000);mt=bytearray(640*16);attrs=bytearray(640*4)
for i,name in enumerate(names):
 q=loadimg('tile_'+name+'.png',16,16);b=encode(q);baseidx=1+4*i;tiledata[32*baseidx:32*(baseidx+4)]=b
 S.pack_into('<8H',mt,i*16,*range(baseidx,baseidx+4),0,0,0,0)
 # same rendering layer as existing Shrine; door native south arrow 0x65.
 S.pack_into('<I',attrs,i*4,0x20000065 if name=='door' else 0x20000000)
pal=palette(loadimg('tile_floor.png',16,16))*13
tiles=alloc('higan_arena_tilebytes',tiledata);pp=alloc('higan_arena_palettes',pal);meta=alloc('higan_arena_metatiles',mt);attr=alloc('higan_arena_attributes',attrs)
ts1=alloc('higan_arena_tileset_primary',pk('6I',0,tiles,pp,meta,0,attr))
ts2=alloc('higan_arena_tileset_secondary',pk('6I',0x100,alloc('arena_secondary_blank',b'\0'*0x3000),pp,alloc('arena_secondary_metatiles',b'\0'*(384*16)),0,alloc('arena_secondary_attributes',b'\0'*(384*4))))
gw,gh=32,28;arena=[0x3400|metaid['dark']]*(gw*gh)
def at(x,y,name,walk=False):arena[y*gw+x]=(0x3000 if walk else 0x3400)|metaid[name]
def box(x,y,w,h,name,walk=False):
 for yy in range(y,y+h):
  for xx in range(x,x+w):at(xx,yy,name,walk)
# Walls, perimeter, central promenade, four platforms and wooden bridges. 
box(0,0,32,2,'wall_top')
for x in range(1,31):at(x,1,'wall' if x%4==1 else 'wall_top')
box(1,2,30,1,'wall_top')
for x in (0,31):box(x,2,1,25,'wall')
box(2,3,3,23,'floor',True);box(27,3,3,23,'floor',True)
box(2,23,28,3,'floor',True);box(13,8,6,18,'floor',True)
box(8,3,16,5,'wood',True);box(8,7,5,1,'railing');box(19,7,5,1,'railing');box(13,8,6,1,'steps',True)
box(5,9,5,5,'floor',True);box(9,11,4,2,'bridge',True)
box(22,5,4,4,'floor',True);box(23,8,2,3,'bridge',True)
box(21,11,4,4,'floor',True);box(19,12,2,2,'bridge',True);box(25,12,2,2,'bridge',True)
box(6,17,5,5,'floor',True);box(5,18,1,2,'bridge',True);box(11,18,2,2,'bridge',True)
box(21,17,5,5,'floor',True);box(19,18,2,2,'bridge',True);box(26,18,1,2,'bridge',True)
# Decorative floor variants, pillars, lanterns and statues. Accessible adjacent positions ensured.
for x,y in [(2,4),(2,8),(2,14),(2,21),(29,4),(29,8),(29,14),(29,21)]:at(x,y,'pillar_top');at(x,y+1,'pillar')
for x,y in [(13,24),(18,24)]:at(x,y,'statue')
for x,y in [(7,10),(23,11),(8,18),(23,18),(23,6)]:at(x,y,'lamp_top');at(x,y+1,'lamp_base')
box(14,25,4,1,'entry',True);box(15,26,2,1,'door',True);box(0,27,32,1,'void');box(1,26,14,1,'wall_top');box(17,26,14,1,'wall_top')
# Existing map layout header cloned from normal gym with new tilesets and borders.
_,oldl,_,_,_,_=mapinfo(10,16);newar=bytearray(p[oldl:oldl+28]);S.pack_into('<II',newar,0,gw,gh);ptrat(newar,8,alloc('arena_border',b'\0'*8));ptrat(newar,12,alloc('arena_map',pk('%dH'%(gw*gh),*arena)));ptrat(newar,16,ts1);ptrat(newar,20,ts2);al=alloc('arena_layout',newar);layoutid=0x16e
# old layout referenced by no existing map; preserve its original bytes.
patchptr(0x312c38+4*layoutid,al)
# --- Native trainer engine, all prior 750 copies preserved; reserve entries through 759.
# All proposed Higan moves validated in extracted dataset. Gym trainer teams use native level-up records.
roster=[(120,48,279,187,391,419,282,109),(135,49,218,142,53,387,261,392),(145,50,91,200,405,242,334,103),(160,51,214,141,434,292,185,574),(180,52,53,196,521,370,277,269)]
data=out/'endgame-evidence'
if not data.is_dir():data=out.parent/'endgame-evidence'
rows=lambda name:list(csv.DictReader((data/name).open(encoding='utf-8-sig')))
sl={int(v['ID']):v for v in rows('Native_Species.csv')};mv={int(v['Move_ID']):v for v in rows('Native_Moves.csv')};learn=rows('Native_Levelup.csv')
def verify(q):
 iv,lv,sid,held,*ms=q
 for m in ms:assert any(int(v['Species_ID'])==sid and int(v['Move_ID'])==m and int(v['Level'])<=lv for v in learn),(sid,m)
for q in roster:verify(q)
def auto(sid,lv):
 st=sl[sid];types={int(st['Type1_ID']),int(st['Type2_ID'])};cand=[]
 for v in learn:
  m=int(v['Move_ID'])
  if int(v['Species_ID'])!=sid or int(v['Level'])>lv or m not in mv:continue
  t=mv[m];power=int(t['Power']);acc=int(t['Accuracy'])
  if power>=40 and (acc>=80 or acc==0):cand.append((power+(25 if int(t['Type_ID'])in types else 0),m,int(t['Type_ID'])))
 chosen=[]
 for _,m,t in sorted(set(cand),reverse=True):
  if m not in chosen and len(chosen)<4:chosen.append(m)
 assert len(chosen)==4,(sid,chosen)
 a=(100,lv,sid,0,*chosen);verify(a);return a
trainer_teams=[[auto(245,45),auto(98,46)],[auto(232,45),auto(182,46)],[auto(70,46),auto(108,47)],[auto(307,46),auto(132,47)]]
template_ids=[146,19,91,148];names2=['ヨモギ','スミレ','カエデ','クズ']
table+=table[:32]*10
assert len(table)==760*32
for j,team in enumerate(trainer_teams+[roster]):
 i=760+j;t=bytearray(table[(template_ids[j] if j<4 else 419)*32:((template_ids[j] if j<4 else 419)+1)*32]);t[0]=3;t[4:16]=enc(names2[j] if j<4 else 'ヒガン').ljust(12,b'\xff');t[24]=len(team)
 if j==4:t[3]=portrait_id;t[1]=0x54
 ptrat(t,28,alloc(f'trainer_{i}_party',b''.join(pk('8H',*q)for q in team)));table+=t
assert len(table)==765*32
nt=alloc('trainer_table13',table);refs=[i*4 for i,(v,)in enumerate(S.iter_unpack('<I',p)) if v==ptr(base)];assert len(refs)==22
for a in refs:patchptr(a,nt)
# Lamps and gym trainers, native scripts. Four lamp flags persist; no puzzle reset on exit.
lamps=[0x1f2,0x1f3,0x1f4,0x1f5];battleflags=list(range(0x7f8,0x7fc));leaderflag=0x7fc
post=notice('higan_done','よくぞ ここまで きた。\nリーグへの みちが ひらけよう。')
need=notice('need_seven','バッジを ななつ あつめてこい。')
puzz=notice('need_lamps','よっつの あかりを ともし\nトレーナーに かつのだ。')
relit=notice('lamp_already','あかりが ともっている。')
lamp_scripts=[]
for j,f in enumerate(lamps):
 lamp_scripts.append(alloc(f'lamp_{j}',b'\x6a'+chk(f,relit,1)+setf(f)+msg(txt(f'lamp_{j}_text','ランタンに あかりを ともした!'),6)+b'\x6c\x02'))
trainer_obj=[]
for j,(x,y)in enumerate([(10,11),(4,15),(12,18),(26,13)]):
 intro=txt(f'gymtrainer{j}_intro','かげの ちからを みせよう!')
 loss=txt(f'gymtrainer{j}_loss','みごとだ!')
 sc=alloc(f'gymtrainer{j}',b'\x5c\x00'+pk('HHII',760+j,0,intro,loss)+msg(txt(f'gymtrainer{j}_post','あかりを ともすのだ。'),6)+b'\x02')
 trainer_obj.append(obj([0x19,0x25,0x1d,0x28][j],2+j,x,y,sc))
leadintro=txt('higan_intro','わたしは ヒガン。\nかげと ひかりを あやつるもの。\fきみの ちからを みせてくれ!')
leadloss=txt('higan_loss','すばらしい!\nきみの かちだ。')
award=alloc('higan_award',setf(0x827)+msg(txt('higan_award_text','さいごの バッジを\nてに いれた!'),4)+b'\x6c\x02')
leader_script=alloc('higan_script',b'\x6a\x5a'+b''.join(chk(f,need)for f in range(0x820,0x827))+chk(0x7ed,need)+chk(0x827,post,1)+b''.join(chk(f,puzz)for f in lamps+battleflags)+b'\x5c\x01'+pk('HHIII',764,0,leadintro,leadloss,award)+b'\x02')
guide=obj(0x5b,6,18,23,notice('gymguide','よっつの ランタンに あかりを!\nトレーナーを たおして すすもう。'))
gbg=[(7,11,lamp_scripts[0]),(23,12,lamp_scripts[1]),(8,19,lamp_scripts[2]),(23,19,lamp_scripts[3])]
gev=make_events('higan_gym',[obj(gfxid,1,15,5,leader_script)]+trainer_obj+[guide],[(15,26,3,2,15,3),(16,26,3,2,15,3)],gbg)
append_map('higan_gym',(10,16),al,layoutid,gev)
# Two lived-in native houses, with new occupants and working doors.
for j in range(3):
 hh,hl,_,_,_,_=mapinfo(9,4)
 ev=make_events('kihada_house'+str(j),[obj(0x11 if j==0 else 0x1c,1,4,4,notice('house'+str(j),'キハダシティへ ようこそ。\nゆっくり していってね。'))],[(3,7,3,3+j,15,3),(4,7,3,3+j,15,3),(5,7,3,3+j,15,3)])
 append_map('kihada_house'+str(j),(9,4),ptr(hl),11,ev)
assert len(maps)==6
group+=pk('6I',*maps);patchptr(0x3167e0,alloc('group34_extended',group))
# City five building warps and residents. Existing map header retains original connections/map script.
residents=[obj(0x28,1,11,15,notice('city_resident1','キハダシティは しずかな まち。\nジムへ いってみると いいよ。')),obj(0x20,2,28,17,notice('city_resident2','リーグは きたの しまに あるよ。')),obj(0x1a,3,30,31,notice('city_resident3','ポケモンと いっしょに\nさんぽを しているの。')),obj(0x16,4,16,29,notice('city_resident4','いけの そばは きもちが いいね。')),obj(0x34,5,37,11,notice('city_resident5','ヒガンさんは かげの ジムリーダー。'))]
ce=make_events('kihada_city',residents,[(x,y,0,1 if i in (1,3,4,5) else 0,8+i,34)for i,(x,y)in enumerate(doors)],[(5,19,notice('city_sign','キハダシティ\nかげと ひかりの まち'))])
patchptr(ch+4,ce)
# Restrict native League entrance pending repair; facade/warp coordinates preserved, add no invalid access.
# Currently existing broken lobby untouched, protected by new reversible gate (after badge still closed until repaired).
rh,rl,rw,rhgt,rt,re=mapinfo(3,9)
ro=po(re+4);existing=[p[ro+i*24:ro+(i+1)*24]for i in range(p[re])]
# Keep native objects/coords and original events by cloning, attach guard ahead of existing door.
guard=notice('league_pending','ポケモンリーグは じゅんびちゅう。\nいまは たちいり できない。')
guard_obj=obj(0x5b,4,11,7,guard)
eo=alloc('rokusho_guard_objects',b''.join(existing)+guard_obj);rb=bytearray(p[re:re+20]);rb[0]+=1;ptrat(rb,4,eo);patchptr(rh+4,alloc('rokusho_guard_events',rb))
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
meta=b'Isolated Test13; Gemini Higan and Kihada supplemental reconstruction, original source retained; League lobby protected.'
patch=bytearray(b'BPS1'+num(len(s))+num(len(r))+num(len(meta))+meta);pos=0;changes=[]
for a,b in edits:
 if a>pos:patch+=num((a-pos-1)<<2)
 patch+=num(((b-a-1)<<2)|1)+r[a:b];pos=b
 changes.append(dict(offset=a,length=b-a,old_sha256=sha(s[a:b]),new_sha256=sha(r[a:b])))
if pos<len(r):patch+=num((len(r)-pos-1)<<2)
patch+=pk('II',crc(s),crc(r));patch+=pk('I',crc(patch))
manifest=dict(source_size=len(s),source_sha1=hashlib.sha1(s).hexdigest(),source_crc32=f'{crc(s):08X}',target_sha256=sha(r),target_crc32=f'{crc(r):08X}',patch_sha256=sha(patch),parent_test12_sha256=sha(p),symbols=symbols,changes=changes,roster=roster,trainer_teams=trainer_teams,city_doors=doors,scope='Supplemental Kihada City and Higan Gym; League protected, not complete',verification={})
for f,b in [('Procyon_Higan_Test_13.bps',patch),('patch-manifest.json',json.dumps(manifest,indent=2).encode()),('Test_13.private.gba',r)]: (out/f).write_bytes(b)
print('target',sha(r),'CRC',hex(crc(r)),'patch',len(patch),'allocated',sum(v['length'] for v in symbols.values()))
