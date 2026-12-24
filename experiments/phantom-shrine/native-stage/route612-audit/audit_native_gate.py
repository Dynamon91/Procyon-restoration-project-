"""Read-only native Route 612 story gate audit. Requires user's own exact April 2018 ROM."""
import hashlib, struct, sys, json
from pathlib import Path
rom=Path(sys.argv[1]).read_bytes()
assert hashlib.sha1(rom).hexdigest()=="9245bb00cdea9b963910a3e1d4b9ae1a98c53921", "Wrong original ROM"
u32=lambda a:struct.unpack_from("<I",rom,a)[0]
p=lambda a:u32(a)-0x08000000
def hdr(g,n):return p(p(0x316758+g*4)+n*4)
def coords(g,n):
    h=hdr(g,n);e=p(h+4)
    return [{"xy":list(struct.unpack_from("<hh",rom,p(e+12)+i*16)),"variable":hex(struct.unpack_from("<H",rom,p(e+12)+i*16+6)[0]),"value":struct.unpack_from("<H",rom,p(e+12)+i*16+8)[0],"script":hex(p(p(e+12)+i*16+12))} for i in range(rom[e+2])]
route=coords(3,31);city=coords(3,8)
assert route[:2]==[{"xy":[15,9],"variable":"0x4071","value":10,"script":"0x37c268"},{"xy":[15,10],"variable":"0x4071","value":10,"script":"0x37c2b9"}]
assert all(a["variable"]=="0x4071" and a["value"]==9 for a in city[:4])
assert rom[0x37bc7d:0x37bc82]==bytes.fromhex("1671400a00")
assert rom[0x37cb30:0x37cb41]==bytes.fromhex("530800530900530a002977111671400b00")
assert rom[0x37c312:0x37c316]==bytes.fromhex("5c032c00")
assert rom[0x37c354:0x37c358]==bytes.fromhex("5c030201")
assert rom[0x37c38f:0x37c393]==bytes.fromhex("5c03df00")
# Original two Futaai door blockers remain unconditional (flag 0).
e=p(hdr(3,14)+4);objs=p(e+4)
assert [(struct.unpack_from("<hh",rom,objs+i*24+4),struct.unpack_from("<H",rom,objs+i*24+20)[0],p(objs+i*24+16)) for i in [8,9]]==[((10,7),0,0x37c4d3),((11,7),0,0x37c4dc)]
print(json.dumps({"route612":route[:2],"ryokuou":city[:4],"route_trainers":[44,258,223],"native_end":{"flag_set":"0x1177","var":"0x4071","value":11},"original_shrine_door":"unconditional blockers; no confirmed original unlock"},indent=2))
