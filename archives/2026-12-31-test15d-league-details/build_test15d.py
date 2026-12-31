"""Private cumulative Test15d, native-style League lobby detail pass.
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
assert sha(p)=='b1cb07b402c05c68393a7fb483aba52ed5cf3a22388729887a16732b3a97fd40'
r=bytearray(p);banks=[(0x16d1014,0x16dd700),(0x1b3b490,0x1b47728)];BANK,END=banks[0];cursor=BANK;symbols={};bi=0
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





from PIL import ImageDraw
# Preserve prior native League geometry, only extend private tileset and change the lobby map/event table.
lh,lo,W,H,a,le=mapinfo(13,0); assert(W,H)==(25,18)
ts=po(lo+20); ats=po(ts+20); mts=po(ts+12); p1=po(po(lo+16)+12)
def at(x,y,t):
 assert 0<=x<W and 0<=y<H; a[y*W+x]=t
def getmeta(mid):
 return list(S.unpack_from('<8H',p,(p1+mid*16) if mid<640 else (mts+(mid-640)*16)))
def lz(o):
 assert p[o]==16
 n=int.from_bytes(p[o+1:o+4],'little');i=o+4;b=bytearray()
 while len(b)<n:
  f=p[i];i+=1
  for k in range(8):
   if len(b)>=n:break
   if f&(128>>k):
    aa,cc=p[i:i+2];i+=2;d=((aa&15)<<8|cc)+1
    for _ in range((aa>>4)+3):b.append(b[-d])
   else:b.append(p[i]);i+=1
 return bytes(b[:n])
def lz_literal(b):
 return bytes([16])+len(b).to_bytes(3,'little')+b''.join(b'\0'+b[i:i+8] for i in range(0,len(b),8))
g=bytearray(lz(po(ts+4)));assert len(g)<=384*32;assert len(g)==340*32
met=bytearray(p[mts:mts+384*16]);attr=bytearray(p[ats:ats+384*4]);pal=bytearray(p[po(ts+8):po(ts+8)+416])
usedmet=set(v&1023 for v in a)
usedtiles=set(v&1023 for mid in usedmet for v in getmeta(mid))
usedpal=set(v>>12 for mid in usedmet for v in getmeta(mid)); assert not usedpal.intersection({10,11,12})
# Custom palette 10 uses native League warm wall palette and existing blue/neutral colours.
pal7=S.unpack_from('<16H',pal,7*32);pal8=S.unpack_from('<16H',pal,8*32)
def rgb(r,g,b):return (r*31//255)|((g*31//255)<<5)|((b*31//255)<<10)
colors=[0,pal7[1],pal7[7],pal7[6],pal7[5],pal7[4],pal7[8],0x7fff,pal8[3],pal8[5],pal8[4],rgb(197,63,79),rgb(59,127,99),rgb(72,90,116),rgb(229,212,146),rgb(57,47,45)]
S.pack_into('<16H',pal,10*32,*colors)
# Palette 11 is exact native Pokemon Center plant/bench palette 8.
pc=0x298c94;pcg=lz(po(pc+4));pcm=po(pc+12);pcpal=po(pc+8);pal[11*32:12*32]=p[pcpal+8*32:pcpal+9*32];pal[12*32:13*32]=p[pcpal+7*32:pcpal+8*32]
free=iter(i for i in range(0x390,0x2bf,-1) if i not in usedtiles)
ids=iter(i for i in range(0x3c0,0x400) if i not in usedmet)
cache={};defs={}
def gfx(raw):
 if raw==b'\0'*32:return 0
 if raw in cache:return cache[raw]
 t=next(free);g[(t-640)*32:(t-639)*32]=raw;cache[raw]=t;return t
def raw8(im):
 return bytes(im.getpixel((x,y))|(im.getpixel((x+1,y))<<4) for y in range(8)for x in range(0,8,2))
def art_tile(im):
 assert im.size==(16,16) and im.mode=='P'
 return [(0xa000|t) if t else 0 for t in (gfx(raw8(im.crop((x,y,x+8,y+8)))) for y in (0,8) for x in (0,8))]
def define(name,front,base=0x2a8,behavior=0x20000000,blocked=False):
 mid=next(ids);b=getmeta(base)[:4]+front;S.pack_into('<8H',met,(mid-640)*16,*b);S.pack_into('<I',attr,(mid-640)*4,behavior);defs[name]=mid
 return (0x3400 if blocked else 0x3000)|mid
def pcfront(mid):
 vals=S.unpack_from('<8H',p,pcm+(mid-640)*16)[4:];res=[]
 for v in vals:
  if v==0:res.append(0);continue
  t=v&1023;pi=v>>12;assert pi in (7,8)
  if t<640:nt=t
  else:nt=gfx(pcg[(t-640)*32:(t-639)*32])
  res.append(((11 if pi==8 else 12)<<12)|(v&0xc00)|nt)
 return res
plant=define('native_plant',pcfront(0x2b9),blocked=True)
benchL=define('native_bench_left',pcfront(0x2f2),blocked=True)
benchR=define('native_bench_right',pcfront(0x2f3),blocked=True)
terminal=define('native_service_terminal',pcfront(0x306),blocked=True)
for x in (6,18):at(x,4,terminal)
# Continuous five-metatile wood service desks with small enamel signs.
# Native counter behavior is 0x80 (talk over the counter), tested with actual native clerk and nurse.
def indexed(w,h):return Image.new('P',(w,h),0)
def desk(which):
 im=indexed(80,16);d=ImageDraw.Draw(im)
 d.rectangle((2,12,77,15),fill=15);d.rectangle((0,5,79,12),fill=2)
 d.polygon([(0,5),(3,1),(76,1),(79,5),(79,8),(0,8)],fill=3)
 d.rectangle((3,2,76,3),fill=6);d.line((2,4,77,4),fill=5);d.rectangle((2,8,77,11),fill=4)
 d.line((2,8,77,8),fill=5);d.line((2,12,77,12),fill=2)
 for x in (3,19,60,76):
  d.line((x,9,x,11),fill=3)
 d.rectangle((35,6,44,12),fill=1);d.rectangle((36,7,43,11),fill=7)
 if which=='heal':
  d.rectangle((39,7,40,11),fill=11);d.rectangle((37,9,42,9),fill=11)
 else:
  d.rectangle((38,8,41,11),fill=8);d.line((39,7,40,7),fill=8);d.point((37,9),fill=9);d.point((42,9),fill=9)
 return im
for cx,which in ((7,'heal'),(17,'shop')):
 im=desk(which)
 for i in range(5):
  name=f'{which}_desk_{i}';t=define(name,art_tile(im.crop((i*16,0,(i+1)*16,16))),base=0x2b2,behavior=0x20000080,blocked=True)
  at(cx-2+i,5,t)
# Service plaques are mounted on the existing native panel, not floating above the floor.
for x,which in ((7,'heal'),(17,'shop')):
 im=indexed(16,16);d=ImageDraw.Draw(im)
 d.rectangle((3,2,12,12),fill=2);d.rectangle((4,3,11,11),fill=6);d.rectangle((5,4,10,10),fill=7)
 if which=='heal':
  d.rectangle((7,4,8,10),fill=11);d.rectangle((5,6,10,8),fill=11)
 else:
  d.rectangle((6,6,9,10),fill=8);d.line((7,5,8,5),fill=8)
 at(x,1,define(which+'_wall_plaque',art_tile(im),base=a[W+x]&1023,blocked=True))
# Complete native decorative planters and four original waiting benches.
for x,y in [(3,3),(21,3),(3,13),(21,13),(9,14),(15,14)]:at(x,y,plant)
for x,y in [(6,8),(17,8),(6,11),(17,11)]:
 at(x,y,benchL);at(x+1,y,benchR)
# Wayfinding signs, with native dialogue attached.
def sign(kind):
 im=indexed(16,16);d=ImageDraw.Draw(im)
 d.rectangle((6,11,9,15),fill=2);d.rectangle((4,14,11,15),fill=15)
 d.rounded_rectangle((1,1,14,11),radius=2,fill=2);d.rectangle((2,2,13,9),fill=6);d.rectangle((3,3,12,8),fill=8)
 if kind=='left':
  d.line((10,6,5,6),fill=7,width=2);d.line((5,6,7,4),fill=7);d.line((5,6,7,8),fill=7)
 elif kind=='right':
  d.line((5,6,10,6),fill=7,width=2);d.line((10,6,8,4),fill=7);d.line((10,6,8,8),fill=7)
 else:
  d.line((8,8,8,4),fill=7,width=2);d.line((8,4,6,6),fill=7);d.line((8,4,10,6),fill=7)
 return im
for x,y,k in [(9,7,'left'),(15,7,'right'),(10,13,'up')]:
 at(x,y,define('sign_'+k,art_tile(sign(k)),blocked=True))
# Narrow native bordered approach links entry to crest. Keep center x12 completely walkable.
for y in (6,13,14):
 at(11,y,0x32b6)
 at(12,y,0x32b2);at(13,y,0x32b7)
# Private extensions are never referenced by original League chambers.
tz=bytearray(p[ts:ts+24]);ptrat(tz,4,alloc('detail_gfx_lz',lz_literal(g)));ptrat(tz,8,alloc('detail_palette',pal));ptrat(tz,12,alloc('detail_metatiles',met));ptrat(tz,20,alloc('detail_attributes',attr));tzp=alloc('detail_tileset',tz)
lay=bytearray(p[lo:lo+28]);ptrat(lay,12,alloc('detail_lobby_tiles',pk('%dH'%(W*H),*a)));ptrat(lay,20,tzp)
layptr=alloc('detail_lobby_layout',lay);lid=S.unpack_from('<H',p,lh+18)[0];assert u(0x312c38+4*lid)==ptr(lo)
patchptr(lh,layptr);patchptr(0x312c38+4*lid,layptr)
# Guard moves right of portal. Actual original lobby entrance remains usable; E4 remains intentionally sealed.
objects=bytearray(p[po(le+4):po(le+4)+24*p[le]]);assert p[le]==5
S.pack_into('<hh',objects,2*24+4,13,3)
# Signs are supplementary guidance; no story flags or rewards.
bg=[]
for x,y,name,line in [(9,7,'heal_sign','ひだりは かいふくの うけつけ。\nポケモンを やすませよう。'),(15,7,'shop_sign','みぎは フレンドリィショップ。\nどうぐを かうことが できる。'),(10,13,'league_sign','ポケモンリーグへ ようこそ!\nおくに してんのうへの とびら。'),(12,2,'gate_sign','してんのうは まだ じゅんびちゅう。')]:
 bg.append((x,y,notice(name,line)))
ev=bytearray(p[le:le+20]);ev[3]=len(bg);ptrat(ev,4,alloc('detail_lobby_objects',objects));ptrat(ev,16,alloc('detail_lobby_signs',b''.join(pk('hhBBBBI',x,y,0,0,0,0,t) for x,y,t in bg)));patchptr(lh+4,alloc('detail_lobby_events',ev))
print('New art:',defs,'new tile graphics:',len(cache))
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
meta=b'Isolated Test15d; furnished native-style lobby, service counters, waiting areas and side guard; safe services and exit.'
patch=bytearray(b'BPS1'+num(len(s))+num(len(r))+num(len(meta))+meta);pos=0;changes=[]
for a,b in edits:
 if a>pos:patch+=num((a-pos-1)<<2)
 patch+=num(((b-a-1)<<2)|1)+r[a:b];pos=b
 changes.append(dict(offset=a,length=b-a,old_sha256=sha(s[a:b]),new_sha256=sha(r[a:b])))
if pos<len(r):patch+=num((len(r)-pos-1)<<2)
patch+=pk('II',crc(s),crc(r));patch+=pk('I',crc(patch))
manifest=dict(source_size=len(s),source_sha1=hashlib.sha1(s).hexdigest(),source_crc32=f'{crc(s):08X}',target_sha256=sha(r),target_crc32=f'{crc(r):08X}',patch_sha256=sha(patch),parent_test15c_sha256=sha(p),symbols=symbols,changes=changes,scope='Native League architecture with private detail tileset, native furnishings, new service counters and signs; guard off portal; original services unchanged; E4 remains closed',verification={})
for f,b in [('Procyon_League_Details_Test_15d.bps',patch),('patch-manifest.json',json.dumps(manifest,indent=2).encode()),('Test_15d.private.gba',r)]: (out/f).write_bytes(b)
print('target',sha(r),'CRC',hex(crc(r)),'patch',len(patch),'allocated',sum(v['length'] for v in symbols.values()))
