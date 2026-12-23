import ctypes as C,sys,pathlib,os,numpy as np,struct,json
from PIL import Image
P=pathlib.Path('.')
lib=C.CDLL(str((P/'build/mgba_libretro.so').resolve()))
ENV=C.CFUNCTYPE(C.c_bool,C.c_uint,C.c_void_p)
VIDEO=C.CFUNCTYPE(None,C.c_void_p,C.c_uint,C.c_uint,C.c_size_t)
AUDIO=C.CFUNCTYPE(None,C.c_int16,C.c_int16)
BATCH=C.CFUNCTYPE(C.c_size_t,C.POINTER(C.c_int16),C.c_size_t)
POLL=C.CFUNCTYPE(None)
INPUT=C.CFUNCTYPE(C.c_int16,C.c_uint,C.c_uint,C.c_uint,C.c_uint)
class Desc(C.Structure):
 _fields_=[('flags',C.c_uint64),('ptr',C.c_void_p),('offset',C.c_size_t),('start',C.c_size_t),('select',C.c_size_t),('disconnect',C.c_size_t),('len',C.c_size_t),('addrspace',C.c_char_p)]
class MMap(C.Structure):
 _fields_=[('descriptors',C.POINTER(Desc)),('num_descriptors',C.c_uint)]
class Game(C.Structure):
 _fields_=[('path',C.c_char_p),('data',C.c_void_p),('size',C.c_size_t),('meta',C.c_char_p)]
fmt=2;frame=None;keys=set();memory={}
@ENV
def env(cmd,data):
 global fmt
 cmd=cmd&0xffff
 if cmd==10:fmt=C.cast(data,C.POINTER(C.c_int))[0];return True
 if cmd==3:C.cast(data,C.POINTER(C.c_bool))[0]=True;return True
 if cmd==17:C.cast(data,C.POINTER(C.c_bool))[0]=False;return True
 if cmd==36:
  mm=C.cast(data,C.POINTER(MMap))[0]
  for i in range(mm.num_descriptors):
   d=mm.descriptors[i]
   if d.ptr:memory[d.start]=(d.ptr+d.offset,d.len)
  return True
 return False
@VIDEO
def video(data,w,h,pitch):
 global frame
 if not data:return
 raw=C.string_at(data,pitch*h)
 if fmt==2:
  a=np.frombuffer(raw,dtype='<u2').reshape(h,pitch//2)[:,:w]
  frame=np.stack([((a>>11)&31)*255//31,((a>>5)&63)*255//63,(a&31)*255//31],2).astype(np.uint8)
 elif fmt==1:
  a=np.frombuffer(raw,dtype='<u4').reshape(h,pitch//4)[:,:w]
  frame=np.stack([(a>>16)&255,(a>>8)&255,a&255],2).astype(np.uint8)
 else:
  a=np.frombuffer(raw,dtype='<u2').reshape(h,pitch//2)[:,:w]
  frame=np.stack([((a>>10)&31)*255//31,((a>>5)&31)*255//31,(a&31)*255//31],2).astype(np.uint8)
@AUDIO
def audio(a,b):pass
@BATCH
def batch(a,n):return n
@POLL
def poll():pass
@INPUT
def inp(p,d,index,id):return 1 if id in keys else 0
for name,cb in [('environment',env),('video_refresh',video),('audio_sample',audio),('audio_sample_batch',batch),('input_poll',poll),('input_state',inp)]:
 f=getattr(lib,'retro_set_'+name);f.argtypes=[type(cb)];f(cb)
lib.retro_load_game.argtypes=[C.POINTER(Game)];lib.retro_load_game.restype=C.c_bool
lib.retro_serialize_size.restype=C.c_size_t
lib.retro_serialize.argtypes=[C.c_void_p,C.c_size_t];lib.retro_serialize.restype=C.c_bool
lib.retro_unserialize.argtypes=[C.c_void_p,C.c_size_t];lib.retro_unserialize.restype=C.c_bool
lib.retro_get_memory_data.argtypes=[C.c_uint];lib.retro_get_memory_data.restype=C.c_void_p
lib.retro_get_memory_size.argtypes=[C.c_uint];lib.retro_get_memory_size.restype=C.c_size_t
lib.retro_init()
rom=P/os.environ.get('TEST_ROM','Test_01.private.gba');data=rom.read_bytes();buf=C.create_string_buffer(data)
game=Game(str(rom.resolve()).encode(),C.cast(buf,C.c_void_p),len(data),None)
assert lib.retro_load_game(C.byref(game))
names={'B':0,'SEL':2,'START':3,'U':4,'D':5,'L':6,'R':7,'A':8,'RT':9,'LT':10}
def run(n,button=''):
 global keys
 keys={names[k] for k in button.split('+') if k}
 for _ in range(n):lib.retro_run()
def state(path):
 n=lib.retro_serialize_size();b=C.create_string_buffer(n);assert lib.retro_serialize(b,n);pathlib.Path(path).write_bytes(b.raw)
def load(path):
 b=pathlib.Path(path).read_bytes();c=C.create_string_buffer(b);assert lib.retro_unserialize(c,len(b))
def screenshot(path):
 assert frame is not None
 Image.fromarray(frame).save(path)
def dump():
 for base in [0x02000000,0x03000000]:
  if base in memory:
   ptr,len_=memory[base];pathlib.Path(f'ram-{base:08x}.bin').write_bytes(C.string_at(ptr,len_))
# command form: in=state, N:button, N, out=state, png=file
for arg in sys.argv[1:]:
 if arg.startswith('in='):load(arg[3:])
 elif arg.startswith('out='):state(arg[4:])
 elif arg.startswith('png='):screenshot(arg[4:])
 elif arg=='dump':dump()
 elif arg.startswith('battery='):
  n=lib.retro_get_memory_size(0);assert n>0
  pathlib.Path(arg[8:]).write_bytes(C.string_at(lib.retro_get_memory_data(0),n));print('battery bytes',n)
 elif arg.startswith('importbattery='):
  b=pathlib.Path(arg[14:]).read_bytes();n=lib.retro_get_memory_size(0);assert len(b)<=n and len(b)>0
  C.memmove(lib.retro_get_memory_data(0),b,len(b));print('imported battery bytes',len(b))
 elif ':' in arg:
  n,k=arg.split(':');run(int(n),k)
 else:run(int(arg))
lib.retro_unload_game();lib.retro_deinit()
