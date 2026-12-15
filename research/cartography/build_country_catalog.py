"""Read-only country catalog from the locked map sources and pinned flag-icons artwork.
No inferred legal eligibility; the lab intentionally has zero playable countries.
"""
import argparse,json,hashlib,urllib.request,zipfile,re
from pathlib import Path
import geopandas as gpd
import cairosvg
from build_picking import digest
FLAG_REV='be7326a805e1b9fbcc0afcce17cbe4fc5782ec57'
FLAG_URL=f'https://github.com/lipis/flag-icons/archive/{FLAG_REV}.zip'
def field(row,key):
    v=row.get(key,'')
    return v.strip() if isinstance(v,str) and v.strip() not in ('','-99','nan') else None
def main():
    p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--data',type=Path,required=True);a=p.parse_args()
    country_archive=a.cache/'countries-10m.zip';place_archive=a.cache/'places-10m.zip'
    countries=gpd.read_file('zip://'+str(country_archive.resolve()))
    places=gpd.read_file('zip://'+str(place_archive.resolve()))
    countries.columns=[str(x).upper() for x in countries.columns]
    places.columns=[str(x).upper() for x in places.columns]
    capitals={}
    for _,row in places.iterrows():
        if row.get('ADM0CAP',0)!=1:continue
        code=field(row,'ADM0_A3');name=field(row,'NAME')
        if code and name:capitals.setdefault(code,set()).add(name)
    flags=a.cache/'flag-icons.zip'
    if not flags.exists():
        temp=flags.with_suffix('.partial')
        with urllib.request.urlopen(FLAG_URL,timeout=90) as src,temp.open('wb') as dst:
            while chunk:=src.read(1024*1024):dst.write(chunk)
        temp.replace(flags)
    out=a.data/'country-catalog';out.mkdir(parents=True,exist_ok=True)
    records={};flag_hashes={}
    world=json.loads((a.data/'world/map.json').read_text())
    all_records=list(world['countries'].values())+world['not_resolved_at_this_resolution']
    with zipfile.ZipFile(flags) as z:
        prefix=f'flag-icons-{FLAG_REV}/'
        license=z.read(prefix+'LICENSE')
        assert b'MIT License' in license and b'Panayiotis Lipiridis' in license
        (out/'LICENSE.flag-icons').write_bytes(license)
        for rec in all_records:
            key=rec['source_key'];code=rec['code'];idx=int(key.rsplit(':',1)[1])
            row=countries.loc[idx]
            assert row['ADM0_A3']==code
            iso=field(row,'ISO_A2')
            country_flags=None
            if iso and re.fullmatch('[A-Z]{2}',iso):
                svg_name=prefix+'flags/4x3/'+iso.lower()+'.svg'
                if svg_name in z.namelist():
                    raw=z.read(svg_name)
                    stem=iso.lower()
                    if stem not in flag_hashes:
                        (out/(stem+'.svg')).write_bytes(raw)
                        cairosvg.svg2png(bytestring=raw,write_to=str(out/(stem+'.png')),output_width=160,output_height=120)
                        flag_hashes[stem]={'svg_sha256':digest(out/(stem+'.svg')),'png_sha256':digest(out/(stem+'.png'))}
                    country_flags=stem+'.png'
            cap=sorted(capitals.get(code,set()))
            records[key]={'source_key':key,'code':code,'name_fr':field(row,'NAME_FR') or rec['label'],'name_en':rec['label'],'continent':field(row,'CONTINENT'),'capital_candidates':cap,'flag':country_flags,'eligibility':'UNQUALIFIED','legal_pack':None,'political_context':None}
    assert len(records)==len(all_records)
    cm=[v for v in records.values() if v['code']=='CMR']
    assert len(cm)==1 and cm[0]['flag']=='cm.png' and len(cm[0]['capital_candidates'])==1 and cm[0]['capital_candidates'][0].casefold() in ('yaoundé','yaounde')
    meta={'status':'DISPLAY_ONLY_NO_PLAYABLE_COUNTRY','sources':{'countries_sha256':digest(country_archive),'places_sha256':digest(place_archive),'flags_revision':FLAG_REV,'flags_archive_sha256':digest(flags),'flags_license':'MIT'},'flags':flag_hashes,'records':records}
    (out/'catalog.json').write_text(json.dumps(meta,sort_keys=True,ensure_ascii=False),encoding='utf-8')
    print('Country catalog',len(records),'records;',len(flag_hashes),'flag assets; zero eligible')
if __name__=='__main__':main()
