"""Resample supplied reference to native GBA indexed assets, not a new artwork.
Fidelity to user supplied Gemini sheet; 16 palette entries incl transparent."""
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
import struct
from pathlib import Path
ROOT=Path(__file__).parent
im=Image.open(ROOT/'image(5).png').convert('RGB')
# Subtle dark indigo, red flower and green/yellow lantern, as visibly shown.
cols=[(0,0,0),(24,25,36),(38,37,52),(55,53,75),(78,69,106),(112,89,145),(180,154,180),(245,216,190),(201,159,136),(128,90,84),(43,53,83),(76,87,125),(142,60,55),(188,94,83),(232,238,140),(126,111,60)]
pal5=[tuple(round(c*31/255)for c in t)for t in cols];pal=np.array([[round(c*255/31) for c in col]for col in pal5],dtype=float)
def cut(box):
 a=np.array(im.crop(box)).astype(float);bg=np.median(np.concatenate([a[:5].reshape(-1,3),a[-5:].reshape(-1,3),a[:,:5].reshape(-1,3),a[:,-5:].reshape(-1,3)]),axis=0)
 # Dark gradient behind figure; color-distance seed, fill enclosed dark cloth.
 dist=np.linalg.norm(a-bg,axis=2);mask=dist>23
 lab,n=ndimage.label(mask);sz=np.bincount(lab.flatten());mask=(lab!=0)&(sz[lab]>=10);mask=ndimage.binary_fill_holes(ndimage.binary_closing(mask,structure=np.ones((3,3),bool)))
 b=Image.fromarray(np.uint8(mask*255)).getbbox();return a[b[1]:b[3],b[0]:b[2]],mask[b[1]:b[3],b[0]:b[2]]
def render(box,height,canvas,palette=pal,th=.30):
 a,mask=cut(box);w=min(canvas[0],round(a.shape[1]*height/a.shape[0]));size=(w,height)
 cv=np.array(Image.fromarray(mask.astype('float32')).resize(size,Image.Resampling.BOX),dtype=float)
 rgb=np.stack([np.array(Image.fromarray((a[:,:,k]*mask).astype('float32')).resize(size,Image.Resampling.BOX),dtype=float)/np.maximum(cv,.001) for k in range(3)],axis=2)
 q=1+(((rgb[:,:,None,:]-palette[None,None,1:,:])**2)*[1.1,1.0,1.0]).sum(3).argmin(2);q[cv<th]=0
 out=Image.new('P',canvas,0);out.putpalette([round(v)for row in palette for v in row]+[0]*((256-16)*3));out.paste(Image.fromarray(q.astype('uint8'),'P'),((canvas[0]-w)//2,canvas[1]-height-2));out.info['transparency']=0;return out
# Reference actual figure: lantern included, title and captions excluded.
b=render((105,96,378,499),60,(64,64),th=.29);b.save(ROOT/'Higan_Battle_64x64.png',transparency=0)
# Existing native object palette 0x1103 (purple native); separately allocate new palette later if safe.
r=(ROOT.parent/'test12/Test_12.private.gba').read_bytes();vals=struct.unpack_from('<16H',r,0x3318b0)
owpal=np.array([[(v&31)*255/31,(v>>5&31)*255/31,(v>>10&31)*255/31]for v in vals],dtype=float)
# Original sheet frame bounds by grid; reference rows front/back/left and right.
def sprite(col,row):
 x=615+col*77;y=103+row*97;return render((x+1,y+1,x+75,y+95),22,(16,32),palette=owpal,th=.25)
front,back,left=sprite(0,0),sprite(0,1),sprite(0,2)
frames=[front,back,left,sprite(1,0),sprite(2,0),sprite(1,1),sprite(2,1),sprite(1,2),sprite(2,2),front]
for i,f in enumerate(frames):f.save(ROOT/f'higan_ow_{i}.png',transparency=0)
sheet=Image.new('RGB',(800,350),'#475268');d=ImageDraw.Draw(sheet);bb=b.convert('RGBA').resize((256,256),Image.Resampling.NEAREST);sheet.paste(bb,(16,16),bb);d.text((20,285),'Higan / 64x64',fill='white')
for i,f in enumerate(frames):
 x=300+(i%5)*95;y=12+(i//5)*160;f=f.convert('RGBA').resize((64,128),Image.Resampling.NEAREST);sheet.paste(f,(x,y),f);d.text((x,y+132),str(i),fill='white')
sheet.save(ROOT/'Higan_Asset_Preview.png')
