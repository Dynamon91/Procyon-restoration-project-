from mapdata import *
import hashlib
def identity(path,content,sha):
 got=hashlib.sha1(content).hexdigest()
 assert got==sha,(path,got)
 print(path,got,f'CRC {zlib.crc32(content):08X}')
p=Path('base-src/pokefirered.gba').read_bytes()
identity('FireRed Rev0',p,'41cb23d8dccc8ebd7c649cd8fbb58eeace6e2fdc')
identity('April Procyon original',Path('original.gba').read_bytes(),'9245bb00cdea9b963910a3e1d4b9ae1a98c53921')
en=unpack(Path('translation.bps').read_bytes(),p)
identity('Raizen English',en,'c2d5197fd798acac68d221091cb53aa90955ad3c')
v=unpack(Path('Procyon-Victory-Road-Ridge-Survey-v0.6.bps').read_bytes(),en)
identity('Ridge Survey v0.6',v,'fe1afcfcf4f4153c4c4ba0b9329f71e6e11b3293')
for name, data in [('verified.gba',en),('verified-v06-bps.gba',v)]:
 Path(name).write_bytes(data)
