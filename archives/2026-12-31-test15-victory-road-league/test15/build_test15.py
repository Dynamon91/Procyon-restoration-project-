"""Private cumulative Test15, native Victory Road ladders and supplemental safe entrance/exit.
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
assert sha(p)=='88ee1f7568c8880d98501148c9bc1e76ac457cc8119e4579c817debb34ec0d0a'
r=bytearray(p);banks=[(0x1b00010,0x1b0d800),(0x17a3704,0x17b0998)];BANK,END=banks[0];cursor=BANK;symbols={};bi=0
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


# Reuse native cave tile data, except one necessary one-tile floor opening.
plan=json.loads((out/'warp_plan.json').read_text())
maps=[tuple(v)for v in plan['maps']];entry=tuple(plan['entry']);exitvr=tuple(plan['exit'])
pairlist=[(tuple(a),tuple(b))for a,b in plan['exact_pairs']+plan['supplemental_pairs']]
pairs={x:y for a,b in pairlist for x,y in [(a,b),(b,a)]}
assert len(pairs)==40
visit=dict(zip(maps,range(0x361,0x368)));OPEN=0x369;CLEAR=0x36a
# Each candidate flag was absent from source and parent script opcode sequences and event object flags.
reserved=set(visit.values())|{OPEN,CLEAR}
for f in reserved:
 assert not any(bytes([op])+pk('H',f)in p for op in (0x29,0x2a,0x2b))
# Open a single separating wall tile at the original 1:41 upper-left alcove
# so the coordinate-matched ladder into 1:62 can actually be reached.
h,l,W,H,tiles,_=mapinfo(1,41);assert tiles[6*W+7]==0x0683
tiles[6*W+7]=0x3281;ll=bytearray(p[l:l+28]);ptrat(ll,12,alloc('native_floor41_opened_tiles',pk('%dH'%(W*H),*tiles)));newl=alloc('native_floor41_layout',ll)
lid=S.unpack_from('<H',p,h+18)[0];assert u(0x312c38+4*lid)==ptr(l);patchptr(h,newl);patchptr(0x312c38+4*lid,newl)
# Rokusho uses the same primary outdoor tiles as other native routes. Place two compact native-style cavern mouths,
# keeping existing League façade, original connection, and every non-grass tile unmodified.
rh,rl,rw,rhgt,rt,re=mapinfo(3,9);assert(rw,rhgt)==(24,40);old=rt[:]
def put(x,y,v):
 assert 0<=x<rw and 0<=y<rhgt and rt[y*rw+x]==0x3001,(x,y,hex(rt[y*rw+x]))
 rt[y*rw+x]=v
# One compact rock outcrop with a native 3-tile mouth (primary shared metatiles).
rock=[[0x046b,0x046c,0x046c,0x046c,0x046c,0x046c,0x046d],
 [0x047b,0x047c,0x047c,0x047c,0x047c,0x047c,0x047d],
 [0x047b,0x047c,0x060f,0x0617,0x0607,0x047c,0x047d],
 [0x0479,0x0479,0x063a,0x323e,0x063f,0x0479,0x0479]]
for x,y in [(3,26),(15,12)]:
 for j,row in enumerate(rock):
  for i,t in enumerate(row):put(x+i,y+j,t)
mouth0=(6,29);mouth1=(18,15)
# Native pavement path in Rokusho, branching toward the two entrances.
path=set()
def rect(x,y,w,h):
 for yy in range(y,y+h):
  for xx in range(x,x+w):path.add((xx,yy))
rect(10,8,4,30);rect(6,30,7,3);rect(5,30,3,3);rect(12,16,8,3);rect(17,16,3,3)
for x,y in sorted(path):
 if rt[y*rw+x]!=0x3001:continue
 left=(x-1,y)in path;right=(x+1,y)in path;up=(x,y-1)in path;down=(x,y+1)in path or y==36 and 10<=x<=13
 tile=0x31c1
 if not up:tile=0x31b9 if left and right else 0x31b8 if not left else 0x31ba
 elif not down:tile=0x31c9 if left and right else 0x31c8 if not left else 0x31ca
 elif not left:tile=0x31c0
 elif not right:tile=0x31c2
 put(x,y,tile)
# Plant completed native forest footprints on the empty sides of the island, not across entrances or paths.
tree=(0x31c5,0x31bf,0x5c6,0x5c7,0x5f7,0x5ff);count=0
for x,y in [(0,y)for y in range(2,38,3)]+[(22,y)for y in range(2,38,3)]+[(3,10),(4,16),(2,20),(5,20),(18,21),(20,25),(18,31),(2,33),(15,33),(4,5),(20,5)]:
 cells=[(x+dx,y+dy)for dy in range(3)for dx in range(2)]
 if all(0<=xx<rw and 0<=yy<rhgt and rt[yy*rw+xx]==0x3001 for xx,yy in cells):
  for (xx,yy),t in zip(cells,tree):put(xx,yy,t)
  count+=1
# Only new visual content on empty grass; façade and native southern connection untouched.
assert all(before==after or before==0x3001 for before,after in zip(old,rt))
assert all(rt[y*rw+x]==old[y*rw+x]for y in range(0,8)for x in range(6,17))
ll=bytearray(p[rl:rl+28]);ptrat(ll,12,alloc('rokusho_victory_road_tiles',pk('%dH'%(rw*rhgt),*rt)));lp=alloc('rokusho_victory_road_layout',ll);lid=S.unpack_from('<H',p,rh+18)[0];assert u(0x312c38+4*lid)==ptr(rl);patchptr(rh,lp);patchptr(0x312c38+4*lid,lp)
# New gates do not change story or trainer records. All eight badges and native Aran test flag are required.
need=notice('vr_need_badges','バッジを やっつ あつめ\nコスモだんを とめてこい。')
gateopen=alloc('vr_entrance_guard',b'\x6a\x5a'+b''.join(chk(f,need)for f in range(0x820,0x828))+chk(0x7fd,need)+msg(txt('vr_entrance_open','チャンピオンロードへ ようこそ!\nななつの どうくつを たどるのだ。'))+setf(OPEN)+b'\x53'+pk('H',5)+b'\x6c\x02')
exitlocked=notice('vr_exit_locked','こちらは ロードの でぐちだ。\nいりぐちから すすんでくれ。')
notdone=notice('vr_not_done','まだ すべての どうくつを\nまわって いないようだ。')
done=alloc('vr_exit_open',b'\x6a\x5a'+b''.join(chk(f,notdone)for f in visit.values())+msg(txt('vr_exit_open_text','ななつの どうくつを\nすべて まわったのだな!\fリーグへの みちが ひらけよう。'))+setf(CLEAR)+b'\x53'+pk('H',1)+b'\x6c\x02')
facade=notice('league_vr_pending','リーグは じゅんびちゅう。\nロードを さきに すすもう。')
facadedone=notice('league_vr_passed','ロードを こえたのだな!\nリーグは まだ じゅんびちゅう。')
facadegate=alloc('league_vr_guard',chk(CLEAR,facade)+b'\x05'+pk('I',facadedone))
ro=po(re+4);objs=bytearray(p[ro:ro+24*p[re]]);assert p[re]==4 and S.unpack_from('<hh',objs,3*24+4)==(11,7)
ptrat(objs,3*24+16,facadegate)
objs+=obj(0x5b,5,*mouth0,gateopen,OPEN)+obj(0x5b,6,*mouth1,exitlocked,CLEAR)
# Native facade warp preserved at index 0; unused native dummy warp removed from active table (original bytes retained).
warps_old=p[po(re+8):po(re+8)+8];assert S.unpack('<hhBBBB',warps_old)==(11,6,0,0,0,13)
# Each native ladder and exit gets stable indices within its map.
warps_by={m:[] for m in maps}
for a in sorted(pairs):warps_by[a[:2]].append(a)
warps_by[entry[:2]]=[entry,exitvr]+warps_by[entry[:2]]
index={a:i for m,vs in warps_by.items()for i,a in enumerate(vs)}
new_warps=warps_old+pk('hhBBBB',*mouth0,0,index[entry],39,1)+pk('hhBBBB',*mouth1,0,index[exitvr],39,1)
ev=bytearray(p[re:re+20]);ev[0]=6;ev[1]=3;ptrat(ev,4,alloc('rokusho_road_objects',objs));ptrat(ev,8,alloc('rokusho_road_warps',new_warps));patchptr(rh+4,alloc('rokusho_road_events',ev))
# All nine coordinate-matched links and eleven explicitly supplemental pairs. Native original map events are null.
# On-transition script only records visits; archived prior script bytes retained but not executed (no original object tables).
for m,vs in warps_by.items():
 g,n=m;hh,ll,ww,hg,aa,ee=mapinfo(g,n);assert u(hh+4)==0
 rows=[]
 for a in vs:
  _,_,x,y=a
  if a==entry:b=(3,9,*mouth0);wi=1
  elif a==exitvr:b=(3,9,*mouth1);wi=2
  else:b=pairs[a];wi=index[b]
  rows.append((x,y,aa[y*ww+x]>>12,wi,b[1],b[0]))
 objects=[obj(0x5b,1,exitvr[2],exitvr[3],done,CLEAR)]if m==exitvr[:2]else []
 ep=make_events(f'vr_{g}_{n}',objects,rows)
 patchptr(hh+4,ep)
 sc=alloc(f'vr_{g}_{n}_visit_script',setf(visit[m])+b'\x02')
 patchptr(hh+8,alloc(f'vr_{g}_{n}_on_transition',b'\x03'+pk('I',sc)+b'\x00'))
print('trees',count,'paired',len(pairs)//2)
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
meta=b'Isolated Test15; native Victory Road tile layouts and matched ladder pairs plus supplemental safe connectors; League lobby protected.'
patch=bytearray(b'BPS1'+num(len(s))+num(len(r))+num(len(meta))+meta);pos=0;changes=[]
for a,b in edits:
 if a>pos:patch+=num((a-pos-1)<<2)
 patch+=num(((b-a-1)<<2)|1)+r[a:b];pos=b
 changes.append(dict(offset=a,length=b-a,old_sha256=sha(s[a:b]),new_sha256=sha(r[a:b])))
if pos<len(r):patch+=num((len(r)-pos-1)<<2)
patch+=pk('II',crc(s),crc(r));patch+=pk('I',crc(patch))
manifest=dict(source_size=len(s),source_sha1=hashlib.sha1(s).hexdigest(),source_crc32=f'{crc(s):08X}',target_sha256=sha(r),target_crc32=f'{crc(r):08X}',patch_sha256=sha(patch),parent_test14_sha256=sha(p),symbols=symbols,changes=changes,scope='Seven native Victory Road maps; nine matching ladder pairs, eleven supplemental pairs; one tile opening; new Rokusho entrances and seven visit gates; League protected',warp_plan=plan,visit_flags={str(k):v for k,v in visit.items()},entrance_flag=OPEN,clear_flag=CLEAR,verification={})
for f,b in [('Procyon_Victory_Road_Test_15.bps',patch),('patch-manifest.json',json.dumps(manifest,indent=2).encode()),('Test_15.private.gba',r)]: (out/f).write_bytes(b)
print('target',sha(r),'CRC',hex(crc(r)),'patch',len(patch),'allocated',sum(v['length'] for v in symbols.values()))
