extends Resource
# Adapted Configura character_state.gd, 0a7b08b74a5a7e684d3242cf3f1140cffed023cb, MIT.
# Keep node-independent values and record operation; remove wall clock, arbitrary metadata,
# external asset paths and Godot 4.4 typed dictionaries. Presentation draft only.
@export var values: Dictionary = {}
func record(option_id: String, value: Variant) -> void:
    values[option_id] = value
