from mapdata import *
import re,hashlib
a=Path('verified.gba').read_bytes();j=Path('original.gba').read_bytes();v=Path('v04.gba').read_bytes()
assert hashlib.sha1(v).hexdigest()=='2583993ecb67255df6aecb19763d7fd16d149bb6'
b=bytearray(v); next_free=0x1d28600
H=lambda x:s.pack('<H',x); W=lambda x:s.pack('<I',x); P=lambda x:W(0x8000000+x)
def write(at,content):b[at:at+len(content)]=content
def put(raw,align=4):
 global next_free
 x=(next_free+align-1)//align*align
 assert b[x:x+len(raw)]==b'\xff'*len(raw)
 write(x,raw);next_free=x+len(raw)
 return x
ch={x:int(v,16) for x,v in re.findall(r"^'([^'\n])'\s*=\s*([0-9A-F]{2})\s*(?:@.*)?$",Path("base-src/charmap.txt").read_text(),re.M)}
ch.update({"'":0xb4,'\n':0xfe,'\f':0xfb})
def txt(st):return put(bytes(ch[x] for x in st)+b'\xff',1)
lock=b'\x6a\x5a'; done=b'\x6c\x02'
def msg(st,kind=4):return b'\x0f\x00'+P(txt(st))+bytes([9,kind])
def tell(st):return put(lock+msg(st)+done)
def jump(target):return b'\x05'+P(target)
def yes(target):return b'\x06\x01'+P(target)
def warp(g,n,x,y):return bytes([0x39,g,n,255])+H(x)+H(y)+b'\x27\x02'
def link(g,n,x,y):return put(warp(g,n,x,y))
def ask(st,go,no):return put(lock+msg(st,5)+b'\x21\x0d\x80\x01\x00'+yes(go)+msg(no)+done)
def npc(i,gr,x,y,script):return s.pack('<BBBBHHBBBBHHIHH',i,gr,1,0,x,y,3,8,0x11,0,0,0,0x8000000+script,0,0)
def bg(x,y,st):return s.pack('<HHBBBBI',x,y,0,0,0,0,0x8000000+put(msg(st,3)+b'\x02'))
def layer(g,n,npcs,signs):
 z=info(b,g,n);f=info(j,g,n,True);assert f[5:7]==z[5:7] and f[-1]==z[-1]
 assert b[z[2]:z[2]+4]==bytes(4) and z[4]<0 and b[z[3]]==0
 ev=put(bytes([len(npcs),0,0,len(signs)])+P(put(b''.join(npcs)))+W(0)+W(0)+(P(put(b''.join(signs))) if signs else W(0)))
 write(z[0]+4,P(ev))
 return z
checkflag=lambda n:b'\x2b'+H(n)
setflag=lambda n:b'\x29'+H(n)

# Native Victory Road section names and terrain; no new metatiles.
gid1,n1,gid2,n2=35,62,36,55
lobby=link(47,0,7,15); cave1=link(gid1,n1,12,4); cave1east=link(gid1,n1,30,8); cave2=link(gid2,n2,25,26)
gate=ask("A trail into Victory Road is open.\nThe League is still closed.\fWant to join the cave survey?",cave1,"I'll be right here.")
room=info(b,13,0);os=ptr(b,room[2]+4)
assert b[os+48+4:os+48+8]==H(7)+H(14)
write(os+48+16,P(gate))
out=ask("Head back to the Rokusho reception?",lobby,"The survey trail stays open.")
onward=ask("We've marked a dry trail through\nthe lower cavern.\fReady to take the survey lift?",cave2,"Watch your step near the water.")
back=ask("Take the lift back to the upper cave?",cave1east,"I'll wait by the lift.")
quit2=ask("Want a lift straight to reception?",lobby,"The lift will be here.")

# The bird and its species art/stats are inherited. Its gift event is fan-made.
GIFT=0x11e1
assert all(a[0x321000:0x400000].count(bytes([c])+H(GIFT))==0 for c in [0x29,0x2a,0x2b])
seen=tell("How's Borutefu doing?\nCome back whenever you like.")
full=tell("Your party and boxes are full.\nBorutefu can wait here.")
give=put(lock+bytes.fromhex('23 f5 1b 23 0a 00 06')+s.pack('<HHI',1677,42,0)+b'\x21\x0d\x80\x02\x00'+yes(full)+setflag(GIFT)+b'\x31\x6f\x01'+msg("Borutefu joined you!\nLook after its wings.")+done)
bird=ask("This Borutefu has recovered.\nIt wants to fly with you.\fWill you take it along?",give,"I'll look after it here.")
rescue=put(checkflag(GIFT)+yes(seen)+jump(bird))
layer(1,n1,[npc(1,0x14,12,3,out),npc(2,0x14,30,7,onward)],
 [bg(11,3,"VICTORY ROAD\nUpper cave survey trail.")])
layer(2,n2,[npc(1,0x14,25,25,back),npc(2,0x0d,22,96,rescue),npc(3,0x14,21,97,quit2)],
 [bg(21,96,"End of the surveyed trail.")])
Path('Procyon-Victory-v05.gba').write_bytes(b)
print('data end',hex(next_free),'crc',hex(zlib.crc32(b)), 'old+cumulative maps unchanged apart from hooks')
