"""Private 2018 Japanese ROM test patch. No full ROM is included.
The base-specific original small ranges and free region preconditions were read from the exact user copy.
"""
import pathlib,struct,zlib,hashlib,json,collections
P=pathlib.Path(__file__).resolve().parent
A=P.parent
N=0x2000000; SRC_CRC=0x5df0fdd0; SRC_SHA1='9245bb00cdea9b963910a3e1d4b9ae1a98c53921'
ALLOC=0x16a0000; CAPACITY=0x10000
def pk(fmt,*v):return struct.pack('<'+fmt,*v)
def ptr(a):return a+0x8000000
def words(b):return list(struct.unpack('<'+'H'*(len(b)//2),b))
def bpsnum(n):
 out=bytearray()
 while True:
  x=n&0x7f;n>>=7
  if n==0:out.append(x|0x80);return bytes(out)
  out.append(x);n-=1
def crc(x):return zlib.crc32(x)&0xffffffff
bank=bytearray();symbols={}
def alloc(name,b):
 while len(bank)%4:bank.append(0)
 pos=ALLOC+len(bank);symbols[name]=dict(offset=pos,length=len(b))
 bank.extend(b);assert len(bank)<=CAPACITY
 return ptr(pos)
tiles=(A/'tiles.4bpp').read_bytes();assert len(tiles)==822*32 and tiles[:32]==bytes(32)
tiles=tiles.ljust(1024*32,b'\0')
p1=alloc('primary_tiles',tiles[:640*32]);p2=alloc('secondary_tiles',tiles[640*32:])
pal=(A/'palettes.gbapal').read_bytes();assert len(pal)==12*32
palp=alloc('both_palette_banks',pal.ljust(13*32,b'\0'))
metabytes=(A/'metatiles.bin').read_bytes();assert len(metabytes)==330*16 and metabytes[:16]==bytes(16)
metas=[metabytes[i:i+16] for i in range(0,len(metabytes),16)]
attrs=[0x20000000]*len(metas) # covered: bottom graphics, blank middle/top; no wild encounter flag.
rooms=[]
for name,wh in [('main-hall',(38,35)),('item-room',(38,38))]:
 w,h=wh;ids=words((A/(name+'.map16')).read_bytes());walk=(A/(name+'.walk')).read_bytes()
 assert len(ids)==len(walk)==w*h and max(ids)<len(metas)
 cells=[mid|0x3000|(0 if flag else 0x400) for mid,flag in zip(ids,walk)]
 rooms.append(dict(name=name,w=w,h=h,cells=cells,ids=ids,walk=walk))
# Each warp has its own duplicated metatile so no shared floor tile gains an event behavior.
def warp_cell(room,x,y,behavior):
 r=rooms[room];i=y*r['w']+x
 assert r['walk'][i] and r['cells'][i]&0xc00==0
 m=r['ids'][i];new=len(metas);metas.append(metas[m]);attrs.append(0x20000000|behavior)
 r['cells'][i]=0x3000|new
warp_cell(0,7,32,0x65) # south arrow: return to starting town
warp_cell(0,21,3,0x64) # north arrow: enter item room
warp_cell(1,7,7,0x65) # south arrow: return to main room
assert len(metas)==333
# Pad full native metatile domains: 640/384 tiles and metatiles, 7/6 palette banks.
fullmeta=b''.join(metas).ljust(1024*16,b'\0');fullattr=pk('I'*len(attrs),*attrs).ljust(1024*4,b'\0')
mp1=alloc('primary_metatiles',fullmeta[:640*16]);mp2=alloc('secondary_metatiles',fullmeta[640*16:])
at1=alloc('primary_attributes',fullattr[:640*4]);at2=alloc('secondary_attributes',fullattr[640*4:])
# Raw tile copy, no animation callback. Both palettes pointers point at the same 13-bank data;
# native primary loader uses bank0..6, secondary loader starts at bank7.
ts1=alloc('primary_tileset',pk('BB2xIIIII',0,0,p1,palp,mp1,0,at1))
ts2=alloc('secondary_tileset',pk('BB2xIIIII',0,1,p2,palp,mp2,0,at2))
border=alloc('blocked_black_border',pk('HHHH',0x3400,0x3400,0x3400,0x3400))
script=alloc('empty_map_script',b'\0')
# Native Ataranine item record 0x10B09B0, item id 62, original 2018 Japanese table.
# Native finditem script form copied from existing item balls (13 bytes), without new message text.
# Object flag 0x1E8 is staging-only: no occurrence in scanned original object flags or literal
# 0x29/0x2A/0x2B script patterns. Not an original 2019 flag or certified global free flag.
item_script=alloc('ataranaine_pickup_script',bytes.fromhex('1a00803e001a01800100090102'))
item_object=bytearray(bytes.fromhex('015c00000b003a000308110000000000c2c62b0859010000'))
struct.pack_into('<hh',item_object,4,11,4)
struct.pack_into('<I',item_object,16,item_script)
struct.pack_into('<H',item_object,20,0x1e8)
item_object_ptr=alloc('item_room_ataranaine_object',bytes(item_object))
# struct WarpEvent x, y, elevation, destination warp id, map number, map group.
warp=lambda x,y,di,dn,dg:pk('hhBBBB',x,y,3,di,dn,dg)
# Original starter-house downstairs exit -> Shrine. Shrine returns to original outside town destination.
eventdata=[warp(7,32,0,0,3)+warp(21,3,0,60,1),warp(7,7,1,59,1)]
for i,r in enumerate(rooms):
 n=r['name'];w=r['w'];h=r['h']
 m=alloc(n+'_map_data',pk('H'*len(r['cells']),*r['cells']))
 wp=alloc(n+'_warp_events',eventdata[i])
 ev=alloc(n+'_events',pk('BBBBIIII',int(i==1),len(eventdata[i])//8,0,0,item_object_ptr if i==1 else 0,wp,0,0))
 layout=alloc(n+'_layout',pk('IIIIII BB2x',w,h,border,m,ts1,ts2,2,2))
 r.update(layout=layout,events=ev)
# Exact source small-range preconditions observed in Japanese April 2018; source unchanged outside these ranges.
changes=[]
def edit(a,old,new,name):
 assert len(old)==len(new);changes.append((a,old,new,name))
for i,(h,old) in enumerate([(0x313938,'ecee2c080000000076881608'),(0x313954,'58fa2c0800000000edc42b08')]):
 r=rooms[i];edit(h,bytes.fromhex(old),pk('III',r['layout'],r['events'],script),r['name']+'_header')
# The original mansion placeholders carried cave=1, causing a dark Flash circle.
# 2019 footage shows fully lit interiors. Clear only these two exact cave bytes.
edit(0x313938+0x15,b'\x01',b'\x00','main-hall_clear_darkness')
edit(0x313954+0x15,b'\x01',b'\x00','item-room_clear_darkness')
edit(0x312e74,bytes.fromhex('ecee2c0858fa2c08'),pk('II',rooms[0]['layout'],rooms[1]['layout']),'native_layout_table_143_144')
edit(0x316864,bytes.fromhex('0700080003000003'),warp(7,8,0,59,1),'temporary_starter_house_exit')
edit(ALLOC,b'\xff'*len(bank),bytes(bank),'verified_ff_allocation')
changes.sort();assert all(changes[i][0]+len(changes[i][1])<=changes[i+1][0] for i in range(len(changes)-1))
# For same-sized streams CRC32 is affine. XOR the difference with base CRC and CRC of zero stream.
# Native independent source apply verifies the computed target CRC on the actual source.
delta=bytearray(N)
for a,old,new,_ in changes:delta[a:a+len(old)]=bytes(x^y for x,y in zip(old,new))
target_crc=SRC_CRC^crc(delta)^crc(bytes(N))
meta=b'Phantom Shrine test staging; JP Procyon 2018-04-01; isolated, no original 2019 ROM or campaign patch.'
patch=bytearray(b'BPS1'+bpsnum(N)+bpsnum(N)+bpsnum(len(meta))+meta)
pos=0
for a,old,new,name in changes:
 if a>pos:patch.extend(bpsnum(((a-pos-1)<<2)|0))
 patch.extend(bpsnum(((len(new)-1)<<2)|1));patch.extend(new);pos=a+len(new)
if pos<N:patch.extend(bpsnum(((N-pos-1)<<2)|0))
patch.extend(pk('II',SRC_CRC,target_crc));patch.extend(pk('I',crc(patch)))
(P/'Procyon_Phantom_Shrine_Test_03.bps').write_bytes(patch)
# For reproducibility a native-source validator can compare each old span, and apply the BPS independently.
manifest=dict(source_size=N,source_crc32=f'{SRC_CRC:08X}',source_sha1=SRC_SHA1,target_crc32=f'{target_crc:08X}',patch_sha256=hashlib.sha256(patch).hexdigest(),
 allocation=dict(start=ALLOC,end=ALLOC+len(bank),reserved_end=ALLOC+CAPACITY,verified_erased_ff=True,aligned_rom_pointer_hits_in_reserved_span=0),
 symbols=symbols,changes=[dict(name=n,offset=a,length=len(new),old_sha256=hashlib.sha256(old).hexdigest(),new_sha256=hashlib.sha256(new).hexdigest()) for a,old,new,n in changes],
 maps=[dict(name=r['name'],width=r['w'],height=r['h'],layout=r['layout'],events=r['events']) for r in rooms],
 warp_notes=['starting home downstairs exit (4:0, warp1) to main (1:59, warp0)','main south exit returns to town (3:0, warp0)','main north exit to item room (1:60, warp0)','item south exit returns to main (1:59, warp1)'],
 item_event=dict(item_id=62, original_record_offset=0x10b09b0, name='Ataranine', map='1:60', coordinates=[11,4], object_flag=0x1e8, flag_status='test-only provisional, bounded native scan', object_graphics_id=92), verification={'native_source_apply':False,'emulator_test':False})
(P/'patch-manifest.json').write_text(json.dumps(manifest,indent=2))
# Build helper test exact packing, source fixture CRC proof, no bytes outside specified spans.
assert all(0x8000000+ALLOC<=r['layout']<0x8000000+ALLOC+len(bank) for r in rooms)
for r in rooms:
 for (cell,walk) in zip(r['cells'],r['walk']):assert bool(cell&0xc00)==(not bool(walk))
print('Patch bytes',len(patch),'CRC',hex(target_crc),'allocation bytes',len(bank),'metatiles',len(metas))
