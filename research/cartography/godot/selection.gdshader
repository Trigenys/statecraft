shader_type canvas_item;
uniform sampler2D id_map : filter_nearest, repeat_disable;
uniform sampler2D terrain_map : filter_linear, repeat_disable;
uniform sampler2D label_map : filter_linear, repeat_disable;
uniform bool terrain_mode = true;
uniform vec2 selected_id = vec2(0.0);
void fragment(){
    vec2 k = texture(id_map, UV).rg;
    vec2 step_uv = 1.0 / vec2(textureSize(id_map, 0));
    bool land = length(k)>0.001;
    bool border = distance(k,texture(id_map,UV+vec2(step_uv.x,0.0)).rg)>0.001 ||
                  distance(k,texture(id_map,UV+vec2(0.0,step_uv.y)).rg)>0.001 ||
                  distance(k,texture(id_map,UV-vec2(step_uv.x,0.0)).rg)>0.001 ||
                  distance(k,texture(id_map,UV-vec2(0.0,step_uv.y)).rg)>0.001;
    vec3 political=texture(TEXTURE,UV).rgb;
    vec3 relief=texture(terrain_map,UV).rgb;
    vec3 c = terrain_mode ? mix(relief,political,land ? 0.12 : 0.14) : mix(political,relief,0.22);
    if (land && border) c = mix(c,vec3(0.89,0.83,0.67),0.70);
    if (length(selected_id)>0.0 && distance(k,selected_id)<0.001){
        c = mix(c,vec3(0.91,0.71,0.31),border ? 0.88 : 0.23);
    }
    vec4 labels=texture(label_map,UV);
    COLOR=vec4(mix(c,labels.rgb,labels.a),1.0);
}
