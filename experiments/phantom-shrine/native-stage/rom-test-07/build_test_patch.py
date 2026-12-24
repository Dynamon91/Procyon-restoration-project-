"""Experimental, supplemental campaign access to the recovered Shrine.
Uses proven original George + three-grunt completion, not a claimed recovered 2019 unlock.
No native story flags/variables written; no original campaign trainer changed.
"""
import pathlib as P,struct as S,hashlib,zlib,json,sys
s=P.Path(sys.argv[1]).read_bytes();p=P.Path(sys.argv[2]).read_bytes();out=P.Path(sys.argv[3]);out.mkdir(exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest();crc=lambda b:zlib.crc32(b)&0xffffffff
pk=lambda fmt,*v:S.pack('<'+fmt,*v);ptr=lambda a:a+0x8000000
assert hashlib.sha1(s).hexdigest()=="9245bb00cdea9b963910a3e1d4b9ae1a98c53921"
assert sha(p)=="1735b7671b18e91fb362ec5db225c1d4e532ef117fd6d0ce93c75b473e817781"
r=bytearray(p)
BANK=0xef0ef0; END=0xef2bf4
assert s[BANK:END]==p[BANK:END]==b'\xff'*(END-BANK)
assert not any(ptr(BANK)<=v<ptr(END) for v, in S.iter_unpack('<I',s))
assert not any(ptr(BANK)<=v<ptr(END) for v, in S.iter_unpack('<I',p))
cursor=BANK;symbols={}
def alloc(name,b):
 global cursor
 cursor=(cursor+3)&~3;a=cursor;cursor+=len(b)
 assert cursor<=END
 r[a:cursor]=b;symbols[name]={"offset":a,"length":len(b)};return ptr(a)
def go(a):return pk('BI',5,a)
def conditional(flag,dst):return pk('BHBBI',0x2b,flag,6,0,dst)
def gate(negative):
 # 1176 set by George, 1177 set by Route 612 sequence; state must be >=11.
 return conditional(0x1176,negative)+conditional(0x1177,negative)+pk('BHHBBI',0x21,0x4071,11,6,0,negative)
end=alloc('end',b'\x02')
old_obj=0x4fda70;objs=bytearray(s[old_obj:old_obj+11*24])
# Wrap original dialogue. Before the fully verified prerequisite, dispatch to exact original scripts.
for i,original,observed in [(8,0x37c4d3,0xef0c74),(9,0x37c4dc,0xef0c80)]:
 # manifest verifies observed script pointer addresses
 scr=alloc('conditional_guard_'+str(i+1),gate(ptr(original))+go(ptr(observed)))
 S.pack_into('<I',objs,i*24+16,scr)
op=alloc('original_futaai_objects_wrapped',objs)
# Native entrance warps retained behind both original blocking actors; remove the test shortcut slot.
warp=bytearray(s[0x4fdb78:0x4fdb78+8*8])
warp[4*8:6*8]=pk('hhBBBB',10,6,0,0,59,1)+pk('hhBBBB',11,6,0,0,59,1)
wp=alloc('native_door_warps',warp)
e=bytearray(s[0x4fdc98:0x4fdc98+20]);S.pack_into('<II',e,4,op,wp)
ep=alloc('futaai_event_header',e);S.pack_into('<I',r,0x314850+4,ep)
# Load-time native map script retains exact Fly visit command, then updates both
# original objects only after the supplemental gate predicate. Template and runtime
# coordinates are synchronized without adding flag IDs or changing original story state.
assert s[0x174450:0x174454]==bytes.fromhex('d0970802')
move=b''
for local,x,y,m in [(9,9,7,7),(10,14,8,9)]:
 move+=pk('BHHH',0x63,local,x,y)+pk('BHB',0x65,local,m)+pk('BHHH',0x57,local,x,y)
ms=alloc('conditional_futaai_transition',bytes.fromhex('d09708')+gate(end)+move+b'\x02')
mt=alloc('transition_script_header',pk('BI',3,ms)+b'\x00')
S.pack_into('<I',r,0x314850+8,mt)
# Original starter-house downstairs exit. Test helper actor and warp removed above.
assert p[0x316864:0x31686c]==bytes.fromhex('0700080003080e03')
r[0x316864:0x31686c]=s[0x316864:0x31686c]
# Ensure all observed text pointers resolve to Test06 scripts.
assert p[0xef0c74:0xef0c76]==bytes.fromhex('0f00') and p[0xef0c80:0xef0c82]==bytes.fromhex('0f00')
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
meta=b'Isolated Phantom Shrine Test 07; supplemental gate from native George and Route 612 completion, no recovered 2019 unlock claim.'
patch=bytearray(b'BPS1'+num(len(s))+num(len(r))+num(len(meta))+meta);pos=0;changes=[]
for a,b in edits:
 if a>pos:patch+=num((a-pos-1)<<2)
 patch+=num(((b-a-1)<<2)|1)+r[a:b];pos=b
 changes.append(dict(offset=a,length=b-a,old_sha256=sha(s[a:b]),new_sha256=sha(r[a:b])))
if pos<len(r):patch+=num((len(r)-pos-1)<<2)
patch+=pk('II',crc(s),crc(r));patch+=pk('I',crc(patch))
manifest=dict(source_size=len(s),source_sha1=hashlib.sha1(s).hexdigest(),source_crc32=f'{crc(s):08X}',target_sha256=sha(r),target_crc32=f'{crc(r):08X}',patch_sha256=sha(patch),parent_test06_sha256=sha(p),symbols=symbols,changes=changes,gate={"required_flags":["0x1176","0x1177"],"story_var":"0x4071","minimum":11,"supplemental":True},verification={})
for f,b in [('Procyon_Phantom_Shrine_Test_07.bps',patch),('patch-manifest.json',json.dumps(manifest,indent=2).encode()),('Test_07.private.gba',r)]:
 path=out/f
 if path.exists():assert path.read_bytes()==b,'Refuse to replace differing output'
 else:path.write_bytes(b)
print('target',sha(r),'CRC',hex(crc(r)),'patch',len(patch),'allocated',cursor-BANK)
