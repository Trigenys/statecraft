extends Control
const Appearance = preload("res://third_party/configura/appearance_state.gd")
const Blend = preload("res://third_party/configura/blendshape_apply.gd")
var appearance = Appearance.new()
var rig: Node3D
var head: MeshInstance3D
var head_data: Dictionary
var age_slider: HSlider
var age_label: Label
const NEUTRAL_AGE=40
const MIN_AGE=18
const MAX_AGE=100
var expression_select: OptionButton
var expression_tween: Tween
const EXPRESSIONS=["neutral","smile","concern","displeasure","surprise","blink"]
var eye_mesh: MeshInstance3D
var hair_mesh: MeshInstance3D
var outfit_mesh: MeshInstance3D
var bust_mesh: MeshInstance3D
var outfit_catalog: Array = []
var outfit_select: OptionButton
var portrait_camera: Camera3D
var hair_catalog: Array = []
var hair_select: OptionButton
var hair_color_select: OptionButton
const HAIR_COLORS=[Color.WHITE,Color("#4a2d21"),Color("#a56b3d"),Color("#c9b17f"),Color("#999999")]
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
    for key in d.get("expressions",{}): keys.append(key)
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
        var shape_data: Dictionary=d.shapes[key] if d.shapes.has(key) else d.expressions[key]
        shape[Mesh.ARRAY_VERTEX] = vectors(shape_data.vertices)
        shape[Mesh.ARRAY_NORMAL] = vectors(shape_data.normals)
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
    head_data=d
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
    portrait_camera=camera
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
    info.text="Maillage humain MPFB2 CC0\nMorphologie native MPFB2 + Configura MIT\nCartes de peau et yeux MakeHuman CC0."
    info.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
    controls.add_child(info)
    hair_select=OptionButton.new()
    hair_select.add_item("Sans cheveux")
    hair_color_select=OptionButton.new()
    for name in ["Original","Brun foncé","Châtain","Blond","Gris"]: hair_color_select.add_item(name)
    controls.add_child(hair_select)
    controls.add_child(hair_color_select)
    if FileAccess.file_exists("res://data/hair-catalog.json"):
        var catalog: Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://data/hair-catalog.json"))
        assert(catalog.status=="CC0_HAIR_CANDIDATE")
        hair_catalog=catalog.styles
        for style in hair_catalog: hair_select.add_item(style.label)
    hair_select.item_selected.connect(change_hair)
    hair_color_select.item_selected.connect(change_hair_color)
    change_hair(0)
    outfit_select=OptionButton.new()
    outfit_select.add_item("Portrait visage")
    controls.add_child(outfit_select)
    if FileAccess.file_exists("res://data/outfit-catalog.json"):
        var wardrobe: Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://data/outfit-catalog.json"))
        assert(wardrobe.status=="CC0_WARDROBE_CANDIDATE")
        outfit_catalog=wardrobe.styles
        for outfit in outfit_catalog: outfit_select.add_item(outfit.label)
    outfit_select.item_selected.connect(change_outfit)
    change_outfit(0)
    expression_select=OptionButton.new()
    for name in ["Neutre","Sourire","Inquiétude","Mécontentement","Surprise","Clignement"]: expression_select.add_item(name)
    controls.add_child(expression_select)
    expression_select.item_selected.connect(func(i): change_expression(i,true))
    age_label=Label.new()
    controls.add_child(age_label)
    age_slider=HSlider.new()
    age_slider.min_value=MIN_AGE
    age_slider.max_value=MAX_AGE
    age_slider.step=1
    age_slider.value=NEUTRAL_AGE
    controls.add_child(age_slider)
    age_slider.value_changed.connect(func(value): change_age(roundi(value)))
    change_age(NEUTRAL_AGE)
    for control in morph_controls:
        if control.id=="visual_age": continue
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
            if control.id=="visual_age": continue
            sliders[control.id].value=0
            change_morph(0.0,control)
        tone.select(0)
        change_tone(0)
        rotate.value=0
        hair_select.select(0)
        hair_color_select.select(0)
        change_hair(0)
        change_hair_color(0)
        outfit_select.select(0)
        change_outfit(0)
        expression_select.select(0)
        change_expression(0,false)
        age_slider.value=NEUTRAL_AGE
        change_age(NEUTRAL_AGE)
    )
    change_tone(0)
    if qualifying: call_deferred("qualify")
func change_hair(index: int) -> void:
    if is_instance_valid(hair_mesh):
        rig.remove_child(hair_mesh)
        hair_mesh.queue_free()
        hair_mesh=null
    if index==0:
        appearance.record("hair_style","none")
        return
    var style: Dictionary=hair_catalog[index-1]
    var data: Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://data/"+style.file))
    hair_mesh=MeshInstance3D.new()
    hair_mesh.mesh=make_mesh(data,morph_controls)
    var mat:=ShaderMaterial.new()
    mat.shader=preload("res://hair.gdshader")
    if style.texture!=null:
        mat.set_shader_parameter("hair_texture",load_texture(style.texture))
    else:
        var fallback:=Image.create(1,1,false,Image.FORMAT_RGBA8)
        fallback.fill(Color.WHITE)
        mat.set_shader_parameter("hair_texture",ImageTexture.create_from_image(fallback))
    hair_mesh.material_override=mat
    rig.add_child(hair_mesh)
    appearance.record("hair_style",style.id)
    for control in morph_controls:
        change_morph(float(appearance.values.get(control.id+"_percent",0))/100.0,control)
    change_hair_color(int(appearance.values.get("hair_color",0)))
func change_hair_color(index: int) -> void:
    assert(index>=0 and index<HAIR_COLORS.size())
    appearance.record("hair_color",index)
    if is_instance_valid(hair_color_select): hair_color_select.select(index)
    if is_instance_valid(hair_mesh):
        var age:=int(appearance.values.get("portrait_age",NEUTRAL_AGE))
        # Shader mixes neutral gray independently of the original texture hue.
        hair_mesh.material_override.set_shader_parameter("hair_tint",HAIR_COLORS[index])
        hair_mesh.material_override.set_shader_parameter("gray_amount",gray_fraction(age))
func change_outfit(index: int) -> void:
    for old in [outfit_mesh,bust_mesh]:
        if is_instance_valid(old):
            rig.remove_child(old)
            old.queue_free()
    outfit_mesh=null
    bust_mesh=null
    if is_instance_valid(expression_tween): expression_tween.kill()
    head.mesh=make_mesh(head_data,morph_controls)
    if index==0:
        appearance.record("outfit","none")
        restore_head_state()
        portrait_camera.position=Vector3(0,0.06,2.1)
        portrait_camera.look_at(Vector3.ZERO)
        return
    var style: Dictionary=outfit_catalog[index-1]
    var data: Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://data/"+style.file))
    var masked: Dictionary=head_data.duplicate(false)
    masked.indices=data.head_indices
    head.mesh=make_mesh(masked,morph_controls)
    if data.bust!=null:
        bust_mesh=MeshInstance3D.new()
        bust_mesh.mesh=make_mesh(data.bust,morph_controls)
        bust_mesh.material_override=color_material
        rig.add_child(bust_mesh)
    outfit_mesh=MeshInstance3D.new()
    outfit_mesh.mesh=make_mesh(data.garment,morph_controls)
    var mat:=StandardMaterial3D.new()
    mat.albedo_texture=load_texture(style.texture)
    mat.roughness=0.8
    mat.cull_mode=BaseMaterial3D.CULL_DISABLED
    outfit_mesh.material_override=mat
    rig.add_child(outfit_mesh)
    appearance.record("outfit",style.id)
    for control in morph_controls:
        change_morph(float(appearance.values.get(control.id+"_percent",0))/100.0,control)
    restore_head_state()
    portrait_camera.position=Vector3(0,-0.36,3.8)
    portrait_camera.look_at(Vector3(0,-0.36,0))
func restore_head_state() -> void:
    for control in morph_controls:
        change_morph(float(appearance.values.get(control.id+"_percent",0))/100.0,control)
    change_expression(int(appearance.values.get("expression",0)),false)
func change_expression(index: int, animate: bool) -> void:
    appearance.record("expression",index)
    if is_instance_valid(expression_tween): expression_tween.kill()
    if animate: expression_tween=create_tween().set_parallel(true)
    for i in range(1,EXPRESSIONS.size()):
        var idx:=head.find_blend_shape_by_name(EXPRESSIONS[i])
        if idx<0: continue
        var value:=1.0 if i==index else 0.0
        if animate:
            expression_tween.tween_method(func(v): head.set_blend_shape_value(idx,v),head.get_blend_shape_value(idx),value,0.22)
        else:
            head.set_blend_shape_value(idx,value)
func age_weight(age: int) -> float:
    var years:=clampi(age,MIN_AGE,MAX_AGE)
    return float(years-NEUTRAL_AGE)/float(NEUTRAL_AGE-MIN_AGE if years<NEUTRAL_AGE else MAX_AGE-NEUTRAL_AGE)
func gray_fraction(age: int) -> float:
    return clampf(float(age-45)/40.0,0.0,0.85)
func change_age(age: int) -> void:
    var years:=clampi(age,MIN_AGE,MAX_AGE)
    appearance.record("portrait_age",years)
    if is_instance_valid(age_label): age_label.text="Âge visuel : %d ans" % years
    for control in morph_controls:
        if control.id=="visual_age":
            change_morph(age_weight(years),control)
            break
    if is_instance_valid(hair_color_select): change_hair_color(int(appearance.values.get("hair_color",0)))
func change_morph(value: float, control: Dictionary) -> void:
    appearance.record(control.id+"_percent",roundi(value*100))
    Blend.apply_to_character(rig,control.positive,maxf(0,value))
    Blend.apply_to_character(rig,control.negative,maxf(0,-value))
func change_tone(index: int) -> void:
    appearance.record("tone",index)
    color_material.set_shader_parameter("skin_tone",TONES[index])
func qualify() -> void:
    assert(morph_controls.size()==9 and head.mesh.get_blend_shape_count()==23 and eye_mesh.mesh.get_blend_shape_count()==18)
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
    if "--qualify-hair" in OS.get_cmdline_user_args():
        assert(hair_catalog.size()==5)
        for i in range(1,hair_catalog.size()+1):
            hair_select.select(i)
            change_hair(i)
            assert(hair_mesh.mesh.get_blend_shape_count()==18)
            assert(appearance.values.hair_style==hair_catalog[i-1].id)
            change_morph(0.55,morph_controls[0])
            assert(is_equal_approx(hair_mesh.get_blend_shape_value(hair_mesh.find_blend_shape_by_name(morph_controls[0].positive)),0.55))
            change_hair_color(2)
            assert(appearance.values.hair_color==2)
            await get_tree().process_frame
            await RenderingServer.frame_post_draw
            assert(get_viewport().get_texture().get_image().save_png("res://capture-hair-"+hair_catalog[i-1].id+".png")==OK)
        change_hair(0)
        assert(hair_mesh==null and appearance.values.hair_style=="none")
        print("STATECRAFT_HAIR_PREVIEW_OK")
    if "--qualify-wardrobe" in OS.get_cmdline_user_args():
        assert(outfit_catalog.size()>=4 and hair_catalog.size()==5)
        hair_select.select(1)
        change_hair(1)
        for i in range(1,outfit_catalog.size()+1):
            outfit_select.select(i)
            change_outfit(i)
            assert(is_instance_valid(outfit_mesh))
            assert(outfit_mesh.mesh.get_blend_shape_count()==18)
            assert(is_instance_valid(bust_mesh)==(int(outfit_catalog[i-1].visible_bust_faces)>0))
            if is_instance_valid(bust_mesh): assert(bust_mesh.mesh.get_blend_shape_count()==18)
            assert(outfit_mesh.material_override.albedo_texture!=null)
            assert(appearance.values.outfit==outfit_catalog[i-1].id)
            change_morph(0.55,morph_controls[0])
            assert(is_equal_approx(outfit_mesh.get_blend_shape_value(outfit_mesh.find_blend_shape_by_name(morph_controls[0].positive)),0.55))
            if is_instance_valid(bust_mesh): assert(is_equal_approx(bust_mesh.get_blend_shape_value(bust_mesh.find_blend_shape_by_name(morph_controls[0].positive)),0.55))
            await get_tree().process_frame
            await RenderingServer.frame_post_draw
            assert(get_viewport().get_texture().get_image().save_png("res://capture-outfit-"+outfit_catalog[i-1].id+".png")==OK)
        change_outfit(0)
        assert(outfit_mesh==null and bust_mesh==null and appearance.values.outfit=="none")
        print("STATECRAFT_WARDROBE_PREVIEW_OK")
    for i in range(1,EXPRESSIONS.size()):
        change_expression(i,false)
        for j in range(1,EXPRESSIONS.size()):
            assert(is_equal_approx(head.get_blend_shape_value(head.find_blend_shape_by_name(EXPRESSIONS[j])),1.0 if i==j else 0.0))
        assert(appearance.values.expression==i)
    change_expression(0,false)
    change_expression(1,true)
    await expression_tween.finished
    assert(is_equal_approx(head.get_blend_shape_value(head.find_blend_shape_by_name("smile")),1.0))
    change_expression(2,true)
    await expression_tween.finished
    assert(is_zero_approx(head.get_blend_shape_value(head.find_blend_shape_by_name("smile"))))
    assert(is_equal_approx(head.get_blend_shape_value(head.find_blend_shape_by_name("concern")),1.0))
    change_expression(0,false)
    print("STATECRAFT_EXPRESSION_PREVIEW_OK")
    assert(is_equal_approx(age_weight(18),-1.0))
    assert(is_zero_approx(age_weight(40)))
    assert(is_equal_approx(age_weight(100),1.0))
    assert(gray_fraction(30)==0.0 and gray_fraction(80)>gray_fraction(60))
    if "--qualify-age" in OS.get_cmdline_user_args():
        assert(hair_catalog.size()==5 and outfit_catalog.size()>=4)
        hair_select.select(1)
        change_hair(1)
        outfit_select.select(1)
        change_outfit(1)
        change_hair_color(2)
        var identity_width=appearance.values.face_width_percent
        for years in [18,40,65,85,100]:
            age_slider.set_value_no_signal(years)
            change_age(years)
            assert(appearance.values.portrait_age==years and appearance.values.face_width_percent==identity_width)
            for mesh in [head,eye_mesh,hair_mesh,outfit_mesh,bust_mesh]:
                if not is_instance_valid(mesh): continue
                var node: MeshInstance3D=mesh
                assert(is_equal_approx(node.get_blend_shape_value(node.find_blend_shape_by_name("visual_age_positive")),maxf(0,age_weight(years))))
                assert(is_equal_approx(node.get_blend_shape_value(node.find_blend_shape_by_name("visual_age_negative")),maxf(0,-age_weight(years))))
            assert(is_equal_approx(float(hair_mesh.material_override.get_shader_parameter("gray_amount")),gray_fraction(years)))
            assert(hair_mesh.material_override.get_shader_parameter("hair_tint").is_equal_approx(HAIR_COLORS[2]))
            change_expression(1,false)
            assert(is_equal_approx(head.get_blend_shape_value(head.find_blend_shape_by_name("smile")),1.0))
            await get_tree().process_frame
            await RenderingServer.frame_post_draw
            assert(get_viewport().get_texture().get_image().save_png("res://capture-age-%d.png" % years)==OK)
            change_expression(0,false)
        change_age(40)
        assert(appearance.values.portrait_age==40 and appearance.values.visual_age_percent==0)
        print("STATECRAFT_AGE_PREVIEW_OK")
    if "--qualify-cache" in OS.get_cmdline_user_args():
        var cache=preload("res://portrait_cache.gd").new(head_data,16)
        var profile:Array[int]=[]
        profile.resize(morph_controls.size())
        profile.fill(0)
        var start:=Time.get_ticks_usec()
        var neutral: ArrayMesh=cache.get_portrait(profile)
        assert(neutral.get_blend_shape_count()==0)
        var baseline: PackedVector3Array=neutral.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
        var expected:=vectors(head_data.vertices)
        assert(baseline.size()==expected.size())
        for i in baseline.size(): assert(baseline[i].is_equal_approx(expected[i]))
        assert(cache.get_portrait(profile)==neutral)
        for i in range(1,21):
            profile[0]=i*5
            var candidate: ArrayMesh=cache.get_portrait(profile)
            assert(candidate.get_blend_shape_count()==0)
        assert(cache.entries.size()==16 and cache.evictions==5 and cache.hits==1)
        var final_mesh: ArrayMesh=cache.get_portrait(profile)
        assert(cache.hits==2)
        var endpoint:=vectors(head_data.shapes[morph_controls[0].positive].vertices)
        var actual: PackedVector3Array=final_mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
        for i in actual.size(): assert(actual[i].distance_to(endpoint[i])<0.0001)
        head.mesh=final_mesh
        await get_tree().process_frame
        await RenderingServer.frame_post_draw
        assert(get_viewport().get_texture().get_image().save_png("res://capture-cache.png")==OK)
        print("STATECRAFT_PORTRAIT_CACHE_OK ",JSON.stringify({"capacity":16,"entries":cache.entries.size(),"hits":cache.hits,"misses":cache.misses,"evictions":cache.evictions,"elapsed_us_including_render":Time.get_ticks_usec()-start}))
    print("STATECRAFT_CONFIGURA_MPFB_OK")
    get_tree().quit(0)
