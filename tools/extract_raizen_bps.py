import ctypes as C,sys
from pathlib import Path
from ctypes.util import find_library
a=C.CDLL(find_library('archive'));p=C.c_void_p
def fn(n,restype,*argtypes):
 f=getattr(a,'archive_'+n);f.restype=restype;f.argtypes=argtypes;return f
x=fn('read_new',p)();fn('read_support_filter_all',C.c_int,p)(x);fn('read_support_format_all',C.c_int,p)(x)
assert fn('read_open_filename',C.c_int,p,C.c_char_p,C.c_size_t)(x,sys.argv[1].encode(),65536)==0
next=fn('read_next_header',C.c_int,p,C.POINTER(p))
read=fn('read_data',C.c_ssize_t,p,p,C.c_size_t)
name=fn('entry_pathname',C.c_char_p,p)
e=p()
while next(x,C.byref(e))==0:
 n=name(e).decode();print(n)
 if n.lower().endswith('.bps'):
  buf=C.create_string_buffer(1<<20);f=open('translation.bps','wb')
  while (m:=read(x,buf,len(buf)))>0:f.write(buf.raw[:m])
  assert m==0;f.close()
