extends RefCounted
# The authoring mesh represents a bowed leaf spray with four triangles
# attached to a centre. Flatten it into two triangles for distant crowns.
# Keep the original contour and UVs, including each atlas cell's margin.
var cache={}
const SPLIT=158.

func ring_indices(ids,first):
    var first_tri=[ids[first],ids[first+1],ids[first+2]]
    for center in first_tri:
        var links={}
        for f in range(first,first+12,3):
            var tri=[ids[f],ids[f+1],ids[f+2]]
            var j=tri.find(center)
            if j<0:break
            links[tri[(j+1)%3]]=tri[(j+2)%3]
        if links.size()!=4:continue
        var a=links.keys()[0]
        var b=links[a]
        if not links.has(b):continue
        var c=links[b]
        if not links.has(c):continue
        var d=links[c]
        if not links.has(d) or links[d]!=a:continue
        return PackedInt32Array([a,b,c,a,c,d])
    return PackedInt32Array()

func distant(mesh):
    var id=mesh.get_instance_id()
    if cache.has(id):return cache[id]
    var copy=ArrayMesh.new()
    var foliage_found=false
    for i in mesh.get_surface_count():
        var material=mesh.surface_get_material(i)
        var label=material.resource_name
        if label not in ["朴树树皮","小叶榕枝叶"]:continue
        var data=mesh.surface_get_arrays(i)
        if label=="小叶榕枝叶":
            var ids=data[Mesh.ARRAY_INDEX]
            if ids==null or ids.size()<900 or ids.size()%12!=0:continue
            var reduced=PackedInt32Array()
            for f in range(0,ids.size(),12):
                # The nine sprays on a tuft use a golden-angle progression.
                # Keep an upper spray and four at different azimuths.
                if int(f/12)%9 in [1,4,6,8]:continue
                var block=ring_indices(ids,f)
                if block.size()==0:
                    # No assumption about index order after mesh optimisation.
                    # A non-quad index sequence is always kept as-is.
                    block=ids.slice(f,f+12)
                reduced.append_array(block)
            if reduced.is_empty():continue
            data[Mesh.ARRAY_INDEX]=reduced
            foliage_found=true
        var slot=copy.get_surface_count()
        copy.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
        copy.surface_set_material(slot,material)
    if not foliage_found:
        cache[id]=null
        return null
    copy.custom_aabb=mesh.get_aabb()
    cache[id]=copy
    return copy

func install(layer,node,cluster):
    var proxy=distant(cluster.mesh)
    if not proxy:return 0
    var coarse=MultiMesh.new()
    coarse.transform_format=MultiMesh.TRANSFORM_3D
    coarse.mesh=proxy
    coarse.instance_count=cluster.instance_count
    coarse.buffer=cluster.buffer
    var next=MultiMeshInstance3D.new()
    next.name=node.name+"远"
    next.multimesh=coarse
    # Identical bounds keep both threshold tests in sync. Avoid alpha
    # crossfades on cutout textures which otherwise double fragment overdraw.
    var box=cluster.get_aabb()
    node.custom_aabb=box
    next.custom_aabb=box
    next.visibility_range_begin=SPLIT
    next.visibility_range_begin_margin=0.
    next.visibility_range_end=node.visibility_range_end
    next.visibility_range_end_margin=node.visibility_range_end_margin
    node.visibility_range_end=SPLIT
    node.visibility_range_end_margin=0.
    layer.add_child(next)
    return cluster.instance_count
