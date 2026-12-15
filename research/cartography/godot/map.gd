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
var catalog: Dictionary
var country_search: LineEdit
var country_results: ItemList
var country_card: PanelContainer
var country_title: Label
var country_flag: TextureRect
var country_details: Label
var play_button: Button
var preview_button: Button
var character_wizard
var wizard_overlay: ColorRect
const CharacterWizard = preload("res://character_wizard.gd")
var search_keys: Array[String] = []
var drill_button: Button
var back_button: Button
var current_map := "world"
var previous_map := "world"
var previous_source_key := ""
var map_size := Vector2.ZERO
const PanAdapter = preload("res://pan_adapter.gd")
const LabelLayout = preload("res://third_party/opengs/label_regression.gd")
var inertia
var pan_speed := Vector2.ZERO
var last_motion_ms := 0
var country_overlay: Control
var country_labels: Array[Label] = []
var qualifying := false
var labels_dirty := true

func _ready() -> void:
    mouse_filter = Control.MOUSE_FILTER_STOP
    texture = TextureRect.new()
    texture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
    texture.mouse_filter = Control.MOUSE_FILTER_IGNORE
    add_child(texture)
    inertia = PanAdapter.new(self)
    country_overlay = Control.new()
    country_overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
    add_child(country_overlay)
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
    drill_button = Button.new()
    drill_button.text = "Explorer les régions"
    drill_button.disabled = true
    drill_button.pressed.connect(drill_selected)
    stack.add_child(drill_button)
    back_button = Button.new()
    back_button.text = "Retour au pays"
    back_button.pressed.connect(back_to_country)
    back_button.hide()
    stack.add_child(back_button)
    mode_button = Button.new()
    mode_button.text = "Terrain / Politique"
    mode_button.pressed.connect(toggle_mode)
    row.add_child(mode_button)
    for factor in [1.2,1.0/1.2]:
        var z := Button.new()
        z.text = "+" if factor > 1.0 else "−"
        z.pressed.connect(zoom_center.bind(factor))
        row.add_child(z)
    catalog = JSON.parse_string(FileAccess.get_file_as_string("res://data/country-catalog/catalog.json"))
    assert(catalog.status=="DISPLAY_ONLY_NO_PLAYABLE_COUNTRY")
    create_country_card()
    create_character_preview()
    country_search = LineEdit.new()
    country_search.placeholder_text = "Rechercher un pays / territoire"
    country_search.text_changed.connect(refresh_search)
    stack.add_child(country_search)
    country_results = ItemList.new()
    country_results.custom_minimum_size = Vector2(280,100)
    country_results.item_selected.connect(choose_search_result)
    country_results.hide()
    stack.add_child(country_results)
    resized.connect(layout_map)
    qualifying = "--qualify" in OS.get_cmdline_user_args()
    load_map("world")
    if qualifying:
        call_deferred("qualify")

func create_country_card() -> void:
    country_card = PanelContainer.new()
    var style := StyleBoxFlat.new()
    style.bg_color = Color("#14232cf2")
    style.border_color = Color("#dfbf83")
    style.set_border_width_all(1)
    style.content_margin_left = 18
    style.content_margin_right = 18
    style.content_margin_top = 18
    style.content_margin_bottom = 18
    country_card.add_theme_stylebox_override("panel",style)
    add_child(country_card)
    country_card.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
    country_card.offset_left = -304
    country_card.offset_right = -16
    country_card.offset_top = 16
    var stack := VBoxContainer.new()
    stack.add_theme_constant_override("separation",10)
    country_card.add_child(stack)
    var eyebrow := Label.new()
    eyebrow.text = "FICHE TERRITORIALE"
    eyebrow.add_theme_color_override("font_color",Color("#dfbf83"))
    stack.add_child(eyebrow)
    country_flag = TextureRect.new()
    country_flag.custom_minimum_size = Vector2(160,84)
    country_flag.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
    country_flag.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
    stack.add_child(country_flag)
    country_title = Label.new()
    country_title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
    country_title.add_theme_font_size_override("font_size",24)
    stack.add_child(country_title)
    country_details = Label.new()
    country_details.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
    country_details.add_theme_font_size_override("font_size",14)
    stack.add_child(country_details)
    play_button = Button.new()
    play_button.text = "Commencer une partie"
    play_button.disabled = true
    play_button.tooltip_text = "Aucun dossier juridique et moteur de partie qualifiés"
    stack.add_child(play_button)
    preview_button = Button.new()
    preview_button.text = "Essayer la création (fiction)"
    preview_button.pressed.connect(open_character_preview)
    stack.add_child(preview_button)
    country_card.hide()

func create_character_preview() -> void:
    wizard_overlay = ColorRect.new()
    wizard_overlay.color = Color("#101a22dd")
    wizard_overlay.mouse_filter = Control.MOUSE_FILTER_STOP
    add_child(wizard_overlay)
    wizard_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    character_wizard = CharacterWizard.new()
    wizard_overlay.add_child(character_wizard)
    character_wizard.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
    character_wizard.offset_left = -300
    character_wizard.offset_right = 300
    character_wizard.offset_top = -310
    character_wizard.offset_bottom = 310
    character_wizard.closed.connect(func(): wizard_overlay.hide())
    wizard_overlay.hide()

func open_character_preview() -> void:
    inertia.stop()
    dragging = false
    wizard_overlay.move_to_front()
    wizard_overlay.show()
    character_wizard.begin()

func refresh_search(query: String) -> void:
    country_results.clear()
    search_keys.clear()
    var q := query.strip_edges().to_lower()
    country_results.visible = not q.is_empty()
    if q.is_empty(): return
    var options: Array[String] = []
    for key in metadata.countries:
        var rec: Dictionary = metadata.countries[key]
        var profile: Dictionary = catalog.records.get(rec.source_key,{})
        var search_text := ("%s %s %s" % [rec.label,rec.code,profile.get("name_fr","")]).to_lower()
        if search_text.contains(q):
            options.append(str(key))
    options.sort_custom(func(x,y): return str(metadata.countries[x].label)<str(metadata.countries[y].label))
    for key in options:
        var rec: Dictionary = metadata.countries[key]
        country_results.add_item("%s · %s" % [catalog.records.get(rec.source_key,{}).get("name_fr",rec.label),rec.code])
        search_keys.append(key)
    if search_keys.is_empty():
        country_results.add_item("Aucun territoire visible")
        country_results.set_item_disabled(0,true)

func choose_search_result(index: int) -> void:
    if index<0 or index>=search_keys.size(): return
    var id := int(search_keys[index])
    select_id(id)
    for anchor in metadata.country_labels:
        if int(anchor.id)==id:
            inertia.stop()
            zoom = maxf(zoom,2.0)
            layout_map()
            offset += size/2.0-point_for(anchor)
            offset = offset.clamp(-(map_size+size)*0.45,(map_size+size)*0.45)
            layout_map()
            break
    country_search.clear()
    refresh_search("")

func update_country_card() -> void:
    country_card.visible = selected != 0
    play_button.disabled = true
    preview_button.visible = current_map != "cameroon-admin1"
    country_flag.texture = null
    country_flag.hide()
    if selected == 0: return
    var rec: Dictionary = metadata.countries[str(selected)]
    if current_map == "cameroon-admin1":
        country_title.text = rec.label
        country_details.text = "Cameroun · Région administrative\nIdentifiant : "+str(rec.code)+"\n\nGéographie de référence uniquement."
        return
    var profile: Dictionary = catalog.records.get(rec.source_key,{})
    country_title.text = str(profile.get("name_fr",rec.label))
    var capitals: Array = profile.get("capital_candidates",[])
    var cap := "Non documentée dans ce référentiel"
    if not capitals.is_empty(): cap = ", ".join(PackedStringArray(capitals))
    var continent: Variant = profile.get("continent")
    country_details.text = "Capitale : %s\nContinent : %s\nCode : %s\n\nContexte politique : dossier non qualifié.\n\nAccès : consultation uniquement." % [cap,continent if continent!=null else "Non documenté",rec.code]
    var flag: Variant = profile.get("flag")
    if flag is String:
        var image := Image.load_from_file("res://data/country-catalog/"+flag)
        if image != null and not image.is_empty():
            country_flag.texture = ImageTexture.create_from_image(image)
            country_flag.show()

func load_map(name: String) -> void:
    inertia.stop()
    pan_speed = Vector2.ZERO
    dragging = false
    current_map = name
    back_button.visible = name == "cameroon-admin1"
    heading.text = "STATECRAFT  |  CAMEROUN · RÉGIONS" if name == "cameroon-admin1" else "STATECRAFT  |  CHOISIR UN PAYS"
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
    country_search.clear()
    refresh_search("")
    select_id(0)
    rebuild_country_labels()
    layout_map()

func drill_selected() -> void:
    if selected == 0 or current_map == "cameroon-admin1": return
    var record: Dictionary = metadata.countries[str(selected)]
    if record.code != "CMR": return
    previous_map = current_map
    previous_source_key = record.source_key
    load_map("cameroon-admin1")
    assert(metadata.parent_source_key == previous_source_key)

func back_to_country() -> void:
    if current_map != "cameroon-admin1": return
    load_map(previous_map)
    for key in metadata.countries:
        if metadata.countries[key].source_key == previous_source_key:
            select_id(int(key))
            return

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
    labels_dirty = true

func rebuild_country_labels() -> void:
    for label in country_labels:
        country_overlay.remove_child(label)
        label.queue_free()
    country_labels.clear()
    for rec in metadata.get("country_labels",[]):
        var label := Label.new()
        label.text = str(metadata.countries[str(int(rec.id))].label).to_upper()
        label.mouse_filter = Control.MOUSE_FILTER_IGNORE
        label.add_theme_font_size_override("font_size",13)
        label.add_theme_color_override("font_color",Color("#f4efe5"))
        label.add_theme_color_override("font_outline_color",Color("#14232c"))
        label.add_theme_constant_override("outline_size",4)
        label.hide()
        country_overlay.add_child(label)
        country_labels.append(label)
    labels_dirty = true

func update_country_labels() -> void:
    labels_dirty = false
    var occupied: Array[Rect2] = []
    var scale_uv := map_size / Vector2(ids.get_size())
    for i in range(country_labels.size()):
        var label := country_labels[i]
        var rec: Dictionary = metadata.country_labels[i]
        var anchor := texture.position + Vector2(float(rec.x)+0.5,float(rec.y)+0.5)*scale_uv
        var extent := label.get_combined_minimum_size()
        var rect := Rect2(anchor-extent/2.0,extent).grow(6.0)
        var room := float(rec.radius)*minf(scale_uv.x,scale_uv.y)
        label.hide()
        if room < maxf(12.0,extent.x*0.32): continue
        if not Rect2(Vector2.ZERO,size).encloses(rect): continue
        # Reserve top-left controls; labels do not intercept clicks.
        if rect.intersects(Rect2(0,0,550,310)): continue
        if country_card.visible and rect.intersects(country_card.get_rect()): continue
        var overlaps := false
        for other in occupied:
            if other.intersects(rect):
                overlaps = true
                break
        if overlaps: continue
        var samples: Array = []
        for p in rec.points:
            samples.append(Vector2(float(p[0]),float(p[1]))*scale_uv)
        label.position = anchor-extent/2.0
        label.size = extent
        label.pivot_offset = extent/2.0
        label.rotation = LabelLayout.readable_angle(samples)
        occupied.append(rect.grow(8.0))
        label.show()

func _process(delta: float) -> void:
    if ids == null: return
    if not qualifying and not dragging and inertia.velocity.length() > 0.0:
        inertia.step(minf(delta,0.05))
    if labels_dirty:
        update_country_labels()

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
    drill_button.disabled = true
    drill_button.visible = current_map != "cameroon-admin1"
    if selected == 0:
        info.text = "Sélectionnez un territoire"
        detail_label.text = "Géographie réelle · données politiques non chargées"
    else:
        var country: Dictionary = metadata.countries[str(selected)]
        info.text = "%s  ·  %s" % [country.label,country.code]
        if current_map == "cameroon-admin1":
            detail_label.text = "Cameroun · Région administrative · géographie de référence"
        else:
            detail_label.text = "Fiche géographique · pays jouable non qualifié"
            drill_button.disabled = country.code != "CMR"
    update_country_card()
    labels_dirty = true

# A display-only palette update, not a political state mutation.
func set_display_color(id: int, color: Color) -> bool:
    if id == 0 or not metadata.countries.has(str(id)): return false
    palette.set_pixel(id&255,id>>8,color)
    palette_texture.update(palette)
    palette_updates += 1
    return true

func zoom_at(pos: Vector2, factor: float) -> void:
    inertia.stop()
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
                inertia.stop()
                pan_speed = Vector2.ZERO
                last_motion_ms = Time.get_ticks_msec()
                dragging = true
                moved = false
            else:
                if dragging and not moved: select_id(id_at(event.position))
                if dragging and moved and Time.get_ticks_msec()-last_motion_ms < 100:
                    inertia.velocity = pan_speed.limit_length(1800.0)
                dragging = false
    elif event is InputEventMouseMotion and dragging:
        if event.relative.length() > 0.0:
            moved = true
            var now := Time.get_ticks_msec()
            var elapsed := maxf(0.008,float(now-last_motion_ms)/1000.0)
            pan_speed = event.relative/elapsed
            last_motion_ms = now
        offset = (offset+event.relative).clamp(-(map_size+size)*0.45,(map_size+size)*0.45)
        layout_map()

func point_for(t: Dictionary) -> Vector2:
    return texture.position + Vector2((float(t.x)+0.5)/ids.get_width(),(float(t.y)+0.5)/ids.get_height())*map_size

func qualify() -> void:
    var count := 0
    for name in ["world","central-africa","cameroon-admin1"]:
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
        # Exercise the actual OpenGS-adapted camera integrator, with deterministic steps.
        offset = Vector2.ZERO
        layout_map()
        inertia.velocity = Vector2(120.0,0.0)
        inertia.step(0.13)
        assert(absf(offset.x-15.6)<0.001)
        assert(absf(inertia.velocity.x-60.0)<0.001)
        inertia.stop()
        offset = Vector2.ZERO
        layout_map()
        assert(absf(LabelLayout.calculate_linear_regression([Vector2(1,2),Vector2(2,4),Vector2(3,6)]).y-2.0)<0.001)
        assert(LabelLayout.readable_angle([Vector2(1,2),Vector2(1,3)])==0.0)
        update_country_labels()
        assert(country_labels.size()>0)
        for rec in metadata.country_labels:
            var p := point_for(rec)
            assert(id_at(p)==int(rec.id),"country label anchor")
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
    # Traverse the public UI actions, not a second unrelated mock.
    load_map("world")
    select_id(int(metadata.tests[0].id))
    assert(not drill_button.disabled)
    var parent_key: String = metadata.countries[str(selected)].source_key
    drill_selected()
    assert(current_map=="cameroon-admin1" and metadata.parent_source_key==parent_key)
    assert(metadata.countries.size()==10)
    for t in metadata.tests:
        select_id(id_at(point_for(t)))
        assert(selected==int(t.id))
        if selected!=0:
            assert(metadata.countries[str(selected)].parent_source_key==parent_key)
    back_to_country()
    assert(current_map=="world" and selected!=0)
    assert(metadata.countries[str(selected)].source_key==parent_key)
    # Search and selection go through the same public UI handlers.
    refresh_search("cameroun")
    assert(search_keys.size()==1)
    choose_search_result(0)
    assert(metadata.countries[str(selected)].code=="CMR")
    assert(country_title.text=="Cameroun" and country_flag.texture!=null)
    assert(country_details.text.to_lower().contains("yaound"))
    assert(play_button.disabled)
    refresh_search("zzzz-no-such-country")
    assert(search_keys.is_empty() and country_results.is_item_disabled(0))
    refresh_search("")
    select_id(0)
    assert(not country_card.visible and play_button.disabled)
    select_id(int(metadata.tests[0].id))
    await get_tree().process_frame
    await RenderingServer.frame_post_draw
    assert(get_viewport().get_texture().get_image().save_png("res://capture-country-card.png")==OK)
    open_character_preview()
    character_wizard.qualify()
    assert(wizard_overlay.visible and play_button.disabled)
    await get_tree().process_frame
    await RenderingServer.frame_post_draw
    assert(get_viewport().get_texture().get_image().save_png("res://capture-character-preview.png")==OK)
    character_wizard.back()
    character_wizard.back()
    await get_tree().process_frame
    await RenderingServer.frame_post_draw
    assert(get_viewport().get_texture().get_image().save_png("res://capture-personality-preview.png")==OK)
    character_wizard.advance()
    character_wizard.advance()
    character_wizard.advance()
    assert(not wizard_overlay.visible and character_wizard.draft.is_empty())
    assert(play_button.disabled)
    print("STATECRAFT_CHARACTER_PROFILE_OK")
    print("STATECRAFT_CHARACTER_PREVIEW_OK")
    print("STATECRAFT_COUNTRY_CATALOG_OK ",catalog.records.size())
    print("STATECRAFT_ADMIN1_DRILLDOWN_OK 10")
    print("STATECRAFT_OPEN_GS_CAMERA_LABELS_OK")
    print("STATECRAFT_OPEN_GS_PALETTE_OK ",palette_updates)
    print("STATECRAFT_MAP_PICKING_OK ",count)
    get_tree().quit(0)
