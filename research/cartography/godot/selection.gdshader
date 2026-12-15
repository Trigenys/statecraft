shader_type canvas_item;
uniform sampler2D id_map : filter_nearest, repeat_disable;
uniform vec2 selected_id = vec2(0.0);
void fragment(){
    vec4 c = texture(TEXTURE, UV);
    vec2 k = texture(id_map, UV).rg;
    if (length(selected_id)>0.0 && distance(k,selected_id)<0.001) {
        c.rgb = mix(c.rgb,vec3(0.95,0.75,0.36),0.55);
    }
    COLOR=c;
}
