"""Read-only cross-check: published community reference -> original April 2018 species records.
Does not read or write an emulator save or modify the ROM."""
import argparse, hashlib, json, struct, re
from pathlib import Path
from collections import defaultdict
def sha(x): return hashlib.sha256(x).hexdigest()
def lz(r,p,n):
    assert 0<=p<len(r)-4 and r[p]==0x10
    size=int.from_bytes(r[p+1:p+4],'little'); assert size==n,(hex(p),size,n)
    out=bytearray();p+=4
    while len(out)<size:
        mask=r[p];p+=1
        for bit in range(7,-1,-1):
            if len(out)==size:break
            if mask>>bit&1:
                a,b=r[p:p+2];p+=2
                d=((a&15)<<8|b)+1; count=(a>>4)+3
                assert d<=len(out),(hex(p),d,len(out),size)
                for _ in range(min(count,size-len(out))):out.append(out[-d])
            else:out.append(r[p]);p+=1
    return bytes(out)
def obj(r,base,i,n):
    p=struct.unpack_from('<I',r,base+8*i)[0]-0x8000000
    return lz(r,p,n),p
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('rom');ap.add_argument('community_json');ap.add_argument('--charmap',required=True);ap.add_argument('--out',default='.')
    args=ap.parse_args();out=Path(args.out);out.mkdir(exist_ok=True,parents=True)
    r=Path(args.rom).read_bytes();j=Path(args.community_json).read_bytes();data=json.loads(j)
    assert sha(r)=='f7165eb62287e21ec8b7fd3bc54dedb6cdff7c08782567b0ff5597ac63de7ef1'
    # Japanese character mapping from pret/pokefirered; native name records are 8 bytes.
    mapping={k:int(v,16) for k,v in re.findall(r"^'([^'])'\s*=\s*([0-9A-F]{2})\s*$",Path(args.charmap).read_text(),re.M)}
    stats=0x21118c; F=0x1f4690;B=0x1f5b30;P=0x1f68f0
    bystats=defaultdict(list)
    for i in range(1,412):
        b=r[stats+i*28:stats+i*28+6]
        if all(b):bystats[b].append(i)
    placeholder=[obj(r,b,164,n)[0] for b,n in [(F,2048),(B,2048),(P,32)]]
    result=[];assets={}
    for entry in data:
        hp,atk,defn,spa,spd,spe=entry['basestats']
        matched=bystats[bytes([hp,atk,defn,spe,spa,spd])]
        assert len(matched)==1,(entry['name'],matched)
        i=matched[0]
        encoded=bytes(mapping[c] for c in entry['name'])+b'\xff'
        assert r[0x1060ba0+i*8:0x1060ba8+i*8].startswith(encoded),(i,entry['name'])
        try:
            front,fo=obj(r,F,i,2048);back,bo=obj(r,B,i,2048);pal,po=obj(r,P,i,32)
        except AssertionError as error:
            result.append(dict(name=entry['name'],internal_species_id=i,stats=entry['basestats'],standard_sprite_check_exception=str(error)))
            continue
        assets[i]=(front,back,pal)
        result.append(dict(name=entry['name'],internal_species_id=i,stats=entry['basestats'],
            front_sha256=sha(front),back_sha256=sha(back),palette_sha256=sha(pal),
            front_offset=hex(fo),back_offset=hex(bo),palette_offset=hex(po),
            front_is_question_placeholder=front==placeholder[0],back_is_question_placeholder=back==placeholder[1],community_move_ids=len(entry['move_ids'])))
    assert len({p['internal_species_id'] for p in result})==len(result)==len(bystats)==313
    controls=[]
    for i,name in [(164,'Shunpu'),(210,'Meadoa')]:
        assert r[stats+i*28:stats+(i+1)*28]==bytes(28)
        a=[obj(r,b,i,n)[0] for b,n in [(F,2048),(B,2048),(P,32)]]
        assert a==placeholder
        assets[i]=a; controls.append({'id':i,'name':name,'zero_stats':True,'front_back_question_placeholder':True})
    # The guide explicitly says not obtainable for 22,23,70,116; it omits
    # individual acquisition lines for the remaining original-data candidates.
    # No claim of intended map, encounter, or story role.
    chosen=[22,23,70,116,153,158,159,160,218,222,310,311,347,356,360,394,164,210]
    report=dict(source_rom_sha256=sha(r),community_json_sha256=sha(j),data_source='https://github.com/pit-true/gyakubikiPD/blob/main/all_pokemon_data.json',
      native_species_ids_checked=411,defined_stat_records=313,zero_or_incomplete_stat_records=98,
      exact_unique_community_stat_matches=len(result),exact_native_name_matches=len(result),
      valid_lz_front_back_palette_records=len(assets)-len(controls),
      matches_question_placeholder_front=sum(p.get('front_is_question_placeholder',False) for p in result),
      matches_question_placeholder_back=sum(p.get('back_is_question_placeholder',False) for p in result),
      controls=controls,community_moves_not_yet_compared=True,shown_ids=chosen,
      native_data=result)
    (out/'results.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    print({k:v for k,v in report.items() if k!='native_data'})
    from PIL import Image,ImageDraw,ImageFont
    def render(raw,pal):
        colors=[(v&31, v>>5&31,v>>10&31) for v in struct.unpack('<16H',pal)]
        colors=[tuple((v<<3)|(v>>2) for v in c) for c in colors]
        im=Image.new('RGBA',(64,64)); pix=im.load()
        for tile in range(64):
            for y in range(8):
                for x in range(8):
                    b=raw[tile*32+y*4+x//2]; idx=b>>4 if x&1 else b&15
                    pix[tile%8*8+x,tile//8*8+y]=(*colors[idx],255 if idx else 0)
        return im.resize((128,128),Image.Resampling.NEAREST)
    W,H=1200,5*186+92; im=Image.new('RGB',(W,H),'#e9edf4');d=ImageDraw.Draw(im)
    try: font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16);big=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24)
    except OSError:font=big=None
    d.text((24,16),'Procyon: original April 2018 data, not a new build',font=big,fill='#14213b')
    d.text((24,50),'Original sprite pairs  •  313 name/stat matches  •  2 blank-slot controls  •  romanization provisional',font=font,fill='#334766')
    # 4 columns of pairs, scale to 110 each
    labels={22:'Shoubuna',23:'Zebattle',70:'Hantama',116:'Voltef',153:'Reetin',154:'Reetail',158:'Aktashi',159:'Rekuore',160:'Tateboshi',218:'Homurosoku',222:'Waragashira',310:'Dankansu',311:'Dosamon',347:'Stortus',356:'Seldy',360:'Presenta',394:'Shamon',164:'Shunpu (blank)',210:'Meadoa (blank)'}
    for ci,i in enumerate(chosen):
        x=ci%4*300+12; y=ci//4*186+82
        d.rounded_rectangle((x,y,x+286,y+174),radius=10,fill='#fff')
        front,back,pal=assets[i]; 
        for offset,raw in [(6,front),(146,back)]:
            sp=render(raw,pal); im.paste(sp,(x+offset,y+26),sp)
        d.text((x+10,y+6),f'ID {i}  {labels[i]}',font=font,fill='#17233d' if i not in (164,210) else '#962a2a')
        d.text((x+45,y+154),'Front',font=font,fill='#526478');d.text((x+180,y+154),'Back',font=font,fill='#526478')
    im.save(out/'Original_2018_Leftover_Sprites.png')
if __name__=='__main__':main()
