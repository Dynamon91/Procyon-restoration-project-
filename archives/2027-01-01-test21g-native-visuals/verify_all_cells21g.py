"""Verify every map cell in the scoped 38-map review against exact Test19 Final,
including behavior bytes, collision, elevation and native header entries."""
from pathlib import Path
import struct as S,json,hashlib,sys
a,b=[Path(x).read_bytes() for x in sys.argv[1:3]]
sha=lambda x:hashlib.sha256(x).hexdigest()
assert sha(a)=='931e958b9d79f6e0a5875390098de997cfb5b1707d5da0241582de194235952b'
assert sha(b)=='a9b26deb96ac6d54cf06e97e8c56a0e902983d180785249bbfdec4f669f29bd5'
def ptr(b,a):return S.unpack_from('<I',b,a)[0]-0x8000000
def info(b,g,n):
 h=ptr(b,ptr(b,0x316758+g*4)+n*4);l=ptr(b,h);w,ht=S.unpack_from('<II',b,l);a=S.unpack_from('<%dH'%(w*ht),b,ptr(b,l+12));return h,l,w,ht,a
def attr(b,l,v):
 m=v&1023;ts=ptr(b,l+16 if m<640 else l+20);off=ptr(b,ts+20)+4*(m if m<640 else m-640);return b[off:off+4]
maps=[(3,n)for n in (1,9,15,25,27,28,30,34,36,38,43,6,33,14)]+[(13,0)]+[(1,n)for n in (75,76,77,78,79,80,59,60,61,39,40,41,62)]+[(2,55),(3,64),(3,65),(11,3)]+[(34,n)for n in (8,9,10,11,12,13)]
total=0;report=[]
for g,n in maps:
 h,l,w,ht,x=info(a,g,n);hh,ll,ww,hht,y=info(b,g,n);assert (w,ht)==(ww,hht)
 assert a[h+4:h+28]==b[hh+4:hh+28]
 assert all(v>>10==z>>10 and attr(a,l,v)==attr(b,ll,z)for v,z in zip(x,y)),(g,n)
 total+=len(x)
 report.append({'map':[g,n],'cells':len(x),'grid_changed':sum(v!=z for v,z in zip(x,y))})
print('PASS: all',total,'cells across',len(maps),'maps same exact attrs and high bits compared Test20m')
Path(sys.argv[3]).write_text(json.dumps({'base_sha256':sha(a),'target_sha256':sha(b),'total_cells_verified':total,'maps':report},indent=2))
