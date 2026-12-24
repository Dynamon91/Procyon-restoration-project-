"""Reproduce the isolated Test 04 candidate from the exact Japanese source and archived Test 03.
Original encounter cells, trainer roster/placement and unavailable details clearly staged.
Never overwrite an existing ROM or save.
"""
import pathlib as P, struct as S, json, hashlib, zlib, re, sys, array
base=P.Path(sys.argv[1] if len(sys.argv)>1 else 'procyon-2018-04-01.gba')
parent=P.Path(sys.argv[2] if len(sys.argv)>2 else 'Test_03.private.gba')
out=P.Path(sys.argv[3] if len(sys.argv)>3 else 'test04');out.mkdir(exist_ok=True)
s=base.read_bytes();p=parent.read_bytes();r=bytearray(p)
sha=lambda b:hashlib.sha256(b).hexdigest()
crc=lambda b:zlib.crc32(b)&0xffffffff
pk=lambda fmt,*v:S.pack('<'+fmt,*v)
ptr=lambda off:off+0x8000000
assert hashlib.sha1(s).hexdigest()=='9245bb00cdea9b963910a3e1d4b9ae1a98c53921'
assert sha(p)=='486079780ead7f6134f9b59201c10a3e661b77eecf6dfc41f84515c3964a7e60'
# New bank from verified erased source, no aligned original ROM pointers.
BANK=0x9c3304; END=BANK+24576
assert s[BANK:END]==b'\xff'*(END-BANK) and p[BANK:END]==s[BANK:END]
assert not any(ptr(BANK)<=v<ptr(END) for v, in S.iter_unpack('<I',s))
cursor=BANK;symbols={}
def alloc(name,b):
 global cursor
 cursor=(cursor+3)&~3;off=cursor;cursor+=len(b)
 assert cursor<=END
 r[off:cursor]=b;symbols[name]={'offset':off,'length':len(b)};return ptr(off)
# Original native roster table, independent new record appended.
table=0x1fdfd8;n=743;size=32
orig=s[table:table+n*size]
rec=bytearray(s[0x1ffbd8:0x1ffbd8+32]);assert rec[:4]==bytes.fromhex('00559b89')
# Observed Lv36 Kazeconco (internal 363, not dex 315), Lv37 Dampire, Lv36 Nera.
party=alloc('guard_party',b''.join(pk('4H',50,lv,sp,0) for lv,sp in [(36,363),(37,21),(36,107)]))
rec[24]=3;S.pack_into('<I',rec,28,party)
newtable=alloc('trainer_table',orig+rec)
refs=[i*4 for i,(v,) in enumerate(S.iter_unpack('<I',s)) if v==ptr(table)]
assert refs==[0xf5c0,0xf63c,0x10c04,0x10c60,0x10f6c,0x14f40,0x25110,0x375dc,0x377ac,0x42d54,0x42f40,0x43670,0x7f5ac,0x7f6d8,0xc80f0,0xd90a8,0xd918c,0x114334,0x115d08,0x12c834,0x2066b0,0xe2fdd4]
assert len(refs)==22
for i in refs:r[i:i+4]=pk('I',newtable)
# Observed Japanese text from video; existing Japanese encoding and control codes.
# Hiragana map as native FireRed: sequential explicitly extracted from original font mapping.
kana='あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをんぁぃぅぇぉゃゅょがぎぐげござじずぜぞだぢづでどばびぶべぼぱぴぷぺぽっ'
# The exact mapping can be checked against the native charmap; use stored explicit byte table.
chars={c:i+1 for i,c in enumerate(kana)}
# Verify against decomp (local text file is not a build input, just mapping check).
if P.Path('charmap.txt').exists():
 for line in P.Path('charmap.txt').read_text().splitlines():
  m=re.fullmatch(r"'(.)'\s*=\s*([0-9A-F]{2})",line.strip())
  if m and m[1] in kana:assert chars[m[1]]==int(m[2],16),(m[1],chars[m[1]],m[2])
chars.update({'ポ':0x9f,'ケ':0x59,'モ':0x73,'ン':0x7e,' ':0,'　':0,'!':0xab,'?':0xac,'…':0xb0,'\n':0xfe,'\r':0xfa})
if P.Path('charmap.txt').exists():
 for line in P.Path('charmap.txt').read_text().splitlines():
  m=re.fullmatch(r"'(.)'\s*=\s*([0-9A-F]{2})",line.strip())
  if m and m[1] in 'ポケモン':assert chars[m[1]]==int(m[2],16),(m[1],chars[m[1]],m[2])
def enc(t):return bytes(chars[c] for c in t)+b'\xff'
intro=alloc('guard_intro',enc('ここで　みはりって　いっても\nしんにゅうしゃ　なんて\rくるわけが　……しんにゅうしゃ!?'))
defeat=alloc('guard_defeat',enc('ちょっと　いりぐちの　みはりは\nなにを　してるのよ!'))
# Post battle reuse defeat wording, not a purported recovered extra dialogue.
script=alloc('guard_script',pk('BBHHII',0x5c,0,n,0,intro,defeat)+pk('BBI',0x0f,0,defeat)+bytes.fromhex('090602'))
obj=bytearray(bytes.fromhex('0f320000230008000308110001000200c5ad370870110000'))
obj[0]=1;S.pack_into('<hh',obj,4,8,26);obj[9]=9;S.pack_into('<H',obj,14,1);S.pack_into('<I',obj,16,script);S.pack_into('<H',obj,20,0)
guard=alloc('guard_object',obj)
# Staging-only helper blocks the entrance until A is pressed with a real party.
# No map transition command or global flag is touched.
assert s.count(bytes.fromhex('29e901'))==0 and s.count(bytes.fromhex('2ae901'))==0 and s.count(bytes.fromhex('2be901'))==0
allow=alloc('party_access_allow',pk('BHBH',0x29,0x1e9,0x53,2)+bytes.fromhex('6c02'))
no_text=alloc('party_access_text',enc('ポケモンを　つれてきてね!'))
gate=alloc('entry_party_gate',b'\x6a\x43'+pk('BHH',0x21,0x800d,0)+pk('BBI',0x06,5,allow)+pk('BBI',0x0f,0,no_text)+bytes.fromhex('09066c02'))
helper=bytearray(obj);helper[0]=2;S.pack_into('<hh',helper,4,7,31);helper[9]=7
S.pack_into('<H',helper,12,0);S.pack_into('<H',helper,14,0);S.pack_into('<I',helper,16,gate);S.pack_into('<H',helper,20,0x1e9)
objects=alloc('main_objects',bytes(obj)+helper)
# Main map event pointer, retain its existing warps and other data unchanged.
ev=0x16adc78
assert r[ev:ev+4]==bytes([0,2,0,0]),(hex(ev),r[ev:ev+20].hex())
r[ev:ev+4]=bytes([2,2,0,0]);S.pack_into('<I',r,ev+4,objects)
# Native encounter table only main map 1:59. Preserve original rate 7 as provisional.
encs=alloc('meadoa_slots',b''.join(pk('BBH',34,34,210) for _ in range(12)))
info=alloc('meadoa_land_info',pk('B3xI',7,encs))
assert r[0x390c74:0x390c7c]==bytes.fromhex('013b0000e0e53808')
S.pack_into('<I',r,0x390c78,info)
# Distinct floor tile copies preserve all graphics and side room attributes.
md=0x16ad204 # overwritten below from parent manifest, independently validated from map layout
layout=S.unpack_from('<I',r,0x313938)[0]-0x8000000
w,h,_,map_ptr,tset,_=S.unpack_from('<IIIIII',r,layout)
assert (w,h)==(38,35)
md=map_ptr-0x8000000
ts=tset-0x8000000
meta=S.unpack_from('<I',r,ts+12)[0]-0x8000000
attr=S.unpack_from('<I',r,ts+20)[0]-0x8000000
copies={};cells=[]
for y in range(16,20):
 for x in range(2,20):
  i=md+2*(y*w+x);v=S.unpack_from('<H',r,i)[0]
  if v&0xc00:continue
  old=v&0x3ff
  if old not in copies:
   new=333+len(copies);assert new<640 and r[meta+16*new:meta+16*(new+1)]==bytes(16) and r[attr+4*new:attr+4*(new+1)]==bytes(4)
   r[meta+16*new:meta+16*(new+1)]=r[meta+16*old:meta+16*(old+1)]
   assert S.unpack_from('<I',r,attr+4*old)[0]==0x20000000
   S.pack_into('<I',r,attr+4*new,0x21000008)
   copies[old]=new
  S.pack_into('<H',r,i,(v&0xfc00)|copies[old]);cells.append([x,y])
# Original native species 210 is a question-mark placeholder on both sides.
# Restore only visible front pixels from preserved 2019 source still. Unknown back/shiny remain
# explicitly unrecovered. Use recovered normal colors as a provisional shiny fallback.
from PIL import Image
img_path=P.Path('Meadoa_2019_Visible_Front.png')
assert sha(img_path.read_bytes())=='0151fc34afb5d16fa696699159a6b6c7a80da7a09e45d3aadfe6ae32e6270244'
im=Image.open(img_path);assert im.mode=='P' and im.size==(64,64) and im.info.get('transparency')==0
pixels=list(im.getdata());assert sum(v!=0 for v in pixels)==1273 and max(pixels)==15
tiles=bytearray()
for ty in range(8):
 for tx in range(8):
  for y in range(8):
   for x in range(0,8,2):
    a=pixels[(ty*8+y)*64+tx*8+x];b=pixels[(ty*8+y)*64+tx*8+x+1];tiles.append(a|(b<<4))
palette=im.getpalette()
colors=[(palette[i]>>3)|((palette[i+1]>>3)<<5)|((palette[i+2]>>3)<<10) for i in range(0,48,3)]
assert all(v%8==0 for v in palette[:48])
def lz_literal(data):
 return b'\x10'+len(data).to_bytes(3,'little')+b''.join(b'\x00'+data[i:i+8] for i in range(0,len(data),8))
BANK2=0xbc08bc;END2=BANK2+4096
assert s[BANK2:END2]==b'\xff'*(END2-BANK2) and p[BANK2:END2]==s[BANK2:END2]
assert not any(ptr(BANK2)<=v<ptr(END2) for v, in S.iter_unpack('<I',s))
def alloc2(n,b,off):
 assert off+len(b)<=END2;r[off:off+len(b)]=b;symbols[n]={'offset':off,'length':len(b)};return ptr(off)
front=alloc2('meadoa_front',lz_literal(tiles),BANK2)
pal=alloc2('meadoa_palette',lz_literal(pk('16H',*colors)),BANK2+2312)
front_record=0x1f4690+210*8;palette_record=0x1f68f0+210*8
assert r[front_record:front_record+8]==bytes.fromhex('4407c0080008d200')
assert r[palette_record:palette_record+8]==bytes.fromhex('cc0bc008d2000000')
S.pack_into('<I',r,front_record,front);S.pack_into('<I',r,palette_record,pal)
# Native front metadata: width 5 tiles, height 7, lower 1px from original placeholder.
coord=0x1f3fb0+210*4;assert r[coord:coord+4]==bytes.fromhex('55070000')
r[coord:coord+2]=bytes([0x57,8])
# Original shiny artwork/palette is unknown; show recovered normal colors for both in this test
# rather than apply the original unrelated question-mark palette to the recovered sprite.
shiny_record=0x1f76b0+210*8
assert S.unpack_from('<H',s,shiny_record+4)[0]==710
S.pack_into('<I',r,shiny_record,pal)
# Construct cumulative BPS from exact clean source. Coalesce changes across small gaps.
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
meta=b'Isolated Phantom Shrine Test 04; Japanese April 2018; provisional stage; no original 2019 ROM.'
patch=bytearray(b'BPS1'+num(len(s))+num(len(r))+num(len(meta))+meta);pos=0;changes=[]
for a,b in edits:
 if a>pos:patch+=num((a-pos-1)<<2)
 patch+=num(((b-a-1)<<2)|1)+r[a:b];pos=b
 changes.append(dict(offset=a,length=b-a,old_sha256=sha(s[a:b]),new_sha256=sha(r[a:b])))
if pos<len(r):patch+=num((len(r)-pos-1)<<2)
patch+=pk('II',crc(s),crc(r));patch+=pk('I',crc(patch))
manifest=dict(source_size=len(s),source_sha1=hashlib.sha1(s).hexdigest(),source_crc32=f'{crc(s):08X}',target_sha256=sha(r),target_crc32=f'{crc(r):08X}',patch_sha256=sha(patch),parent_test03_sha256=sha(p),symbols=symbols,changes=changes,trainer_record=743,trainer_table_references=refs,staging_bank=[BANK,cursor,END],encounter_cells=cells,encounter_table=dict(species=210,level=34,rate=7,provisional=True),guard=dict(party=[[36,363],[37,21],[36,107]],coordinate=[8,26],provisional_position=True,default_moves=True,iv_provisional=50),verification={})
(out/'Procyon_Phantom_Shrine_Test_04.bps').write_bytes(patch);(out/'patch-manifest.json').write_text(json.dumps(manifest,indent=2))
target=out/'Test_04.private.gba'
if target.exists(): assert target.read_bytes()==r, 'Refuse to replace differing existing ROM'
else: target.write_bytes(r)
print('target',sha(r),'CRC',hex(crc(r)),'patch',len(patch),'free bytes left',END-cursor,'encounter cells',len(cells),'tile clones',len(copies),'refs',len(refs),'map data',hex(md))
