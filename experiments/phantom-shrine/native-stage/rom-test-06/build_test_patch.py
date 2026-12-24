"""Test 06: evidence-aligned original Futaai facade and observed Shrine guards.
Requires exact original Japanese source and exact Test05 ROM.
Temporary return helper is explicitly test-only. No original ROM or video supplied.
"""
import pathlib as P,struct as S,hashlib,zlib,json,sys
base=P.Path(sys.argv[1] if len(sys.argv)>1 else 'procyon-2018-04-01.gba')
parent=P.Path(sys.argv[2] if len(sys.argv)>2 else 'test05-final/Test_05.private.gba')
out=P.Path(sys.argv[3] if len(sys.argv)>3 else 'test06-verified');out.mkdir(exist_ok=True)
s=base.read_bytes();p=parent.read_bytes();r=bytearray(p)
sha=lambda b:hashlib.sha256(b).hexdigest();crc=lambda b:zlib.crc32(b)&0xffffffff
pk=lambda fmt,*v:S.pack('<'+fmt,*v);ptr=lambda a:a+0x8000000
assert hashlib.sha1(s).hexdigest()=='9245bb00cdea9b963910a3e1d4b9ae1a98c53921'
assert sha(p)=='bd392fd0089b1fb40718a86e269c4a1200ee925d8545b1074528e001e35da42d'
BANK=0xef0bf4;END=BANK+0x2000
assert s[BANK:END]==p[BANK:END]==b'\xff'*(END-BANK)
assert not any(ptr(BANK)<=v<ptr(END) for v, in S.iter_unpack('<I',s))
assert not any(ptr(BANK)<=v<ptr(END) for v, in S.iter_unpack('<I',p))
cursor=BANK;symbols={}
def alloc(name,b):
 global cursor
 cursor=(cursor+3)&~3;a=cursor;cursor+=len(b)
 assert cursor<=END;r[a:cursor]=b;symbols[name]={'offset':a,'length':len(b)};return ptr(a)
# Native Japanese charmap, explicit byte encoding; 0xFE newline, FA scroll, FB page.
kana='あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをんぁぃぅぇぉゃゅょがぎぐげござじずぜぞだぢづでどばびぶべぼぱぴぷぺぽっ'
kata='アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲンァィゥェォャュョガギグゲゴザジズゼゾダヂヅデドバビブベボパピプペポッ'
chars={c:i+1 for i,c in enumerate(kana)};chars.update({c:i+0x51 for i,c in enumerate(kata)})
chars.update({' ':0,'　':0,'!':0xab,'?':0xac,'…':0xb0,'\n':0xfe,'\r':0xfa,'\f':0xfb,'ー':0xae})
def enc(t):return bytes(chars[c] for c in t)+b'\xff'
left_text=alloc('observed_left_guard_text',enc('ボスたちも　なかに　はいったし\nすこしくらい　やすんでも\rもんくは　いわれないよな!'))
right_text=alloc('reserved_text_space',bytes(52))
post_text=alloc('observed_defeated_guard_text',enc('あいつら　いねむり　してるんじゃ\nないでしょうね…　まったく'))
def talk(n,t):return alloc(n,bytes([0x0f,0])+pk('I',t)+bytes.fromhex('090202'))
left=talk('observed_left_guard_script',left_text);right=talk('observed_right_guard_script',right_text)
# The second inside guard is visible but never interacted with in the clip.
# Native female Cosmo sprite staged without unobserved dialogue, roster or reward.
idle=alloc('observed_second_guard_no_dialogue',b'\x02')
# Explicit staging helper, not historical story. Allows new saves to return to
# Shirahana for native starter selection. Futaai map and other events preserved.
ret_text=alloc('staging_return_text',enc('テストよう　いりぐち\nシラハナタウンへ　もどる?'))
ret=alloc('staging_return_warp',pk('BBBBhh',0x39,3,0,0xff,17,15)+bytes.fromhex('276c02'))
ret_script=alloc('staging_return_script',b'\x6a\x5a'+pk('BBI',0x0f,0,ret_text)+bytes.fromhex('0905')+pk('BHHBBI',0x21,0x800d,1,0x06,1,ret)+bytes.fromhex('6c02'))
# Preserve original 11 actors in place; only two old entrance blockers re-stage.
origobj=0x4fda70;objs=bytearray(r[origobj:origobj+11*24]);assert objs==s[origobj:origobj+11*24]
assert objs[8*24:8*24+24].hex()=='093100000a0007000308110000000000d3c4370800000000'
assert objs[9*24:9*24+24].hex()=='0a3100000b0007000308110000000000dcc4370800000000'
for i,x,y,script,movement in [(8,9,7,left,7),(9,14,8,right,9)]:
 S.pack_into('<hh',objs,i*24+4,x,y);objs[i*24+9]=movement;S.pack_into('<I',objs,i*24+16,script)
helper=bytearray(objs[:24]);helper[0]=12;helper[1]=41;S.pack_into('<hh',helper,4,12,18);helper[8:16]=bytes.fromhex('0307110000000000');S.pack_into('<I',helper,16,ret_script);helper[20:24]=bytes(4)
objs+=helper;op=alloc('futaai_original_actors_and_two_observed_guards',objs)
# Original map 3:14 (Futaai). The actual gold entrance has native door behavior 0x60 at both cells.
h=0x314850;assert r[h:h+28]==s[h:h+28]
ev=0x4fdc98;assert r[ev:ev+20].hex()=='0b08080870da4f0878db4f08b8db4f0838dc4f08'
warp=bytearray(r[0x4fdb78:0x4fdb78+8*8])
assert warp[4*8:6*8]==bytes.fromhex('04000100000000000500010000000000')
warp[4*8:6*8]=pk('hhBBBB',10,6,0,0,59,1)+pk('hhBBBB',11,6,0,0,59,1)
# Staging spawn is an ordinary path cell, not a new walk-triggered warp tile.
warp+=pk('hhBBBB',11,9,0,0,0,3)
wp=alloc('futaai_door_warps',warp)
e=bytearray(r[ev:ev+20]);e[0]=12;e[1]=9;S.pack_into('<II',e,4,op,wp)
ep=alloc('futaai_staged_event_header',e);S.pack_into('<I',r,h+4,ep)
# The original map layout, tilesets, collision, ordinary route connection,
# coordinate triggers, signs, scripts and other doors remain exactly unchanged.
# Temporary home exit -> Futaai path warp8 (instead of Test05 direct Shrine).
home=0x316864;assert r[home:home+8]==bytes.fromhex('0700080003003b01')
r[home:home+8]=pk('hhBBBB',7,8,3,8,14,3)
# Main shrine exit -> actual Futaai gold doorway (first of two door tiles).
mw=0x16adc68;assert r[mw:mw+8]==bytes.fromhex('0700200003000003')
r[mw:mw+8]=pk('hhBBBB',7,32,3,4,14,3)
# Align first guard to registered video camera: x8,y23 (old provisional y26).
me=0x16adc78;assert r[me:me+4]==bytes([2,2,0,0])
mo=S.unpack_from('<I',r,me+4)[0]-0x8000000
o=bytearray(r[mo:mo+48]);assert o[:24].hex()=='0132000008001a00030911000100010068909c0800000000'
S.pack_into('<hh',o,4,8,23)
# Replace test05 repeat defeat text, not the native battle defeat message.
gs=0x9c9068;assert r[gs:gs+23].hex()=='5c00e70200001c909c084c909c080f004c909c08090602'
S.pack_into('<I',r,gs+16,post_text)
# Sprite-only second guard: x24,y5, late hallway. Observed standing on floor.
late=bytearray(o[:24]);late[0]=3;late[1]=50;S.pack_into('<hh',late,4,24,5)
late[8:16]=bytes.fromhex('0309110000000000');S.pack_into('<I',late,16,idle);late[20:24]=bytes(4)
o+=late;mp=alloc('main_stage_guard_objects',o);r[me]=3;S.pack_into('<I',r,me+4,mp)
cell=0x16ad204+2*(5*38+24);assert S.unpack_from('<H',r,cell)[0]==0x3432
S.pack_into('<H',r,cell,0x3032) # floor cell stood on in footage
# Exact source proofread at 7 seconds: サボってても (the extra て is visible).
# Allocate at the end so all previously tested object and script pointers stay stable.
right_text=alloc('observed_right_guard_text',enc('みはりの　しごとも\nらくじゃ　ないよな…\fだれも　こないし　すこしくらい\nサボってても　だいじょうぶだよ'))
right_script_offset=right-0x8000000
S.pack_into('<I',r,right_script_offset+2,right_text)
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
meta=b'Isolated Phantom Shrine Test 06; Japanese April 2018; native Futaai exterior connection and observed guard placements.'
patch=bytearray(b'BPS1'+num(len(s))+num(len(r))+num(len(meta))+meta);pos=0;changes=[]
for a,b in edits:
 if a>pos:patch+=num((a-pos-1)<<2)
 patch+=num(((b-a-1)<<2)|1)+r[a:b];pos=b
 changes.append(dict(offset=a,length=b-a,old_sha256=sha(s[a:b]),new_sha256=sha(r[a:b])))
if pos<len(r):patch+=num((len(r)-pos-1)<<2)
patch+=pk('II',crc(s),crc(r));patch+=pk('I',crc(patch))
manifest=dict(source_size=len(s),source_sha1=hashlib.sha1(s).hexdigest(),source_crc32=f'{crc(s):08X}',target_sha256=sha(r),target_crc32=f'{crc(r):08X}',patch_sha256=sha(patch),parent_test05_sha256=sha(p),symbols=symbols,changes=changes,staging_bank=[BANK,cursor,END],native_exterior=dict(map='3:14',header=0x314850,original_layout=True,original_graphics=True,door_cells=[[10,6],[11,6]],new_warp_slots=[4,5],temporary_spawn=[11,9],temporary_helper=[12,18]),guards=dict(exterior_left=[9,7],exterior_right=[14,8],first_interior=[8,23],second_interior=[24,5],second_script='idle; unobserved original dialogue and roster',second_facing='left; four-direction native sprite visual comparison'),verification={})
for file,b in [('Procyon_Phantom_Shrine_Test_06.bps',patch),('patch-manifest.json',json.dumps(manifest,indent=2).encode()),('Test_06.private.gba',r)]:
 path=out/file
 if path.exists():assert path.read_bytes()==b,'Refuse to replace differing output'
 else:path.write_bytes(b)
print('target',sha(r),'CRC',hex(crc(r)),'patch',len(patch),'allocated',cursor-BANK)
