"""Read-only mGBA party observation, no RAM writes or fixture saves."""
import harness as h
import itertools,struct,json,sys
from walk import ram
tid=int(sys.argv[1]);h.load(sys.argv[2]);h.run(1);r=ram(0x02000000);results=[]
ro=[z for z in json.load(open('test17/gemini_rosters.json'))if z['trainer_id']==tid]
for j,z in enumerate(ro):
 q=r[0x23f8c+j*100:0x23f8c+(j+1)*100];pid,ot=struct.unpack_from('<II',q);order=list(itertools.permutations('GAEM'))[pid%24];a=struct.pack('<12I',*[x^(pid^ot) for x in struct.unpack_from('<12I',q,32)])
 sid,item,exp=struct.unpack_from('<HHI',a,order.index('G')*12);mm=struct.unpack_from('<4H4B',a,order.index('A')*12);stats=struct.unpack_from('<7H',q,86)
 assert (sid,item,q[84],list(mm[:4]))==(z['species_id'],z['item_id'],z['level'],z['move_ids']),(tid,j,sid,item,q[84],mm,z)
 assert all(v>0 for v in mm[4:]) and all(v>0 for v in stats)
 results.append(dict(z,engine_pp=mm[4:],engine_stats=stats))
print('PASS',tid,len(results),len(results)*4)
json.dump(results,open(f'test17/engine_roster_{tid}.json','w'),indent=2)
