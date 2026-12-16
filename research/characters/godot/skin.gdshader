shader_type spatial;
render_mode cull_disabled;
uniform vec4 skin_tone : source_color = vec4(0.71,0.52,0.41,1.0);
uniform sampler2D face_map : filter_linear;
uniform sampler2D lid_map : filter_linear;
uniform sampler2D lip_map : filter_linear;
// Native region maps, not photographic albedo. Modulation deliberately subtle until visual review.
void fragment() {
    float face = texture(face_map, UV).r;
    float lids = texture(lid_map, UV).r;
    float lips = texture(lip_map, UV).r;
    vec3 base = skin_tone.rgb * mix(0.94,1.04,face);
    base = mix(base,base * vec3(0.96,0.86,0.83),lids * 0.18);
    ALBEDO = mix(base,base * vec3(1.05,0.75,0.78),lips * 0.24);
    ROUGHNESS = mix(0.78,0.54,lips * 0.35);
    SPECULAR = 0.28;
}
