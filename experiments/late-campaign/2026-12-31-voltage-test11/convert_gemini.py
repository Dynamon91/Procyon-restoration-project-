"""Asset conversion only: crop and quantize supplied design to reproducible GBA 4bpp.
No new art generated; 15 indexed colors plus transparent 0, bottom aligned.
"""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
from scipy import ndimage
import sys
ROOT=Path(__file__).parent
im=Image.open(ROOT/'Kamukamu_Gemini_reference.jpg').convert('RGB')
# Sample actual concept palette, then reduce 16 swatches to 15 visible colors.
# Remove redundant teal-dark (accent still represented by turquoise).
sw=[im.getpixel((int(265+(i+.5)*495/16),915)) for i in range(16)]
palette5=[(0,0,0)]+[tuple(round(c*31/255) for c in col) for i,col in enumerate(sw) if i!=9]
assert len(palette5)==16
palette=np.array([[round(c*255/31) for c in col] for col in palette5],dtype=np.float32)
def extract(box):
 a=np.array(im.crop(box)).astype(float);bg=np.median(np.concatenate([a[:8].reshape(-1,3),a[-8:].reshape(-1,3),a[:,:8].reshape(-1,3),a[:,-8:].reshape(-1,3)],axis=0),axis=0)
 dist=np.linalg.norm(a-bg,axis=2)
 mask=dist>28
 labels,n=ndimage.label(mask)
 sizes=np.bincount(labels.flatten());mask=(labels!=0)&(sizes[labels]>=15)
 # Preserve dark cloth whose color is close to the slate presentation background.
 # Fill enclosed holes inside the actual character, not the separate microphone cable loop.
 if box==(140,255,415,744):
  closed=ndimage.binary_closing(mask,structure=np.ones((3,3),bool))
  holes=ndimage.binary_fill_holes(closed)&~mask
  yy,xx=np.indices(mask.shape)
  # Character body lies right of x=235; microphone/cable space on left stays clear.
  mask|=holes&(xx>=92)
 else:
  # No independent prop loop in the overworld sprites.
  mask|=ndimage.binary_fill_holes(ndimage.binary_closing(mask,structure=np.ones((3,3),bool)))
 # Remove background contamination at boundary but keep genuine small holes (e.g. cable).
 m=Image.fromarray(np.uint8(mask*255),'L');b=m.getbbox();assert b
 return a[b[1]:b[3],b[0]:b[2]],mask[b[1]:b[3],b[0]:b[2]]
def render(box,height,canvas=(64,64),threshold=.32,mode='area',pal=palette,yellow_idx=8):
 a,mask=extract(box)
 w=round(a.shape[1]*height/a.shape[0]);w=min(w,canvas[0]);size=(w,height)
 if mode=='nearest':
  rgb=np.array(Image.fromarray(a.astype('uint8')).resize(size,Image.Resampling.NEAREST),dtype=float)
  cv=np.array(Image.fromarray(np.uint8(mask*255)).resize(size,Image.Resampling.NEAREST),dtype=float)/255
 else:
  cv=np.array(Image.fromarray(mask.astype('float32')).resize(size,Image.Resampling.BOX),dtype=float)
  rgb=np.stack([np.array(Image.fromarray((a[:,:,k]*mask).astype('float32')).resize(size,Image.Resampling.BOX),dtype=float)/np.maximum(cv,.001) for k in range(3)],axis=2)
 # Palette-distance weighted by RGB luminance.
 dist=(((rgb[:,:,None,:]-pal[None,None,1:,:])**2)*[.9,1.3,1.0]).sum(axis=3)
 q=(1+dist.argmin(axis=2)).astype('uint8')
 # Preserve high-saturation reference yellow trim, which area averages otherwise mute into skin shadows.
 yellow=((a[:,:,0]>155)&(a[:,:,1]>125)&((a[:,:,1]-a[:,:,2])>42)&((a[:,:,0]-a[:,:,1])<65)&mask)
 yellow_area=np.array(Image.fromarray(yellow.astype('float32')).resize(size,Image.Resampling.BOX),dtype=float)
 # categorical accent vote, only where the source clearly contains yellow
 q[(yellow_area/np.maximum(cv,.001))>.23]=yellow_idx
 q[cv<threshold]=0
 out=Image.new('P',canvas,0);out.putpalette([int(v) for row in pal for v in row]+[0]*((256-16)*3))
 out.paste(Image.fromarray(q,'P'),((canvas[0]-w)//2,canvas[1]-height-2))
 out.info['transparency']=0
 return out
def preview():
 # Actual sprite crop, no label or overworld.
 cands=[]
 for h in [55,57,59,61]:
  for th in [.25,.42,.55]:
   cands.append((f'{h}px, alpha {th}',render((140,255,415,744),h,threshold=th)))
 sheet=Image.new('RGB',(4*224,3*224),'#394857');d=ImageDraw.Draw(sheet)
 for k,(label,s) in enumerate(cands):
  x=k%4*224;y=k//4*224
  p=s.convert('RGBA').resize((192,192),Image.Resampling.NEAREST)
  sheet.paste(p,(x+16,y+25),p);d.text((x+10,y+5),label,fill='white')
 sheet.save(ROOT/'battle_candidates.png')
def overworld():
 import struct
 rom=(ROOT.parent/'test10/Test_10.private.gba').read_bytes()
 vals=struct.unpack_from('<16H',rom,0x3318b0)
 pal=np.array([[(v&31)*255/31,(v>>5&31)*255/31,(v>>10&31)*255/31] for v in vals],dtype=np.float32)
 def ow(box):return render(box,21,(16,32),.25,pal=pal,yellow_idx=5)
 f=ow((572,326,701,509));b=ow((703,326,825,509));l=ow((827,525,946,699))
 fw=ow((572,525,701,699));bw=ow((703,525,825,699))
 # Other feet phase, preserve hair and torso pixels; only lower legs mirror.
 def opposite(im):
  z=im.copy();z.paste(im.crop((0,24,16,32)).transpose(Image.Transpose.FLIP_LEFT_RIGHT),(0,24));return z
 def side_step(im,phase):
  z=im.copy()
  # Keep head and torso identical. Shift lower leg/shoe 1 pixel and create opposite foot phase.
  a=np.array(im);lo=a[25:31].copy();q=np.zeros_like(lo)
  for yy in range(lo.shape[0]):
   for xx in range(16):
    if lo[yy,xx] and 0<=xx+phase<16:q[yy,xx+phase]=lo[yy,xx]
  a[25:31]=q
  z.paste(Image.fromarray(a,'P'));return z
 frames=[f,b,l,fw,opposite(fw),bw,opposite(bw),side_step(l,-1),side_step(l,1),f]
 sheet=Image.new('RGB',(10*76,156),'#394857');d=ImageDraw.Draw(sheet)
 for i,z in enumerate(frames):
  z.save(ROOT/f'ow_{i}.png',transparency=0)
  a=z.convert('RGBA').resize((64,128),Image.Resampling.NEAREST);sheet.paste(a,(i*76+6,3),a);d.text((i*76+5,135),str(i),fill='white')
 sheet.save(ROOT/'overworld_preview.png')
if __name__=='__main__':
 preview()
 battle=render((140,255,415,744),59,threshold=.25)
 # Pixel-level readability at native size: eye outlines, sclera, mouth, turquoise hair accent.
 # All adjustments remain in the supplied palette; the source pose is unchanged.
 for x,y,v in [(33,14,3),(34,14,14),(36,14,3),(37,14,14),(35,15,7),(34,17,11),(35,17,13),(31,10,9)]:
  assert battle.getpixel((x,y))!=0
  battle.putpixel((x,y),v)
 battle.save(ROOT/'Kamukamu_Gemini_Battle_64x64.png',transparency=0)
 overworld()
