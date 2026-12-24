"""Isolated Test 05: use original GBA transition animation with video-derived Cosmo logo.
Requires exact original Japanese base, exact Test 04 and archived video-derived logo PNG.
No ROM/save data included or overwritten. Affected battle only: staged trainer 743.
"""
import pathlib as P,struct as S,hashlib,zlib,json,sys
from PIL import Image
from keystone import Ks,KS_ARCH_ARM,KS_MODE_THUMB
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB
base=P.Path(sys.argv[1] if len(sys.argv)>1 else 'procyon-2018-04-01.gba')
parent=P.Path(sys.argv[2] if len(sys.argv)>2 else 'test04/Test_04.private.gba')
logo=P.Path(sys.argv[3] if len(sys.argv)>3 else 'cosmo-logo-recovered.png')
out=P.Path(sys.argv[4] if len(sys.argv)>4 else 'test05-final');out.mkdir(exist_ok=True)
s=base.read_bytes();p=parent.read_bytes();r=bytearray(p)
sha=lambda b:hashlib.sha256(b).hexdigest();crc=lambda b:zlib.crc32(b)&0xffffffff
pk=lambda fmt,*v:S.pack('<'+fmt,*v);ptr=lambda a:a+0x8000000
assert hashlib.sha1(s).hexdigest()=='9245bb00cdea9b963910a3e1d4b9ae1a98c53921'
assert sha(p)=='945418cd032a5a0e09da2d5d179f53a5cc91cabf48d90d259d0d39a92c0ad5e1'
assert sha(logo.read_bytes())=='80ee0e878761c3453f995a8809fad43be7d1437cc1bbbee77af6e4896bc71fd9'
BANK=0x13a7abc;END=BANK+0x6000
assert s[BANK:END]==p[BANK:END]==b'\xff'*(END-BANK)
assert not any(ptr(BANK)<=v<ptr(END) for v, in S.iter_unpack('<I',s))
cursor=BANK;symbols={};patches=[]
def alloc(name,b):
 global cursor
 cursor=(cursor+3)&~3;a=cursor;cursor+=len(b)
 assert cursor<=END;r[a:cursor]=b;symbols[name]={'offset':a,'length':len(b)};return ptr(a)
# Tile data from extracted frame. Unique tile 0 must be transparent.
img=Image.open(logo);assert img.mode=='P' and img.size==(240,160) and img.info['transparency']==0
pix=list(img.getdata());assert max(pix)<16
tiles={bytes(32):0};data=bytearray(32);tilemap=[]
for ty in range(20):
 for tx in range(30):
  b=bytes(pix[(ty*8+y)*240+tx*8+x]|pix[(ty*8+y)*240+tx*8+x+1]<<4 for y in range(8) for x in range(0,8,2))
  if b not in tiles:tiles[b]=len(tiles);data+=b
  tilemap.append(tiles[b])
assert len(tiles)<=256 and len(data)==32*len(tiles)
palette=img.getpalette();pal=pk('16H',*((palette[i]>>3)|((palette[i+1]>>3)<<5)|((palette[i+2]>>3)<<10) for i in range(0,48,3)))
gfx=alloc('cosmo_logo_tiles',data);mp=alloc('cosmo_logo_map',pk('600H',*tilemap));pl=alloc('cosmo_logo_palette',pal)
k=Ks(KS_ARCH_ARM,KS_MODE_THUMB);d=Cs(CS_ARCH_ARM,CS_MODE_THUMB)
def asm(name,src):
 global cursor
 cursor=(cursor+3)&~3;a=ptr(cursor)
 b=bytes(k.asm(src,a)[0]);assert len(b)%2==0
 addr=alloc(name,b);assert addr==a
 return addr
sel=asm('native_transition_selector_hook',"""
 ldr r3, op
 ldrh r1,[r3]
 ldr r2, wanted
 cmp r1,r2
 bne original
 movs r0,#3
 bx lr
original:
 push {r4,r5,r6,lr}
 adds r4,r3,#0
 movs r0,#0x80
 ldr r3,resume
 bx r3
 .align 2
op: .word 0x020385e2
wanted: .word 743
resume: .word 0x0807f6ad
""")
gfxhook=asm('native_gfx_palette_hook',f"""
 ldr r0,op
 ldrh r0,[r0]
 ldr r3,wanted
 cmp r0,r3
 bne vanilla_gfx
 ldr r0,flags
 ldr r0,[r0]
 movs r3,#8
 tst r0,r3
 beq vanilla_gfx
 ldr r0,cosmo_gfx
 ldr r2,cosmo_size
 b copy_gfx
vanilla_gfx:
 ldr r0,old_gfx
 movs r2,#0xb0
 lsls r2,r2,#2
copy_gfx:
 ldr r1,[sp,#8]
 ldr r3,cpu_set
 bl call_r3
 ldr r0,op
 ldrh r0,[r0]
 ldr r3,wanted
 cmp r0,r3
 bne vanilla_pal
 ldr r0,flags
 ldr r0,[r0]
 movs r3,#8
 tst r0,r3
 beq vanilla_pal
 ldr r0,cosmo_pal
 b copy_pal
vanilla_pal:
 ldr r0,old_pal
copy_pal:
 movs r1,#0xf0
 movs r2,#0x20
 ldr r3,load_palette
 bl call_r3
 ldr r3,resume
 bx r3
call_r3:
 bx r3
 .align 2
op: .word 0x020385e2
wanted: .word 743
flags: .word 0x02022aac
cosmo_gfx: .word {gfx}
cosmo_size: .word {len(data)//2}
old_gfx: .word 0x083bf30c
cosmo_pal: .word {pl}
old_pal: .word 0x083c11a4
cpu_set: .word 0x081c7a89
load_palette: .word 0x0806fb91
resume: .word 0x080d2069
""")
maphook=asm('native_tilemap_hook',f"""
 ldr r0,op
 ldrh r0,[r0]
 ldr r3,wanted
 cmp r0,r3
 bne vanilla_map
 ldr r0,flags
 ldr r0,[r0]
 movs r3,#8
 tst r0,r3
 beq vanilla_map
 ldr r5,cosmo_map
 b call_get_bg
vanilla_map:
 ldr r5,old_map
call_get_bg:
 add r1,sp,#0xc
 add r0,sp,#8
 ldr r3,get_bg
 bl call_r3
 ldr r3,resume
 bx r3
call_r3:
 bx r3
 .align 2
op: .word 0x020385e2
wanted: .word 743
flags: .word 0x02022aac
cosmo_map: .word {mp}
old_map: .word 0x083c12f0
get_bg: .word 0x080d4ee9
resume: .word 0x080d20ab
""")
# Exact original byte preconditions and complete Thumb instruction boundaries.
# Transfer to appended code with literal bx; original instructions reproduced for non-Cosmo.
def trampoline(a,n,target,expected):
 assert r[a:a+n]==bytes.fromhex(expected),(hex(a),r[a:a+n].hex())
 literal=(a+4+3)&~3 # 4-byte alignment after two Thumb instructions
 pc=(a+4)&~3
 imm=(literal-pc)//4
 b=bytearray(pk('HH',0x4b00|imm,0x4718))
 while a+len(b)<literal:b+=pk('H',0x46c0)
 b+=pk('I',target|1)
 while len(b)<n:b+=pk('H',0x46c0)
 assert len(b)==n
 r[a:a+n]=b;patches.append(dict(offset=a,old=expected,new=b.hex()))
trampoline(0x7f6a4,8,sel,'70b50b4c21888020')
trampoline(0xd2052,22,gfxhook,'0e480299b0229200f5f015fd0c48f02120229df794fd')
trampoline(0xd20a0,10,maphook,'1e4d03a902a802f01fff') # exact bytes checked below
# Native FireRed-style reward reads the level of the final party record.
# 2019 video reward is 1480. Test04 victory gave 1440. Reorder only the appended
# private staging party, preserving all three species, levels and native AI.
party=0x9c3304
assert r[party:party+24]==bytes.fromhex('320024006b0100003200250015000000320024006b000000')
r[party+8:party+24]=r[party+16:party+24]+r[party+8:party+16]
# BPS cumulative from exact clean source, coalesce small gaps.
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
meta=b'Isolated Phantom Shrine Test 05; Japanese April 2018; video-derived Cosmo transition, not original 2019 ROM.'
patch=bytearray(b'BPS1'+num(len(s))+num(len(r))+num(len(meta))+meta);pos=0;changes=[]
for a,b in edits:
 if a>pos:patch+=num((a-pos-1)<<2)
 patch+=num(((b-a-1)<<2)|1)+r[a:b];pos=b
 changes.append(dict(offset=a,length=b-a,old_sha256=sha(s[a:b]),new_sha256=sha(r[a:b])))
if pos<len(r):patch+=num((len(r)-pos-1)<<2)
patch+=pk('II',crc(s),crc(r));patch+=pk('I',crc(patch))
manifest=dict(source_size=len(s),source_sha1=hashlib.sha1(s).hexdigest(),source_crc32=f'{crc(s):08X}',target_sha256=sha(r),target_crc32=f'{crc(r):08X}',patch_sha256=sha(patch),parent_test04_sha256=sha(p),symbols=symbols,changes=changes,hook_patches=patches,staging_bank=[BANK,cursor,END],logo=dict(source_sha256=sha(logo.read_bytes()),tiles=len(tiles),size_bytes=len(data),native_transition_id=3,trainer_id=743,decoded_frame_approximation=True),staged_party_order=[[363,36],[107,36],[21,37]],expected_native_reward=1480,verification={})
for file,b in [('Procyon_Phantom_Shrine_Test_05.bps',patch),('patch-manifest.json',json.dumps(manifest,indent=2).encode()),('Test_05.private.gba',r)]:
 path=out/file
 if path.exists():assert path.read_bytes()==b,'Refuse to replace differing output'
 else:path.write_bytes(b)
print('target',sha(r),'CRC',hex(crc(r)),'patch',len(patch),'tiles',len(tiles),'allocated',cursor-BANK)
