"""MPFB2 CC0 data-only head preview. No GPL program code shipped."""
import argparse,hashlib,json,urllib.request
from pathlib import Path
import numpy as np
REV='232321450cb8f1090efb30dd70465c6749dc94d6'
ROOT=f'https://raw.githubusercontent.com/makehumancommunity/mpfb2/{REV}/'
SOURCES=['src/mpfb/data/3dobjs/base.obj','src/mpfb/data/mesh_metadata/basemesh_vertex_groups.json']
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
    v=v[used];lo=v.min(0);hi=v.max(0);center=(lo+hi)/2
    v=(v-center)/(hi[1]-lo[1])
    # Statecraft lab morph: a gentle width variation of the actual MPFB head;
    # not a claim that the upstream MPFB morph library has been integrated.
    wide=v.copy();wide[:,0]*=1.16
    narrow=v.copy();narrow[:,0]*=.86
    result={'status':'CC0_HEAD_GEOMETRY_LAB','revision':REV,'sources':{s:sha(p) for s,p in zip(SOURCES,(obj,groups))},'license':'CC0-1.0','vertices':v.round(6).tolist(),'normals':normal(v,tri).round(6).tolist(),'wide':wide.round(6).tolist(),'wide_normals':normal(wide,tri).round(6).tolist(),'narrow':narrow.round(6).tolist(),'narrow_normals':normal(narrow,tri).round(6).tolist(),'indices':tri[:,[0,2,1]].ravel().tolist(),'vertex_count':len(v),'triangle_count':len(tri)}
    assert len(tri)>500 and np.isfinite(v).all()
    (a.out/'head.json').write_text(json.dumps(result,separators=(',',':')),encoding='utf-8')
    print('STATECRAFT_MPFB_GEOMETRY_OK',len(v),len(tri))
if __name__=='__main__':main()
