"""Reinstate the exact Japanese Procyon Hisoku trade in the cumulative English restoration."""
from mapdata import *
import hashlib,re
base=Path('strawick/test.gba').read_bytes()
jp=Path('original.gba').read_bytes()
assert hashlib.sha1(base).hexdigest()=='698109d0729407c777553b928e6b8bd54e759f41'
assert hashlib.sha1(jp).hexdigest()=='9245bb00cdea9b963910a3e1d4b9ae1a98c53921'
b=bytearray(base)
cursor=0x1d30000
H=lambda x:s.pack('<H',x)
P=lambda x:s.pack('<I',x+0x8000000)
def put(raw):
 global cursor
 start=(cursor+3)&~3
 assert b[start:start+len(raw)]==b'\xff'*len(raw)
 b[start:start+len(raw)]=raw
 cursor=start+len(raw)
 return start
ch={x:int(v,16) for x,v in re.findall(r"^'([^'\n])'\s*=\s*([0-9A-F]{2})\s*(?:@.*)?$",Path("base-src/charmap.txt").read_text().split('@ Hiragana')[0],re.M)}
ch.update({' ':0,'\n':0xfe,'\f':0xfb,"'":0xb4})
def encode(st):return bytes(ch[x] for x in st)+b'\xff'
def msg(st,k=4):return b'\x0f\x00'+P(put(encode(st)))+bytes([9,k])
def setvar(v,n):return b'\x16'+H(v)+H(n)
def copy(v,n):return b'\x19'+H(v)+H(n)
def eq(v,n):return b'\x21'+H(v)+H(n)
def cond(n,target):return bytes([6,n])+P(target)
def call(target):return b'\x04'+P(target)
done=b'\x6c\x02';lock=b'\x6a\x5a'
PERAME,DORFIN,ORAN=1642,1800,520
for j,e,n in [(77,PERAME,'Perame'),(336,DORFIN,'Dorfin')]:
 o=0xab2a8c+e*264
 assert base[o:o+6]==jp[0x21118c+j*28:0x21118c+j*28+6]
 assert base[o+44:o+44+len(encode(n))]==encode(n)
q=ptr(base,0xa97ea4+(ORAN-139)*48)
assert base[q:q+len(encode('Oran Berry'))]==encode('Oran Berry')
FLAG=0x1217; NATIVE_FLAG=0x274
assert all(bytes([c])+H(FLAG) not in base[0x1d28000:0x1d30000] for c in [0x29,0x2a,0x2b])
old=0x1d2a100;idx=16
table0=base[old:old+idx*60]
assert s.unpack_from('<H',table0,14*60+14)[0]==1666
assert s.unpack_from('<H',table0,15*60+14)[0]==1794
rec=jp[0x22d2f8+6*60:0x22d2f8+7*60]
assert rec[:6]==bytes.fromhex('292e292effff')
assert rec[12:14]==H(336) and rec[56:58]==H(77) and rec[40:42]==H(139)
assert rec[43:47]==bytes.fromhex('19281006')
new=bytearray(60)
new[:len(encode('Runrun'))]=encode('Runrun')
new[14:16]=H(DORFIN)
new[16:23]=rec[14:21]
new[24:42]=rec[24:42]
new[40:42]=H(ORAN)
new[42]=0xff
new[43:43+len(encode('Noritaka'))]=encode('Noritaka')
new[54:56]=rec[54:56]
new[56:58]=H(PERAME)
table=put(table0+new)
for p in (0x248a48,0x24fc3c,0x254bb0,0x254ec8):
 assert b[p:p+4]==P(old)
 b[p:p+4]=P(table)
repeat=put(msg("How's Runrun doing?\nTake good care of Dorfin.")+done)
cancel=put(msg("No problem. The offer still stands.")+done)
wrong=put(msg("That's not a Perame.\nI'd like to trade for a Perame.")+done)
action=put(lock+b'\x2b'+H(FLAG)+cond(1,repeat)
 +msg("I'll trade my Dorfin for a Perame.\nInterested?",5)
 +eq(0x800d,0)+cond(1,cancel)
 +call(0x3b1c12)+eq(0x8004,6)+cond(4,cancel)
 +call(0x3b1c1e)+eq(0x800d,PERAME)+cond(5,wrong)
 +copy(0x8004,0x800a)+setvar(0x8005,idx)
 +b'\x25\xfe\x00\x25\xff\x00\x27'+lock
 +b'\x29'+H(FLAG)+b'\x29'+H(NATIVE_FLAG)
 +msg("Thanks! I'll take good care of Perame.")+done)
z=info(b,11,8)
assert info(jp,11,8,True)[-1]==z[-1]
ev=bytearray(b[z[2]:z[2]+20])
o=ptr(b,z[2]+4); obs=bytearray(b[o:o+24*ev[0]])
assert ev[0]==1 and s.unpack_from('<HH',obs,4)==(7,4) and obs[16:20]==P(0x3ac7a0)
obs[16:20]=P(action);ev[4:8]=P(put(obs)); b[z[0]+4:z[0]+8]=P(put(ev))
assert info(b,11,8)[-1]==z[-1]
Path('hisokutrade/test.gba').write_bytes(b)
print('target CRC32',f'{zlib.crc32(b):08X}','SHA1',hashlib.sha1(b).hexdigest(),'custom data ends',hex(cursor))
