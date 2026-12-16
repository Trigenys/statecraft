"""MPFB2 CC0 data-only head preview. No GPL program code shipped."""
import argparse,gzip,hashlib,json,urllib.request,shutil
from pathlib import Path
import numpy as np
REV='232321450cb8f1090efb30dd70465c6749dc94d6'
ROOT=f'https://raw.githubusercontent.com/makehumancommunity/mpfb2/{REV}/'
SOURCES=['src/mpfb/data/3dobjs/base.obj','src/mpfb/data/mesh_metadata/basemesh_vertex_groups.json']
CONTROLS=[
  {
    "id": "face_width",
    "label": "Largeur du visage",
    "stems": [
      "head/head-scale-horiz"
    ]
  },
  {
    "id": "face_height",
    "label": "Hauteur du visage",
    "stems": [
      "head/head-scale-vert"
    ]
  },
  {
    "id": "nose_width",
    "label": "Largeur du nez",
    "stems": [
      "nose/nose-scale-horiz"
    ]
  },
  {
    "id": "mouth_width",
    "label": "Largeur de la bouche",
    "stems": [
      "mouth/mouth-scale-horiz"
    ]
  },
  {
    "id": "lip_volume",
    "label": "Volume des lèvres",
    "stems": [
      "mouth/mouth-lowerlip-volume",
      "mouth/mouth-upperlip-volume"
    ]
  },
  {
    "id": "eye_size",
    "label": "Taille des yeux",
    "stems": [
      "eyes/l-eye-scale",
      "eyes/r-eye-scale"
    ]
  },
  {
    "id": "chin_width",
    "label": "Largeur du menton",
    "stems": [
      "chin/chin-width"
    ]
  },
  {
    "id": "cheekbones",
    "label": "Pommettes",
    "stems": [
      "cheek/l-cheek-bones",
      "cheek/r-cheek-bones"
    ]
  }
]
# Shared by head, eye, hair and wardrobe generators.
CONTROLS.append({'id':'visual_age','label':'Âge visuel','stems':['head/head-age']})
TARGET_ROOT='src/mpfb/data/targets/'
def target_delta(path,count):
    # Raw MakeHuman target triples use the native Y-up OBJ coordinate frame.
    delta=np.zeros((count,3),dtype=np.float64)
    seen=set()
    with gzip.open(path,'rt',encoding='utf-8') as stream:
        for line in stream:
            line=line.strip()
            if not line or line.startswith(('#','"')):continue
            fields=line.split()
            if len(fields)!=4:raise ValueError(f'Invalid target row: {path.name}')
            i=int(fields[0]);values=np.asarray([float(x) for x in fields[1:]],dtype=np.float64)
            if not 0<=i<count or i in seen or not np.isfinite(values).all():raise ValueError(f'Invalid target vertex: {path.name}:{i}')
            seen.add(i);delta[i]=values
    if not seen:raise ValueError(f'Empty target: {path.name}')
    return delta
# Neutral, fixed average of the three upstream expression libraries; not an ethnicity inference.
EXPRESSION_UNITS={
    'smile':[('mouth-corner-puller',.8)],
    'concern':[('eyebrows-left-inner-up',.65),('eyebrows-right-inner-up',.65),('mouth-depression',.35)],
    'displeasure':[('eyebrows-left-down',.65),('eyebrows-right-down',.65),('mouth-compression',.5)],
    'surprise':[('eyebrows-left-up',.7),('eyebrows-right-up',.7),('eye-left-opened-up',.5),('eye-right-opened-up',.5),('mouth-open',.3)],
    'blink':[('eye-left-closure',1.),('eye-right-closure',1.)],
}
def expression_delta(cache,count,units,sources):
    delta=np.zeros((count,3),dtype=np.float64)
    for unit,weight in units:
        for variant in ('african','asian','caucasian'):
            source=TARGET_ROOT+'expression/units/'+variant+'/'+unit+'.target.gz'
            # Names repeat across variants; isolate each cache directory.
            folder=cache/variant;folder.mkdir(parents=True,exist_ok=True)
            path=get(folder,source);sources[source]=sha(path)
            delta+=target_delta(path,count)*(weight/3)
    return delta
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def get(cache,source):
    out=cache/Path(source).name
    if not out.exists():
        with urllib.request.urlopen(ROOT+source,timeout=90) as r:out.write_bytes(r.read())
    return out
EYE_REV='a8bc2d54ff0ac92e78ff71431b1023eda42bf482'
EYE_ROOT=f'https://raw.githubusercontent.com/makehumancommunity/makehuman/{EYE_REV}/'
EYE_OBJ='makehuman/data/eyes/low-poly/low-poly.obj'
EYE_MAP='makehuman/data/eyes/low-poly/low-poly.mhclo'
EYE_TEXTURE='makehuman/data/eyes/materials/brown_eye.png'
SKIN_MASKS=['mpfb_face.jpg','mpfb_eyelids.jpg','mpfb_lips.jpg']
def read_obj(path):
    vertices=[];uv=[];faces=[]
    for line in path.read_text().splitlines():
        fields=line.split()
        if not fields:continue
        if fields[0]=='v':vertices.append([float(x) for x in fields[1:4]])
        elif fields[0]=='vt':uv.append([float(fields[1]),1-float(fields[2])])
        elif fields[0]=='f':
            face=[]
            for token in fields[1:]:
                v,t,*_=token.split('/')
                assert int(v)>0 and int(t)>0
                face.append((int(v)-1,int(t)-1))
            faces.append(face)
    v=np.asarray(vertices,dtype=np.float64);uv=np.asarray(uv,dtype=np.float64)
    assert np.isfinite(v).all() and np.isfinite(uv).all()
    assert all(0<=i<len(v) and 0<=t<len(uv) for face in faces for i,t in face)
    return v,uv,faces
def topology(faces,uv):
    # Split UV seams without changing native vertex IDs used by the morph library.
    corners=[(face[0],face[j],face[j+1]) for face in faces for j in range(1,len(face)-1)]
    pairs=sorted({p for tri in corners for p in tri})
    index={p:i for i,p in enumerate(pairs)}
    ids=np.asarray([p[0] for p in pairs],dtype=np.int32)
    raw_tri=np.asarray([[p[0] for p in tri] for tri in corners],dtype=np.int32)
    indices=np.asarray([[index[p] for p in tri] for tri in corners],dtype=np.int32)
    return ids,raw_tri,indices,uv[[p[1] for p in pairs]]
def surface(v,tri,ids):
    return {'vertices':v[ids].round(6).tolist(),'normals':normal(v,tri)[ids].round(6).tolist()}
def get_eye(cache,source):
    out=cache/('mh-'+Path(source).name)
    if not out.exists():
        with urllib.request.urlopen(EYE_ROOT+source,timeout=90) as r:out.write_bytes(r.read())
    return out
def normal(v,tri):
    n=np.zeros_like(v)
    cross=np.cross(v[tri[:,1]]-v[tri[:,0]],v[tri[:,2]]-v[tri[:,0]])
    for i in range(3):np.add.at(n,tri[:,i],cross)
    length=np.linalg.norm(n,axis=1)
    return n/np.maximum(length[:,None],1e-12)
def main():
    p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    a.cache.mkdir(parents=True,exist_ok=True);a.out.mkdir(parents=True,exist_ok=True)
    obj,groups=map(lambda s:get(a.cache,s),SOURCES)
    g=json.loads(groups.read_text())
    v,uv,faces=read_obj(obj)
    def group(name):return {i for lo,hi in g[name] for i in range(lo,hi+1)}
    body=group('body')
    neck=v[sorted(group('joint-neck'))].mean(axis=0)
    head=v[sorted(group('joint-head'))].mean(axis=0)
    assert head[1]>neck[1]
    # Only head/upper neck, never body or helper geometry.
    cutoff=neck[1]-.12*(head[1]-neck[1])
    head_faces=[face for face in faces if all(i in body and v[i,1]>=cutoff for i,t in face)]
    ids,tri,indices,skin_uv=topology(head_faces,uv)
    used=sorted(set(ids));assert 500<len(used)<len(body)
    original=v
    head_vertices=original[used];lo=head_vertices.min(0);hi=head_vertices.max(0);center=(lo+hi)/2
    scale=hi[1]-lo[1];assert scale>0
    v=(original-center)/scale
    eye_obj,eye_map,eye_texture=map(lambda s:get_eye(a.cache,s),(EYE_OBJ,EYE_MAP,EYE_TEXTURE))
    eye_v,eye_uv,eye_faces=read_obj(eye_obj)
    lines=eye_map.read_text().splitlines()
    start=lines.index('verts 0')
    mapping=[int(line.strip()) for line in lines[start+1:] if line.strip() and not line.startswith('#')]
    assert len(mapping)==len(eye_v)==96 and len(set(mapping))==96
    eye_group=group('helper-l-eye')|group('helper-r-eye')
    assert set(mapping)<=eye_group
    mapping=np.asarray(mapping,dtype=np.int32)
    # Proxy mapping follows native helper vertices, not a guessed sphere.
    # Reject incompatible base revisions rather than silently misplacing eyes.
    assert np.max(np.linalg.norm(original[mapping]-eye_v,axis=1))<0.05
    eids,etri,eindices,euv=topology(eye_faces,eye_uv)
    eyes=(original[mapping]-center)/scale
    assert len(etri)>0 and len(eids)>=96
    for name in SKIN_MASKS:
        source='src/mpfb/data/textures/'+name
        shutil.copyfile(get(a.cache,source),a.out/name)
    shutil.copyfile(eye_texture,a.out/'brown_eye.png')
    sources={s:sha(p) for s,p in zip(SOURCES,(obj,groups))}
    sources.update({'src/mpfb/data/textures/'+name:sha(a.out/name) for name in SKIN_MASKS})
    eye_sources={s:sha(path) for s,path in zip((EYE_OBJ,EYE_MAP,EYE_TEXTURE),(eye_obj,eye_map,eye_texture))}
    shapes={};eye_shapes={};control_list=[]
    for control in CONTROLS:
        entry={'id':control['id'],'label':control['label']}
        for side,suffix in [('negative','decr'),('positive','incr')]:
            delta=np.zeros_like(original);target_sources=[]
            for stem in control['stems']:
                source=TARGET_ROOT+stem+'-'+suffix+'.target.gz'
                path=get(a.cache,source)
                sources[source]=sha(path);target_sources.append(source)
                part=target_delta(path,len(original))
                assert np.any(part[used]),f'Target has no retained head displacement: {source}'
                delta+=part
            moved=delta[used]/scale
            assert np.isfinite(moved).all() and np.max(np.abs(moved))>1e-5
            shaped=v+delta/scale
            key=control['id']+'_'+side
            shapes[key]={**surface(shaped,tri,ids),'source_paths':target_sources,'affected_vertices':int(np.count_nonzero(np.any(moved!=0,axis=1)))}
            eye_shapes[key]=surface(eyes+delta[mapping]/scale,etri,eids)
            entry[side]=key
        assert shapes[entry['negative']]['vertices']!=shapes[entry['positive']]['vertices']
        control_list.append(entry)
    assert len(shapes)==2*len(CONTROLS)
    expressions={}
    for name,units in EXPRESSION_UNITS.items():
        delta=expression_delta(a.cache,len(original),units,sources)
        moved=delta[used]/scale
        assert np.isfinite(moved).all() and 1e-5<np.max(np.abs(moved))<0.5
        expressions[name]=surface(v+delta/scale,tri,ids)
    print('STATECRAFT_EXPRESSIONS_OK',len(expressions))
    result={'status':'CC0_HEAD_MORPH_LAB','revision':REV,'sources':sources,'license':'CC0-1.0',**surface(v,tri,ids),'uv':skin_uv.round(7).tolist(),'controls':control_list,'shapes':shapes,'expressions':expressions,'indices':indices[:,[0,2,1]].ravel().tolist(),'weld_ids':ids.tolist(),'vertex_count':len(ids),'native_vertex_count':len(used),'triangle_count':len(tri),'eyes':{**surface(eyes,etri,eids),'uv':euv.round(7).tolist(),'indices':eindices[:,[0,2,1]].ravel().tolist(),'shapes':eye_shapes,'revision':EYE_REV,'sources':eye_sources,'license':'CC0-1.0'}}
    assert len(tri)>500 and np.isfinite(v).all()
    assert len(result['vertices'])==len(result['uv'])==len(result['normals'])
    assert len(result['eyes']['vertices'])==len(result['eyes']['uv'])
    (a.out/'head.json').write_text(json.dumps(result,separators=(',',':')),encoding='utf-8')
    print('STATECRAFT_MPFB_GEOMETRY_OK',len(v),len(tri),len(shapes),len(sources)-len(SOURCES)-len(SKIN_MASKS))
if __name__=='__main__':main()
