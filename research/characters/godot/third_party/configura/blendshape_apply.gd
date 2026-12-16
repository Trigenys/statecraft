extends RefCounted
# Extracted/adapted from Configura blendshape_option.gd, 0a7b08b74a5a7e684d3242cf3f1140cffed023cb.
# MIT license. Pass blendshape name explicitly and remove unrelated CreatorManager coupling.
static func apply_to_character(skeleton: Node, blend_shape_name: String, value: Variant) -> void:
    for mesh in skeleton.get_children():
        var current = mesh as MeshInstance3D
        if current == null: 
            continue
        var idx := current.find_blend_shape_by_name(blend_shape_name)
        if idx != -1:
            current.set_blend_shape_value(idx, value as float)

