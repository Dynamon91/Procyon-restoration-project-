# Extends the exact published v0.5. Uses its script-building primitives.
from mapdata import *
import hashlib
src=Path('build_victory.py').read_text()
exec(src.split('# Native Victory Road')[0])
base=Path('Procyon-Victory-v05.gba').read_bytes()
assert hashlib.sha1(base).hexdigest()=='799976a749adee9993b7dbd94712aa28e54dc0c2'
b=bytearray(base);next_free=0x1d28c00
marks=[0x11e2,0x11e3,0x11e4,0x11e5]
for f in marks:
 for c in (0x29,0x2a,0x2b):
  assert bytes([c])+H(f) not in a[0x321000:0x400000]

def add_obj(g,n,character):
 z=info(b,g,n);e=bytearray(b[z[2]:z[2]+20]);old=ptr(b,z[2]+4);assert 0<e[0]<254
 assert all(b[old+24*i]!=character[0] for i in range(e[0]))
 npcs=b[old:old+24*e[0]]+character
 e[0]+=1
 s.pack_into('<I',e,4,0x8000000+put(npcs))
 write(z[0]+4,P(put(e)))

def install(n,npcs,signs):
 e=info(b,1,n);p=info(j,1,n,True)
 assert (e[5],e[6],e[-1])==(p[5],p[6],p[-1])
 assert b[e[2]:e[2]+4]==bytes(4) and e[4]<0
 # Keep original load script entry, region, wild encounter headers and terrain.
 # Despite some dormant Japanese tile actions, their full controller sequence
 # was not recovered. The new survey actions are separate from that system.
 ev=bytes([len(npcs),0,0,len(signs)])+P(put(b''.join(npcs)))+W(0)+W(0)+P(put(b''.join(signs)))
 write(e[0]+4,P(put(ev)))
 assert info(b,1,n)[-1]==p[-1]

def floor(n,x,y):
 z=info(b,1,n);v=z[-1][y*z[5]+x]
 assert v>>12==3 and not v&0xc00, (n,x,y,hex(v))
def survey_npc(n,i,t,x,y,p):
 floor(n,x,y);return npc(i,t,x,y,p)
def go(n,x,y):floor(n,x,y);return link(35,n,x,y)
def take(st,dst):return ask(st,dst,"I'll keep the lift here.")
lobby=link(47,0,7,15)
home=go(62,14,6)
northwest=go(39,7,16)
junction=go(40,11,12)
eastbank=go(40,29,16)
overlook=go(41,6,13)

none=tell("The ridge survey hasn't started.\nThe other guide can take you in.")
p1=tell("Northwest marker recorded.\nThree markers are still out there.")
p2=tell("Two markers recorded.\nThe east bank is next.")
p3=tell("Three markers recorded.\nOnly the overlook remains.")
complete=tell("All four markers are recorded.\nThe Victory Road survey is complete.\fLeague registration is still closed.")
def if_mark(flag,yes_dest,no_dest):
 return put(checkflag(flag)+yes(yes_dest)+jump(no_dest))
progress=if_mark(marks[0],if_mark(marks[1],if_mark(marks[2],if_mark(marks[3],complete,p3),p2),p1),none)
add_obj(13,0,npc(7,0x10,10,14,progress))

entry=take("The ridge trail is ready. Four\nmarkers need checking.\fTake the lift to the northwest cave?",northwest)
add_obj(1,62,survey_npc(62,3,0x14,14,5,entry))
ret=take("Take the lift back to the upper cave?",home)
west_ret=take("Take the lift back to the northwest\ncave?",northwest)
junction_ret=take("Take the lift back to the west bank?",junction)
bank_ret=take("Take the lift back to the east bank?",eastbank)
finish=take("All four markers are on the record.\nReturn to Rokusho reception?",lobby)

def marker(flag,how,after):
 first=put(lock+setflag(flag)+msg(how)+done)
 return if_mark(flag,after,first)
m1=marker(marks[0],"Northwest marker logged.\nTalk to me again to head east.",take("Ride to the west bank?",junction))
m2=marker(marks[1],"West Bank marker logged.\nTalk to me again to cross the gap.",take("Ride across to the east bank?",eastbank))
m3=marker(marks[2],"East Bank marker logged.\nTalk to me again to reach the ridge.",take("Ride up to the overlook?",overlook))
m4=marker(marks[3],"Overlook marker logged.\nThe ridge survey is complete.\fTalk to me again for a lift back.",finish)
install(39,[survey_npc(39,1,0x14,7,15,ret),survey_npc(39,2,0x10,12,14,m1)],[bg(11,14,"Northwest survey marker.")])
install(40,[survey_npc(40,1,0x14,11,11,west_ret),survey_npc(40,2,0x10,13,11,m2),
            survey_npc(40,3,0x14,30,15,junction_ret),survey_npc(40,4,0x10,33,16,m3)],
        [bg(12,10,"West Bank survey marker."),bg(34,16,"East Bank survey marker.")])
install(41,[survey_npc(41,1,0x14,6,12,bank_ret),survey_npc(41,2,0x10,10,12,m4)],
        [bg(11,12,"Overlook survey marker.")])
# Independent no-layout change check across all five published cave maps.
for g,n in [(1,39),(1,40),(1,41),(1,62),(2,55)]:
 o=info(base,g,n);z=info(b,g,n);assert (o[5:7],o[-1])==(z[5:7],z[-1])
Path('Procyon-Victory-Survey-v06.gba').write_bytes(b)
print('data end',hex(next_free),'crc',hex(zlib.crc32(b)),hashlib.sha1(b).hexdigest())
