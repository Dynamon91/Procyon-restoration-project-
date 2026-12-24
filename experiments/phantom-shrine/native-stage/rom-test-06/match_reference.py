"""Register the preserved 2019 source video against the original native Futaai map.
Private inputs: exact user original April 2018 ROM and preserved clip.
No reconstruction of raw original tiles or public source video is distributed.
Requires ffmpeg, NumPy, SciPy, Pillow. Run next to the original ROM.
"""
import pathlib as P,subprocess,tempfile,hashlib,sys
import numpy as np
from scipy.signal import fftconvolve
from PIL import Image
import map_render
p=P.Path(sys.argv[1])
assert hashlib.sha256(p.read_bytes()).hexdigest()=='9023dc444f3775e31103ec00e6fb41f0a0c69aee01f06b2a39e1b2fbf8b7de88' # exact preserved video
assert hashlib.sha1(map_render.r).hexdigest()=='9245bb00cdea9b963910a3e1d4b9ae1a98c53921'
a=np.asarray(map_render.render(3,14)).astype(float)
expected={'0':(64,56),'0.5':(64,56),'1':(64,56),'2':(64,40),'3':(48,40),'4':(48,40),'5':(112,40),'6':(112,40),'7':(112,40),'8':(112,40),'9':(64,24)}
with tempfile.TemporaryDirectory() as d:
 for t,xy in expected.items():
  f=P.Path(d)/'frame.png'
  subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',t,'-i',str(p),'-frames:v','1','-an',str(f)],check=True)
  b=np.asarray(Image.open(f).convert('RGB')).astype(float)[:110]
  res=0
  for c in range(3):
   v=a[:,:,c];w=b[:,:,c];res+=fftconvolve(v*v,np.ones(w.shape),mode='valid')-2*fftconvolve(v,w[::-1,::-1],mode='valid')+np.sum(w*w)
  y,x=np.unravel_index(res.argmin(),res.shape)
  assert (x,y)==xy,(t,x,y,xy)
  print(t,xy,round(float(res[y,x]/b.size)**.5,2))
print('All 11 frame registrations aligned with native Futaai map.')
