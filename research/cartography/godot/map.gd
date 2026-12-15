extends Control
# Display-only geographic selection. Never grants a mandate or creates a world.
var ids: Image
var metadata: Dictionary
var texture: TextureRect
var material_view: ShaderMaterial
var info: Label
var heading: Label
var zoom: float = 1.0
var offset := Vector2.ZERO
var dragging := false
var moved := false
var selected := 0
var palette: Image
var palette_texture: ImageTexture
var palette_rows := 0
var palette_updates := 0
var terrain_mode := true
var detail_label: Label
var mode_button: Button
var map_size := Vector2.ZERO

func _ready() -> void:
    mouse_filter = Control.MOUSE_FILTER_STOP
    texture = TextureRect.new()
    texture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
    texture.mouse_filter = Control.MOUSE_FILTER_IGNORE
    add_child(texture)
    material_view = ShaderMaterial.new()
    material_view.shader = preload("res://selection.gdshader")
    texture.material = material_view
    var panel := PanelContainer.new()
    panel.position = Vector2(18,18)
    var style := StyleBoxFlat.new()
    style.bg_color = Color("#14232cee")
    style.border_color = Color("#dfbf83")
    style.set_border_width_all(1)
    style.content_margin_left = 16
    style.content_margin_right = 16
    style.content_margin_top = 12
    style.content_margin_bottom = 12
    panel.add_theme_stylebox_override("panel",style)
    add_child(panel)
    var stack := VBoxContainer.new()
    panel.add_child(stack)
    heading = Label.new()
    heading.text = "STATECRAFT  |  CHOISIR UN PAYS"
    stack.add_child(heading)
    info = Label.new()
    info.text = "Sélectionnez un territoire"
    stack.add_child(info)
    detail_label = Label.new()
    detail_label.text = "Géographie réelle · données politiques non chargées"
    detail_label.modulate = Color("#a8bdc2")
    detail_label.add_theme_font_size_override("font_size",13)
    stack.add_child(detail_label)
    var row := HBoxContainer.new()
    stack.add_child(row)
    for item in ["world","central-africa"]:
        var b := Button.new()
        b.text = "Monde" if item == "world" else "Afrique centrale"
        b.pressed.connect(load_map.bind(item))
        row.add_child(b)
    mode_button = Button.new()
    mode_button.text = "Terrain / Politique"
    mode_button.pressed.connect(toggle_mode)
    row.add_child(mode_button)
    for factor in [1.2,1.0/1.2]:
        var z := Button.new()
        z.text = "+" if factor > 1.0 else "−"
        z.pressed.connect(zoom_center.bind(factor))
        row.add_child(z)
    resized.connect(layout_map)
    load_map("world")
    if "--qualify" in OS.get_cmdline_user_args():
        call_deferred("qualify")

func load_map(name: String) -> void:
    var root := "res://data/" + name + "/"
    metadata = JSON.parse_string(FileAccess.get_file_as_string(root + "map.json"))
    ids = Image.load_from_file(root + "ids.png")
    var visible := Image.load_from_file(root + "political.png")
    var terrain := Image.load_from_file(root + "terrain.png")
    var labels := Image.load_from_file(root + "labels.png")
    var sdf := Image.load_from_file(root + "country-sdf.png")
    palette = Image.load_from_file(root + "palette.png")
    assert(sdf != null and palette != null)
    palette_rows = int(metadata.palette.rows_per_bank)
    assert(palette.get_width()==256 and palette.get_height()==palette_rows*3)
    assert(sdf.get_size()==ids.get_size())
    palette_texture = ImageTexture.create_from_image(palette)
    selected = 0
    assert(terrain != null and labels != null)
    assert(terrain.get_size() == ids.get_size() and labels.get_size() == ids.get_size())
    assert(ids != null and visible != null)
    assert(ids.get_size() == visible.get_size())
    texture.texture = ImageTexture.create_from_image(visible)
    material_view.set_shader_parameter("id_map", ImageTexture.create_from_image(ids))
    material_view.set_shader_parameter("terrain_map", ImageTexture.create_from_image(terrain))
    material_view.set_shader_parameter("label_map", ImageTexture.create_from_image(labels))
    material_view.set_shader_parameter("color_map_image",palette_texture)
    material_view.set_shader_parameter("country_sdf_image",ImageTexture.create_from_image(sdf))
    material_view.set_shader_parameter("terrain_mode",terrain_mode)
    zoom = 1.0
    offset = Vector2.ZERO
    select_id(0)
    layout_map()

func toggle_mode() -> void:
    terrain_mode = not terrain_mode
    material_view.set_shader_parameter("terrain_mode",terrain_mode)
    mode_button.text = "Terrain" if terrain_mode else "Politique"

func zoom_center(factor: float) -> void:
    zoom_at(size/2.0,factor)

func layout_map() -> void:
    if ids == null: return
    var native := Vector2(ids.get_size())
    var fit := minf(size.x/native.x, size.y/native.y)
    map_size = native * fit * zoom
    texture.size = map_size
    texture.position = (size-map_size)/2.0 + offset

func id_at(screen: Vector2) -> int:
    if ids == null or map_size.x <= 0.0 or map_size.y <= 0.0: return 0
    var uv := (screen-texture.position)/map_size
    if uv.x < 0.0 or uv.x >= 1.0 or uv.y < 0.0 or uv.y >= 1.0: return 0
    var px := Vector2i(floori(uv.x*ids.get_width()),floori(uv.y*ids.get_height()))
    var c := ids.get_pixelv(px)
    return c.r8 + c.g8*256

func select_id(id: int) -> void:
    if selected != 0:
        palette.set_pixel(selected&255,(selected>>8)+2*palette_rows,Color.BLACK)
    selected = id if metadata.get("countries",{}).has(str(id)) else 0
    if selected != 0:
        palette.set_pixel(selected&255,(selected>>8)+2*palette_rows,Color("#dfbf83"))
    palette_texture.update(palette)
    palette_updates += 1
    if selected == 0:
        info.text = "Sélectionnez un territoire"
        detail_label.text = "Géographie réelle · données politiques non chargées"
    else:
        var country: Dictionary = metadata.countries[str(selected)]
        info.text = "%s  ·  %s" % [country.label,country.code]
        detail_label.text = "Fiche géographique · pays jouable non qualifié"

# A display-only palette update, not a political state mutation.
func set_display_color(id: int, color: Color) -> bool:
    if id == 0 or not metadata.countries.has(str(id)): return false
    palette.set_pixel(id&255,id>>8,color)
    palette_texture.update(palette)
    palette_updates += 1
    return true

func zoom_at(pos: Vector2, factor: float) -> void:
    var uv := (pos-texture.position)/map_size
    zoom = clampf(zoom*factor,1.0,12.0)
    layout_map()
    offset += pos-(texture.position+uv*map_size)
    # Bound panning to keep at least part of the map visible.
    offset = offset.clamp(-(map_size+size)*0.45,(map_size+size)*0.45)
    layout_map()

func _gui_input(event: InputEvent) -> void:
    if event is InputEventMagnifyGesture:
        zoom_at(event.position,event.factor)
    elif event is InputEventMouseButton:
        if event.pressed and event.button_index == MOUSE_BUTTON_WHEEL_UP: zoom_at(event.position,1.2)
        elif event.pressed and event.button_index == MOUSE_BUTTON_WHEEL_DOWN: zoom_at(event.position,1.0/1.2)
        elif event.button_index == MOUSE_BUTTON_LEFT:
            if event.pressed:
                dragging = true
                moved = false
            else:
                if dragging and not moved: select_id(id_at(event.position))
                dragging = false
    elif event is InputEventMouseMotion and dragging:
        if event.relative.length() > 0.0: moved = true
        offset = (offset+event.relative).clamp(-(map_size+size)*0.45,(map_size+size)*0.45)
        layout_map()

func point_for(t: Dictionary) -> Vector2:
    return texture.position + Vector2((float(t.x)+0.5)/ids.get_width(),(float(t.y)+0.5)/ids.get_height())*map_size

func qualify() -> void:
    var count := 0
    for name in ["world","central-africa"]:
        load_map(name)
        for t in metadata.tests:
            var point := point_for(t)
            assert(id_at(point) == int(t.id),str(t))
            select_id(id_at(point))
            assert(selected == int(t.id))
            zoom_at(point,1.15)
            assert(id_at(point_for(t)) == int(t.id),"zoom picking")
            zoom = 1.0
            offset = Vector2.ZERO
            layout_map()
            count += 1
        assert(id_at(texture.position-Vector2(1,1)) == 0)
        var cam: Dictionary = metadata.tests[0]
        var original_ids := ids.get_data()
        var cid := int(cam.id)
        var old := palette.get_pixel(cid&255,cid>>8)
        var tex_instance := palette_texture.get_instance_id()
        var updates_before := palette_updates
        assert(set_display_color(cid,Color("#618caa")))
        assert(palette.get_pixel(cid&255,cid>>8).is_equal_approx(Color("#618caa")))
        assert(not set_display_color(0,Color.WHITE))
        assert(set_display_color(cid,old))
        assert(palette_updates == updates_before + 2)
        assert(palette_texture.get_instance_id()==tex_instance)
        assert(ids.get_data()==original_ids)
        select_id(cid)
        assert(palette.get_pixel(cid&255,(cid>>8)+2*palette_rows).is_equal_approx(Color("#dfbf83")))
        select_id(0)
        assert(palette.get_pixel(cid&255,(cid>>8)+2*palette_rows).is_equal_approx(Color.BLACK))
        select_id(cid)
        await get_tree().process_frame
        await RenderingServer.frame_post_draw
        var screenshot := get_viewport().get_texture().get_image()
        assert(screenshot.save_png("res://capture-"+name+".png") == OK)
        toggle_mode()
        assert(id_at(point_for(cam)) == int(cam.id))
        await get_tree().process_frame
        await RenderingServer.frame_post_draw
        assert(get_viewport().get_texture().get_image().save_png("res://capture-"+name+"-political.png") == OK)
        toggle_mode()
    print("STATECRAFT_OPEN_GS_PALETTE_OK ",palette_updates)
    print("STATECRAFT_MAP_PICKING_OK ",count)
    get_tree().quit(0)
