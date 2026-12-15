extends Control
const Appearance = preload("res://third_party/configura/appearance_state.gd")
const Blend = preload("res://third_party/configura/blendshape_apply.gd")
var appearance = Appearance.new()
var rig: Node3D
var head: MeshInstance3D
var eye_mesh: MeshInstance3D
var viewport: SubViewport
var tone: OptionButton
var sliders: Dictionary = {}
var morph_controls: Array = []
var color_material: ShaderMaterial
var qualifying := false
const TONES=[Color("#b68669"),Color("#72452e"),Color("#e1b4a0"),Color("#956348")]
func vectors(raw: Array) -> PackedVector3Array:
    var v := PackedVector3Array()
    for x in raw: v.append(Vector3(float(x[0]),float(x[1]),float(x[2])))
    return v
func uv_vectors(raw: Array) -> PackedVector2Array:
    var v := PackedVector2Array()
    for x in raw: v.append(Vector2(float(x[0]),float(x[1])))
    return v
func make_mesh(d: Dictionary, controls: Array) -> ArrayMesh:
    var mesh := ArrayMesh.new()
    var keys: Array = []
    for control in controls:
        keys.append(control.negative)
        keys.append(control.positive)
    for key in keys: mesh.add_blend_shape(StringName(key))
    mesh.blend_shape_mode = Mesh.BLEND_SHAPE_MODE_NORMALIZED
    var arrays := []
    arrays.resize(Mesh.ARRAY_MAX)
    arrays[Mesh.ARRAY_VERTEX] = vectors(d.vertices)
    arrays[Mesh.ARRAY_NORMAL] = vectors(d.normals)
    arrays[Mesh.ARRAY_TEX_UV] = uv_vectors(d.uv)
    arrays[Mesh.ARRAY_INDEX] = PackedInt32Array(d.indices)
    var shapes: Array[Array] = []
    for key in keys:
        var shape := []
        shape.resize(Mesh.ARRAY_MAX)
        shape[Mesh.ARRAY_VERTEX] = vectors(d.shapes[key].vertices)
        shape[Mesh.ARRAY_NORMAL] = vectors(d.shapes[key].normals)
        shapes.append(shape)
    mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays,shapes)
    return mesh
func load_texture(filename: String) -> ImageTexture:
    var img:=Image.load_from_file("res://data/"+filename)
    assert(img!=null and not img.is_empty())
    return ImageTexture.create_from_image(img)
func _ready() -> void:
    qualifying = "--qualify" in OS.get_cmdline_user_args()
    var bg := ColorRect.new()
    bg.color = Color("#101a22")
    bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    add_child(bg)
    var stack := HBoxContainer.new()
    stack.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    stack.offset_left=24
    stack.offset_right=-24
    stack.offset_top=24
    stack.offset_bottom=-24
    stack.add_theme_constant_override("separation",24)
    add_child(stack)
    var display := TextureRect.new()
    display.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
    display.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
    display.size_flags_horizontal=Control.SIZE_EXPAND_FILL
    stack.add_child(display)
    viewport=SubViewport.new()
    viewport.size=Vector2i(640,640)
    viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS
    viewport.own_world_3d=true
    add_child(viewport)
    display.texture=viewport.get_texture()
    rig=Node3D.new()
    viewport.add_child(rig)
    var d: Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://data/head.json"))
    assert(d.status=="CC0_HEAD_MORPH_LAB")
    morph_controls=d.controls
    head=MeshInstance3D.new()
    head.mesh=make_mesh(d,morph_controls)
    rig.add_child(head)
    color_material=ShaderMaterial.new()
    color_material.shader=preload("res://skin.gdshader")
    color_material.set_shader_parameter("face_map",load_texture("mpfb_face.jpg"))
    color_material.set_shader_parameter("lid_map",load_texture("mpfb_eyelids.jpg"))
    color_material.set_shader_parameter("lip_map",load_texture("mpfb_lips.jpg"))
    head.material_override=color_material
    eye_mesh=MeshInstance3D.new()
    eye_mesh.mesh=make_mesh(d.eyes,morph_controls)
    var eye_material:=StandardMaterial3D.new()
    eye_material.albedo_texture=load_texture("brown_eye.png")
    eye_material.roughness=0.32
    eye_material.cull_mode=BaseMaterial3D.CULL_DISABLED
    eye_mesh.material_override=eye_material
    rig.add_child(eye_mesh)
    var camera:=Camera3D.new()
    camera.position=Vector3(0,0.06,2.1)
    camera.fov=33
    viewport.add_child(camera)
    camera.look_at(Vector3.ZERO)
    camera.current=true
    var env:=WorldEnvironment.new()
    env.environment=Environment.new()
    env.environment.background_mode=Environment.BG_COLOR
    env.environment.background_color=Color("#24343d")
    env.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
    env.environment.ambient_light_color=Color("#e5d9cc")
    env.environment.ambient_light_energy=0.42
    viewport.add_child(env)
    for pos in [Vector3(-1,1,2),Vector3(1,0.4,1)]:
        var light:=DirectionalLight3D.new()
        viewport.add_child(light)
        light.position=pos
        light.look_at(Vector3.ZERO)
        light.light_energy=0.85
    var controls:=VBoxContainer.new()
    controls.custom_minimum_size=Vector2(350,0)
    controls.add_theme_constant_override("separation",16)
    var scroll:=ScrollContainer.new()
    scroll.custom_minimum_size=Vector2(350,0)
    scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
    stack.add_child(scroll)
    controls.size_flags_horizontal=Control.SIZE_EXPAND_FILL
    scroll.add_child(controls)
    var label:=Label.new()
    label.text="STATECRAFT | APPARENCE"
    label.modulate=Color("#dfbf83")
    controls.add_child(label)
    var title:=Label.new()
    title.text="Laboratoire du visage"
    title.add_theme_font_size_override("font_size",25)
    controls.add_child(title)
    var info:=Label.new()
    info.text="Maillage humain MPFB2 CC0\nMorphologie native MPFB2 + Configura MIT\nCartes de peau et yeux MakeHuman CC0. Sans coiffure."
    info.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
    controls.add_child(info)
    for control in morph_controls:
        var morph_label:=Label.new()
        morph_label.text=control.label
        controls.add_child(morph_label)
        var slider:=HSlider.new()
        slider.min_value=-1
        slider.max_value=1
        slider.step=0.05
        controls.add_child(slider)
        sliders[control.id]=slider
        slider.value_changed.connect(change_morph.bind(control))
        change_morph(0.0,control)
    tone=OptionButton.new()
    for s in ["Teinte 1","Teinte 2","Teinte 3","Teinte 4"]: tone.add_item(s)
    controls.add_child(tone)
    tone.item_selected.connect(change_tone)
    var rotate:=HSlider.new()
    rotate.min_value=-45
    rotate.max_value=45
    controls.add_child(rotate)
    rotate.value_changed.connect(func(v): rig.rotation_degrees.y=v)
    var reset:=Button.new()
    reset.text="Réinitialiser"
    controls.add_child(reset)
    reset.pressed.connect(func():
        for control in morph_controls:
            sliders[control.id].value=0
            change_morph(0.0,control)
        tone.select(0)
        change_tone(0)
        rotate.value=0
    )
    change_tone(0)
    if qualifying: call_deferred("qualify")
func change_morph(value: float, control: Dictionary) -> void:
    appearance.record(control.id+"_percent",roundi(value*100))
    Blend.apply_to_character(rig,control.positive,maxf(0,value))
    Blend.apply_to_character(rig,control.negative,maxf(0,-value))
func change_tone(index: int) -> void:
    appearance.record("tone",index)
    color_material.set_shader_parameter("skin_tone",TONES[index])
func qualify() -> void:
    assert(morph_controls.size()==8 and head.mesh.get_blend_shape_count()==16 and eye_mesh.mesh.get_blend_shape_count()==16)
    assert(head.mesh.surface_get_arrays(0)[Mesh.ARRAY_TEX_UV].size()>500)
    assert(eye_mesh.mesh.surface_get_arrays(0)[Mesh.ARRAY_TEX_UV].size()>=96)
    assert(eye_mesh.material_override.albedo_texture!=null)
    for control in morph_controls:
        var pos:=head.find_blend_shape_by_name(control.positive)
        var neg:=head.find_blend_shape_by_name(control.negative)
        assert(pos>=0 and neg>=0)
        change_morph(0.65,control)
        assert(is_equal_approx(head.get_blend_shape_value(pos),0.65))
        assert(is_equal_approx(eye_mesh.get_blend_shape_value(pos),0.65))
        assert(is_zero_approx(head.get_blend_shape_value(neg)))
        change_morph(-0.4,control)
        assert(is_equal_approx(head.get_blend_shape_value(neg),0.4))
        assert(is_equal_approx(eye_mesh.get_blend_shape_value(neg),0.4))
        assert(is_zero_approx(head.get_blend_shape_value(pos)))
        assert(appearance.values[control.id+"_percent"]==-40)
        change_morph(0.0,control)
        assert(is_zero_approx(head.get_blend_shape_value(pos)) and is_zero_approx(head.get_blend_shape_value(neg)))
    change_morph(0.35,morph_controls[0])
    change_morph(-0.4,morph_controls[2])
    assert(is_equal_approx(head.get_blend_shape_value(head.find_blend_shape_by_name(morph_controls[0].positive)),0.35))
    assert(is_equal_approx(head.get_blend_shape_value(head.find_blend_shape_by_name(morph_controls[2].negative)),0.4))
    change_tone(1)
    assert(appearance.values.face_width_percent==35 and appearance.values.nose_width_percent==-40 and appearance.values.tone==1)
    await get_tree().process_frame
    await RenderingServer.frame_post_draw
    assert(get_viewport().get_texture().get_image().save_png("res://capture-avatar.png")==OK)
    print("STATECRAFT_CONFIGURA_MPFB_OK")
    get_tree().quit(0)
