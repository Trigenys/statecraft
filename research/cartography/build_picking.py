"""Compile real country polygons to separate visual and lossless ID textures.
Regional and world display packs share the same source-feature key; not legal territory IDs.
"""
import argparse,hashlib,json
from pathlib import Path
import geopandas as gpd
import numpy as np
from PIL import Image
from rasterio.features import rasterize
from rasterio.transform import from_bounds,rowcol
from shapely import make_valid
from shapely.geometry import box
from shapely.ops import unary_union

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def polygons(g):
    if g.geom_type in ('Polygon','MultiPolygon'):return g
    if hasattr(g,'geoms'):
        parts=[p for x in g.geoms if (p:=polygons(x)) is not None and not p.is_empty]
        return unary_union(parts) if parts else None
    return None

def build(source,out,name,bounds,width,height):
    out.mkdir(parents=True,exist_ok=True)
    f=gpd.read_file('zip://'+str(source.resolve())).to_crs('EPSG:4326')
    shapes=[];records={};clip=box(*bounds)
    for idx,row in f.iterrows():
        if row.geometry is None or row.geometry.is_empty or not row.geometry.intersects(clip):continue
        g=polygons(make_valid(row.geometry).intersection(clip))
        if g is None or g.is_empty:continue
        code=str(row['ADM0_A3']);label=str(row['NAME_EN'] or row['NAME'])
        if label=='nan':label=str(row['NAME'])
        key=int(idx)+1
        assert 0<key<65536 and key not in records
        records[key]={'source_key':f'NE10:{code}:{idx}','code':code,'label':label}
        shapes.append((g,key))
    transform=from_bounds(*bounds,width,height)
    ids=rasterize(shapes,out_shape=(height,width),transform=transform,fill=0,dtype='uint16',all_touched=False)
    assert ids.max()>0
    mask=np.zeros((height,width,3),dtype=np.uint8)
    mask[:,:,0]=ids&255;mask[:,:,1]=ids>>8
    Image.fromarray(mask).save(out/'ids.png')
    # Deliberately a geographic political view, not a shaded-relief claim.
    colors=np.zeros((max(records)+1,3),dtype=np.uint8);colors[0]=(31,61,75)
    for i,rec in records.items():
        h=hashlib.sha256(rec['source_key'].encode()).digest()
        colors[i]=(105+h[0]%45,126+h[1]%35,102+h[2]%36)
    pixels=colors[ids]
    border=np.zeros_like(ids,dtype=bool)
    border[1:]|=ids[1:]!=ids[:-1];border[:,1:]|=ids[:,1:]!=ids[:,:-1]
    pixels[border&(ids!=0)]=(213,199,160)
    Image.fromarray(pixels).save(out/'political.png')
    # Country fixtures use interior coordinates, not arbitrary synthetic regions.
    tests=[]
    points=[('CMR',11.52,3.87),('NGA',7.4,9.1),('GAB',9.46,.39),('TCD',15.05,12.13)]
    if name=='world':points.extend([('FRA',2.35,48.86),('BRA',-47.88,-15.79),('JPN',139.69,35.69)])
    for code,lon,lat in points:
        y,x=rowcol(transform,lon,lat)
        assert 0<=x<width and 0<=y<height
        key=int(ids[y,x]);assert key and records[key]['code']==code,(name,code,records.get(key))
        tests.append(dict(x=int(x),y=int(y),id=key,code=code))
    yy,xx=np.where(ids==0);assert len(xx)
    tests.append(dict(x=int(xx[len(xx)//2]),y=int(yy[len(yy)//2]),id=0,code='OCEAN'))
    visible={str(i):records[i] for i in sorted(set(int(x) for x in np.unique(ids))-{0})}
    dropped=[records[i] for i in sorted(set(records)-{int(x) for x in np.unique(ids)})]
    meta={'name':name,'width':width,'height':height,'bounds':bounds,'crs':'EPSG:4326','source_sha256':digest(source),'license':'Natural Earth public domain; de facto boundaries','id_encoding':'R=low byte, G=high byte, B=0; nearest; 0=ocean','countries':visible,'not_resolved_at_this_resolution':dropped,'tests':tests,'files':{x:digest(out/x) for x in ('ids.png','political.png')}}
    (out/'map.json').write_text(json.dumps(meta,sort_keys=True,ensure_ascii=False),encoding='utf-8')
    print(name,len(visible),'display features;',len(dropped),'below resolution')
def main():
    p=argparse.ArgumentParser();p.add_argument('--archive',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    build(a.archive,a.out/'world','world',[-180,-90,180,90],4096,2048)
    build(a.archive,a.out/'central-africa','central-africa',[3,-2,21,16],2048,2048)
if __name__=='__main__':main()
