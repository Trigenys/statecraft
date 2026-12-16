"""Import allowlisted CC0 MakeHuman system hair, data only; no upstream program code."""
import argparse,hashlib,json,posixpath,zipfile,tempfile
from pathlib import Path,PurePosixPath
import numpy as np
from build_head import SOURCES,CONTROLS,TARGET_ROOT,get,read_obj,topology,surface,target_delta,REV

STYLES={'afro01':'Afro','short01':'Court','bob01':'Carré','braid01':'Tresse','long01':'Long'}
CATALOG='https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html'
ARCHIVES=['https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip','https://files2.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip']
ARCHIVE_SHA256='b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107'
def verify_archive(path):
    with path.open('rb') as f:actual=hashlib.file_digest(f,'sha256').hexdigest()
    if actual!=ARCHIVE_SHA256:raise ValueError(f'Unapproved system asset archive SHA256: {actual}')
    return actual
def digest(raw):return hashlib.sha256(raw).hexdigest()
def member(z,name,maxsize=32*1024*1024):
    info=z.getinfo(name)
    if info.file_size>maxsize:raise ValueError('Asset member too large: '+name)
    return z.read(info)
def relative(z,origin,value):
    value=value.replace(chr(92),'/')
    name=posixpath.normpath(posixpath.join(posixpath.dirname(origin),value))
    if name.startswith(('/', '../')) or ':' in name:raise ValueError('Unsafe asset path')
    z.getinfo(name)
    return name
def parse_map(raw,n):
    meta={};ids=[];weights=[];active=False
    for line_number,line in enumerate(raw.splitlines(),1):
        s=line.strip()
        if not s:
            active=False;continue
        if s.startswith('#'):
            if 'license' in s.lower() and any(x in s.lower() for x in ('cc-by','cc by','agpl','noncommercial')):
                raise ValueError('Conflicting license')
            continue
        fields=s.split()
        key=fields[0]
        if key in ('obj_file','material','basemesh'):
            meta[key]=' '.join(fields[1:]);continue
        if key=='verts':
            if active or ids:raise ValueError('Duplicate verts block')
            active=True;continue
        if active and key.isdigit():
            if len(fields)==1:i=[int(key)]*3;w=[1.,0.,0.]
            elif len(fields)>=9:
                i=list(map(int,fields[:3]));w=list(map(float,fields[3:6]))
                if not np.isfinite(list(map(float,fields[6:9]))).all():raise ValueError('Invalid offsets')
            else:raise ValueError('Malformed proxy mapping')
            # Match upstream's raw coefficients, including signed extrapolation.
            # Do not silently clamp or renormalize them. Geometry bounds are checked separately.
            if min(i)<0 or max(i)>=n:
                raise ValueError(f'Proxy anchor outside base at line {line_number}: {i}, count={n}')
            if not np.isfinite(w).all():
                raise ValueError(f'Non-finite proxy coefficients at line {line_number}: {w}')
            ids.append(i);weights.append(w);continue
        active=False
    if meta.get('basemesh','hm08')!='hm08' or 'obj_file' not in meta or not ids:raise ValueError('Unsupported proxy')
    return meta,np.asarray(ids,dtype=np.int32),np.asarray(weights,dtype=np.float64)
def transfer(delta,ids,weights):
    return np.einsum('ijk,ij->ik',delta[ids],weights)
def checked_transfer(delta,ids,weights,scale):
    moved=transfer(delta,ids,weights)/scale
    if not np.isfinite(moved).all() or np.max(np.linalg.norm(moved,axis=1))>0.75:
        raise ValueError('Proxy displacement exceeds lab bound (0.75 head heights)')
    return moved
def main():
    p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--archive',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--source-url',required=True);a=p.parse_args()
    if a.source_url not in ARCHIVES:raise ValueError('Unapproved archive source')
    archive_sha=verify_archive(a.archive)
    a.out.mkdir(parents=True,exist_ok=True)
    obj,groups=map(lambda s:get(a.cache,s),SOURCES)
    base,_,faces=read_obj(obj);g=json.loads(groups.read_text())
    def group(name):return {i for lo,hi in g[name] for i in range(lo,hi+1)}
    neck=base[sorted(group('joint-neck'))].mean(axis=0);head=base[sorted(group('joint-head'))].mean(axis=0)
    cutoff=neck[1]-.12*(head[1]-neck[1]);body=group('body')
    used=sorted({i for face in faces if all(i in body and base[i,1]>=cutoff for i,t in face) for i,t in face})
    lo=base[used].min(0);hi=base[used].max(0);center=(lo+hi)/2;scale=hi[1]-lo[1]
    deltas={}
    for c in CONTROLS:
        for side,suffix in [('negative','decr'),('positive','incr')]:
            delta=np.zeros_like(base)
            for stem in c['stems']:delta+=target_delta(get(a.cache,TARGET_ROOT+stem+'-'+suffix+'.target.gz'),len(base))
            deltas[c['id']+'_'+side]=delta
    entries=[]
    with zipfile.ZipFile(a.archive) as z, tempfile.TemporaryDirectory() as temp:
        names=z.namelist()
        if len(set(names))!=len(names):raise ValueError('Duplicate archive members')
        for style,label in STYLES.items():
            candidates=[n for n in names if PurePosixPath(n).suffix.lower()=='.mhclo' and PurePosixPath(n).stem.lower()==style]
            if len(candidates)!=1:raise ValueError('Missing or ambiguous hair: '+style)
            mapping=candidates[0];raw=member(z,mapping)
            print('STATECRAFT_HAIR_SOURCE',style,mapping,flush=True)
            meta,anchor,weights=parse_map(raw.decode('utf-8-sig'),len(base))
            stats={'max_abs_weight':float(np.max(np.abs(weights))),'max_sum_error':float(np.max(np.abs(weights.sum(axis=1)-1))),'signed_rows':int(np.count_nonzero(np.any(weights<0,axis=1)))}
            print('STATECRAFT_PROXY_WEIGHTS',style,json.dumps(stats),flush=True)
            obj_name=relative(z,mapping,meta['obj_file']);obj_raw=member(z,obj_name)
            obj_path=Path(temp)/'asset.obj';obj_path.write_bytes(obj_raw)
            v,uv,faces=read_obj(obj_path);assert len(v)==len(anchor) and 20<len(v)<=30000
            # Neutral proxy is retained; blend deltas are barycentrically transferred from the full native mesh.
            # No claim of full MakeClothes scaling or collision correction.
            residual=v-transfer(base,anchor,weights)
            neutral_error=float(np.max(np.linalg.norm(residual,axis=1))/scale)
            if not np.isfinite(neutral_error) or neutral_error>=2.5:
                raise ValueError(f'Neutral proxy mismatch {style}: {neutral_error} head heights')
            stats['neutral_anchor_residual_head_heights']=neutral_error
            ids,tri,idx,tex=topology(faces,uv);v=(v-center)/scale
            assert len(tri)>0 and len(ids)>0
            shapes={k:surface(v+checked_transfer(delta,anchor,weights,scale),tri,ids) for k,delta in deltas.items()}
            assert shapes['face_width_negative']['vertices']!=shapes['face_width_positive']['vertices']
            sources={mapping:digest(raw),obj_name:digest(obj_raw)}
            texture=None
            if 'material' in meta:
                mat=relative(z,mapping,meta['material']);mat_raw=member(z,mat);sources[mat]=digest(mat_raw)
                for line in mat_raw.decode('utf-8-sig').splitlines():
                    fields=line.strip().split(maxsplit=1)
                    if len(fields)==2 and fields[0].lower()=='diffusetexture':
                        tex_name=relative(z,mat,fields[1]);suffix=PurePosixPath(tex_name).suffix.lower()
                        if suffix not in ('.png','.jpg','.jpeg'):raise ValueError('Unsupported texture')
                        image=member(z,tex_name);texture='hair-'+style+suffix
                        (a.out/texture).write_bytes(image);sources[tex_name]=digest(image);break
            data={**surface(v,tri,ids),'uv':tex.round(7).tolist(),'indices':idx[:,[0,2,1]].ravel().tolist(),'shapes':shapes}
            file='hair-'+style+'.json';(a.out/file).write_text(json.dumps(data,separators=(',',':')),encoding='utf-8')
            entries.append({'id':style,'label':label,'file':file,'texture':texture,'license':'CC0-1.0','sources':sources,'vertex_count':len(ids),'triangle_count':len(tri),'mapping_stats':stats})
    result={'status':'CC0_HAIR_CANDIDATE','catalog_url':CATALOG,'source_url':a.source_url,'archive_sha256':archive_sha,'base_revision':REV,'styles':entries}
    (a.out/'hair-catalog.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print('STATECRAFT_HAIR_IMPORT_OK',len(entries),archive_sha)
if __name__=='__main__':main()
