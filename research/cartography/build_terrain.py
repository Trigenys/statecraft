"""Natural Earth real shaded relief and real place labels aligned to the verified pick grid.
No invented elevation or country data. 50m raster is a base map, not local DEM.
"""
import argparse,hashlib,json,tempfile,urllib.request,zipfile
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import geopandas as gpd
import rasterio
from rasterio.enums import Resampling
from rasterio.windows import from_bounds
from rasterio.features import rasterize
from rasterio.transform import from_bounds as grid_from_bounds,rowcol
from shapely.geometry import box
URL='https://naturalearth.s3.amazonaws.com/50m_raster/HYP_50M_SR_W.zip'
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load_archive(path):
    if not path.exists():
        temp=path.with_suffix('.partial')
        with urllib.request.urlopen(URL,timeout=120) as src,temp.open('wb') as dst:
            while chunk:=src.read(1024*1024):dst.write(chunk)
        temp.replace(path)
def labels(places,meta,mask,out):
    w,h=meta['width'],meta['height'];bounds=meta['bounds']
    grid=grid_from_bounds(*bounds,w,h)
    layer=Image.new('RGBA',(w,h));draw=ImageDraw.Draw(layer)
    font=ImageFont.truetype(FONT,24 if meta['name']=='central-africa' else 28)
    occupied=[];chosen=[]
    candidates=[]
    for _,row in places.iterrows():
        if row.geometry is None or row.geometry.geom_type!='Point' or not box(*bounds).contains(row.geometry):continue
        label=str(row.get('NAME',row.get('name','')));rank=int(row.get('SCALERANK',row.get('scalerank',99)))
        cap=bool(row.get('ADM0CAP',row.get('adm0cap',0))==1)
        if not label or label=='nan' or (meta['name']=='world' and not cap):continue
        if meta['name']!='world' and not cap and rank>5 and label not in ('Douala','Bamenda','Garoua','Maroua'):continue
        y,x=rowcol(grid,row.geometry.x,row.geometry.y)
        if not (0<=x<w and 0<=y<h) or mask[y,x]==0:continue
        candidates.append((not cap,rank,label,int(x),int(y),cap))
    for _,rank,label,x,y,cap in sorted(candidates):
        text_box=draw.textbbox((x+10,y-13),label,font=font,stroke_width=2)
        padded=(min(x-8,text_box[0]-5),min(y-8,text_box[1]-5),text_box[2]+5,max(y+8,text_box[3]+5))
        if padded[0]<0 or padded[1]<0 or padded[2]>=w or padded[3]>=h:continue
        if any(not (padded[2]<q[0] or padded[0]>q[2] or padded[3]<q[1] or padded[1]>q[3]) for q in occupied):continue
        occupied.append(padded)
        radius=6 if cap else 4
        draw.ellipse((x-radius,y-radius,x+radius,y+radius),fill='#dfbf83' if cap else '#f4efe5',outline='#14232c',width=2)
        draw.text((x+10,y-13),label,font=font,fill='#f4efe5',stroke_width=2,stroke_fill='#14232c')
        chosen.append({'name':label,'x':x,'y':y,'capital':cap})
    assert chosen
    layer.save(out/'labels.png')
    return chosen
def main():
    p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--data',type=Path,required=True);a=p.parse_args()
    archive=a.cache/'HYP_50M_SR_W.zip';load_archive(archive)
    places=gpd.read_file('zip://'+str((a.cache/'places-10m.zip').resolve())).to_crs('EPSG:4326')
    rivers=gpd.read_file('zip://'+str((a.cache/'rivers-10m.zip').resolve())).to_crs('EPSG:4326')
    with tempfile.TemporaryDirectory() as tmp,zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        tif=[n for n in z.namelist() if n.lower().endswith(('.tif','.tiff'))];assert len(tif)==1,tif
        path=Path(tmp)/Path(tif[0]).name
        path.write_bytes(z.read(tif[0]))
        for n in z.namelist():
            if n.lower().endswith(('.tfw','.tifw','.prj')): (Path(tmp)/Path(n).name).write_bytes(z.read(n))
        with rasterio.open(path) as src:
            assert src.count>=3 and (src.width,src.height)==(10800,5400),(src.width,src.height)
            assert all(abs(x-y)<0.1 for x,y in zip(src.bounds,(-180,-90,180,90))),src.bounds
            if src.crs is not None:assert src.crs.to_epsg()==4326,src.crs
            for out in sorted(a.data.iterdir()):
                if not (out/'map.json').is_file():continue
                meta=json.loads((out/'map.json').read_text());w,h=meta['width'],meta['height']
                # Exact geographic grid, not a crop based on display pixels.
                window=from_bounds(*meta['bounds'],transform=src.transform)
                image=src.read([1,2,3],window=window,out_shape=(3,h,w),resampling=Resampling.bilinear).transpose(1,2,0)
                assert image.dtype==np.uint8
                rgb=np.asarray(Image.open(out/'ids.png').convert('RGB')).astype(np.uint16)
                ids=rgb[:,:,0]+256*rgb[:,:,1]
                terrain=image.copy()
                # Natural Earth palette remains legible; soften ocean and low-saturation terrain.
                terrain=(terrain.astype(np.float32)*.92+np.array([12,18,19],dtype=np.float32)*.08).astype(np.uint8)
                b=box(*meta['bounds'])
                shapes=[(g.intersection(b),1) for g in rivers.geometry if g is not None and not g.is_empty and g.intersects(b)]
                river_mask=rasterize(shapes,out_shape=(h,w),transform=grid_from_bounds(*meta['bounds'],w,h),fill=0,dtype='uint8') if shapes else np.zeros((h,w),np.uint8)
                terrain[(river_mask>0)&(ids>0)]=[80,133,156]
                Image.fromarray(terrain).save(out/'terrain.png')
                chosen=labels(places,meta,ids,out)
                meta['terrain']={'source':URL,'upstream_version':'3.2.0','archive_sha256':sha(archive),'source_dimensions':[src.width,src.height],'resolution_limit':'50m shaded-relief raster, no local DEM','license':'Natural Earth public domain','labels':chosen}
                for n in ('terrain.png','labels.png'):meta['files'][n]=sha(out/n)
                (out/'map.json').write_text(json.dumps(meta,sort_keys=True,ensure_ascii=False),encoding='utf-8')
                print(out.name,len(chosen),'real city labels')
if __name__=='__main__':main()
