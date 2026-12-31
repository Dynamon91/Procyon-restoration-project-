"""Private cumulative Test15b, repaired League lobby and native-species encounter restoration.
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
assert sha(p)=='082bd763218713433bf6731cfae9e0d1590da57fa7c6fb769345b630e52f64d8'
r=bytearray(p);banks=[(0x17a3704,0x17b0998),(0x1c277d8,0x1c342cc)];BANK,END=banks[0];cursor=BANK;symbols={};bi=0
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



# Rokusho facade and Victory Road are preserved. Fix border mismatch with existing native Futaai forest border.
rh,rl,rw,rhgt,rt,re=mapinfo(3,9);_,fl,_,_,_,_=mapinfo(3,14);assert u(rl+16)==u(fl+16)
# Border four metatiles are all primary (shared tileset); no replacement of the actual native facade.
border=po(fl+8);bt=S.unpack_from('<4H',p,border);assert all((v&0x3ff)<640 for v in bt),bt
ll=bytearray(p[rl:rl+28]);ptrat(ll,8,u(fl+8))
# One top pavement line follows the existing front steps without a lone protruding corner.
assert(rt[8*rw+13]&0x3ff)<640
for x in (10,11,12,13):
 if rt[8*rw+x] in (0x31b8,0x31b9,0x31ba,0x31c0,0x31c1,0x31c2):rt[8*rw+x]=0x31c0 if x==10 else 0x31c2 if x==13 else 0x31c1
ptrat(ll,12,alloc('rokusho_clean_road',pk('%dH'%(rw*rhgt),*rt)));lp=alloc('rokusho_clean_border_layout',ll);lid=S.unpack_from('<H',p,rh+18)[0];assert u(0x312c38+4*lid)==ptr(rl);patchptr(rh,lp);patchptr(0x312c38+4*lid,lp)
# New League lobby, original 25×18 dimensions, native PC interior assets, native nurse and original lobby shop.
# Retain original parent layout/event bytes; old inherited scripts have invalid warp destinations. Battle rooms stay sealed.
lh,lo,W,H,old,le=mapinfo(13,0);assert(W,H)==(25,18)
_,pcL,pw,ph,pc,_=mapinfo(11,5);assert(pw,ph)==(20,20)
assert u(lo+16)==u(pcL+16) and u(lo+20)==u(pcL+20)
a=[0x0408]*(W*H)
def at(x,y,t):assert 0<=x<W and 0<=y<H;a[y*W+x]=t
def get(x,y):return pc[y*pw+x]
def crop(sx,sy,w,h,dx,dy):
 for j in range(h):
  for i in range(w):at(dx+i,dy+j,get(sx+i,sy+j))
# Walls and lower hall (native primary wall and native PC floor).
for y in range(2,17):
 for x in range(1,24):at(x,y,0x3281)
 at(1,y,0x328b);at(23,y,0x328a)
for x in range(1,24):
 at(x,0,0x0694 if x==1 else 0x0697 if x==23 else 0x0695)
 at(x,1,0x069c if x==1 else 0x069f if x==23 else 0x069d)
# Wall art columns from original room at x5,15; complete floor-front desk blocks.
for x in(3,9,15,21):at(x,0,0x0696);at(x,1,0x06b1)
at(12,1,0x06de) # native stairs art, sealed by attendant; no active warp toward unfinished rooms
crop(8,11,7,2,4,3);crop(8,11,7,2,14,3)
# Native PC decorative emblem (five full rows) and native statue/column corner.
crop(9,13,5,4,10,9);crop(16,13,2,4,21,9)
# Native potted plants on either side of central staircase, same art and tile layer.
at(10,2,0x06b8);at(14,2,0x06b8)
at(2,13,0x06b8);at(22,13,0x06b8)
# Front edge and entrance arrow, using original exact 3-tile native PC rug and threshold.
for x in range(1,24):at(x,17,0x0408)
crop(10,17,3,2,11,16)
assert a[16*W+12]==0x32ad
# Copy layout metadata from working native room; preserve 25×18 and use original League layout ID.
lay=bytearray(p[pcL:pcL+28]);S.pack_into('<II',lay,0,W,H);ptrat(lay,12,alloc('league_lobby_tiles',pk('%dH'%(W*H),*a)));layptr=alloc('league_lobby_layout',lay)
lid=S.unpack_from('<H',p,lh+18)[0];assert u(0x312c38+4*lid)==ptr(lo);patchptr(lh,layptr);patchptr(0x312c38+4*lid,layptr)
guard=notice('lobby_league_guard','してんのうは まだ じゅんびちゅう。\nここで ポケモンを やすませよう。')
welcome=notice('lobby_guide','ポケモンリーグへ ようこそ!\nかいふくと かいものが できるよ。')
other=notice('lobby_guest','チャンピオンロードを こえたね。\nつぎは してんのうだ!') 
nurse=obj(0x40,1,7,3,0x8187717);shop=obj(0x44,2,17,3,0x8189b97)
# Original League clerk script preserves original shop list; nurse uses verified native Futaai healing script.
ev=make_events('league_lobby',[nurse,shop,obj(0x5b,3,12,2,guard),obj(0x1e,4,10,15,welcome),obj(0x28,5,20,13,other)],[(12,16,3,0,9,3)])
patchptr(lh+4,ev);patchptr(lh+8,alloc('league_lobby_empty_script',b'\0'));r[lh+20]=0x89
# Enable access only after the actual reconstructed Victory Road clear, eight badges and Aran.
# Flag 0x36b is unused by known original and parent script opcode sequences.
LOBBY=0x36b;assert not any(bytes([op])+pk('H',LOBBY)in p for op in (0x29,0x2a,0x2b))
deny=notice('league_need_road','チャンピオンロードを こえてから\nここへ もどってくるんだ。')
openlobby=alloc('league_lobby_open',b'\x6a\x5a'+b''.join(chk(f,deny)for f in range(0x820,0x828))+chk(0x7fd,deny)+chk(0x36a,deny)+msg(txt('league_lobby_open_text','ポケモンリーグへ ようこそ!\nゆっくり やすんでいくと いい。'))+setf(LOBBY)+b'\x53'+pk('H',4)+b'\x6c\x02')
ro=po(re+4);objs=bytearray(p[ro:ro+24*p[re]]);assert p[re]==6 and S.unpack_from('<hh',objs,3*24+4)==(11,7)
ptrat(objs,3*24+16,openlobby);S.pack_into('<H',objs,3*24+20,LOBBY)
ev=bytearray(p[re:re+20]);ptrat(ev,4,alloc('rokusho_lobby_objects',objs));patchptr(rh+4,alloc('rokusho_lobby_events',ev))
# All 84 Victory Road land slots were species1 (starter), original unused placeholders. Preserve exact original encounter levels and rates;
# use only native cave species and evolved relatives with complete native stats and level-up data. This is explicitly supplemental ecology.
addresses={(1,39):0x390c38,(1,40):0x390c4c,(1,41):0x390c60,(1,62):0x390cb0,(2,55):0x391430,(3,64):0x3910ac,(3,65):0x391570}
rosters={(1,39):[61,62,20,50,58,21,190,294,62,50,59,68],
 (1,40):[62,21,50,59,190,62,63,51,294,59,386,68],
 (1,41):[62,21,59,51,190,62,63,295,50,21,386,69],
 (1,62):[63,21,51,59,190,62,60,295,386,63,51,69],
 (2,55):[62,21,51,190,59,63,295,60,386,51,69,387],
 (3,64):[63,21,51,190,295,59,60,386,62,51,69,387],
 (3,65):[63,21,51,190,295,59,60,386,62,63,69,387]}
import collections
data=out.parent/'endgame-evidence'
species={int(x['ID']):x for x in csv.DictReader((data/'Native_Species.csv').open(encoding='utf-8-sig'))}
lv=collections.defaultdict(list)
for x in csv.DictReader((data/'Native_Levelup.csv').open(encoding='utf-8-sig')):lv[int(x['Species_ID'])].append((int(x['Level']),int(x['Move_ID'])))
records=[]
for (g,n),addr in addresses.items():
 assert p[addr:addr+4]==bytes([g,n,0,0]);oldinfo=po(addr+4);oldslots=po(oldinfo+4);rate=p[oldinfo];assert rate==7 and p[oldinfo:oldinfo+4]==s[oldinfo:oldinfo+4]
 values=[]
 for i,sid in enumerate(rosters[g,n]):
  mn,mx,oldid=S.unpack_from('<BBH',p,oldslots+i*4);assert oldid==1 and p[oldslots+i*4:oldslots+i*4+4]==s[oldslots+i*4:oldslots+i*4+4]
  assert all(int(species[sid][k])>0 for k in ('HP','Atk','Def','Speed','SpAtk','SpDef'))
  assert len({m for lev,m in lv[sid] if lev<=mn})>=4
  values.append((mn,mx,sid))
 ip=alloc(f'vr_{g}_{n}_encounters',b''.join(pk('BBH',*x)for x in values))
 z=bytearray(p[oldinfo:oldinfo+8]);ptrat(z,4,ip);patchptr(addr+4,alloc(f'vr_{g}_{n}_wild_info',z))
 records.append({'map':[g,n],'rate':rate,'slots':values})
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
meta=b'Isolated Test15b; League lobby repair with native services and safe exit; supplemental native-species cave ecology; League battle rooms protected.'
patch=bytearray(b'BPS1'+num(len(s))+num(len(r))+num(len(meta))+meta);pos=0;changes=[]
for a,b in edits:
 if a>pos:patch+=num((a-pos-1)<<2)
 patch+=num(((b-a-1)<<2)|1)+r[a:b];pos=b
 changes.append(dict(offset=a,length=b-a,old_sha256=sha(s[a:b]),new_sha256=sha(r[a:b])))
if pos<len(r):patch+=num((len(r)-pos-1)<<2)
patch+=pk('II',crc(s),crc(r));patch+=pk('I',crc(patch))
manifest=dict(source_size=len(s),source_sha1=hashlib.sha1(s).hexdigest(),source_crc32=f'{crc(s):08X}',target_sha256=sha(r),target_crc32=f'{crc(r):08X}',patch_sha256=sha(patch),parent_test15_sha256=sha(p),symbols=symbols,changes=changes,scope='Native-asset repaired League lobby and safe services; native species cave ecology retains original levels and rates; League battle rooms protected',native_encounter_records=records,lobby_flag=LOBBY,verification={})
for f,b in [('Procyon_League_Lobby_Test_15b.bps',patch),('patch-manifest.json',json.dumps(manifest,indent=2).encode()),('Test_15b.private.gba',r)]: (out/f).write_bytes(b)
print('target',sha(r),'CRC',hex(crc(r)),'patch',len(patch),'allocated',sum(v['length'] for v in symbols.values()))
