"""Private cumulative Test15c, unified League architectural correction.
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
assert sha(p)=='e950804e9fd7dc5ce5d8e92414cc36f72be584e8a4c42e4c9c8f0eaa23e7d42d'
r=bytearray(p);banks=[(0x1c277d8,0x1c342cc)];BANK,END=banks[0];cursor=BANK;symbols={};bi=0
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




# Rebuild the lobby with the native League's own architecture rather than copied Pokecenter artwork.
# Preserve dimensions, all event coordinates for existing save compatibility, services, and encounter data.
lh,lo,W,H,old,le=mapinfo(13,0); assert (W,H)==(25,18)
ch,cl,cw,cht,c,ce=mapinfo(1,75); assert (cw,cht)==(13,13)
_,bl,bw,bh,b,be=mapinfo(1,78)
a=[0x0408]*(W*H)
def at(x,y,t):assert 0<=x<W and 0<=y<H; a[y*W+x]=t
def get(x,y):return c[y*cw+x]
# Blue chamber tiling is native League flooring; matching gold wall, trim and confined floor.
for y in range(3,15):
 for x in range(2,23):at(x,y,0x32a8 if x%2==0 else 0x32a9)
 at(1,y,0x06d5);at(23,y,0x06d4)
# Continuous top and bottom architectural walls. Native monumental portal in the middle.
for x in range(1,24):
 at(x,0,0x0683) 
 at(x,1,0x0684 if x%2 else 0x0686);at(x,2,0x0685 if x%2 else 0x0687)
 at(x,15,0x3290 if 1<x<23 else 0x0690)
 at(x,16,0x0685 if x%2 else 0x0687)
for x in range(11,14):
 at(x,1,get(x-6,1));at(x,2,get(x-6,2))
# Central native entrance graphic and matched walkable threshold (existing warp point x12,y16).
for x in range(11,14):
 at(x,15,get(x-6,11));at(x,16,get(x-6,12))
at(12,16,0x3339)
at(12,15,0x3331)
# Native blue crest from the fourth chamber, complete 5x6 panel placed in the center.
for y in range(7,13):
 for x in range(4,9):at(x+6,y,b[y*bw+x])
# Complete matching spiral/statue columns (native fourth chamber hall). Both sides retain circulation.
for x in (4,20):
 for y in (7,11):
  at(x,y,0x335c);at(x,y+1,0x075d)
  at(x,y+2,0x32a8)
# Two matching native League floor panels designate service stations.
# Complete corners and borders, no cut-off pillar fragments.
for cx in (7,17):
 for dy,row in enumerate(((0x32b3,0x32b4,0x32b4,0x32b4,0x32b5),(0x32b6,0x32b2,0x32b2,0x32b2,0x32b7),(0x32c8,0x32c9,0x32c9,0x32c9,0x32ca))):
  for dx,v in enumerate(row):at(cx-2+dx,3+dy,v)
# Complete native stone statues flank monumental entrance.
for x in (10,14):
 at(x,3,0x335c);at(x,4,0x075d)
# Keep central approach to gate and all NPCs walkable; guard moved from former stair position to north door.
at(12,3,0x32a8)
# Copy the chamber secondary tileset privately and give its existing lower portal the native PC exit-arrow behavior.
# The shared real League tileset is not changed.
ts=po(cl+20);oldattr=po(ts+20); size=(1024-640)*4
assert 0<=oldattr<len(p)-size
attrs=bytearray(p[oldattr:oldattr+size])
S.pack_into('<I',attrs,(0x339-640)*4,0x20000065)
tz=bytearray(p[ts:ts+24]);ptrat(tz,20,alloc('league_private_attributes',attrs))
tzp=alloc('league_private_tileset',tz)
lay=bytearray(p[cl:cl+28]);S.pack_into('<II',lay,0,W,H);ptrat(lay,12,alloc('league_architecture_tiles',pk('%dH'%(W*H),*a)));ptrat(lay,20,tzp)
layptr=alloc('league_architecture_layout',lay)
lid=S.unpack_from('<H',p,lh+18)[0];assert u(0x312c38+4*lid)==ptr(lo)
patchptr(lh,layptr);patchptr(0x312c38+4*lid,layptr)
# Keep native scripts and local IDs. Guard now stands in front of actual League door, not on former stairs.
objects=bytearray(p[po(le+4):po(le+4)+24*p[le]])
assert p[le]==5
S.pack_into('<hh',objects,0*24+4,7,4)
S.pack_into('<hh',objects,1*24+4,17,4)
S.pack_into('<hh',objects,2*24+4,12,3)
# Avoid player/save overlap: guard should occupy (12,2) as before (door graphics block further travel).
S.pack_into('<hh',objects,2*24+4,12,2)
# Existing visitor at 10,15 would be on lower wall; shift north into hall.
S.pack_into('<hh',objects,3*24+4,8,13)
S.pack_into('<hh',objects,4*24+4,17,13)
ev=bytearray(p[le:le+20]);ptrat(ev,4,alloc('league_architecture_objects',objects));patchptr(lh+4,alloc('league_architecture_events',ev))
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
meta=b'Isolated Test15c; native League architecture, symmetrical service alcoves, unobstructed central passage; safe services and exit.'
patch=bytearray(b'BPS1'+num(len(s))+num(len(r))+num(len(meta))+meta);pos=0;changes=[]
for a,b in edits:
 if a>pos:patch+=num((a-pos-1)<<2)
 patch+=num(((b-a-1)<<2)|1)+r[a:b];pos=b
 changes.append(dict(offset=a,length=b-a,old_sha256=sha(s[a:b]),new_sha256=sha(r[a:b])))
if pos<len(r):patch+=num((len(r)-pos-1)<<2)
patch+=pk('II',crc(s),crc(r));patch+=pk('I',crc(patch))
manifest=dict(source_size=len(s),source_sha1=hashlib.sha1(s).hexdigest(),source_crc32=f'{crc(s):08X}',target_sha256=sha(r),target_crc32=f'{crc(r):08X}',patch_sha256=sha(patch),parent_test15b_sha256=sha(p),symbols=symbols,changes=changes,scope='League architectural reconstruction using native chamber assets; native nurse and shop preserved; safe exit retained; E4 closed',verification={})
for f,b in [('Procyon_League_Architecture_Test_15c.bps',patch),('patch-manifest.json',json.dumps(manifest,indent=2).encode()),('Test_15c.private.gba',r)]: (out/f).write_bytes(b)
print('target',sha(r),'CRC',hex(crc(r)),'patch',len(patch),'allocated',sum(v['length'] for v in symbols.values()))
