"""Cumulative isolated Test11. Converts user-provided Gemini reference into GBA assets.
No original trainer, species, gym route or story data changed.
"""
import pathlib as P,struct as S,hashlib,zlib,json,sys
from PIL import Image
s=P.Path(sys.argv[1]).read_bytes();p=P.Path(sys.argv[2]).read_bytes();out=P.Path(sys.argv[3]);out.mkdir(exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest();crc=lambda b:zlib.crc32(b)&0xffffffff
pk=lambda fmt,*v:S.pack('<'+fmt,*v);ptr=lambda a:a+0x8000000
u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
assert hashlib.sha1(s).hexdigest()=="9245bb00cdea9b963910a3e1d4b9ae1a98c53921"
assert sha(p)=="3c54f533b27633abad6985b741a48f63e684f3ba001a60c932a95ec774f46b68"
r=bytearray(p)
BANK=27553624;END=BANK+0x1000
assert s[BANK:END]==p[BANK:END]==b'\xff'*(END-BANK)
assert not any(ptr(BANK)<=v<ptr(END) for v, in S.iter_unpack('<I',p))
cursor=BANK;symbols={}
def alloc(name,b):
 global cursor
 cursor=(cursor+3)&~3;a=cursor;cursor+=len(b);assert cursor<=END
 r[a:cursor]=b;symbols[name]={"offset":a,"length":len(b)};return ptr(a)
def patchptr(a,t):S.pack_into('<I',r,a,t)
def literal_lz(b):return b'\x10'+len(b).to_bytes(3,'little')+b''.join(b'\0'+b[i:i+8] for i in range(0,len(b),8))
def load_indexed(f,w,h):
 im=Image.open(out/f);assert im.mode=='P' and im.size==(w,h) and im.info.get('transparency')==0
 assert all(0<=i<=15 for i in im.getdata())
 return im
def encode(im):
 w,h=im.size;b=bytearray()
 for ty in range(h//8):
  for tx in range(w//8):
   for y in range(8):
    for x in range(0,8,2):b.append(im.getpixel((tx*8+x,ty*8+y))|(im.getpixel((tx*8+x+1,ty*8+y))<<4))
 return bytes(b)
# Existing Test10 dedicated portrait payload and palette pointer; all native source records stay unchanged.
portrait=load_indexed('Kamukamu_Gemini_Battle_64x64.png',64,64);tile=literal_lz(encode(portrait))
palraw=portrait.getpalette();pal=[]
for i in range(16):
 red,green,blue=[round(j*31/255) for j in palraw[i*3:i*3+3]];pal.append(red|(green<<5)|(blue<<10))
palette=literal_lz(pk('16H',*pal))
assert len(tile)==2308 and len(palette)==40
gfxat=27525540;palat=27527848;assert u(0x1f8b60+0x5d*8)==ptr(gfxat) and u(0x1f9000+0x5d*8)==ptr(palat)
r[gfxat:gfxat+len(tile)]=tile;r[palat:palat+len(palette)]=palette
symbols['gemini_portrait']={'offset':gfxat,'length':len(tile)};symbols['gemini_palette']={'offset':palat,'length':len(palette)}
# Overworld: native 16x32 graphics descriptor and existing purple/yellow palette 0x1103;
# source slot E0 is an unused duplicate descriptor in the static map audit.
# All original descriptors and palette bytes are preserved; only that one lookup entry is repointed.
graphic_id=0xe0;gfx_table=0x4efda0;base=po(gfx_table+0x2a*4)
assert base==0x4f05f8 and po(gfx_table+graphic_id*4)==0x4f2140
assert p[base+8:base+12]==pk('HH',16,32)
for g in range(43):
 start=po(0x316758+g*4);end=po(0x316758+(g+1)*4) if g<42 else 0x316758
 for i in range((end-start)//4):
  h=po(start+4*i)
  if not 0<=h<len(p)-28:continue
  ev=po(h+4)
  if not 0<=ev<len(p)-20:continue
  o=po(ev+4)
  if not 0<=o<len(p)-p[ev]*24:continue
  for j in range(p[ev]):assert p[o+j*24+1]!=graphic_id
frames=[]
for i in range(10):
 im=load_indexed(f'ow_{i}.png',16,32)
 # Validate external PNG palette equals the native object palette when rounded to BGR555.
 c=im.getpalette()
 vals=[round(c[j*3]*31/255)|(round(c[j*3+1]*31/255)<<5)|(round(c[j*3+2]*31/255)<<10) for j in range(16)]
 assert vals==list(S.unpack_from('<16H',p,0x3318b0)), (i,vals)
 frame=alloc(f'overworld_frame_{i}',encode(im));frames.append(pk('IHH',frame,256,0))
images=alloc('overworld_frame_table',b''.join(frames))
info=bytearray(p[base:base+36]);S.pack_into('<I',info,28,images);info_p=alloc('overworld_info',info)
patchptr(gfx_table+graphic_id*4,info_p)
obj=27552624;assert p[obj:obj+2]==bytes([1,0x2a]);r[obj+1]=graphic_id
# Refine team from native learnsets and native real trainer evidence.
# Voltef: Air Slash / Discharge / Volt Switch (level up) + Aqua Bolt (native trainer 417).
# Voltock retains proven four moves from evolution line. Dolmain retains George's native actual trainer set.
# Kasoudan: two level-up-confirmed STAB moves plus two native trainer moves, Leftovers native item in place of dummy BrightPowder.
roster=[(120,44,116,243,373,400,625,435),(145,45,102,0,128,588,86,669),(160,46,225,401,547,85,435,387),(170,48,396,200,384,85,136,157)]
teamat=27527888
assert p[teamat:teamat+64]==b''.join(pk('8H',*m) for m in [(120,44,116,243,295,584,257,435),(145,45,102,0,128,588,86,669),(160,46,225,401,547,85,435,387),(170,48,396,179,136,360,339,157)])
r[teamat:teamat+64]=b''.join(pk('8H',*m) for m in roster)
assert r[27527984:27527984+748*32]==p[27527984:27527984+748*32]
assert r[0x21118c:0x21118c+440*28]==p[0x21118c:0x21118c+440*28]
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
meta=b'Isolated Test11; user-provided Gemini concept adapted to 4bpp battle/field graphics and grounded Electric roster. Supplemental content, not recovered original.'
patch=bytearray(b'BPS1'+num(len(s))+num(len(r))+num(len(meta))+meta);pos=0;changes=[]
for a,b in edits:
 if a>pos:patch+=num((a-pos-1)<<2)
 patch+=num(((b-a-1)<<2)|1)+r[a:b];pos=b
 changes.append(dict(offset=a,length=b-a,old_sha256=sha(s[a:b]),new_sha256=sha(r[a:b])))
if pos<len(r):patch+=num((len(r)-pos-1)<<2)
patch+=pk('II',crc(s),crc(r));patch+=pk('I',crc(patch))
manifest=dict(source_size=len(s),source_sha1=hashlib.sha1(s).hexdigest(),source_crc32=f'{crc(s):08X}',target_sha256=sha(r),target_crc32=f'{crc(r):08X}',patch_sha256=sha(patch),parent_test10_sha256=sha(p),symbols=symbols,changes=changes,graphic_id=graphic_id,proposed_roster=roster,scope='Supplemental Gemini-derived art, native evidence-guided team, existing gym and story unchanged',verification={})
for f,b in [('Procyon_Voltage_Test_11.bps',patch),('patch-manifest.json',json.dumps(manifest,indent=2).encode()),('Test_11.private.gba',r)]: (out/f).write_bytes(b)
print('target',sha(r),'CRC',hex(crc(r)),'patch',len(patch),'allocated',cursor-BANK)
