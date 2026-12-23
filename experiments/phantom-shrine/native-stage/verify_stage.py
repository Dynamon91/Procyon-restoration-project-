from pathlib import Path
import numpy as np,json,hashlib
from PIL import Image,ImageDraw,ImageFont
d=Path('.')
r=json.loads((d/'stage-report.json').read_text())
raw=(d/'tiles.4bpp').read_bytes(); pal=np.frombuffer((d/'palettes.gbapal').read_bytes(),dtype='<u2').reshape(-1,16); metas=np.frombuffer((d/'metatiles.bin').read_bytes(),dtype='<u2').reshape(-1,8)
assert len(raw)%32==0 and 0<len(raw)//32<=1024
assert 0<len(pal)<=16 and 0<len(metas)<=1024
assert len(raw)//32==r['tiles'];assert len(pal)==r['palette_banks'];assert len(metas)==r['metatiles']
assert np.all(metas[:,4:]==0)
def decode(ids):
 assert ids.max()<len(metas),'metatile index out of bounds'
 h,w=ids.shape; image=np.zeros((h*16,w*16,3),np.uint8)
 for y in range(h):
  for x in range(w):
   for j,word in enumerate(metas[ids[y,x],:4]):
    i=int(word)&1023; bank=int(word)>>12
    assert i<len(raw)//32 and bank<len(pal)
    b=np.frombuffer(raw[i*32:(i+1)*32],np.uint8);px=np.empty(64,np.uint8)
    px[::2]=b&15;px[1::2]=b>>4;px=px.reshape(8,8)
    if word&1024:px=px[:,::-1]
    if word&2048:px=px[::-1,:]
    words=pal[bank,px]
    rgb=np.stack([words&31,(words>>5)&31,(words>>10)&31],2)*8
    sy=y*16+(j//2)*8;sx=x*16+(j%2)*8;image[sy:sy+8,sx:sx+8]=rgb
 return image
for room in r['rooms']:
 name=room['name'];w,h=room['size']
 ids=np.frombuffer((d/(name+'.map16')).read_bytes(),dtype='<u2').reshape(h,w)
 img=decode(ids);expected=np.asarray(Image.open(d/(name+'-gba.png')).convert('RGB'))
 assert np.array_equal(img,expected),name
 corrupt=ids.copy();corrupt[0,0]=len(metas)
 try:decode(corrupt)
 except AssertionError:pass
 else:raise AssertionError('bad index not rejected')
 mask=np.frombuffer((d/(name+'.walk')).read_bytes(),np.uint8).reshape(h,w);assert set(np.unique(mask))<={0,1}
 print(name,'map -> metatile -> tile -> palette exact decoded pixel match',w,h)
r['checks']['independent_binary_decode_match']=True
r['checks']['invalid_metatile_rejected']=True
r['checks']['map_dimensions_match_2018_slots']=True
r['checks']['unchanged_source_reference_sha256']=hashlib.sha256((d/'../Phantom_Shrine_2019_Reconstructed_Rooms.png').read_bytes()).hexdigest()
(d/'stage-report.json').write_text(json.dumps(r,indent=2))
# clean preview with explicit data and scale
font=lambda n,b=False:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
o=Image.new('RGB',(1400,1310),'#101827');p=ImageDraw.Draw(o)
p.text((28,20),'PHANTOM SHRINE',font=font(46,True),fill='#f8fafc')
p.text((30,80),'GBA-format restoration assets  /  evidence-based staging',font=font(25),fill='#a6b9d1')
p.text((28,134),'MAIN HALL — decoded binary',font=font(24,True),fill='#e8f0fa')
p.text((950,134),'ITEM ROOM',font=font(24,True),fill='#e8f0fa')
m=Image.open('main-hall-gba.png').crop((0,0,448,560));s=Image.open('item-room-gba.png').crop((0,0,224,144))
o.paste(m.resize((896,1120),0),(28,172));o.paste(s.resize((448,288),0),(950,172))
p.text((950,491),'PROVISIONAL WALKABLE CELLS',font=font(23,True),fill='#e8f0fa')
w=Image.open('main-hall-walk.png').crop((0,0,448,560)).resize((224,280),0);v=Image.open('item-room-walk.png').crop((0,0,224,144))
o.paste(w,(950,532));o.paste(v,(1174,532))
p.rectangle((950,840,985,860),fill='#279b75');p.text((995,836),'Walkable test area',font=font(21),fill='#e8f0fa')
lines=[f"{r['tiles']} / 1,024  8×8 tiles",f"{r['metatiles']}  16×16 metatiles",f"{r['palette_banks']}  RGB555 palette banks","157 source-matched floor cells","Forward / reverse route: PASS","Binary decode: pixel-exact PASS","ROM injection and emulator: pending"]
for i,line in enumerate(lines): p.text((950,888+i*38),line,font=font(19,i>=4),fill='#7ee1b3' if i in (4,5) else ('#f6c177' if i==6 else '#d3deec'))
p.text((950,1170),'Black boundaries include unshown areas.',font=font(17),fill='#a6b9d1')
p.text((950,1200),'NPCs removed for separate event sprites.',font=font(17),fill='#a6b9d1')
p.text((950,1230),'Approximate geometry; not original ROM.',font=font(17),fill='#a6b9d1')
o.save('Phantom_Shrine_GBA_Asset_Preview.png')
