"""Build Cameroon ADM1 visual pack from Natural Earth; retain parent and source identity.
No administrative or political eligibility inferred from visual geometry.
"""
import argparse,json,urllib.request,zipfile,hashlib
from pathlib import Path
import geopandas as gpd
import numpy as np
from PIL import Image
from shapely import make_valid
from shapely.ops import unary_union
from rasterio.features import rasterize
from rasterio.transform import from_bounds,rowcol
from scipy.ndimage import distance_transform_edt,maximum_position
from build_picking import polygons,digest
URL='https://naturalearth.s3.amazonaws.com/10m_cultural/ne_10m_admin_1_states_provinces.zip'
EXPECTED={'CM-AD','CM-CE','CM-EN','CM-ES','CM-LT','CM-NO','CM-NW','CM-OU','CM-SU','CM-SW'}
FR={'CM-AD':'Adamaoua','CM-CE':'Centre','CM-EN':'Extrême-Nord','CM-ES':'Est','CM-LT':'Littoral','CM-NO':'Nord','CM-NW':'Nord-Ouest','CM-OU':'Ouest','CM-SU':'Sud','CM-SW':'Sud-Ouest'}
def acquire(cache):
    archive=cache/'admin1-10m.zip'
    if not archive.exists():
        tmp=archive.with_suffix('.partial')
        with urllib.request.urlopen(URL,timeout=120) as src,tmp.open('wb') as out:
            while chunk:=src.read(1024*1024):out.write(chunk)
        tmp.replace(archive)
    with zipfile.ZipFile(archive) as z:assert z.testzip() is None
    return archive
def main():
    p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--data',type=Path,required=True);a=p.parse_args()
    archive=acquire(a.cache)
    countries=gpd.read_file('zip://'+str((a.cache/'countries-10m.zip').resolve())).to_crs('EPSG:4326')
    parent=countries[countries.ADM0_A3=='CMR'];assert len(parent)==1
    parent_shape=make_valid(parent.geometry.iloc[0]);parent_idx=int(parent.index[0])
    parent_key=f'NE10:CMR:{parent_idx}'
    admin=gpd.read_file('zip://'+str(archive.resolve())).to_crs('EPSG:4326')
    admin.columns=[str(x).lower() for x in admin.columns]
    subset=admin[admin.adm0_a3=='CMR'].copy()
    assert len(subset)==10 and set(subset.iso_3166_2)==EXPECTED,subset[['name','iso_3166_2']].to_string()
    assert subset.iso_3166_2.is_unique
    w,s,e,n=parent_shape.bounds;bounds=[w-.65,s-.65,e+.65,n+.65]
    height=2048;width=round(height*(bounds[2]-bounds[0])/(bounds[3]-bounds[1]))
    grid=from_bounds(*bounds,width,height)
    parent_mask=rasterize([(parent_shape,1)],out_shape=(height,width),transform=grid,fill=0,dtype='uint8')
    ids=np.zeros(parent_mask.shape,np.uint16);coverage=np.zeros(parent_mask.shape,np.uint8);records={}
    for i,(_,row) in enumerate(subset.sort_values('iso_3166_2').iterrows(),1):
        code=row.iso_3166_2
        geom=polygons(make_valid(row.geometry).intersection(parent_shape))
        assert geom is not None and not geom.is_empty and geom.is_valid
        mask=rasterize([(geom,1)],out_shape=ids.shape,transform=grid,fill=0,dtype='uint8')
        coverage+=mask
        ids[mask>0]=i
        records[str(i)]={'source_key':f'NE10ADM1:{code}:{row.adm1_code}','code':code,'label':FR[code],'source_name':str(row['name']),'parent_source_key':parent_key,'parent_code':'CMR','parent_label':'Cameroun','level':'ADM1'}
    assert not np.any((ids>0)&(parent_mask==0))
    assert set(np.unique(ids))==set(range(11))
    gaps=int(np.count_nonzero((parent_mask>0)&(ids==0)))
    overlaps=int(np.count_nonzero(coverage>1))
    land=int(parent_mask.sum())
    # Expose discrepancies; never silently fill them with a guessed region.
    assert gaps/land<.03 and overlaps/land<.005,(gaps,overlaps,land)
    ids[coverage>1]=0
    assert set(np.unique(ids))==set(range(11))
    edges=np.zeros(ids.shape,bool);h=ids[:,1:]!=ids[:,:-1];v=ids[1:,:]!=ids[:-1,:]
    edges[:,1:]|=h;edges[:,:-1]|=h;edges[1:,:]|=v;edges[:-1,:]|=v
    distance=distance_transform_edt(~edges)
    tests=[]
    for i,(y,x) in zip(range(1,11),maximum_position(distance,labels=ids,index=list(range(1,11)))):
        assert ids[y,x]==i
        tests.append({'x':int(x),'y':int(y),'id':i,'code':records[str(i)]['code']})
    # Outside the national outline, no neighboring country is falsely selectable as a region.
    y,x=next((int(y),int(x)) for y,x in zip(*np.where(parent_mask==0)))
    tests.append({'x':x,'y':y,'id':0,'code':'OUTSIDE'})
    for code,lon,lat in [('CM-LT',9.704,4.051),('CM-CE',11.52,3.87),('CM-NO',13.39,9.30),('CM-EN',14.32,10.59)]:
        y,x=rowcol(grid,lon,lat);i=int(ids[y,x])
        assert i>0 and records[str(i)]['code']==code,(code,i)
        tests.append({'x':int(x),'y':int(y),'id':i,'code':code})
    out=a.data/'cameroon-admin1';out.mkdir(parents=True,exist_ok=True)
    mask=np.zeros((*ids.shape,3),np.uint8);mask[:,:,0]=ids&255;mask[:,:,1]=ids>>8
    Image.fromarray(mask).save(out/'ids.png')
    colors=np.zeros((11,3),np.uint8);colors[0]=(31,61,75)
    for i in range(1,11):
        b=hashlib.sha256(records[str(i)]['source_key'].encode()).digest()
        colors[i]=(105+b[0]%45,126+b[1]%35,102+b[2]%36)
    pixels=colors[ids];pixels[edges&(ids>0)]=(213,199,160)
    Image.fromarray(pixels).save(out/'political.png')
    meta={'name':'cameroon-admin1','level':'ADM1','parent_code':'CMR','parent_source_key':parent_key,'width':width,'height':height,'bounds':bounds,'crs':'EPSG:4326','source_url':URL,'source_sha256':digest(archive),'parent_archive_sha256':digest(a.cache/'countries-10m.zip'),'license':'Natural Earth public domain; display only','id_encoding':'R=low byte, G=high byte, B=0; nearest; 0=outside/unresolved','countries':records,'not_resolved_at_this_resolution':[],'tests':tests,'coverage':{'parent_pixels':land,'unassigned_pixels':gaps,'overlap_pixels_excluded':overlaps},'files':{x:digest(out/x) for x in ('ids.png','political.png')}}
    (out/'map.json').write_text(json.dumps(meta,sort_keys=True,ensure_ascii=False),encoding='utf-8')
    print('ADM1 Cameroon:',len(records),'regions,',len(tests),'fixtures;',gaps,'unassigned pixels;',overlaps,'excluded overlaps')
if __name__=='__main__':main()
