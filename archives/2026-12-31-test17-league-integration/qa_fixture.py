"""Private isolated engine QA, never a campaign patch. Each fixture enters only one room.
No stats/moves/items/difficulty edits, no save or RAM mutation, no fixtures delivered."""
import struct,json,sys
from pathlib import Path
p=Path('test17/Test_17.private.gba').read_bytes();m=json.load(open('test17/patch-manifest.json'));r=bytearray(p)
u=lambda a:struct.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
pk=lambda fmt,*v:struct.pack('<'+fmt,*v)
tid=int(sys.argv[1]);n={410:75,411:76,412:77,413:78,438:79}[tid]
bank=0x17ad400;assert p[bank:bank+256]==b'\xff'*256
lh=po(po(0x316758+13*4));le=po(lh+4);bg=po(le+16)
h=po(po(0x316758+4)+n*4);e=po(h+4);o=po(e+4);x,y=struct.unpack_from('<hh',p,po(e+8))
# Enter at actual native lower door landing; this is only an isolated test fixture.
w=b'\x69\x39'+bytes([1,n,0xff])+pk('HH',x,y)+b'\x02';r[bank:bank+len(w)]=w;struct.pack_into('<I',r,bg+3*12+8,bank+0x8000000)
sym=m['symbols'];intro=sym['room'+str(n)+'_intro']['offset']+0x8000000;loss=sym['room'+str(n)+'_loss']['offset']+0x8000000
b=b'\x6a\x5a\x5c\x00'+pk('HHII',tid,0,intro,loss)+b'\x6c\x02';r[bank+32:bank+32+len(b)]=b;struct.pack_into('<I',r,o+16,bank+32+0x8000000)
Path(f'test17/qa_{tid}.private.gba').write_bytes(r)
print('QA fixture',tid,n,'native landing',x,y,'trainer',struct.unpack_from('<hh',p,o+4))
