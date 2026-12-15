shader_type spatial;
render_mode cull_disabled;
uniform sampler2D hair_texture : source_color, filter_linear_mipmap;
uniform vec4 hair_tint : source_color = vec4(1.0);
uniform float gray_amount : hint_range(0.0,0.85) = 0.0;
void fragment() {
    vec4 texel=texture(hair_texture,UV);
    vec3 dyed=texel.rgb*hair_tint.rgb;
    float luminance=dot(texel.rgb,vec3(0.2126,0.7152,0.0722));
    vec3 silver=vec3(mix(0.20,0.72,luminance));
    ALBEDO=mix(dyed,silver,gray_amount);
    ALPHA=texel.a;
    ALPHA_SCISSOR_THRESHOLD=0.4;
    ROUGHNESS=0.82;
}
