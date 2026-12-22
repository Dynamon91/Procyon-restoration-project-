import os,ctypes as C,struct,json
from PIL import Image,ImageDraw
from collections import deque
core=C.CDLL(os.path.abspath(os.environ.get('MGBACORE','mgba_libretro.so'))); F=C.CFUNCTYPE; p=C.c_void_p
V=F(None,p,C.c_uint,C.c_uint,C.c_size_t); E=F(C.c_bool,C.c_uint,p)
N=F(None); I=F(C.c_int16,C.c_uint,C.c_uint,C.c_uint,C.c_uint)
AU=F(None,C.c_int16,C.c_int16); AB=F(C.c_size_t,p,C.c_size_t)
class D(C.Structure):_fields_=[('flags',C.c_uint64),('ptr',p),('offset',C.c_size_t),('start',C.c_size_t),('select',C.c_size_t),('disconnect',C.c_size_t),('len',C.c_size_t),('name',C.c_char_p)]
class M(C.Structure):_fields_=[('desc',C.POINTER(D)),('n',C.c_uint)]
class G(C.Structure):_fields_=[('path',C.c_char_p),('data',p),('size',C.c_size_t),('meta',C.c_char_p)]
class Var(C.Structure):_fields_=[('key',C.c_char_p),('value',C.c_char_p)]
maps={};fmt=0;im=None;active=set()
@E
def env(cmd,v):
 global fmt
 cmd&=65535
 if cmd==10:fmt=C.c_int.from_address(v).value;return True
 if cmd==36:
  t=M.from_address(v)
  for j in range(t.n):
   d=t.desc[j]
   if d.ptr:maps[d.start]=(d.ptr+d.offset,d.len)
  return True
 if cmd==15:
  va=Var.from_address(v)
  if b'bios' in va.key:va.value=b'OFF';return True
 if cmd in (9,31):
  C.cast(v,C.POINTER(C.c_char_p))[0]=b'/tmp';return True
 if cmd in (18,37,42,63,67):return True
 return False
@V
def vid(data,w,h,pitch):
 global im
 if not data:return
 im=(C.string_at(data,h*pitch),w,h,pitch,fmt)
def shot(name):
 raw,w,h,pitch,fmt=im
 mode={0:'BGR;15',1:'BGRX',2:'BGR;16'}[fmt]
 Image.frombytes('RGB',(w,h),raw,'raw',mode,pitch,1).save(name)
@I
def input(p,d,i,b):return sum(1<<j for j in active) if b==256 else int(b in active)
nop=N(lambda:None);au=AU(lambda a,b:None);ab=AB(lambda p,n:n)
for n,cb in [('environment',env),('video_refresh',vid),('input_poll',nop),('input_state',input),('audio_sample',au),('audio_sample_batch',ab)]:
 f=getattr(core,'retro_set_'+n);f(cb)
core.retro_init()
rom=os.environ.get('ROM','v04.gba'); data=open(rom,'rb').read();buf=C.create_string_buffer(data)
core.retro_load_game.argtypes=[C.POINTER(G)]; core.retro_load_game.restype=C.c_bool
assert core.retro_load_game(C.byref(G(os.path.abspath(rom).encode(),C.cast(buf,p),len(data),None)))
core.retro_serialize_size.restype=C.c_size_t
core.retro_serialize.argtypes=[p,C.c_size_t];core.retro_serialize.restype=C.c_bool
core.retro_unserialize.argtypes=[p,C.c_size_t];core.retro_unserialize.restype=C.c_bool
core.retro_get_memory_data.argtypes=[C.c_uint];core.retro_get_memory_data.restype=p
core.retro_get_memory_size.argtypes=[C.c_uint];core.retro_get_memory_size.restype=C.c_size_t
sc=lambda name:os.environ.get(name)
if sc('LOADRAM'):
 d=open(sc('LOADRAM'),'rb').read();assert len(d)==core.retro_get_memory_size(0)
 C.memmove(core.retro_get_memory_data(0),d,len(d))
if sc('FROM'):
 b=open(sc('FROM'),'rb').read();assert core.retro_unserialize(C.create_string_buffer(b),len(b))
keys={'B':0,'S':3,'U':4,'D':5,'L':6,'R':7,'A':8}
def run(n,btn=''):
 global active
 active={keys[i] for i in btn}
 for _ in range(n):core.retro_run()
 active=set()
def coord():
 try:
  i=maps[0x3000000][0]; e=maps[0x2000000][0]
  a=C.c_uint32.from_address(i+0x2494).value
  if 0x2000000<=a<0x2040000:return struct.unpack('<hhBB',C.string_at(e+a-0x2000000,6))
 except KeyError:pass
 return None
dirs={'U':(0,-1),'D':(0,1),'L':(-1,0),'R':(1,0)}
def nav(goal,cells,allow_ledge=False):
 invalid=set(); goal=tuple(goal);cells=set(map(tuple,cells))
 while (o:=coord())[:2]!=goal:
  q=[o[:2]];prev={q[0]:None}
  for x,y in q:
   if goal in prev:break
   for c,(dx,dy) in dirs.items():
    v=x+dx,y+dy
    if v in cells and v not in prev and ((x,y),v) not in invalid:
     prev[v]=((x,y),c);q.append(v)
  assert goal in prev,(o,goal,sorted(invalid))
  seq=[]; v=goal
  while prev[v]:
   pos,c=prev[v];seq.append((pos,v,c));v=pos
  for pos,v,c in reversed(seq):
   for _ in range(2):
    run(5,c);run(19)
    if coord()[:2]!=pos:break
   if coord()[:2]==pos:
    invalid.add((pos,v));break
   if allow_ledge and coord()[2:]==o[2:] and coord()[:2]!=v:
    invalid.add((pos,v));break
   assert coord()==(*v,*o[2:]),(pos,v,coord())
 print('nav',coord(), 'blocked',len(invalid))
def picture():
 raw,w,h,pitch,ft=im
 mode={0:'BGR;15',1:'BGRX',2:'BGR;16'}[ft]
 return Image.frombytes('RGB',(w,h),raw,'raw',mode,pitch,1)
battle_positions=[(210,150),(151,157),(147,118),(231,124),(150,135),(158,150),(127,110),(137,120)]
def ready():
 a=picture()
 return sum(a.getpixel(q)==v for q,v in zip(battle_positions,[(255,250,255),(74,72,106),(255,250,255),(255,250,255),(255,250,255),(255,250,255),(172,170,189),(41,48,49)]))>=7
def tap_input(k,n):run(5,k);run(n)
def untilready(limit=22):
 run(4)
 for _ in range(limit):
  if ready():print('battle menu ready');return True
  tap_input('B',40)
 print('battle prompt not found');return False
def move(idx):
 if not untilready():return
 for btn in 'UL':tap_input(btn,12)
 tap_input('A',45)
 for btn in 'UL':tap_input(btn,12)
 if idx&1:tap_input('R',16)
 if idx&2:tap_input('D',16)
 tap_input('A',145);untilready()
for a in json.loads(sc('AUTO') or '[]'):
 if 'ready' in a:untilready(a['ready'])
 if 'move' in a:move(a['move'])
 if 'run' in a:run(a['run'],a.get('key',''))
 if 'tap' in a:run(5,a['tap']);run(a.get('wait',90))
 if 'repeat' in a:
  for _ in range(a['repeat']):run(5,a.get('key','A'));run(a.get('wait',22))
 if 'nav' in a:
  if im is None:run(1)
  try:nav(a['nav'],a['cells'],a.get('allow_ledge',False))
  except AssertionError as e:
   print('Stopped at unplanned event or terrain:',e)
   break
 if 'shot' in a:shot(a['shot']+'.png')
 if 'expect' in a:assert coord()==tuple(a['expect']),(coord(),a['expect'])
print('player',coord())
if sc('SAVE'):
 n=core.retro_serialize_size();x=C.create_string_buffer(n)
 assert core.retro_serialize(x,n);open(sc('SAVE'),'wb').write(x.raw)
if sc('SAVERAM'):open(sc('SAVERAM'),'wb').write(C.string_at(core.retro_get_memory_data(0),core.retro_get_memory_size(0)))
if sc('LAST'):shot(sc('LAST'))
core.retro_unload_game();core.retro_deinit()
