"""Private cumulative Test16, concept-based League architecture.
Uses only user-provided exact source+Test12 and supplied reference crops.
Never edits originals. Source and existing records are preserved."""
from pathlib import Path
import struct as S,sys,zlib,hashlib,json,csv,collections
from PIL import Image
s=Path(sys.argv[1]).read_bytes();p=Path(sys.argv[2]).read_bytes();out=Path(sys.argv[3]).resolve()
sha=lambda b:hashlib.sha256(b).hexdigest();crc=lambda b:zlib.crc32(b)&0xffffffff
pk=lambda fmt,*v:S.pack('<'+fmt,*v);ptr=lambda a:a+0x8000000
u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000
assert hashlib.sha1(s).hexdigest()=='9245bb00cdea9b963910a3e1d4b9ae1a98c53921'
assert sha(p)=='bbcc4db8a0da978bfde3d7970ccd972c19471004f78c29c3e8d5a30f47c3205a'
r=bytearray(p);banks=[(0x1b9999c,0x1ba57b4),(0x17a6000,0x17b0998)];BANK,END=banks[0];cursor=BANK;symbols={};bi=0
for lo,hi in banks:
 assert s[lo:hi]==p[lo:hi]==b'\xff'*(hi-lo)
assert not any(any(ptr(lo)<=v<ptr(hi) for lo,hi in banks) for v, in S.iter_unpack('<I',p))
def alloc(name,b):
 global cursor,bi,BANK,END
 cursor=(cursor+3)&~3
 if cursor+len(b)>END:
  bi+=1;BANK,END=banks[bi];cursor=BANK
 a=cursor;cursor+=len(b);assert cursor<=END
 r[a:cursor]=b;symbols[name]={'offset':a,'length':len(b)};return ptr(a)
def patchptr(a,t):S.pack_into('<I',r,a,t)
def ptrat(b,o,v):S.pack_into('<I',b,o,v)
kana='あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをんぁぃぅぇぉゃゅょがぎぐげござじずぜぞだぢづでどばびぶべぼぱぴぷぺぽっ'
kata='アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲンァィゥェォャュョガギグゲゴザジズゼゾダヂヅデドバビブベボパピプペポッ'
chars={c:i+1 for i,c in enumerate(kana)};chars.update({c:i+0x51 for i,c in enumerate(kata)});chars.update({' ':0,'　':0,'!':0xab,'?':0xac,'。':0xad,'…':0xb0,'\n':0xfe,'\r':0xfa,'\f':0xfb,'ー':0xae});chars.update({str(i):0xa1+i for i in range(10)})
def enc(t):return bytes(chars[c]for c in t)+b'\xff'
def txt(name,t):return alloc(name,enc(t))
def msg(t,mode=4):return b'\x0f\x00'+pk('I',t)+bytes([9,mode])
def chk(f,t,cond=0):return b'\x2b'+pk('H',f)+bytes([6,cond])+pk('I',t)
def setf(f):return b'\x29'+pk('H',f)
def notice(name,t):return alloc(name,msg(txt(name+'_text',t),6)+b'\x6c\x02')
def mapinfo(g,n):
 h=po(po(0x316758+g*4)+n*4);l=po(h);W,H=S.unpack_from('<II',p,l);a=list(S.unpack_from('<%dH'%(W*H),p,po(l+12)));return h,l,W,H,a,po(h+4)
def obj(gfx,lid,x,y,script,flag=0):
 z=bytearray(p[po(po(mapinfo(1,61)[0]+4)+4):po(po(mapinfo(1,61)[0]+4)+4)+24]);z[0]=lid;z[1]=gfx;S.pack_into('<hh',z,4,x,y);z[9:16]=bytes([8,0x11,0,0,0,0,0]);ptrat(z,16,script);S.pack_into('<H',z,20,flag);return bytes(z)
def make_events(name,objects,warps,bg=()):
 o=alloc(name+'_objects',b''.join(objects)) if objects else 0
 w=alloc(name+'_warps',b''.join(pk('hhBBBB',*v)for v in warps)) if warps else 0
 b=alloc(name+'_bg',b''.join(pk('hhBBBBI',x,y,0,0,0,0,t)for x,y,t in bg))if bg else 0
 return alloc(name+'_events',bytes([len(objects),len(warps),0,len(bg)])+pk('IIII',o,w,0,b))





from PIL import ImageDraw
def lz(o):
 assert p[o]==16
 n=int.from_bytes(p[o+1:o+4],'little');i=o+4;b=bytearray()
 while len(b)<n:
  f=p[i];i+=1
  for k in range(8):
   if len(b)>=n:break
   if f&(128>>k):
    aa,cc=p[i:i+2];i+=2;d=((aa&15)<<8|cc)+1
    for _ in range((aa>>4)+3):b.append(b[-d])
   else:b.append(p[i]);i+=1
 return bytes(b[:n])
def lz_literal(b):
 return bytes([16])+len(b).to_bytes(3,'little')+b''.join(b'\0'+b[i:i+8] for i in range(0,len(b),8))
# Private tile builder: only replace metatiles/graphics of the target map's private clone.
# The shared world map and genuine chamber resources are never edited.
def rgb(r,g,b):return (r*31//255)|((g*31//255)<<5)|((b*31//255)<<10)
def pal16(seq):return [rgb(*v)for v in seq]
def indexed(w,h):return Image.new('P',(w,h),0)
def raw8(im):return bytes(im.getpixel((x,y))|(im.getpixel((x+1,y))<<4) for y in range(8)for x in range(0,8,2))
class Tiles:
 def __init__(self,l,protected=()):
  self.ts=po(l+20);self.m=po(self.ts+12);self.a=po(self.ts+20)
  self.g=bytearray(lz(po(self.ts+4)));self.g.extend(b'\0'*(340*32-len(self.g)));assert len(self.g)==340*32
  self.met=bytearray(p[self.m:self.m+384*16]);self.attr=bytearray(p[self.a:self.a+384*4]);self.pal=bytearray(p[po(self.ts+8):po(self.ts+8)+416])
  self.protected={v&1023 for v in protected if (v&1023)>=640}
  self.free=iter(i for i in range(0x390,0x280,-1)if i not in self.protected)
  self.ids=iter(range(0x280,0x400));self.cache={};self.defs={}
 def old(self,mid):return list(S.unpack_from('<8H',p,self.m+(mid-640)*16))
 def palette(self,i,cols):S.pack_into('<16H',self.pal,i*32,*pal16(cols))
 def gfx(self,raw):
  if raw==b'\0'*32:return 0
  if raw in self.cache:return self.cache[raw]
  t=next(self.free);self.g[(t-640)*32:(t-639)*32]=raw;self.cache[raw]=t;return t
 def refs(self,im,pi):
  assert im.size==(16,16) and im.mode=='P'
  return [pi<<12|v if v else 0 for v in(self.gfx(raw8(im.crop((x,y,x+8,y+8))))for y in(0,8)for x in(0,8))]
 def put(self,name,base,front=(0,0,0,0),attr=0x20000000,blocked=False):
  mid=next(self.ids);S.pack_into('<8H',self.met,(mid-640)*16,*base,*front);S.pack_into('<I',self.attr,(mid-640)*4,attr);self.defs[name]=mid
  return (0x3400 if blocked else 0x3000)|mid
 def art(self,name,im,pi,blocked=False,attr=0x20000000):
  return self.put(name,self.refs(im,pi),attr=attr,blocked=blocked)
 def drawn(self,name,im,pi,base,blocked=True,attr=0x20000000):
  return self.put(name,base,self.refs(im,pi),attr,blocked)
 def tileset(self,name):
  tz=bytearray(p[self.ts:self.ts+24]);ptrat(tz,4,alloc(name+'_gfx',lz_literal(self.g)));ptrat(tz,8,alloc(name+'_pal',self.pal))
  ptrat(tz,12,alloc(name+'_meta',self.met));ptrat(tz,20,alloc(name+'_attr',self.attr));return alloc(name+'_tileset',tz)
def layout(g,n,arr,tileset,name):
 h,l,W,H,_,ev=mapinfo(g,n);assert len(arr)==W*H;z=bytearray(p[l:l+28]);ptrat(z,12,alloc(name+'_tiles',pk('%dH'%(W*H),*arr)));ptrat(z,20,tileset)
 q=alloc(name+'_layout',z);lid=S.unpack_from('<H',p,h+18)[0];assert u(0x312c38+4*lid)==ptr(l);patchptr(h,q);patchptr(0x312c38+4*lid,q)
# INTERIOR — compact adaptation of the provided Gemini architecture, with actual sequential League portal.
# No image pixels are directly resized; GBA 16px metatiles rebuilt to fit the existing 25x18 map.
lh,lo,W,H,old,le=mapinfo(13,0);assert(W,H)==(25,18)
m=po(po(lo+20)+12)
def parent_meta(mid):return list(S.unpack_from('<8H',p,m+(mid-640)*16))
# Preserve exact original native plant, terminal, statue and prior sign/counter graphics.
import_ids=[0x3c0,0x3c3,*[old[5*W+x]&1023 for x in range(5,10)],*[old[5*W+x]&1023 for x in range(15,20)],old[7*W+9]&1023,old[7*W+15]&1023,old[13*W+10]&1023,0x35c,0x35d]
t=Tiles(lo,[v for mid in import_ids for v in parent_meta(mid)[4:]])
t.palette(7,[(0,0,0),(46,49,56),(93,99,94),(127,132,121),(158,163,148),(190,193,172),(215,217,197),(237,238,218),(75,81,91),(96,106,108),(169,153,109),(204,182,117),(246,227,155),(80,86,125),(114,125,159),(43,46,57)])
t.palette(8,[(0,0,0),(55,68,76),(93,114,124),(117,137,145),(132,152,158),(150,168,173),(168,184,184),(184,195,192),(119,130,136),(136,148,151),(157,166,163),(206,211,197),(75,85,92),(202,182,135),(70,75,97),(231,233,218)])
t.palette(10,[(0,0,0),(64,68,77),(111,110,98),(164,158,135),(194,186,149),(225,215,174),(241,231,196),(250,248,231),(54,59,101),(84,91,144),(132,140,183),(185,69,82),(65,112,91),(70,76,131),(203,183,120),(44,48,58)])
a=[0x0408]*(W*H)
def at(x,y,v):assert 0<=x<W and 0<=y<H;a[y*W+x]=v
# Stone floor with staggered masonry and subtle, varied clusters, not stretched or anti-aliased.
floors=[];floorrefs=[]
for k in range(2):
 im=indexed(16,16);d=ImageDraw.Draw(im);d.rectangle((0,0,15,15),fill=2)
 for y in (0,8):
  for x in range(-8 if y else 0,16,8):
   if y and x==-8:continue
   v=4+(x//8+y//8+k)%2
   d.rectangle((x,y,x+6,y+6),fill=v);d.line((x,y,x+6,y),fill=6);d.line((x,y,x,y+5),fill=5);d.point((x+5,y+5),fill=3)
 floors.append(t.art('stone_floor_'+str(k),im,8));floorrefs.append(t.refs(im,8))
f=floorrefs[0]
for y in range(3,15):
 for x in range(2,23):at(x,y,floors[(x+y)%2])
# Wall block/bricks and horizontal cornice.
def wallpart(part):
 im=indexed(16,16);d=ImageDraw.Draw(im);d.rectangle((0,0,15,15),fill=3)
 if part=='ceiling':
  d.rectangle((0,0,15,3),fill=1);d.rectangle((0,4,15,6),fill=7);d.rectangle((0,7,15,9),fill=5);d.rectangle((0,10,15,15),fill=4)
 elif part=='top':
  d.rectangle((0,0,15,2),fill=7);d.rectangle((0,3,15,4),fill=5)
  for y in (5,10):
   d.line((0,y,15,y),fill=2);d.line((4+(y%3)*3,y,4+(y%3)*3,y+4),fill=2)
  d.line((0,6,15,6),fill=5)
 elif part=='base':
  for y in (0,5):
   d.line((0,y,15,y),fill=2);d.line((4+(y%3)*3,y,4+(y%3)*3,y+4),fill=2)
  d.rectangle((0,10,15,12),fill=5);d.line((0,10,15,10),fill=7);d.rectangle((0,13,15,15),fill=2)
 else:
  d.rectangle((0,0,15,15),fill=3);d.rectangle((2,0,4,15),fill=6);d.rectangle((5,0,6,15),fill=4);d.line((13,0,13,15),fill=2)
 return im
walls={k:t.art('wall_'+k,wallpart(k),7,True) for k in ('ceiling','top','base','side')}
for x in range(1,24):
 for y,k in [(0,'ceiling'),(1,'top'),(2,'base'),(15,'ceiling'),(16,'base')]:at(x,y,walls[k])
for y in range(3,15):
 at(1,y,walls['side']);at(23,y,walls['side'])
# side service wings: stone partitions from either wall, open in center.
for x in [*range(1,9),*range(16,24)]:
 at(x,6,walls['ceiling']);at(x,7,walls['base'])
# Four ornamented RECESSES for the Elite Four: actual sole portal is center x12,2.
# Shape each 3x2 bay as pale stone arch with panel / trophy instead of an inaccessible fake door.
def arch(portal):
 im=indexed(48,32);im.paste(wallpart('top'),(0,0));im.paste(wallpart('top'),(16,0));im.paste(wallpart('top'),(32,0))
 for x in (0,16,32):im.paste(wallpart('base'),(x,16))
 d=ImageDraw.Draw(im)
 d.rounded_rectangle((6,2,41,31),radius=15,fill=2);d.rounded_rectangle((8,3,39,31),radius=13,fill=7)
 d.rounded_rectangle((11,5,36,31),radius=11,fill=4);d.rounded_rectangle((13,7,34,31),radius=9,fill=15)
 d.rectangle((13,18,34,31),fill=15);d.rectangle((6,24,12,31),fill=6);d.rectangle((35,24,41,31),fill=6)
 d.rectangle((21,3,26,8),fill=5);d.line((21,3,26,3),fill=7)
 if portal:
  for x in (15,19,23,27,31):d.line((x,13+abs(x-23)//4,x,29),fill=5);d.point((x,14+abs(x-23)//4),fill=11)
  d.line((14,17,33,17),fill=5,width=2);d.line((14,29,33,29),fill=4);d.rectangle((22,20,25,24),fill=11)
 else:
  d.rectangle((19,22,28,26),fill=3);d.rectangle((18,24,29,28),fill=5)
  d.ellipse((18,11,29,22),fill=11);d.ellipse((20,13,27,20),fill=12);d.line((19,16,28,16),fill=10)
 return im
for portal,x0 in ((False,3),(False,7),(True,11),(False,15),(False,19)):
 im=arch(portal);key='door' if portal else 'niche'
 # deduplicate repeated niche metatiles in ROM, not just 8px graphics
 if key not in globals():
  tiles=[t.art(key+'_'+str(i),im.crop(((i%3)*16,(i//3)*16,(i%3+1)*16,(i//3+1)*16)),7,True)for i in range(6)]
  globals()[key]=tiles
 else:tiles=globals()[key]
 for i,v in enumerate(tiles):at(x0+i%3,1+i//3,v)
# Fluted off-white pillars with complete capital/base, overlay on actual stone floor.
def column():
 im=indexed(16,32);d=ImageDraw.Draw(im);d.rectangle((2,2,13,31),fill=2)
 d.rounded_rectangle((1,0,14,7),radius=2,fill=7);d.rectangle((2,6,13,9),fill=4);d.rectangle((4,9,11,24),fill=5)
 for x in (5,8,10):d.line((x,10,x,24),fill=7 if x==5 else 3)
 d.rectangle((3,24,12,27),fill=4);d.rounded_rectangle((1,27,14,31),radius=1,fill=6);d.line((2,27,13,27),fill=7)
 return im
im=column();top=t.drawn('column_top',im.crop((0,0,16,16)),7,t.refs(wallpart('base'),7))
bottom=t.drawn('column_base',im.crop((0,16,16,32)),7,f)
for x in (2,6,10,14,18,22):at(x,2,top);at(x,3,bottom)
for x in (9,15):
 at(x,6,top);at(x,7,bottom)
 # Lower free-standing columns use a stone floor behind both pieces.
 topfloor=t.drawn('column_top_floor_'+str(x),im.crop((0,0,16,16)),7,f)
 at(x,12,topfloor);at(x,13,bottom)
# Central runner is uninterrupted through the aisle, with gold geometric trim and quiet violet-blue center.
im=indexed(48,16);d=ImageDraw.Draw(im);d.rectangle((0,0,47,15),fill=13)
for x in (1,46):d.line((x,0,x,15),fill=14)
for x in (3,44):
 d.line((x,0,x,15),fill=8)
 for y in (3,11):d.polygon([(x,y-2),(x+(-1 if x>20 else 1),y),(x,y+2),(x+(1 if x>20 else -1),y)],fill=14)
runner=[t.art('runner_'+str(i),im.crop((i*16,0,(i+1)*16,16)),10)for i in range(3)]
for y in range(3,15):
 for i,v in enumerate(runner):at(11+i,y,v)
# Keep entrance warp exactly at (12,16) with original arrow behavior, clear adjacent corridor.
im=indexed(48,32);d=ImageDraw.Draw(im);d.rectangle((0,0,47,31),fill=3);d.rectangle((1,1,46,16),fill=8)
for x in (2,17,32):
 d.rectangle((x,2,x+13,14),fill=9);d.line((x+2,12,x+11,3),fill=10,width=2);d.line((x,2,x+13,2),fill=7)
d.rectangle((0,16,47,31),fill=5);d.line((0,16,47,16),fill=6);d.rectangle((10,20,37,29),fill=14);d.rectangle((12,22,35,27),fill=4)
for i in range(6):
 x=11+i%3;y=15+i//3
 at(x,y,t.art('entry_'+str(i),im.crop(((i%3)*16,(i//3)*16,(i%3+1)*16,(i//3+1)*16)),10,blocked=x!=12,attr=0x20000065 if (x,y)==(12,16) else 0x20000000))
# Service desks, native plant/terminal overlays, and stone statues survive the transition.
def overlay(name,mid,blocked=True,attr=0x20000000):
 return t.put(name,f,parent_meta(mid)[4:],attr,blocked)
for x0,xold in ((3,5),(17,15)):
 for i in range(5):at(x0+i,9,overlay('service_'+str(x0)+'_'+str(i),old[5*W+xold+i]&1023,attr=0x20000080))
plant=overlay('potted_plant',0x3c0);terminal=overlay('native_terminal',0x3c3)
for x,y in ((2,4),(22,4),(2,14),(22,14),(2,11),(22,11)):at(x,y,plant)
for x in (6,20):at(x,8,terminal)
for x in (10,14):
 at(x,10,overlay('statue_head_'+str(x),0x35c,attr=0))
 at(x,11,overlay('statue_base_'+str(x),0x35d))
# Distinct service equipment in each side wing, side-by-side healing panel and shop shelves.
for mode,x0 in (('heal',3),('shop',21)):
 im=indexed(32,16);d=ImageDraw.Draw(im);d.rounded_rectangle((0,1,31,15),radius=2,fill=15);d.rectangle((1,1,30,13),fill=4);d.rectangle((2,2,29,11),fill=6)
 if mode=='heal':
  d.rectangle((4,3,15,8),fill=8);d.rectangle((5,4,14,7),fill=9)
  for x in (6,12,18,24):d.ellipse((x,10,x+3,13),fill=11)
  d.rectangle((19,3,27,8),fill=3);d.rectangle((20,4,26,7),fill=7)
 else:
  for y in (3,8):
   d.line((2,y+4,29,y+4),fill=2)
   for j,x in enumerate(range(3,29,5)):d.rectangle((x,y,x+3,y+3),fill=(11,9,12,14,7)[j%5])
 for i in range(2):at(x0+i,8,t.drawn(mode+'_equipment_'+str(i),im.crop((i*16,0,(i+1)*16,16)),10,f))
# Wall lamps between niches, below cornice.
im=indexed(16,16);d=ImageDraw.Draw(im);d.rectangle((7,0,8,3),fill=2);d.rounded_rectangle((4,3,11,13),radius=2,fill=2);d.rectangle((5,5,10,11),fill=12);d.rectangle((6,6,9,10),fill=7);d.line((5,12,10,12),fill=10)
# Add to wing walls where they won't overlap the reference-like arches.
for x in (2,8,16,22):at(x,7,t.drawn('wall_lamp_'+str(x),im,7,t.refs(wallpart('base'),7)))
# Service wall plaques on the wing wall.
for x,heal in ((5,True),(19,False)):
 im=indexed(16,16);d=ImageDraw.Draw(im);d.rectangle((3,2,12,11),fill=1);d.rectangle((4,3,11,10),fill=7)
 if heal:
  d.rectangle((7,4,8,9),fill=11);d.rectangle((5,6,10,7),fill=11)
 else:d.rectangle((6,5,9,9),fill=8);d.line((7,4,8,4),fill=8)
 at(x,7,t.drawn('wall_service_'+str(x),im,10,t.refs(wallpart('base'),7)))
# Tables with two chairs in the south service wings. Cream upholstery matches counters.
def chair(flip=False):
 im=indexed(16,16);d=ImageDraw.Draw(im);d.rounded_rectangle((2,2,13,14),radius=2,fill=15);d.rectangle((2,1,11,12),fill=2);d.rectangle((3,2,10,11),fill=5);d.rectangle((5,4,12,10),fill=6);d.line((5,4,5,10),fill=3)
 return im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if flip else im
chairs=[t.drawn('chair_'+str(i),chair(bool(i)),10,f)for i in range(2)]
im=indexed(32,16);d=ImageDraw.Draw(im);d.rounded_rectangle((1,3,30,14),radius=2,fill=15);d.rounded_rectangle((2,1,29,11),radius=2,fill=3);d.rectangle((3,2,28,10),fill=7);d.line((4,2,27,2),fill=6)
table=[t.drawn('table_'+str(i),im.crop((i*16,0,(i+1)*16,16)),10,f)for i in range(2)]
for x in (3,18):
 at(x,13,chairs[0]);at(x+1,13,table[0]);at(x+2,13,table[1]);at(x+3,13,chairs[1])
# Preserve all 4 existing functional sign/door scripts, move them into the new spatial arrangement.
oldbg=p[po(le+16):po(le+16)+12*p[le+3]];newbg=[]
for i,(x,y) in enumerate(((7,11),(17,11),(10,14),(12,2))):
 if i<3:
  mid=old[[7,7,13][i]*W+[9,15,10][i]]&1023;at(x,y,overlay('sign_'+str(i),mid))
 z=bytearray(oldbg[i*12:(i+1)*12]);S.pack_into('<hh',z,0,x,y);newbg.append(z)
objects=bytearray(p[po(le+4):po(le+4)+24*p[le]]);assert p[le]==5
for i,xy in enumerate(((5,8),(19,8),(13,3),(4,12),(20,12))):S.pack_into('<hh',objects,i*24+4,*xy)
# Additional native-sprite visitors are supplementary, not trainer identities.
objects.extend(obj(0x5b,6,5,4,notice('upper_guard','ここから さきは ポケモンリーグ。\nゆっくり じゅんびを してね。')))
objects.extend(obj(0x28,7,19,4,notice('upper_guest','つよい トレーナーが あつまる\nポケモンリーグだ!')))
ev=bytearray(p[le:le+20]);ev[0]=7;ev[3]=len(newbg);ptrat(ev,4,alloc('refined_lobby_objects',objects));ptrat(ev,16,alloc('refined_lobby_bg',b''.join(newbg)));patchptr(lh+4,alloc('refined_lobby_events',ev))
layout(13,0,a,t.tileset('refined_lobby'),'refined_lobby')
print('Interior graphics count',len(t.cache), 'metatiles',len(t.defs))
# EXTERIOR — stone facade/green roof with centered arched gate and low gardens inspired by user's concept.
# Keep the entire cleared native grounds/cave route structure from Test15e.
oh,ol,OW,OH,oa,oe=mapinfo(3,9);assert(OW,OH)==(24,40)
om=po(po(ol+20)+12)
def outdoor_meta(mid):return list(S.unpack_from('<8H',p,om+(mid-640)*16))
# Preserve actual native statue artwork and untouched native statue palette 11; new palette only for facade.
old_statue=[0x307,0x29f,0x2ef];u_out=Tiles(ol,[v for mid in old_statue for v in outdoor_meta(mid)])
u_out.palette(10,[(0,0,0),(44,53,56),(81,92,88),(117,127,116),(151,157,138),(182,186,165),(218,219,192),(46,94,83),(70,134,106),(105,165,122),(54,62,85),(80,107,152),(204,178,101),(130,145,151),(238,232,193),(28,35,43)])
# One full coherent 176x112 hand-tiled facade; exact 11x7 native site/entrance coordinates retained.
im=indexed(176,112);d=ImageDraw.Draw(im)
# Stone side wings with subtly staggered block joints and carved footing.
d.rectangle((0,35,175,111),fill=2)
d.rectangle((3,39,172,108),fill=4)
for y in range(40,109,8):
 for x in range(-8 if (y//8)%2 else 0,176,16):
  ll=max(3,x);rr=min(172,x+14)
  if ll<=rr:
   d.rectangle((ll,y,rr,min(y+6,108)),fill=5);d.line((ll,y,rr,y),fill=6);d.line((ll,y,ll,min(y+5,108)),fill=4)
d.rectangle((0,105,175,108),fill=3);d.rectangle((0,109,175,111),fill=2)
# Green ridged roof wings, shaded base; gabled central pediment.
d.rectangle((0,0,175,41),fill=1);d.rectangle((2,0,173,35),fill=7)
for x in range(3,174,6):
 d.rectangle((x,0,x+2,33),fill=8);d.line((x,0,x,33),fill=9)
d.rectangle((1,34,174,38),fill=7);d.line((1,34,174,34),fill=9);d.rectangle((0,39,175,42),fill=2)
d.polygon([(49,41),(88,13),(127,41),(127,54),(49,54)],fill=2)
d.polygon([(52,41),(88,17),(124,41),(124,52),(52,52)],fill=5)
for y in range(32,53,6):
 lo=max(52,88-int((y-17)*1.5));hi=min(124,88+int((y-17)*1.5))
 d.line((lo,y,hi,y),fill=4)
d.polygon([(44,40),(88,8),(132,40),(128,45),(88,15),(48,45)],fill=7)
d.line((44,40,88,8,132,40),fill=9,width=2)
d.line((49,43,88,15,127,43),fill=1)
# Cream stone pilasters on side wings and inset dark windows.
for x in (4,43,129,168):
 d.rectangle((x,42,x+4,107),fill=3);d.line((x,43,x,106),fill=6);d.line((x+3,44,x+3,106),fill=4)
for x in (17,29,141,153):
 d.rectangle((x-2,56,x+7,72),fill=3);d.rectangle((x,54,x+5,68),fill=10);d.line((x,54,x+5,54),fill=13)
# Broad, arched steel entrance on the exact native doorway.
d.rounded_rectangle((56,49,119,111),radius=23,fill=2);d.rounded_rectangle((58,49,117,111),radius=21,fill=6)
d.rounded_rectangle((63,54,112,111),radius=17,fill=3);d.rounded_rectangle((66,57,109,111),radius=15,fill=10)
d.rectangle((66,75,109,111),fill=15)
# Gate frame and complete vertical bars with gold finials, central clasp.
for x in (69,75,81,87,94,100,106):
 top=62+abs(x-88)//3;d.line((x,top,x,109), fill=13,width=2);d.point((x,top),fill=6)
d.line((67,72,88,60,108,72),fill=13,width=2);d.line((67,107,109,107),fill=13,width=2)
d.line((88,62,88,110),fill=2,width=2);d.rectangle((84,86,91,92),fill=13);d.rectangle((86,88,89,90),fill=12)
# Twin blue-and-gold stendards on the monumental pillars, not loose sprites.
for x in (49,116):
 d.rectangle((x,48,x+11,54),fill=6);d.rectangle((x+1,55,x+10,100),fill=3)
 d.polygon([(x+2,56),(x+9,56),(x+9,91),(x+5,96),(x+2,91)],fill=11)
 d.line((x+2,56,x+2,91,x+5,96,x+9,91,x+9,56),fill=12)
 d.ellipse((x+3,70,x+8,75),fill=12);d.point((x+5,72),fill=14)
# Pediment crest is a miniature gold medallion, supplemental concept art.
d.polygon([(81,32),(95,32),(96,40),(88,47),(80,40)],fill=3)
d.polygon([(82,33),(94,33),(94,39),(88,44),(82,39)],fill=12)
d.ellipse((85,34,91,40),fill=14);d.line((85,37,91,37),fill=12)
# Art at actual door center: preserve original metatile behavior0x69 (north door) and collision/elevation bits.
for y in range(7):
 for x in range(11):
  xx=x+6;yy=y;oldv=oa[yy*OW+xx]
  atile=u_out.art('facade_'+str(x)+'_'+str(y),im.crop((x*16,y*16,(x+1)*16,(y+1)*16)),10,True,0x20000069 if (xx,yy)==(11,6) else 0x20000000)
  oa[yy*OW+xx]=((oldv&0xfc00)|(atile&1023)) if (xx,yy)==(11,6) else atile
# Remove native round-doorstep crop and embedded topiary remains of prior facade; replace with a complete straight stone approach.
for y in (7,8):
 for x in range(6,17):oa[y*OW+x]=0x3001
 for x in (10,11,12):oa[y*OW+x]=0x3000|(0x1c0 if x==10 else 0x1c2 if x==12 else 0x1c1)
# Two genuine native stone statues: preserve original foreground art, composited onto primary native grass.
pri=po(po(ol+16)+12);grass=list(S.unpack_from('<8H',p,pri+16))[:4]
for x,mb in ((8,0x29f),(14,0x2ef)):
 top=u_out.put('statue_top_'+str(x),grass,outdoor_meta(0x307)[4:],attr=0,blocked=True)
 bottom=u_out.put('statue_bottom_'+str(x),grass,outdoor_meta(mb)[4:],attr=0x20000000,blocked=True)
 oa[7*OW+x]=top;oa[8*OW+x]=bottom
# Small coherent native ponds on each side of the entrance, within existing grass and outside every warp footprint.
for x0 in (2,18):
 for dy in range(3):
  for dx in range(4):
   i=(7+dy)*OW+x0+dx
   assert i not in (6*OW+11,15*OW+18,29*OW+6)
   idx=((0x1a0,0x1a1,0x1a2),(0x1a8,0x1a9,0x1aa),(0x1b0,0x1b1,0x1b2))[dy][0 if dx==0 else 2 if dx==3 else 1]
   oa[i]=0x3400|idx
# Complete low flower strips in front of ponds, no scattered tree graphics. Keep original directional signs.
for x0 in (2,19):
 for x in range(x0,x0+3):oa[10*OW+x]=0x3000|(0x004 if x%2==0 else 0x02e)
# Rail segments flank approach; never occupy center or the two statue footprints.
# Native primary metal post pair metatile 0x0e7, on grass.
for x in (6,7,9,13,15,16):oa[8*OW+x]=0x3400|0x0e7
# Supplemental side attendant stays off the actual doorway. Keep all existing original access guards.
ev2=bytearray(p[oe:oe+20]);assert p[oe]==3
ob=bytearray(p[po(oe+4):po(oe+4)+24*p[oe]])
ob.extend(obj(0x5b,7,9,7,notice('facade_attendant','ここから さきは ポケモンリーグ!\n4にんの してんのうが まっている!')))
ev2[0]=4;ptrat(ev2,4,alloc('refined_grounds_objects',ob));patchptr(oh+4,alloc('refined_grounds_events',ev2))
layout(3,9,oa,u_out.tileset('refined_grounds'),'refined_grounds')
print('Exterior graphics count',len(u_out.cache),'metatiles',len(u_out.defs))
# Cumulative patch relative to exact pristine source.
def num(n):
 b=bytearray()
 while True:
  x=n&127;n>>=7
  if not n:b.append(x|128);return bytes(b)
  b.append(x);n-=1
edits=[];start=None;last=None
for i,(a,b)in enumerate(zip(s,r)):
 if a!=b:
  if start is None:start=i
  elif i-last>64:edits.append((start,last+1));start=i
  last=i
if start is not None:edits.append((start,last+1))
meta=b'Isolated Test16; user supplied concept architecture, safe original League route and service scripts retained.'
patch=bytearray(b'BPS1'+num(len(s))+num(len(r))+num(len(meta))+meta);pos=0;changes=[]
for a,b in edits:
 if a>pos:patch+=num((a-pos-1)<<2)
 patch+=num(((b-a-1)<<2)|1)+r[a:b];pos=b
 changes.append(dict(offset=a,length=b-a,old_sha256=sha(s[a:b]),new_sha256=sha(r[a:b])))
if pos<len(r):patch+=num((len(r)-pos-1)<<2)
patch+=pk('II',crc(s),crc(r));patch+=pk('I',crc(patch))
manifest=dict(source_size=len(s),source_sha1=hashlib.sha1(s).hexdigest(),source_crc32=f'{crc(s):08X}',target_sha256=sha(r),target_crc32=f'{crc(r):08X}',patch_sha256=sha(patch),parent_test15e_sha256=sha(p),symbols=symbols,changes=changes,scope='Concept-based stone League hall and facade with native services and progression preserved; E4 remains intentionally closed',verification={})
for f,b in [('Procyon_League_Refined_Test_16.bps',patch),('patch-manifest.json',json.dumps(manifest,indent=2).encode()),('Test_16.private.gba',r)]: (out/f).write_bytes(b)
print('target',sha(r),'CRC',hex(crc(r)),'patch',len(patch),'allocated',sum(v['length'] for v in symbols.values()))
