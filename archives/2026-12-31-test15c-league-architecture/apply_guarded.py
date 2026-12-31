"""Apply the supplied isolated Shrine supplemental chapter update to the user's exact Japanese source, without overwriting."""
from pathlib import Path
import hashlib,struct,zlib,zipfile,sys,json
HERE=Path(__file__).resolve().parent
M=json.loads((HERE/'patch-manifest.json').read_text())
def sha(x):return hashlib.sha256(x).hexdigest()
def crc(x):return zlib.crc32(x)&0xffffffff
def apply(source,patch):
 if len(source)!=M['source_size'] or hashlib.sha1(source).hexdigest()!=M['source_sha1'] or crc(source)!=int(M['source_crc32'],16):
  raise ValueError('Wrong source: only the original Japanese Procyon 2018-04-01 ROM is supported.')
 if sha(patch)!=M['patch_sha256'] or patch[:4]!=b'BPS1' or crc(patch[:-4])!=struct.unpack_from('<I',patch,len(patch)-4)[0]:
  raise ValueError('Patch checksum failed.')
 i=4
 def num():
  nonlocal i
  val=0;m=1
  while i<len(patch)-12:
   x=patch[i];i+=1;val+=(x&127)*m
   if x&128:return val
   m<<=7;val+=m
  raise ValueError('Truncated patch number')
 if num()!=len(source):raise ValueError('Bad source size')
 size=num();meta=num();i+=meta
 if size!=len(source):raise ValueError('Unexpected target size')
 result=bytearray();changed=[]
 while len(result)<size:
  code=num();count=(code>>2)+1;mode=code&3;pos=len(result)
  if pos+count>size:raise ValueError('Patch too long')
  if mode==0:result+=source[pos:pos+count]
  elif mode==1:
   if i+count>len(patch)-12:raise ValueError('Truncated patch data')
   declared=M['changes'][len(changed)]
   if (pos,count,sha(source[pos:pos+count]))!=(declared['offset'],declared['length'],declared['old_sha256']):
    raise ValueError('Original byte range failed validation')
   data=patch[i:i+count];i+=count
   if sha(data)!=declared['new_sha256']:raise ValueError('Replacement checksum failed')
   result+=data;changed.append(pos)
  else:raise ValueError('Unsupported BPS command in this test patch')
 if i!=len(patch)-12 or len(changed)!=len(M['changes']):raise ValueError('Unexpected patch commands')
 sc,tc,pc=struct.unpack_from('<III',patch,i)
 if sc!=crc(source) or tc!=crc(result) or sha(result)!=M['target_sha256']:
  raise ValueError('Target checksum failed. No file was written.')
 return bytes(result)
def main():
 default=Path.home()/'Downloads'/'procyon-2018-04-01.zip'
 sourcepath=Path(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1] else default
 if not sourcepath.is_file():raise ValueError('Source not found. Drag the original .zip or .gba onto Apply_League_Architecture.bat.')
 if sourcepath.suffix.lower()=='.zip':
  with zipfile.ZipFile(sourcepath) as z:
   name='procyon-2018-04-01.gba'
   if name not in z.namelist():raise ValueError('The ZIP does not contain the exact expected ROM member.')
   source=z.read(name)
 else:source=sourcepath.read_bytes()
 target=apply(source,(HERE/'Procyon_League_Architecture_Test_15c.bps').read_bytes())
 out=HERE/'Procyon_League_Architecture_Test_15c.gba'
 if out.exists():
  if sha(out.read_bytes())==M['target_sha256']:
   print('Verified existing test ROM, no overwrite:',out);return
  raise ValueError('Output already exists and differs. Rename it before creating another test copy.')
 with out.open('xb') as f:f.write(target)
 print('PASS: test ROM created:',out)
 print('Source and all existing saves unchanged. Use a copy of a supported test battery save only.')
if __name__=='__main__':
 try:main()
 except (OSError,ValueError,zipfile.BadZipFile,IndexError) as ex:print('ERROR:',ex);sys.exit(1)
