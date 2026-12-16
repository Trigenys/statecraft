"""Independent CPU baking experiment inspired by GD-Human's shared shape approach.
Measures retained NumPy array payload and CPU wall time, not Godot VRAM or rendering."""
import argparse,hashlib,json,time,platform
from pathlib import Path
import numpy as np
def normal(vertices,tri,ids):
    # Weld UV seam copies by native vertex index; preserve native triangle orientation.
    n=np.zeros((int(ids.max())+1,3),dtype=np.float64)
    cross=np.cross(vertices[tri[:,1]]-vertices[tri[:,0]],vertices[tri[:,2]]-vertices[tri[:,0]])
    for i in range(3):np.add.at(n,ids[tri[:,i]],cross)
    n=n[ids]
    return (n/np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-12)).astype(np.float32)
def main():
    p=argparse.ArgumentParser();p.add_argument('--head',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    raw=a.head.read_bytes();d=json.loads(raw)
    base=np.array(d['vertices'],dtype=np.float32);ids=np.array(d['weld_ids'],dtype=np.int32)
    tri=np.array(d['indices'],dtype=np.int32).reshape(-1,3)[:,[0,2,1]]
    uv=np.array(d['uv'],dtype=np.float32)
    names=[c[side] for c in d['controls'] for side in ('negative','positive')]
    target=np.array([d['shapes'][k]['vertices'] for k in names],dtype=np.float32)
    deltas=target-base
    assert len(names)==18 and len(base)==len(ids)==len(uv)
    def bake(weights):
        v=base+np.einsum('i,ijk->jk',weights,deltas,optimize=False)
        return v,normal(v,tri,ids)
    zero=np.zeros(len(names),dtype=np.float32)
    v,n=bake(zero)
    np.testing.assert_array_equal(v,base)
    np.testing.assert_allclose(n,np.array(d['normals']),atol=.003,rtol=0)
    for i in range(len(names)):
        w=zero.copy();w[i]=1
        np.testing.assert_allclose(bake(w)[0],target[i],atol=2e-7,rtol=0)
    rng=np.random.default_rng(20261215)
    values=rng.integers(-100,101,size=(1000,len(names)//2)).astype(np.float32)/100
    weights=np.stack((np.maximum(-values,0),np.maximum(values,0)),axis=-1).reshape(1000,-1)
    reference=base.copy()
    for i,w in enumerate(weights[0]):reference+=deltas[i]*w
    np.testing.assert_allclose(bake(weights[0])[0],reference,atol=2e-6,rtol=0)
    for u,v in zip(bake(weights[0]),bake(weights[0])):np.testing.assert_array_equal(u,v)
    shared_bytes=base.nbytes+ids.nbytes+tri.nbytes+uv.nbytes+deltas.nbytes
    results=[]
    for count in (1,100,1000):
        start=time.perf_counter();cache=[bake(w) for w in weights[:count]]
        elapsed=time.perf_counter()-start
        payload=sum(v.nbytes+n.nbytes for v,n in cache)
        assert all(np.isfinite(v).all() and np.isfinite(n).all() for v,n in cache)
        digest=hashlib.sha256()
        for v,n in cache:digest.update(v.tobytes());digest.update(n.tobytes())
        results.append({'portraits':count,'cpu_seconds':elapsed,'milliseconds_per_portrait':elapsed*1000/count,'cached_vertex_normal_bytes':payload,'shared_source_array_bytes':shared_bytes,'total_array_payload_bytes':payload+shared_bytes,'sha256':digest.hexdigest()})
        del cache
    report={'status':'CPU_HEAD_BAKE_CANDIDATE','source_sha256':hashlib.sha256(raw).hexdigest(),'revision':d['revision'],'numpy':np.__version__,'platform':platform.platform(),'channels':len(names),'vertices':len(base),'triangles':len(tri),'seed':20261215,'results':results,'limits':'Head only, no expressions, eyes, hair, clothing, textures, rig, Godot allocations, GPU VRAM, device or real rendering. Payload size counts retained arrays, not process RSS. Fixed seed and exact same-run replay, no cross-platform float determinism claim.'}
    a.out.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report));print('STATECRAFT_PORTRAIT_BAKE_OK')
if __name__=='__main__':main()
