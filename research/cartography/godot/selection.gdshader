// Adapted from OpenGS map/map_shaders/map2d.gdshader (8cf999c27912b22ca629811b6811e714ec7f1f99).
// Copyright (c) 2025 Thomas-Holtvedt. MIT; see third_party/opengs/LICENSE.
// Palette lookup, country fade and selection logic adapted for Godot 4.3 Compatibility.
// Upstream source retained verbatim as a non-executable reference.
// Changes: no controller checkering; CPU-generated border distance, single ID layer,
// explicit state palette, Natural Earth terrain/labels, no runtime GPU compute.
shader_type canvas_item;

uniform sampler2D id_map : filter_nearest, repeat_disable;
uniform sampler2D color_map_image : filter_nearest, repeat_disable;
uniform sampler2D country_sdf_image : filter_linear, repeat_disable;
uniform sampler2D terrain_map : filter_linear, repeat_disable;
uniform sampler2D label_map : filter_linear, repeat_disable;
uniform bool terrain_mode = true;
uniform float country_fade_inwards = 14.0;
uniform float selection_thickness = 2.5;
const float COUNTRY_SDF_DIST_MAX = 128.0;
// Convert integer pixel coordinates to texel-center UV for pixel-perfect sampling
vec2 cm_uv(int px, int py, ivec2 cm_size) {
	return (vec2(float(px), float(py)) + 0.5) / vec2(cm_size);
}

// Extract integer lookup coordinates from a lookup texture sample
ivec2 lut_coords(vec3 lut_sample) {
	return ivec2(int(lut_sample.r * 255.0 + 0.5), int(lut_sample.g * 255.0 + 0.5));
}


void fragment() {
    // OpenGS byte lookup and texel-centre palette sampling (adapted).
    ivec2 cm_size = textureSize(color_map_image, 0);
    int num_rows = cm_size.y / 3;
    vec3 lookup_texture = texture(id_map, UV).rgb;
    ivec2 lut = lut_coords(lookup_texture);
    vec4 map_mode_primary = texture(color_map_image, cm_uv(lut.x, lut.y, cm_size));
    vec4 map_mode_secondary = texture(color_map_image, cm_uv(lut.x, lut.y + num_rows, cm_size));
    vec4 selected_color = texture(color_map_image, cm_uv(lut.x, lut.y + 2 * num_rows, cm_size));
    bool land = lut.x != 0 || lut.y != 0;
    float country_dist = texture(country_sdf_image, UV).b * COUNTRY_SDF_DIST_MAX;
    // OpenGS inward country fade; no invented ownership outside the geography.
    float fade_dist = country_fade_inwards;
    float final_alpha = fade_dist <= 0.0 ? 0.0 : 1.0 - smoothstep(0.0, fade_dist, country_dist);
    float border_alpha = 1.0 - smoothstep(0.35,1.8,country_dist);
    vec3 relief = texture(terrain_map, UV).rgb;
    vec3 c = relief;
    if (land) {
        float tint = terrain_mode ? 0.06 + final_alpha * 0.30 : 0.36 + final_alpha * 0.38;
        c = mix(relief,map_mode_primary.rgb,tint);
        c = mix(c,map_mode_secondary.rgb,border_alpha*0.70);
        // OpenGS selection edge highlighting adapted to scalar distance.
        if (length(selected_color.rgb) > 0.01) {
            float sel_alpha = 1.0 - smoothstep(selection_thickness - 0.5, selection_thickness + 0.5, country_dist);
            c = mix(c,selected_color.rgb,max(0.14,sel_alpha*0.92));
        }
    }
    vec4 labels = texture(label_map, UV);
    COLOR = vec4(mix(c,labels.rgb,labels.a),1.0);
}
