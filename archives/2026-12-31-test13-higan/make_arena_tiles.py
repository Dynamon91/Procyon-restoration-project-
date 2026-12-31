"""Convert detail crops from supplied arena concept into tiled GBA palette assets."""
from PIL import Image,ImageDraw
from pathlib import Path
import numpy as np
im=Image.open('image(6).png').convert('RGB')
# 16x16 native blocks. Carefully sample tiles without character sprites.
boxes={
 'floor':(622,321,648,347),'floor_decor':(295,322,321,348),
 'dark':(807,448,829,470),'wood':(568,172,594,198),
 'bridge':(765,353,791,379),'railing':(513,237,539,263),
 'wall':(299,84,325,110),'wall_top':(734,64,760,90),
 'pillar_top':(257,171,284,198),'pillar':(257,220,284,247),
 'lamp_top':(848,321,875,348),'lamp_base':(848,348,875,375),
 'steps':(638,258,664,284),'door':(645,724,672,751),
 'entry':(648,680,675,707),'edge':(347,288,373,314),
 'statue':(550,636,577,663)
}
raw={k:im.crop(b).resize((16,16),Image.Resampling.BOX)for k,b in boxes.items()}
# 15 colors selected from reference samples, plus transparent index zero.
a=np.concatenate([np.array(x).reshape(-1,3)for x in raw.values()]);q=Image.fromarray(a.reshape(1,-1,3).astype('uint8')).quantize(colors=15,method=Image.Quantize.MEDIANCUT)
colors=np.array([(20,21,32),(37,38,53),(70,69,87),(91,86,109),(120,111,136),(160,147,170),(67,51,50),(101,74,66),(135,112,101),(186,155,122),(175,107,239),(228,183,248),(169,172,188),(111,140,173),(216,223,230)]);pal5=np.rint(colors*31/255).astype(int);pal=np.rint(pal5*255/31).astype(int);pal=np.vstack(([0,0,0],pal))
from PIL import ImageFilter
for k,x in raw.items():
 if k=='dark':
  x=x.filter(ImageFilter.GaussianBlur(2))
  ar=np.array(x).astype(float);mean=ar.mean(axis=(0,1));x=Image.fromarray(np.uint8(mean+0.20*(ar-mean)))
 ar=np.array(x).astype(float);ind=1+(((ar[:,:,None,:]-pal[None,None,1:,:])**2)).sum(3).argmin(2);z=Image.fromarray(ind.astype('uint8'),'P');z.putpalette(pal.ravel().tolist()+[0]*(240*3));z.save('tile_'+k+'.png')
dark=Image.new('P',(16,16),2);dark.putpalette(pal.ravel().tolist()+[0]*(240*3));dark.save('tile_dark.png')
z=Image.new('P',(16,16),1);z.putpalette(pal.ravel().tolist()+[0]*(240*3));z.save('tile_void.png')
out=Image.new('RGB',(6*100,3*100),'#29313e');d=ImageDraw.Draw(out)
for i,k in enumerate(boxes):
 x=(i%6)*100;y=(i//6)*100;z=Image.open('tile_'+k+'.png').convert('RGB').resize((64,64),Image.Resampling.NEAREST);out.paste(z,(x+18,y+4));d.text((x+4,y+72),k,fill='white')
out.save('Arena_Tile_Preview.png')
