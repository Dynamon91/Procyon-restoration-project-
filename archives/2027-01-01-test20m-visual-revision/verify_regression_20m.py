"""Read-only final regression against exact Test18 native campaign candidate.
Validate preserved map dimensions, headers, event/warp/connection records, selected terrain attributes,
and all five trainer party records. The incremental builders enforce exact change ranges separately.
"""
from pathlib import Path
import struct as S,sys,hashlib,json
p,q=(Path(x).read_bytes() for x in sys.argv[1:3])
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(p)=='87137c8cb335c788d6c73619999645267017798d088239e38a4f900d9979a55d'
assert sha(q)=='931e958b9d79f6e0a5875390098de997cfb5b1707d5da0241582de194235952b'
def ptr(b,a):return S.unpack_from('<I',b,a)[0]-0x8000000
def mapinfo(b,g,n):
 h=ptr(b,ptr(b,0x316758+g*4)+n*4);l=ptr(b,h);w,ht=S.unpack_from('<II',b,l);a=S.unpack_from('<%dH'%(w*ht),b,ptr(b,l+12));return h,l,w,ht,a
def attr(b,l,v):
 m=v&1023;ts=ptr(b,l+16 if m<640 else l+20);off=ptr(b,ts+20)+4*(m if m<640 else m-640);return b[off:off+4]
maps=[(3,n)for n in (1,9,15,25,27,28,30,34,36,38,43,6,33,14)]+[(13,0)]+[(1,n)for n in (75,76,77,78,79,80,59,60,61,39,40,41,62)]+[(2,55),(3,64),(3,65),(11,3)]+[(34,n)for n in (8,9,10,11,12,13)]
cosmetic={(13,0),(1,75),(1,76),(1,77),(1,78),(1,79),(1,80),(1,59),(1,60),(1,61),(11,3),(34,10)}
unchanged={(1,n)for n in (39,40,41,62,80,59,60)}|{(2,55),(3,64),(3,65),(3,33),(3,6),(3,14),(34,8),(34,9),(34,11)}
checks=[]
for g,n in maps:
 h,l,w,ht,a=mapinfo(p,g,n);hh,ll,ww,hht,b=mapinfo(q,g,n);assert (w,ht)==(ww,hht) and h==hh
 assert p[h+4:h+18]==q[hh+4:hh+18] and p[h+20:h+28]==q[hh+20:hh+28]
 if (g,n) not in ((34,12),(34,13)):assert p[h+18:h+20]==q[hh+18:hh+20]
 ev=ptr(p,h+4)
 if ev>=0:
  assert p[ev:ev+20]==q[ev:ev+20]
  for i,sz in enumerate((24,8,16,12)):
   count=p[ev+i];off=ptr(p,ev+4+4*i)
   if count:assert p[off:off+count*sz]==q[off:off+count*sz],(g,n,i)
  # map script and connection header pointers are already identical; keep direct warp attrs.
  if p[ev+1]:
   wo=ptr(p,ev+8)
   for i in range(p[ev+1]):
    x,y=S.unpack_from('<hh',p,wo+8*i)
    if 0<=x<w and 0<=y<ht:
     j=y*w+x;assert (a[j]&0xc00)==(b[j]&0xc00),(g,n,x,y)
     assert attr(p,l,a[j])==attr(q,ll,b[j]),(g,n,x,y,'warp attr')
 conn=ptr(p,h+12)
 if conn>=0:
  assert p[conn:conn+8]==q[conn:conn+8]
  nc=S.unpack_from('<I',p,conn)[0];co=ptr(p,conn+4)
  assert p[co:co+nc*12]==q[co:co+nc*12]
 if (g,n) in unchanged:assert a==b,(g,n,'native grid')
 if (g,n) in cosmetic:
  assert all((v&~1023)==(z&~1023) and attr(p,l,v)==attr(q,ll,z) for v,z in zip(a,b)),(g,n,'cosmetic attrs')
 if (g,n) in ((34,12),(34,13)):assert all((v&0xc00)==(z&0xc00)for v,z in zip(a,b))
 checks.append({'map':[g,n],'dimensions':[w,ht],'map_grid_changes':sum(v!=z for v,z in zip(a,b)),'event_warp_connection_records_preserved':True,'cosmetic_attribute_check':(g,n)in cosmetic,'native_grid_unchanged':(g,n)in unchanged})
# Whole active trainer table and five approved party allocations byte-identical.
for lo,length in [(24797600,24512),(24797184,80),(24797264,80),(24797344,80),(24797424,80),(24797504,96),(0x16a873,0x16a9d8-0x16a873),(0x193de8,0x193e48-0x193de8)]:
 assert p[lo:lo+length]==q[lo:lo+length],hex(lo)
report={'test18_sha256':sha(p),'final_sha256':sha(q),'maps_checked':len(checks),'five_party_records_and_full_trainer_table_unchanged':True,'native_hof_script_bytes_unchanged':True,'maps':checks}
Path(sys.argv[3]).write_text(json.dumps(report,indent=2));print('PASS',len(checks),'maps and trainer/HOF records exact; cosmetic behaviors verified')
