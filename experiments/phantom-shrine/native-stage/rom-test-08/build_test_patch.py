"""Experimental incomplete-species safeguards. No invented species data.
Requires exact original Japanese source and verified Test07 parent.
Requires keystone-engine for ARMv4T Thumb stub assembly.
"""
import pathlib as P,struct as S,hashlib,zlib,json,sys
from keystone import Ks,KS_ARCH_ARM,KS_MODE_THUMB
s=P.Path(sys.argv[1]).read_bytes();p=P.Path(sys.argv[2]).read_bytes();out=P.Path(sys.argv[3]);out.mkdir(exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest();crc=lambda b:zlib.crc32(b)&0xffffffff
pk=lambda fmt,*v:S.pack('<'+fmt,*v);ptr=lambda a:a+0x8000000
assert hashlib.sha1(s).hexdigest()=="9245bb00cdea9b963910a3e1d4b9ae1a98c53921"
assert sha(p)=="99af66424d4ee6caeb57ddaa706aff6416d3a9d0d1548db79a64b9efebda5a57"
r=bytearray(p)
BANK=0xef10e8;END=0xef2bf4
assert s[BANK:END]==p[BANK:END]==b'\xff'*(END-BANK)
assert not any(ptr(BANK)<=v<ptr(END) for v, in S.iter_unpack('<I',s))
assert not any(ptr(BANK)<=v<ptr(END) for v, in S.iter_unpack('<I',p))
cursor=BANK;symbols={}
def alloc(name,b):
 global cursor
 cursor=(cursor+3)&~3;a=cursor;cursor+=len(b)
 assert cursor<=END
 r[a:cursor]=b;symbols[name]={"offset":a,"length":len(b)};return ptr(a)
kana='あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをんぁぃぅぇぉゃゅょがぎぐげござじずぜぞだぢづでどばびぶべぼぱぴぷぺぽっ'
kata='アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲンァィゥェォャュョガギグゲゴザジズゼゾダヂヅデドバビブベボパピプペポッ'
chars={c:i+1 for i,c in enumerate(kana)};chars.update({c:i+0x51 for i,c in enumerate(kata)})
chars.update({' ':0,'　':0,'!':0xab,'?':0xac,'。':0xad,'…':0xb0,'\n':0xfe,'\r':0xfa,'\f':0xfb,'ー':0xae})
def enc(t):return bytes(chars[c] for c in t)+b'\xff'
balltext=alloc('explicit_test_capture_message',enc('テストちゅうの　ポケモンです。\nボールは　つかえません!'))
# Item callbacks have r0 task ID. Native 0x080a30dc removes the ball before battle
# execution. Intercept the 12 ball callback pointers, before that removal. Only
# the single restored Shrine encounter qualifies. The other paths tail-call
# exactly the original callback. The rejection uses its native bag-error UI and
# same original "return to bag" callback; no party or enemy bytes are written.
code_at=(cursor+3)&~3
asm=f'''push {{r4,r5,lr}}
adds r4,r0,#0
ldr r1, =0x02022aac
ldr r1,[r1]
movs r2,#8
tst r1,r2
bne normal
ldr r1,=0x03005048
ldr r1,[r1]
ldrh r1,[r1,#4]
ldr r2,=0x3b01
cmp r1,r2
bne normal
ldr r1,=0x02023b9c
ldrh r1,[r1]
cmp r1,#210
bne normal
adds r0,r4,#0
movs r1,#2
ldr r2,={balltext:#x}
ldr r3,=0x0810acf5
ldr r5,=0x08109969
bl via
pop {{r4,r5}}
pop {{r0}}
bx r0
normal:
adds r0,r4,#0
pop {{r4,r5}}
pop {{r3}}
mov lr,r3
ldr r3,=0x080a30dd
bx r3
via:
bx r5
.align 2
'''
code=bytes(Ks(KS_ARCH_ARM,KS_MODE_THUMB).asm(asm,ptr(code_at))[0])
assert len(code)==100
wrapper=alloc('ball_callback_wrapper',code)|1
old_handler=0x080a30dd
assert p[0xa30dc:0xa30e2]==bytes.fromhex('10b50006040e')
assert S.unpack_from('<I',p,0xa3120)[0]==0x0810acf5
callbacks=[]
for item in range(1,13):
 a=0x10b0000+item*40+32
 assert S.unpack_from('<I',p,a)[0]==old_handler
 S.pack_into('<I',r,a,wrapper);callbacks.append(a)
# Read-only original trade data and native script; clone only the targeted
# house object event table and repoint ONE NPC's script to a clear test notice.
tradetext=alloc('explicit_test_trade_message',enc('メアドアと　シュンプーの\nこうかんは　ちょうさちゅう。\fテストばんでは\nこうかん　できません。'))
trade=alloc('test_trade_notice',b'\x6a\x5a'+pk('BBI',0x0f,0,tradetext)+bytes.fromhex('09046c02'))
h=0x315538;ev=0x6b8de8;obj=0x6b8d70
assert S.unpack_from('<I',p,h+4)[0]==ptr(ev)
assert p[ev:ev+20].hex()=='04030000708d6b08d08d6b08e88d6b08e88d6b08'
assert S.unpack_from('<I',p,obj+16)[0]==0x08513160
objs=bytearray(p[obj:obj+96]);S.pack_into('<I',objs,16,trade)
op=alloc('trade_house_object_clone',objs)
events=bytearray(p[ev:ev+20]);S.pack_into('<I',events,4,op)
ep=alloc('trade_house_event_clone',events);S.pack_into('<I',r,h+4,ep)
for species in (164,210):
 a=0x21118c+species*28;assert r[a:a+28]==p[a:a+28]==s[a:a+28]==bytes(28)
assert r[0x22d2f8+60:0x22d2f8+120]==p[0x22d2f8+60:0x22d2f8+120]==s[0x22d2f8+60:0x22d2f8+120]
assert r[0x513160:0x513180]==p[0x513160:0x513180]==s[0x513160:0x513180]
# Guarded cumulative BPS.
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
meta=b'Isolated Phantom Shrine Test 08; temporary incomplete species capture/trade protection, original species and trade records unchanged.'
patch=bytearray(b'BPS1'+num(len(s))+num(len(r))+num(len(meta))+meta);pos=0;changes=[]
for a,b in edits:
 if a>pos:patch+=num((a-pos-1)<<2)
 patch+=num(((b-a-1)<<2)|1)+r[a:b];pos=b
 changes.append(dict(offset=a,length=b-a,old_sha256=sha(s[a:b]),new_sha256=sha(r[a:b])))
if pos<len(r):patch+=num((len(r)-pos-1)<<2)
patch+=pk('II',crc(s),crc(r));patch+=pk('I',crc(patch))
manifest=dict(source_size=len(s),source_sha1=hashlib.sha1(s).hexdigest(),source_crc32=f'{crc(s):08X}',target_sha256=sha(r),target_crc32=f'{crc(r):08X}',patch_sha256=sha(patch),parent_test07_sha256=sha(p),symbols=symbols,changes=changes,callback_offsets=callbacks,scope={'map':'1:59','wild_species':210,'trade_npc':'11:4 local 1','original_species_stats_unchanged':True,'original_trade_record_unchanged':True,'original_trade_script_unchanged':True},verification={})
for f,b in [('Procyon_Phantom_Shrine_Test_08.bps',patch),('patch-manifest.json',json.dumps(manifest,indent=2).encode()),('Test_08.private.gba',r)]:
 path=out/f
 if path.exists():assert path.read_bytes()==b,'Refuse to replace differing output'
 else:path.write_bytes(b)
(out/'capture_guard.thumb.s').write_text(asm)
print('target',sha(r),'CRC',hex(crc(r)),'patch',len(patch),'allocated',cursor-BANK)
