"""Private cumulative Test14, supplemental Cosmo commander return.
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
assert sha(p)=='d73bdcb676812b08106488ee0bead165fc31292cac20ce4b9824e1403cd8ace0'
r=bytearray(p);banks=[(0x15e692c,0x15f4720)];BANK,END=banks[0];cursor=BANK;symbols={};bi=0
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

# Eight-badge supplemental return to Phantom Shrine. Native commander Aran record
# is cloned, never replaces original. No new legendary/species or unverified boss identity.
base=25991160;table=bytearray(p[base:base+765*32])
entry=bytearray(table[408*32:409*32]);assert entry[3]==0x0b and entry[24]==3
oldparty=po(base+408*32+28);roster=[]
for j,lv in enumerate((52,53,54)):
 q=list(S.unpack_from('<8H',p,oldparty+j*16));q[1]=lv;roster.append(q)
ptrat(entry,28,alloc('aran_native_roster_scaled',b''.join(pk('8H',*q)for q in roster)));table+=entry
nt=alloc('trainer_table14',table);refs=[i*4 for i,(v,)in enumerate(S.iter_unpack('<I',p)) if v==ptr(base)];assert len(refs)==22
for a in refs:patchptr(a,nt)
# Old trainer records, items and moves are unchanged.
assert table[:765*32]==p[base:base+765*32]
need=notice('need_eight','まだ ここに くるのは はやい。\nバッジを やっつ あつめてこい。')
intro=txt('aran_intro','アランだ! ここまで きたか!\nたたかいのかみが ねむる このち。\fコスモだんの じゃまは させない!\nこれが さいごの たたかいだ!')
loss=txt('aran_loss','くっ… まけたか!\nふういんは とけなかった…')
after=txt('aran_post','コスモだんの けいかくは\nここで おわりだ。\fたたかいのかみは まだ ねむる。\nリーグへの みちを さがすがいい。')
post=alloc('aran_post_script',msg(after,6)+b'\x6c\x02')
aran=alloc('aran_return',b'\x6a\x5a'+b''.join(chk(f,need)for f in range(0x820,0x828))+chk(0x7ed,need)+chk(0x7fd,post,1)+b'\x5c\x00'+pk('HHII',765,0,intro,loss)+msg(after,6)+b'\x02')
# Actual factory original Aran object gfx0x31, portrait0x0B.
h,l,w,ht,tiles,e=mapinfo(1,61);assert p[e:e+4]==bytes([2,1,0,1])
objects=p[po(e+4):po(e+4)+48];assert not tiles[3*w+9]&0xc00
newobj=obj(0x31,3,9,3,aran)
bgold=p[po(e+16):po(e+16)+12]
assert S.unpack_from('<hh',bgold)==(7,2)
oldaltar=S.unpack_from('<I',bgold,8)[0]
sealed=notice('seal_safe','コスモだんは さった。\nふういんは まもられた。\fたたかいのかみは\nしずかに ねむっている。')
altar=alloc('seal_status',chk(0x7fd,oldaltar)+b'\x05'+pk('I',sealed))
newbg=bytearray(bgold);ptrat(newbg,8,altar)
ev=bytearray(p[e:e+20]);ev[0]=3;ptrat(ev,4,alloc('sealed_objects14',objects+newobj));ptrat(ev,16,alloc('sealed_altar14',newbg));patchptr(h+4,alloc('sealed_events14',ev))
# League entrance remains protected. Dialogue points back to the shrine until completion.
rh,rl,rw,rhgt,rt,re=mapinfo(3,9);ro=po(re+4);objs=bytearray(p[ro:ro+24*p[re]]);assert p[re]==4 and S.unpack_from('<hh',objs,3*24+4)==(11,7)
back=notice('league_need_cosmo','まぼろししんでんへ もどるんだ。\nコスモだんの けいかくを とめよう。')
safe=notice('league_road_pending','しんでんは まもられたのだな。\nリーグへの みちは じゅんびちゅう。')
gate=alloc('league_cosmo_check',chk(0x7fd,back)+b'\x05'+pk('I',safe))
ptrat(objs,3*24+16,gate);ev=bytearray(p[re:re+20]);ptrat(ev,4,alloc('rokusho_objects14',objs));patchptr(rh+4,alloc('rokusho_events14',ev))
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
meta=b'Isolated Test14; native Aran commander supplemental return after eight badges. No original legendary recovered; League still protected.'
patch=bytearray(b'BPS1'+num(len(s))+num(len(r))+num(len(meta))+meta);pos=0;changes=[]
for a,b in edits:
 if a>pos:patch+=num((a-pos-1)<<2)
 patch+=num(((b-a-1)<<2)|1)+r[a:b];pos=b
 changes.append(dict(offset=a,length=b-a,old_sha256=sha(s[a:b]),new_sha256=sha(r[a:b])))
if pos<len(r):patch+=num((len(r)-pos-1)<<2)
patch+=pk('II',crc(s),crc(r));patch+=pk('I',crc(patch))
manifest=dict(source_size=len(s),source_sha1=hashlib.sha1(s).hexdigest(),source_crc32=f'{crc(s):08X}',target_sha256=sha(r),target_crc32=f'{crc(r):08X}',patch_sha256=sha(patch),parent_test13b_sha256=sha(p),symbols=symbols,changes=changes,roster=roster,trainer_id=765,scope='Supplemental Cosmo commander Aran return; no legendary identity invented, League protected',verification={})
for f,b in [('Procyon_Cosmo_Test_14.bps',patch),('patch-manifest.json',json.dumps(manifest,indent=2).encode()),('Test_14.private.gba',r)]: (out/f).write_bytes(b)
print('target',sha(r),'CRC',hex(crc(r)),'patch',len(patch),'allocated',sum(v['length'] for v in symbols.values()))
