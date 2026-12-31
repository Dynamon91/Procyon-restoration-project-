"""Private cumulative Test15e, formal League lobby and grounds cleanup.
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
assert sha(p)=='98cef54c420d58d0a808b563c7d88ad72faf7b182be98971ddfe3898b70b423f'
r=bytearray(p);banks=[(0x1b3b490,0x1b47728),(0x1b9999c,0x1ba57b4)];BANK,END=banks[0];cursor=BANK;symbols={};bi=0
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
usedpal=set(v>>12 for mid in usedmet for v in getmeta(mid)); assert 10 in usedpal
free=iter(i for i in range(0x390,0x2bf,-1) if i not in usedtiles)
ids=iter(i for i in range(0x3d3,0x400) if i not in usedmet)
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

def indexed(w,h):return Image.new('P',(w,h),0)
# Full width woven runner: dark warm blue, pale piping, central repeated diamond embroidered with gold.
# All new carpet metatiles are collision-free, and share the native room's elevation.
im=indexed(48,16);d=ImageDraw.Draw(im)
d.rectangle((0,0,47,15),fill=13)
for y in range(0,16,2):d.line((3,y,44,y),fill=8)
d.line((1,0,1,15),fill=6);d.line((46,0,46,15),fill=6)
d.line((4,0,4,15),fill=14);d.line((43,0,43,15),fill=14)
for y in (3,11):
 d.polygon([(23,y-2),(25,y),(23,y+2),(21,y)],fill=14)
 d.point((23,y),fill=6)
runner=[define('runner_'+str(i),art_tile(im.crop((i*16,0,(i+1)*16,16)))) for i in range(3)]
for y in (3,4,5,6,13,14):
 for dx,t in enumerate(runner):at(11+dx,y,t)
# Keep native central crest intact, physical guard still at (13,3), no door warp introduced.
# Native floor outline around two waiting alcoves, with complete corners and edges.
for x0 in (5,16):
 for dy in range(6):
  for dx in range(4):
   if dy==0:mid=0x2b3 if dx==0 else 0x2b5 if dx==3 else 0x2b4
   elif dy==5:mid=0x2c8 if dx==0 else 0x2ca if dx==3 else 0x2c9
   else:mid=0x2b6 if dx==0 else 0x2b7 if dx==3 else 0x2b2
   at(x0+dx,7+dy,0x3000|mid)
# Carved wooden settees with cushions, armrests, readable legs and complete silhouettes.
def sofa(reverse=False):
 im=indexed(32,16);d=ImageDraw.Draw(im)
 d.rounded_rectangle((1,2,30,14),radius=2,fill=15)
 d.rounded_rectangle((1,1,30,12),radius=2,fill=2)
 d.rounded_rectangle((3,2,28,8),radius=2,fill=4)
 d.line((4,3,27,3),fill=6)
 for x in (4,16):
  d.rounded_rectangle((x,5,x+11,11),radius=1,fill=13)
  d.rectangle((x+1,6,x+10,9),fill=9);d.line((x+1,6,x+10,6),fill=10)
 d.rectangle((1,6,3,11),fill=4);d.rectangle((28,6,30,11),fill=4)
 d.line((2,6,2,9),fill=6);d.line((29,6,29,9),fill=6)
 d.rectangle((3,13,5,14),fill=2);d.rectangle((26,13,28,14),fill=2)
 if reverse:im=im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
 return im
for y,rev in ((8,False),(11,True)):
 im=sofa(rev)
 ts2=[define('settee_'+str(y)+'_'+str(i),art_tile(im.crop((i*16,0,(i+1)*16,16))),base=0x2b2,blocked=True)for i in range(2)]
 for x in (6,17):
  for i,t in enumerate(ts2):at(x+i,y,t)
# Low paired reading tables with brochures, all walkways to other items remain open.
im=indexed(32,16);d=ImageDraw.Draw(im)
d.rounded_rectangle((2,4,29,14),radius=3,fill=15)
d.rounded_rectangle((2,2,29,11),radius=3,fill=2)
d.rounded_rectangle((3,2,28,9),radius=2,fill=5);d.line((5,3,26,3),fill=6)
d.rectangle((8,4,14,8),fill=13);d.rectangle((9,4,14,7),fill=7);d.line((10,5,13,5),fill=8)
d.rectangle((17,4,23,8),fill=11);d.line((18,5,22,5),fill=7)
table=[define('reading_table_'+str(i),art_tile(im.crop((i*16,0,(i+1)*16,16))),base=0x2b2,blocked=True)for i in range(2)]
for x in (6,17):
 for i,t in enumerate(table):at(x+i,10,t)
# Warm floor lanterns, entirely within one 16x16 metatile.
im=indexed(16,16);d=ImageDraw.Draw(im)
d.ellipse((4,12,11,15),fill=15);d.rectangle((7,7,8,13),fill=2)
d.rounded_rectangle((3,0,12,8),radius=2,fill=2);d.rounded_rectangle((4,1,11,7),radius=1,fill=14)
d.rectangle((6,2,9,6),fill=6);d.point((7,3),fill=7)
d.line((3,7,12,7),fill=4)
lamp=define('warm_lantern',art_tile(im),blocked=True)
for x,y in [(2,6),(22,6),(2,12),(22,12)]:at(x,y,lamp)
# Two glass displays in the side aisles, with neutral commemorative cup and placard, no invented named champion.
im=indexed(16,16);d=ImageDraw.Draw(im)
d.rectangle((1,1,14,15),fill=15);d.rectangle((2,1,13,12),fill=8);d.rectangle((3,2,12,11),fill=10)
d.rectangle((4,3,11,10),fill=9);d.line((4,3,4,10),fill=7);d.point((5,3),fill=7)
d.polygon([(6,4),(10,4),(9,7),(8,8),(8,10),(10,10),(10,11),(6,11),(6,10),(7,10),(7,8),(6,7)],fill=14)
d.rectangle((2,12,13,14),fill=4);d.line((3,12,12,12),fill=6)
case=define('trophy_display',art_tile(im),blocked=True)
for x in (2,22):at(x,9,case)
# Matching pennants on the native wooden wall frames.
for x in (3,9,15,21):
 im=indexed(16,16);d=ImageDraw.Draw(im)
 d.rectangle((2,1,13,2),fill=2);d.rectangle((3,1,12,1),fill=6)
 d.polygon([(4,3),(11,3),(11,11),(7,14),(4,11)],fill=13)
 d.line((4,3,4,11),fill=14);d.line((11,3,11,11),fill=14)
 d.ellipse((5,5,10,10),fill=7);d.pieslice((5,5,10,10),180,360,fill=11)
 d.line((5,8,10,8),fill=8);d.point((7,8),fill=7)
 at(x,1,define('league_pennant_'+str(x),art_tile(im),base=a[W+x]&1023,blocked=True))
# Clone private tileset only; keep native graphics count, avoid menu-overwritten final indices.
tz=bytearray(p[ts:ts+24]);ptrat(tz,4,alloc('polish_gfx_lz',lz_literal(g)));ptrat(tz,12,alloc('polish_metatiles',met));ptrat(tz,20,alloc('polish_attributes',attr));tzp=alloc('polish_tileset',tz)
lay=bytearray(p[lo:lo+28]);ptrat(lay,12,alloc('polish_lobby_tiles',pk('%dH'%(W*H),*a)));ptrat(lay,20,tzp)
layptr=alloc('polish_lobby_layout',lay);lid=S.unpack_from('<H',p,lh+18)[0];assert u(0x312c38+4*lid)==ptr(lo)
patchptr(lh,layptr);patchptr(0x312c38+4*lid,layptr)
# Existing lobby objects/warp/signs unchanged. Add two supplementary display labels.
ev=bytearray(p[le:le+20]);bg=bytearray(p[po(le+16):po(le+16)+12*p[le+3]])
for x,y in ((2,9),(22,9)):
 t=notice('display_'+str(x),'ポケモンリーグの トロフィーが\nかざられている。')
 bg+=pk('hhBBBBI',x,y,0,0,0,0,t)
ev[3]+=2;ptrat(ev,16,alloc('polish_lobby_signs',bg));patchptr(lh+4,alloc('polish_lobby_events',ev))
# Grounds: remove only the malformed inherited object events with null/ROM-base script pointers.
# Preserve local IDs 4-6, their script pointers, original flags, all 3 warps, coordinate and BG events.
oh,ol,ow,ohgt,oa,oe=mapinfo(3,9);assert (ow,ohgt)==(24,40);assert p[oe]==6
oldobj=p[po(oe+4):po(oe+4)+24*6];assert [oldobj[i*24]for i in range(6)]==[1,2,3,4,5,6]
assert [S.unpack_from('<I',oldobj,i*24+16)[0]for i in range(3)]==[0x8000000,0,0x8000000]
ev2=bytearray(p[oe:oe+20]);ev2[0]=3;ptrat(ev2,4,alloc('grounds_active_objects',oldobj[72:]))
# Seven inherited roof triggers have null/ROM-base script pointers; retain three actual native scripts.
coords=p[po(oe+12):po(oe+12)+16*p[oe+2]]
assert [S.unpack_from('<I',coords,i*16+12)[0]for i in range(3,10)]==[0x8000000]+[0]*6
ev2[2]=3;ptrat(ev2,12,alloc('grounds_valid_coords',coords[:48]))
# Two inherited BG records have null pointers. Replace with explicit directional native signs.
oldbg=p[po(oe+16):po(oe+16)+12*p[oe+3]]
assert p[oe+3]==2 and all(S.unpack_from('<I',oldbg,i*12+8)[0]==0 for i in range(2))
bg2=[]
for x,y,name,line in [(6,10,'grounds_league','ポケモンリーグ\nここから ちょうせんだ!'),(17,10,'grounds_road','チャンピオンロード\nポケモンを やすませてから すすもう。')]:
 bg2.append(pk('hhBBBBI',x,y,0,0,0,0,notice(name,line)))
ptrat(ev2,16,alloc('grounds_signs',b''.join(bg2)));patchptr(oh+4,alloc('grounds_clean_events',ev2))
# Remove all isolated 2x3 tree fragments from interior grounds, not the native façade or map border.
treeids={0x1c5,0x1bf,0x1c6,0x1c7,0x1f7,0x1ff}
removed=[]
for y in range(10,38):
 for x in range(ow):
  i=y*ow+x
  if oa[i]&1023 in treeids:
   removed.append((x,y,oa[i]));oa[i]=0x3001
assert removed
# Coherent forecourt paved with native herringbone metatiles; joins the preexisting path above and below.
for y in range(9,12):
 for x in range(7,17):
  if y==9:mid=0x1b8 if x==7 else 0x1ba if x==16 else 0x1b9
  elif y==11:mid=0x1c8 if x==7 else 0x1ca if x==16 else 0x1c9
  else:mid=0x1c0 if x==7 else 0x1c2 if x==16 else 0x1c1
  if (y==9 and x in range(10,13)) or (y==11 and x in range(10,14)):mid=0x1c1
  oa[y*ow+x]=0x3000|mid
# Remove isolated leftover road-edge protrusion outside the native round doorstep.
assert oa[8*ow+13]==0x31c2;oa[8*ow+13]=0x3001
# Low native flower beds in symmetrical clusters, no new tree sprites.
for x0,y0 in ((3,8),(18,8),(7,20),(14,20),(7,35),(14,35)):
 for dy in range(2):
  for dx in range(3):
   i=(y0+dy)*ow+x0+dx
   assert oa[i]&1023==1,(x0+dx,y0+dy,hex(oa[i]))
   oa[i]=0x3000|(0x004 if (dx+dy)%2==0 else 0x02e)
# Native signposts on adjacent grass, not blocking plaza or any entrance.
for x,y in ((6,10),(17,10)):
 assert oa[y*ow+x]&1023==1
 oa[y*ow+x]=0x3403
# Keep original building facade and original cave entrances / road links intact.
oldground=mapinfo(3,9)[4]
for x0,y0 in ((15,12),(3,26)):
 for y in range(y0,y0+4):
  for x in range(x0,x0+7):
   assert oa[y*ow+x]==oldground[y*ow+x]
assert oa[6*ow+11]==oldground[6*ow+11]

lay2=bytearray(p[ol:ol+28]);ptrat(lay2,12,alloc('grounds_clean_tiles',pk('%dH'%(ow*ohgt),*oa)));lp=alloc('grounds_clean_layout',lay2)
lid2=S.unpack_from('<H',p,oh+18)[0];assert u(0x312c38+4*lid2)==ptr(ol)
patchptr(oh,lp);patchptr(0x312c38+4*lid2,lp)
print('New art:',defs,'new tile graphics:',len(cache),'removed tree tiles:',len(removed))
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
meta=b'Isolated Test15e; formal League interior and grounds, remove three malformed inherited events and isolated tree remnants; preserve access and safe services.'
patch=bytearray(b'BPS1'+num(len(s))+num(len(r))+num(len(meta))+meta);pos=0;changes=[]
for a,b in edits:
 if a>pos:patch+=num((a-pos-1)<<2)
 patch+=num(((b-a-1)<<2)|1)+r[a:b];pos=b
 changes.append(dict(offset=a,length=b-a,old_sha256=sha(s[a:b]),new_sha256=sha(r[a:b])))
if pos<len(r):patch+=num((len(r)-pos-1)<<2)
patch+=pk('II',crc(s),crc(r));patch+=pk('I',crc(patch))
manifest=dict(source_size=len(s),source_sha1=hashlib.sha1(s).hexdigest(),source_crc32=f'{crc(s):08X}',target_sha256=sha(r),target_crc32=f'{crc(r):08X}',patch_sha256=sha(patch),parent_test15d_sha256=sha(p),symbols=symbols,changes=changes,scope='League interior visual polish and native grounds clean-up; three obsolete null-script objects removed; native services and progression preserved; E4 remains closed',verification={})
for f,b in [('Procyon_League_Polish_Test_15e.bps',patch),('patch-manifest.json',json.dumps(manifest,indent=2).encode()),('Test_15e.private.gba',r)]: (out/f).write_bytes(b)
print('target',sha(r),'CRC',hex(crc(r)),'patch',len(patch),'allocated',sum(v['length'] for v in symbols.values()))
