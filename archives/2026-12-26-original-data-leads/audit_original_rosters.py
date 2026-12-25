"""Read-only search of native evolution and trainer-party records, then direct map trainer scripts."""
import argparse,struct,re,json,hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('rom');p.add_argument('charmap');p.add_argument('--out',default='roster-evolution-summary.json');args=p.parse_args()
r=Path(args.rom).read_bytes();assert hashlib.sha256(r).hexdigest()=='f7165eb62287e21ec8b7fd3bc54dedb6cdff7c08782567b0ff5597ac63de7ef1'
m={int(v,16):k for k,v in re.findall(r"^'([^'])'\s*=\s*([0-9A-F]{2})\s*$",Path(args.charmap).read_text(),re.M)}
u=lambda p:struct.unpack_from('<I',r,p)[0]-0x8000000
def decode(b):return ''.join(m.get(x,'?') for x in b.split(b'\xff',1)[0])
cands={22,23,70,116,153,158,159,160,218,222,310,311,347,356,360,394,164,210}
evolutions={}
for i in sorted(cands):
    e=[struct.unpack_from('<HHHH',r,0x21615c+i*40+8*j) for j in range(5)]
    evolutions[str(i)]=[list(x) for x in e if any(x)]
assert evolutions['22']==[[4,35,23,0]]
rosters=[]
for i in range(743):
    p=0x1fdfd8+i*32;f=r[p];n=r[p+24];ptr=u(p+28);name=decode(r[p+4:p+12])
    assert f in range(4) and n<=6
    if not n:continue
    assert 0<=ptr<len(r)
    step=16 if f&1 else 8
    for j in range(n):
        iv,lv,sp=struct.unpack_from('<HHH',r,ptr+step*j);assert 0<lv<=100 and 0<sp<=411
        if sp in cands:rosters.append(dict(trainer=i,trainer_name=name,level=lv,species=sp,party_format=f,slot=j))
targets={x['trainer'] for x in rosters};groups=[u(0x316758+i*4) for i in range(43)]+[0x316758];locations=[]
for g in range(43):
    for n,p in enumerate(range(groups[g],groups[g+1],4)):
        h=u(p);e=u(h+4)
        if not 0<=e<len(r) or not r[e]:continue
        o=u(e+4)
        if not 0<=o<len(r):continue
        for i in range(r[e]):
            a=o+24*i;s=u(a+16)
            if not 0<=s<len(r) or r[s]!=0x5c:continue
            t=r[s+1];tid=struct.unpack_from('<H',r,s+2)[0]
            if tid not in targets:continue
            np=u(0x3b86d4+r[h+20]*4);name=decode(r[np:np+32])
            locations.append(dict(trainer=tid,map=[g,n],map_label=name,coordinate=struct.unpack_from('<hh',r,a+4),script_offset=hex(s),trainerbattle_type=t))
report=dict(trainer_records_checked=743,evolution_record_base='0x21615c',evolutions=evolutions,roster_matches=rosters,direct_trainerbattle_map_object_matches=locations,
    limitations='Direct trainerbattle-map-object match only, no claim of later trainer reachability. Dummy trainer parties are not proof of intended use. No ROM/save changes.')
Path(args.out).write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print(len(rosters),locations)
