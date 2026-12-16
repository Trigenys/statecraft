extends "res://third_party/opengs/pva_calculator.gd"
# Statecraft adapter: screen-space pan only, not a 3D camera or political state.
func _init(owner: Node) -> void:
    super(owner, 1.0, 0.13, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO)

func get_value() -> Vector2:
    return global.offset

func set_value(value) -> void:
    global.offset = value
    global.layout_map()

func get_final_frame_acceleration() -> Vector2:
    return frame_acceleration

func stop() -> void:
    velocity = Vector2.ZERO
    frame_acceleration = Vector2.ZERO

func step(delta: float) -> void:
    var bounds: Vector2 = (global.map_size + global.size)*0.45
    min_bound = -bounds
    max_bound = bounds
    process(delta)
    if velocity.length() < 5.0:
        stop()
