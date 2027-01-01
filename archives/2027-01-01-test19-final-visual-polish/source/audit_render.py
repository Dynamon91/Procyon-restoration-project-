import struct as S,sys
from pathlib import Path
from PIL import Image,ImageDraw
p=Path(sys.argv[1]).read_bytes();u=lambda a:S.unpack_from('<I',p,a)[0];po=lambda a:u(a)-0x8000000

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
def color(v):return tuple((v>>(5*k)&31)*255//31 for k in range(3))
def room(n,group=1):
 h=po(po(0x316758+group*4)+n*4);l=po(h);w,ht=S.unpack_from('<II',p,l);a=S.unpack_from('<%dH'%(w*ht),p,po(l+12));return h,l,w,ht,a

def render(n,group=1):
 h,l,w,ht,a=room(n,group);ts=[po(l+16),po(l+20)]; g=[lz(po(t+4)) if p[t] else p[po(t+4):po(t+4)+(0x3000 if p[t+1] else 0x5000)] for t in ts];pal=[S.unpack_from('<208H',p,po(t+8))for t in ts];pal=pal[0][:7*16]+pal[1][7*16:];meta=[po(t+12)for t in ts]
 def tile(v,transparent):
  idx=v&1023;pi=v>>12; k=idx>=640;t=idx-(640 if k else 0);z=g[k][t*32:t*32+32];im=Image.new('RGBA',(8,8));
  if len(z)<32:return im
  for y in range(8):
   for x in range(8):
    c=(z[y*4+x//2]>>(4*(x%2)))&15
    if c or not transparent:im.putpixel((7-x if v&0x400 else x,7-y if v&0x800 else y),(*color(pal[pi*16+c]),255))
  return im
 def mt(mid):
  k=mid>=640;z=meta[k]+(mid-(640 if k else 0))*16;vs=S.unpack_from('<8H',p,z);im=Image.new('RGBA',(16,16),(0,0,0,255))
  for i,v in enumerate(vs):im.alpha_composite(tile(v,i>=4),(i%2*8,i%4//2*8))
  return im
 im=Image.new('RGBA',(w*16,ht*16),(0,0,0,255));
 for i,v in enumerate(a):im.alpha_composite(mt(v&1023),(i%w*16,i//w*16))
 return im,mt,a

if __name__=='__main__':
 import math
 from pathlib import Path
 maps=[(3,9),(13,0)]+[(1,n) for n in range(75,81)]+[(3,15),(1,59),(1,60),(1,61),(1,39),(1,40),(1,41),(1,62),(2,55),(3,64),(3,65)]
 report=[]
 out=Path('test19/audit')
 for g,n in maps:
  h,l,w,ht,a=room(n,g)
  im,mt,_=render(n,g);im.save(out/f'map-{g}-{n}.png')
  report.append((g,n,w,ht,h,l,po(l+16),po(l+20)))
  ids=sorted(set(v&1023 for v in a));atlas=Image.new('RGB',(480,48*((len(ids)+9)//10)),(40,40,40));d=ImageDraw.Draw(atlas)
  for i,t in enumerate(ids):
   x=i%10*48;y=i//10*48;atlas.paste(mt(t).resize((32,32),Image.Resampling.NEAREST),(x,y));d.text((x,y+32),f'{t:03x}',fill='white')
  atlas.save(out/f'atlas-{g}-{n}.png')
 print(report)
 for a in range(0,len(maps),6):
  subset=maps[a:a+6];canvas=Image.new('RGB',(900,750),(22,27,42));d=ImageDraw.Draw(canvas)
  for i,(g,n) in enumerate(subset):
   img=Image.open(out/f'map-{g}-{n}.png');img.thumbnail((280,340),Image.Resampling.NEAREST)
   x=i%3*300;y=i//3*375;d.text((x+10,y+8),f'{g}:{n}',fill='white');canvas.paste(img,(x+10,y+25))
  canvas.save(out/f'contact-{a}.png')
