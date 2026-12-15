"""MPFB2 CC0 data-only head preview. No GPL program code shipped."""
import argparse,gzip,hashlib,json,urllib.request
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
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def get(cache,source):
    out=cache/Path(source).name
    if not out.exists():
        with urllib.request.urlopen(ROOT+source,timeout=90) as r:out.write_bytes(r.read())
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
    g=json.loads(groups.read_text());verts=[];faces=[]
    for line in obj.read_text().splitlines():
        if line.startswith('v '):verts.append([float(x) for x in line.split()[1:4]])
        elif line.startswith('f '):
            face=[int(x.split('/')[0])-1 for x in line.split()[1:]]
            assert min(face)>=0
            faces.append(face)
    v=np.asarray(verts,dtype=np.float64)
    def group(name):return {i for lo,hi in g[name] for i in range(lo,hi+1)}
    body=group('body')
    neck=v[sorted(group('joint-neck'))].mean(axis=0)
    head=v[sorted(group('joint-head'))].mean(axis=0)
    assert head[1]>neck[1]
    # Only head/upper neck, never body or helper geometry.
    cutoff=neck[1]-.12*(head[1]-neck[1])
    ts=[]
    for face in faces:
        if all(i in body and v[i,1]>=cutoff for i in face):
            ts.extend((face[0],face[j],face[j+1]) for j in range(1,len(face)-1))
    used=sorted(set(i for t in ts for i in t));assert 500<len(used)<len(body)
    remap={x:i for i,x in enumerate(used)}
    tri=np.asarray([[remap[i] for i in t] for t in ts],dtype=np.int32)
    original=v
    head_vertices=original[used];lo=head_vertices.min(0);hi=head_vertices.max(0);center=(lo+hi)/2
    scale=hi[1]-lo[1]
    assert scale>0
    v=(head_vertices-center)/scale
    sources={s:sha(p) for s,p in zip(SOURCES,(obj,groups))}
    shapes={};control_list=[]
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
            shaped=v+moved
            key=control['id']+'_'+side
            shapes[key]={'vertices':shaped.round(6).tolist(),'normals':normal(shaped,tri).round(6).tolist(),'source_paths':target_sources,'affected_vertices':int(np.count_nonzero(np.any(moved!=0,axis=1)))}
            entry[side]=key
        assert shapes[entry['negative']]['vertices']!=shapes[entry['positive']]['vertices']
        control_list.append(entry)
    assert len(shapes)==2*len(CONTROLS)
    result={'status':'CC0_HEAD_MORPH_LAB','revision':REV,'sources':sources,'license':'CC0-1.0','vertices':v.round(6).tolist(),'normals':normal(v,tri).round(6).tolist(),'controls':control_list,'shapes':shapes,'indices':tri[:,[0,2,1]].ravel().tolist(),'vertex_count':len(v),'triangle_count':len(tri)}
    assert len(tri)>500 and np.isfinite(v).all()
    (a.out/'head.json').write_text(json.dumps(result,separators=(',',':')),encoding='utf-8')
    print('STATECRAFT_MPFB_GEOMETRY_OK',len(v),len(tri),len(shapes),len(sources)-len(SOURCES))
if __name__=='__main__':main()
