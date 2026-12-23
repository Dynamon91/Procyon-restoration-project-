from pathlib import Path
import json,struct,zlib,numpy as np
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;A=P.parent
m=json.loads((P/'patch-manifest.json').read_text())
b=(P/'Procyon_Phantom_Shrine_Test_02.bps').read_bytes()
i=4
def number():
 global i
 val=0;s=1
 while True:
  x=b[i];i+=1;val+=(x&127)*s
  if x&128:return val
  s<<=7;val+=s
size=number();assert number()==size;length=number();i+=length
ranges={};pos=0
while pos<size:
 x=number();n=(x>>2)+1
 if x&3==1:ranges[pos]=b[i:i+n];i+=n
 else:assert x&3==0
 pos+=n
assert i==len(b)-12
def read(addr,length):
 a=addr-0x8000000
 for start,data in ranges.items():
  if start<=a and a+length<=start+len(data):return data[a-start:a-start+length]
 raise ValueError(hex(addr))
def u32(addr):return struct.unpack('<I',read(addr,4))[0]
images={}
for r in m['maps']:
 w,h,bo,mp,t1,t2=struct.unpack('<IIIIII',read(r['layout'],24));assert [w,h]==[r['width'],r['height']]
 p1=struct.unpack('<BB2xIIIII',read(t1,24));p2=struct.unpack('<BB2xIIIII',read(t2,24))
 assert (p1[:2],p2[:2])==((0,0),(0,1))
 tilegfx=read(p1[2],640*32)+read(p2[2],384*32)
 pal1=np.frombuffer(read(p1[3],7*32),'<u2');pal2=np.frombuffer(read(p2[3]+7*32,6*32),'<u2');pal=np.concatenate([pal1,pal2]).reshape(-1,16)
 meta=np.frombuffer(read(p1[4],640*16)+read(p2[4],384*16),'<u2').reshape(-1,8)
 attrs=np.frombuffer(read(p1[6],640*4)+read(p2[6],384*4),'<u4')
 blocks=np.frombuffer(read(mp,w*h*2),'<u2').reshape(h,w)
 walk=np.frombuffer((A/(r['name']+'.walk')).read_bytes(),np.uint8).reshape(h,w)
 assert np.array_equal((blocks&0xc00)==0,walk==1)
 image=np.zeros((h*16,w*16,3),np.uint8)
 for y in range(h):
  for x in range(w):
   mid=blocks[y,x]&1023;assert attrs[mid]&0x60000000==0x20000000;assert np.all(meta[mid,4:]==0)
   for j,word in enumerate(meta[mid,:4]):
    ti=word&1023;bank=word>>12;assert ti<1024 and bank<13
    raw=np.frombuffer(tilegfx[ti*32:ti*32+32],dtype=np.uint8);p=np.empty(64,np.uint8);p[::2]=raw&15;p[1::2]=raw>>4;p=p.reshape(8,8)
    if word&1024:p=p[:,::-1]
    if word&2048:p=p[::-1,:]
    px=pal[bank,p];rgb=np.stack([px&31,(px>>5)&31,(px>>10)&31],2)*8
    sy=y*16+(j//2)*8;sx=x*16+(j%2)*8;image[sy:sy+8,sx:sx+8]=rgb
 assert np.array_equal(image,np.array(Image.open(A/(r['name']+'-gba.png')).convert('RGB')))
 images[r['name']]=Image.fromarray(image)
 print(r['name'],'native pointers, split primary/secondary, map collision readback, pixel equality PASS')
# Native 240x160 view crops. These are rendered from BPS bytes, not emulator screenshots.
font=lambda size,b=False:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',size)
canvas=Image.new('RGB',(1490,835),'#111827');d=ImageDraw.Draw(canvas)
d.text((24,20),'PHANTOM SHRINE — TEST PATCH 02',font=font(38,True),fill='#f8fafc')
d.text((26,72),'Decoded actual patch data • 240×160 game viewport • no emulator gameplay claim',font=font(22),fill='#cbd5e1')
views=[('Entrance stairs','main-hall',7,32),('Hall','main-hall',11,17),('East corridor','main-hall',19,10),('Doorway','main-hall',21,3),('Item room','item-room',7,4)]
for j,(label,name,x,y) in enumerate(views):
 xx=25+(j%3)*490;yy=125+(j//3)*350
 d.text((xx,yy),label,font=font(21,True),fill='#f8fafc')
 src=images[name];cx=x*16+8;cy=y*16+8;view=src.crop((cx-120,cy-80,cx+120,cy+80))
 canvas.paste(view.resize((480,320),Image.Resampling.NEAREST),(xx,yy+28))
d.text((1005,515),'CHECKS',font=font(23,True),fill='#f8fafc')
for k,line in enumerate(['Exact Japanese source applied','Target CRC and SHA verified','2 native map layouts decoded','3 test warp records verified','Emulator run: still pending']):
 d.text((1005,548+k*43),line,font=font(19),fill='#fbbf24' if k==4 else '#86efac')
canvas.save('Phantom_Shrine_Test_02_Preview.png')
m['verification']['native_binary_render_match']=True;m['verification']['walkability_bitfields_match']=True
(P/'patch-manifest.json').write_text(json.dumps(m,indent=2))
