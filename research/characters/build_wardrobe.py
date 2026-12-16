"""CA-05: offline CC0 garment candidates and masked bust, using the qualified proxy adapter."""
import argparse,json,zipfile,tempfile
from pathlib import Path,PurePosixPath
import numpy as np
from build_head import SOURCES,CONTROLS,TARGET_ROOT,get,read_obj,topology,surface,target_delta,REV
from build_hair import ARCHIVES,CATALOG,verify_archive,member,relative,parse_map,checked_transfer,transfer,digest
OUTFITS={
'male_elegantsuit01':'Costume formel',
'female_elegantsuit01':'Tenue formelle',
'male_casualsuit01':'Tenue civile A',
'female_casualsuit01':'Tenue civile B',
'male_worksuit01':'Tenue de travail',
}
def delete_vertices(raw,count):
    hidden=set();active=False
    for line in raw.splitlines():
        s=line.strip()
        if s.startswith('#'):continue
        if s=='delete_verts':active=True;continue
        if not active:continue
        if not s or not s[0].isdigit():active=False;continue
        fields=s.split();i=0
        while i<len(fields):
            first=int(fields[i]);last=first;i+=1
            if i<len(fields) and fields[i]=='-':
                if i+1>=len(fields):raise ValueError('Missing range end')
                last=int(fields[i+1]);i+=2
            if not 0<=first<=last<count:raise ValueError('Invalid delete_verts range')
            hidden.update(range(first,last+1))
    return hidden
def visible_bust_faces(faces,base,body,head_cut,bust_cut,hidden):
    return [face for face in faces if all(i in body and base[i,1]>=bust_cut and i not in hidden for i,t in face)
            and not all(base[i,1]>=head_cut for i,t in face)]
def crop_vertices(faces,v,bust_cut):
    cropped=[face for face in faces if all(v[i,1]>=bust_cut for i,t in face)]
    used=sorted({i for face in cropped for i,t in face})
    if not used:raise ValueError('Empty garment crop')
    return cropped,np.asarray(used,dtype=np.int32)
def crop_residual(v,base,anchor,weights,used,scale):
    residual=np.linalg.norm(v-transfer(base,anchor,weights),axis=1)/scale
    if not np.isfinite(residual).all():raise ValueError('Nonfinite garment residual')
    return float(residual[used].max()),float(residual.max())
def crop_displacement(delta,anchor,weights,used,scale):
    # Evaluate only vertices actually exported; retain global anchor/index validation in parse_map.
    out=np.zeros((len(anchor),3),dtype=np.float64)
    out[used]=checked_transfer(delta,anchor[used],weights[used],scale)
    return out
def mesh_data(v,uv,faces,shaped):
    if not faces:raise ValueError('Empty visible surface')
    ids,tri,idx,tex=topology(faces,uv)
    return {**surface(v,tri,ids),'uv':tex.round(7).tolist(),'indices':idx[:,[0,2,1]].ravel().tolist(),
            'shapes':{k:surface(vertices,tri,ids) for k,vertices in shaped.items()}}
def write_json(path,value):
    path.write_text(json.dumps(value,separators=(',',':')),encoding='utf-8')
def main():
    p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--archive',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--source-url',required=True);a=p.parse_args()
    if a.source_url not in ARCHIVES:raise ValueError('Unapproved source')
    archive_sha=verify_archive(a.archive)
    a.out.mkdir(parents=True,exist_ok=True)
    obj,groups=map(lambda s:get(a.cache,s),SOURCES)
    base,base_uv,base_faces=read_obj(obj);g=json.loads(groups.read_text())
    def group(name):return {i for lo,hi in g[name] for i in range(lo,hi+1)}
    neck=base[sorted(group('joint-neck'))].mean(axis=0);head=base[sorted(group('joint-head'))].mean(axis=0)
    head_cut=neck[1]-.12*(head[1]-neck[1]);body=group('body')
    used=sorted({i for face in base_faces if all(i in body and base[i,1]>=head_cut for i,t in face) for i,t in face})
    lo=base[used].min(0);hi=base[used].max(0);center=(lo+hi)/2;scale=hi[1]-lo[1]
    bust_cut=head_cut-.85*scale
    head_faces=[face for face in base_faces if all(i in body and base[i,1]>=head_cut for i,t in face)]
    _,head_tri,head_idx,_=topology(head_faces,base_uv)
    # Preserve the face; allow collar masks only in the lower neck band.
    protected_y=head_cut+.30*scale
    normalized=(base-center)/scale;deltas={}
    for c in CONTROLS:
        for side,suffix in [('negative','decr'),('positive','incr')]:
            delta=np.zeros_like(base)
            for stem in c['stems']:delta+=target_delta(get(a.cache,TARGET_ROOT+stem+'-'+suffix+'.target.gz'),len(base))
            deltas[c['id']+'_'+side]=delta
    entries=[];rejected=[]
    with zipfile.ZipFile(a.archive) as z,tempfile.TemporaryDirectory() as temp:
        names=z.namelist()
        if len(set(names))!=len(names):raise ValueError('Duplicate archive members')
        for style,label in OUTFITS.items():
            candidates=[n for n in names if PurePosixPath(n).suffix.lower()=='.mhclo' and PurePosixPath(n).stem.lower()==style]
            if len(candidates)!=1:raise ValueError('Missing or ambiguous garment '+style)
            mapping=candidates[0];raw=member(z,mapping);text=raw.decode('utf-8-sig')
            meta,anchor,weights=parse_map(text,len(base))
            obj_name=relative(z,mapping,meta['obj_file']);obj_raw=member(z,obj_name)
            obj_path=Path(temp)/'garment.obj';obj_path.write_bytes(obj_raw)
            v,uv,faces=read_obj(obj_path)
            assert len(v)==len(anchor) and 20<len(v)<=50000
            cropped,retained=crop_vertices(faces,v,bust_cut)
            residual,full_residual=crop_residual(v,base,anchor,weights,retained,scale)
            print('STATECRAFT_GARMENT_RESIDUAL',style,residual,full_residual,flush=True)
            if residual>=2.5:
                # Quarantine only the known incompatible candidate, never hide new failures.
                if style!='male_worksuit01':raise ValueError(f'Neutral cropped garment mismatch: {style} {residual}')
                rejected.append({'id':style,'reason':'NEUTRAL_CROPPED_RESIDUAL','measured':residual,'limit':2.5,'source':mapping,'mapping_sha256':digest(raw),'obj_sha256':digest(obj_raw)})
                print('STATECRAFT_OUTFIT_QUARANTINED',style,residual,flush=True)
                continue
            hidden=delete_vertices(text,len(base))
            # Never render an unmasked bust as a successful outfit.
            if not hidden:raise ValueError('Missing garment occlusion mask: '+style)
            collar_hidden={i for i in hidden.intersection(used) if base[i,1]<protected_y}
            protected_overlap=hidden.intersection(used)-collar_hidden
            keep=np.asarray([not any(i in collar_hidden for i in t) for t in head_tri])
            # Keep source vertex indices, UVs and blend shapes intact.
            head_indices=head_idx[keep][:,[0,2,1]].ravel().tolist()
            assert len(head_indices)>0
            print('STATECRAFT_COLLAR_MASK',style,len(collar_hidden),len(protected_overlap),flush=True)
            visible=visible_bust_faces(base_faces,base,body,head_cut,bust_cut,hidden)
            full=visible_bust_faces(base_faces,base,body,head_cut,bust_cut,set())
            assert len(visible)<len(full)
            norm=(v-center)/scale
            garment=mesh_data(norm,uv,cropped,{k:norm+crop_displacement(delta,anchor,weights,retained,scale) for k,delta in deltas.items()})
            # A fully covered bust legitimately has no visible skin surface.
            # Still require a nonempty garment and actual masked source faces.
            bust=mesh_data(normalized,base_uv,visible,{k:normalized+delta/scale for k,delta in deltas.items()}) if visible else None
            print('STATECRAFT_BUST_VISIBILITY',style,len(visible),len(full),flush=True)
            sources={mapping:digest(raw),obj_name:digest(obj_raw)}
            texture=None
            if 'material' in meta:
                mat=relative(z,mapping,meta['material']);mat_raw=member(z,mat);sources[mat]=digest(mat_raw)
                for line in mat_raw.decode('utf-8-sig').splitlines():
                    fields=line.strip().split(maxsplit=1)
                    if len(fields)==2 and fields[0].lower()=='diffusetexture':
                        tex_name=relative(z,mat,fields[1]);suffix=PurePosixPath(tex_name).suffix.lower()
                        if suffix not in ('.png','.jpg','.jpeg'):raise ValueError('Unsupported garment texture')
                        image=member(z,tex_name);texture='outfit-'+style+suffix
                        (a.out/texture).write_bytes(image);sources[tex_name]=digest(image);break
            if texture is None:raise ValueError('Missing diffuse garment texture: '+style)
            file='outfit-'+style+'.json';write_json(a.out/file,{'garment':garment,'bust':bust,'head_indices':head_indices})
            entries.append({'id':style,'label':label,'file':file,'texture':texture,'license':'CC0-1.0','sources':sources,'masked_vertices':len(hidden),'collar_masked_vertices':len(collar_hidden),'protected_overlap_ignored':len(protected_overlap),'hidden_bust_faces':len(full)-len(visible),'visible_bust_faces':len(visible),'garment_triangles':len(garment['indices'])//3,'neutral_anchor_residual_head_heights':residual,'full_asset_residual_head_heights':full_residual})
            print('STATECRAFT_OUTFIT',style,len(hidden),len(full)-len(visible),flush=True)
    write_json(a.out/'outfit-catalog.json',{'status':'CC0_WARDROBE_CANDIDATE','catalog_url':CATALOG,'source_url':a.source_url,'archive_sha256':archive_sha,'base_revision':REV,'styles':entries,'rejected':rejected})
    assert len(entries)+len(rejected)==len(OUTFITS) and len(entries)>=4
    print('STATECRAFT_WARDROBE_IMPORT_OK',len(entries),'rejected',len(rejected))
if __name__=='__main__':main()
