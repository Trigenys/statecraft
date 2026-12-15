extends RefCounted
# Static head-only portrait cache. CC0 inputs; independent implementation.
var base: PackedVector3Array
var uv: PackedVector2Array
var indices: PackedInt32Array
var weld: PackedInt32Array
var deltas: Array[PackedVector3Array]=[]
var capacity: int
var entries: Dictionary={}
var lru: Array[String]=[]
var hits:=0
var misses:=0
var evictions:=0
var weld_count:=0
func vec3(raw: Array) -> PackedVector3Array:
    var result:=PackedVector3Array()
    for x in raw: result.append(Vector3(float(x[0]),float(x[1]),float(x[2])))
    return result
func _init(data: Dictionary,limit: int=16) -> void:
    assert(limit>=1 and limit<=128)
    capacity=limit
    base=vec3(data.vertices)
    weld=PackedInt32Array(data.weld_ids)
    indices=PackedInt32Array(data.indices)
    for x in data.uv: uv.append(Vector2(float(x[0]),float(x[1])))
    assert(base.size()==weld.size() and base.size()==uv.size())
    for i in weld: weld_count=maxi(weld_count,i+1)
    for control in data.controls:
        for side in ["negative","positive"]:
            var v:=vec3(data.shapes[control[side]].vertices)
            assert(v.size()==base.size())
            for i in v.size(): v[i]-=base[i]
            deltas.append(v)
func get_portrait(profile: Array[int]) -> ArrayMesh:
    assert(profile.size()*2==deltas.size())
    for p in profile: assert(p>=-100 and p<=100)
    var key:=JSON.stringify(profile)
    if entries.has(key):
        hits+=1
        lru.erase(key)
        lru.append(key)
        return entries[key]
    misses+=1
    var vertices:=base.duplicate()
    for c in profile.size():
        var p:=profile[c]
        if p==0: continue
        var delta:=deltas[2*c+(1 if p>0 else 0)]
        var weight:=absf(float(p))/100.0
        for i in vertices.size(): vertices[i]+=delta[i]*weight
    var accum:=PackedVector3Array()
    accum.resize(weld_count)
    for i in range(0,indices.size(),3):
        var a:=indices[i]
        var b:=indices[i+2]
        var c:=indices[i+1]
        var n:=(vertices[b]-vertices[a]).cross(vertices[c]-vertices[a])
        accum[weld[a]]+=n
        accum[weld[b]]+=n
        accum[weld[c]]+=n
    var normals:=PackedVector3Array()
    for id in weld: normals.append(accum[id].normalized())
    var arrays:Array=[]
    arrays.resize(Mesh.ARRAY_MAX)
    arrays[Mesh.ARRAY_VERTEX]=vertices
    arrays[Mesh.ARRAY_NORMAL]=normals
    arrays[Mesh.ARRAY_TEX_UV]=uv
    arrays[Mesh.ARRAY_INDEX]=indices
    var mesh:=ArrayMesh.new()
    mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
    if entries.size()>=capacity:
        entries.erase(lru.pop_front())
        evictions+=1
    entries[key]=mesh
    lru.append(key)
    return mesh
