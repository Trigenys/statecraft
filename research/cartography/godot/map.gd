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
    add_child(panel)
    var stack := VBoxContainer.new()
    panel.add_child(stack)
    heading = Label.new()
    heading.text = "STATECRAFT  |  CHOISIR UN PAYS"
    stack.add_child(heading)
    info = Label.new()
    info.text = "Sélectionnez un territoire"
    stack.add_child(info)
    var row := HBoxContainer.new()
    stack.add_child(row)
    for item in ["world","central-africa"]:
        var b := Button.new()
        b.text = "Monde" if item == "world" else "Afrique centrale"
        b.pressed.connect(load_map.bind(item))
        row.add_child(b)
    resized.connect(layout_map)
    load_map("world")
    if "--qualify" in OS.get_cmdline_user_args():
        call_deferred("qualify")

func load_map(name: String) -> void:
    var root := "res://data/" + name + "/"
    metadata = JSON.parse_string(FileAccess.get_file_as_string(root + "map.json"))
    ids = Image.load_from_file(root + "ids.png")
    var visible := Image.load_from_file(root + "political.png")
    assert(ids != null and visible != null)
    assert(ids.get_size() == visible.get_size())
    texture.texture = ImageTexture.create_from_image(visible)
    material_view.set_shader_parameter("id_map", ImageTexture.create_from_image(ids))
    zoom = 1.0
    offset = Vector2.ZERO
    select_id(0)
    layout_map()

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
    selected = id if metadata.get("countries",{}).has(str(id)) else 0
    material_view.set_shader_parameter("selected_id",Vector2(float(selected&255),float(selected>>8))/255.0)
    if selected == 0:
        info.text = "Sélectionnez un territoire"
    else:
        var country: Dictionary = metadata.countries[str(selected)]
        info.text = "%s  ·  %s  |  Pays pilote non qualifié" % [country.label,country.code]

func zoom_at(pos: Vector2, factor: float) -> void:
    var uv := (pos-texture.position)/map_size
    zoom = clampf(zoom*factor,1.0,12.0)
    layout_map()
    offset += pos-(texture.position+uv*map_size)
    # Bound panning to keep at least part of the map visible.
    offset = offset.clamp(-(map_size+size)*0.45,(map_size+size)*0.45)
    layout_map()

func _gui_input(event: InputEvent) -> void:
    if event is InputEventMouseButton:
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
        select_id(int(cam.id))
        await get_tree().process_frame
        await RenderingServer.frame_post_draw
        var screenshot := get_viewport().get_texture().get_image()
        assert(screenshot.save_png("res://capture-"+name+".png") == OK)
    print("STATECRAFT_MAP_PICKING_OK ",count)
    get_tree().quit(0)
