"""Recover video-visible logo only, no generated art. Source video must be the archived user copy.
Usage: python extract_cosmo_logo.py unpVlwTmoD2GhOgx.mp4 output.png
Requires ffmpeg, numpy, scipy, Pillow. PNG is a 6-color approximation of a lossy frame;
no claim of original raw tile data.
"""
import pathlib as P,sys,hashlib,subprocess,tempfile
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
p=P.Path(sys.argv[1]);out=P.Path(sys.argv[2])
assert hashlib.sha256(p.read_bytes()).hexdigest()=='9023dc444f3775e31103ec00e6fb41f0a0c69aee01f06b2a39e1b2fbf8b7de88'
with tempfile.TemporaryDirectory() as d:
 subprocess.run(['ffmpeg','-loglevel','error','-ss','16.9','-i',str(p),'-t','2','-an','-vf','fps=30',str(P.Path(d)/'%03d.png')],check=True)
 a=np.asarray(Image.open(P.Path(d)/'017.png').convert('RGB')).astype(int)
r,g,b=a.transpose(2,0,1);yy,xx=np.indices((160,240))
roi=(xx>=25)&(xx<=210)&(yy>=10)&(yy<=148)
red=(r-g>45)&(r-b>40)&(r>90)
dark=(a.max(2)<78)&(a.max(2)>11)&(a.max(2)-a.min(2)<35)
lab,_=ndi.label(roi&(red|dark));cnt=np.bincount(lab.ravel());cnt[0]=0;m=ndi.binary_fill_holes(lab==cnt.argmax())
assert m.sum()==16289
pal=np.array([[0,0,0],[32,32,32],[8,8,8],[248,32,48],[216,24,32],[96,16,24]],np.uint8)
idx=np.zeros((160,240),dtype=np.uint8);idx[m]=1
idx[m&red]=3;idx[m&red&(r<210)]=4;idx[m&red&(r<140)]=5
idx[m&~red&(a.max(2)<19)]=2
im=Image.fromarray(idx,'P');im.putpalette(pal.ravel().tolist()+[0]*(768-len(pal.ravel())));im.info['transparency']=0
if out.exists():raise FileExistsError(out)
im.save(out)
assert hashlib.sha256(out.read_bytes()).hexdigest()=='80ee0e878761c3453f995a8809fad43be7d1437cc1bbbee77af6e4896bc71fd9'
print('Verified extracted logo, 16289 visible mask pixels.')
