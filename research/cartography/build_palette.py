"""Offline Compatibility-profile alternative to OpenGS GPU SDF generation.
Exact ID texture is unchanged. The distance is only a cosmetic unsigned pixel distance.
"""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('data',type=Path);a=p.parse_args()
    for out in sorted(a.data.iterdir()):
        if not (out/'map.json').is_file():continue
        meta=json.loads((out/'map.json').read_text())
        mask_path=out/'ids.png';before=sha(mask_path)
        rgb=np.asarray(Image.open(mask_path).convert('RGB')).astype(np.uint16)
        ids=rgb[:,:,0]+256*rgb[:,:,1]
        edges=np.zeros(ids.shape,dtype=bool)
        horizontal=ids[:,1:]!=ids[:,:-1];vertical=ids[1:,:]!=ids[:-1,:]
        edges[:,1:]|=horizontal;edges[:,:-1]|=horizontal
        edges[1:,:]|=vertical;edges[:-1,:]|=vertical
        assert edges.any()
        distance=distance_transform_edt(~edges)
        encoded=np.rint(np.minimum(distance,128.0)*255.0/128.0).astype(np.uint8)
        sdf=np.zeros((*ids.shape,3),dtype=np.uint8);sdf[:,:,2]=encoded
        assert np.all(encoded[edges]==0)
        assert np.any(encoded>0)
        Image.fromarray(sdf).save(out/'country-sdf.png')
        countries=meta['countries'];max_id=max(map(int,countries));rows=max(1,(max_id+256)//256)
        colors=np.zeros((rows*3,256,3),dtype=np.uint8)
        for key,record in countries.items():
            i=int(key);x=i&255;y=i>>8
            h=hashlib.sha256(record['source_key'].encode()).digest()
            colors[y,x]=[105+h[0]%45,126+h[1]%35,102+h[2]%36]
            colors[y+rows,x]=[223,207,168]
        Image.fromarray(colors).save(out/'palette.png')
        assert sha(mask_path)==before
        meta['palette']={'width':256,'rows_per_bank':rows,'banks':['primary','border','selection'],'max_id':max_id,'distance_range_px':128,'status':'DISPLAY_ONLY'}
        for n in ('country-sdf.png','palette.png'):meta['files'][n]=sha(out/n)
        (out/'map.json').write_text(json.dumps(meta,sort_keys=True,ensure_ascii=False),encoding='utf-8')
        print(out.name,'palette',rows*3,'rows; ID texture unchanged',before)
if __name__=='__main__':main()
