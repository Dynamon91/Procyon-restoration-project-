"""Read-only native encounter audit for selected original-data candidates."""
import argparse,struct,re,json,hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('rom');p.add_argument('charmap');p.add_argument('--out',default='encounter-summary.json');args=p.parse_args()
r=Path(args.rom).read_bytes();assert hashlib.sha256(r).hexdigest()=='f7165eb62287e21ec8b7fd3bc54dedb6cdff7c08782567b0ff5597ac63de7ef1'
m={int(v,16):k for k,v in re.findall(r"^'([^'])'\s*=\s*([0-9A-F]{2})\s*$",Path(args.charmap).read_text(),re.M)}
u=lambda p:struct.unpack_from('<I',r,p)[0]-0x8000000
def mapname(g,n):
    header=u(u(0x316758+g*4)+n*4);sec=r[header+20];pointer=u(0x3b86d4+sec*4)
    name=r[pointer:].split(b'\xff',1)[0];assert len(name)<32
    return ''.join(m.get(x,'?') for x in name)
candidates=[22,23,70,116,153,158,159,160,218,222,310,311,347,356,360,394,164,210]
start,end=0x390b34,0x391584;assert r[end:end+20]==bytes.fromhex('ffff000000000000000000000000000000000000')
matches=[];zero=[];nhead=0;slots=0
for a in range(start,end,20):
    g,n,res,*ptr=struct.unpack_from('<BBH4I',r,a)
    assert res==0 and any(ptr)
    nhead+=1
    for i,addr in enumerate(ptr):
        if not addr:continue
        rate,table=struct.unpack_from('<B3xI',r,addr-0x8000000)
        for k in range((12,5,5,10)[i]):
            off=table-0x8000000+k*4;lo,hi,sp=struct.unpack_from('<BBH',r,off)
            assert 0<lo<=hi<=100 and 0<=sp<=411
            slots+=1
            if sp==0:zero.append({'map':[g,n],'kind':i,'slot':k,'offset':hex(off)})
            if sp not in candidates:continue
            matches.append(dict(species=sp,map=[g,n],map_name=mapname(g,n),kind=['land','water','rock','fishing'][i],slot=k,level_range=[lo,hi],encounter_rate=rate,slot_offset=hex(off),header_offset=hex(a),map_zero_not_normal_evidence=(g,n)==(0,0)))
assert nhead==132
report={'source_sha256':hashlib.sha256(r).hexdigest(),'number_of_headers':nhead,'slots_checked':slots,'native_zero_species_slots':zero,'candidates':candidates,
    'native_nonzero_map_matches':[x for x in matches if not x['map_zero_not_normal_evidence']],
    'map_zero_entries_excluded':[x for x in matches if x['map_zero_not_normal_evidence']],
    'warning':'Map table presence is not proof of reachable encounters, rods, field HM access, or intended later narrative. No ROM/save modification.'}
Path(args.out).write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print(nhead, slots, len(zero), len(report['native_nonzero_map_matches']))
