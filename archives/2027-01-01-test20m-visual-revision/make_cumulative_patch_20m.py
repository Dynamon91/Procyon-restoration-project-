"""Generate a guarded cumulative BPS from pristine Japanese Procyon, using SourceRead and TargetRead only."""
import sys,hashlib,zlib,struct,json
from pathlib import Path
src=Path(sys.argv[1]).read_bytes();dst=Path(sys.argv[2]).read_bytes();out=Path(sys.argv[3])
sha=lambda b:hashlib.sha256(b).hexdigest();crc=lambda b:zlib.crc32(b)&0xffffffff
assert hashlib.sha1(src).hexdigest()=='9245bb00cdea9b963910a3e1d4b9ae1a98c53921' and len(src)==len(dst)==33554432
def num(n):
 b=bytearray()
 while True:
  v=n&127;n>>=7
  if not n:b.append(v|128);return bytes(b)
  b.append(v);n-=1
edits=[];start=None;last=None
for i,(a,b) in enumerate(zip(src,dst)):
 if a!=b:
  if start is None:start=i
  elif i-last>64:edits.append((start,last+1));start=i
  last=i
if start is not None:edits.append((start,last+1))
patch=bytearray(b'BPS1'+num(len(src))+num(len(dst))+num(0));pos=0;changes=[]
for lo,hi in edits:
 if lo>pos:patch+=num((lo-pos-1)*4)
 patch+=num((hi-lo-1)*4+1)+dst[lo:hi];pos=hi
 changes.append(dict(offset=lo,length=hi-lo,old_sha256=sha(src[lo:hi]),new_sha256=sha(dst[lo:hi])))
if pos<len(dst):patch+=num((len(dst)-pos-1)*4)
patch+=struct.pack('<II',crc(src),crc(dst));patch+=struct.pack('<I',crc(patch))
(out/'Procyon_Test20_Visual_Revision.bps').write_bytes(patch)
m=dict(source_size=len(src),source_sha1=hashlib.sha1(src).hexdigest(),source_crc32=f'{crc(src):08X}',target_sha256=sha(dst),target_crc32=f'{crc(dst):08X}',patch_sha256=sha(patch),changes=changes)
(out/'patch-manifest.json').write_text(json.dumps(m,indent=2))
print('target',sha(dst),'patch',sha(patch),'bytes',len(patch))
