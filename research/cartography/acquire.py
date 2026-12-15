"""MAP-02/03 candidate: acquire real Natural Earth layers, validate and produce clipped LOD packs.
Run offline from --cache after acquisition; no runtime network dependency.
"""
import argparse,hashlib,json,zipfile,urllib.request
from pathlib import Path
import geopandas as gpd
from shapely.geometry import box,mapping
from shapely import make_valid
ROOT=Path(__file__).resolve().parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
def main():
    p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--offline',action='store_true');p.add_argument('--lock',type=Path);args=p.parse_args()
    args.cache.mkdir(parents=True,exist_ok=True);args.out.mkdir(parents=True,exist_ok=True)
    spec=json.loads((ROOT/'sources.json').read_text());bounds=box(*spec['bbox'])
    locked=json.loads(args.lock.read_text()) if args.lock else None
    if locked is not None:assert set(locked)=={x['id'] for x in spec['layers']}
    entries=[]
    for src in spec['layers']:
        file=args.cache/(src['id']+'.zip')
        if not file.exists():
            if args.offline:raise FileNotFoundError(file)
            tmp=file.with_suffix('.partial')
            with urllib.request.urlopen(src['url'],timeout=90) as response,tmp.open('wb') as out:
                while data:=response.read(1024*1024):out.write(data)
            tmp.replace(file)
        checksum=sha(file)
        if locked is not None:assert locked[src['id']]==checksum,src['id']
        with zipfile.ZipFile(file) as z:
            assert z.testzip() is None
            names=z.namelist()
            assert len([n for n in names if n.lower().endswith('.shp')])==1
            metadata={n:z.read(n).decode('utf-8','replace')[:1000] for n in names if n.lower().endswith('.version.txt')}
        frame=gpd.read_file('zip://'+str(file.resolve()))
        assert frame.crs is not None,src['id']
        frame=frame.to_crs('EPSG:4326')
        features=[]
        expected={'countries':{'Polygon','MultiPolygon'},'rivers':{'LineString','MultiLineString'},'places':{'Point','MultiPoint'}}[src['theme']]
        for idx,row in frame.iterrows():
            geom=row.geometry
            if geom is None or geom.is_empty or not geom.intersects(bounds):continue
            if not geom.is_valid:geom=make_valid(geom)
            geom=geom.intersection(bounds)
            if geom.is_empty:continue
            if geom.geom_type not in expected:continue
            assert geom.is_valid
            # IDs are display-layer source keys, not institutional identities.
            name=next((str(row[k]) for k in ('NAME_EN','NAME','name','ADMIN','name_en') if k in row and isinstance(row[k],str) and row[k]),'')
            code=next((str(row[k]) for k in ('ADM0_A3','ISO_A3','SOV_A3') if k in row and isinstance(row[k],str) and row[k]),'')
            props={'display_id':src['id']+':'+str(idx),'name':name,'country_code':code}
            features.append({'type':'Feature','properties':props,'geometry':mapping(geom)})
        assert features,src['id']
        if src['theme']=='countries':assert any(f['properties']['country_code']=='CMR' or f['properties']['name']=='Cameroon' for f in features),'Cameroon missing'
        path=args.out/(src['id']+'.geojson');write(path,{'type':'FeatureCollection','features':features})
        entries.append(dict(src,archive_sha256=checksum,upstream_metadata=metadata,output=path.name,output_sha256=sha(path),feature_count=len(features)))
    write(args.out/'manifest.json',{'status':'VISUAL_GEOMETRY_CANDIDATE_NOT_LEGAL_PACK','bbox':spec['bbox'],'crs':'EPSG:4326','locked':locked is not None,'layers':entries})
    write(args.out/'observed-source-digests.json',{e['id']:e['archive_sha256'] for e in entries})
    print(json.dumps({e['id']:e['feature_count'] for e in entries},indent=2))
if __name__=='__main__':main()
