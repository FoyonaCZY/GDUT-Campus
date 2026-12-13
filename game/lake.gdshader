shader_type spatial;
render_mode cull_back, unshaded;
uniform sampler2D mirror_map : source_color, filter_linear, repeat_disable;
uniform mat4 mirror_vp;
uniform bool projection_active=false;
uniform vec3 sun_dir;
uniform float dusk=0.;
uniform float moonlight=0.;
varying vec3 world;
varying vec4 projected;

void vertex(){
    world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    projected=mirror_vp*vec4(world,1.);
}
float hash21(vec2 p){
    vec3 q=fract(p.xyx*vec3(.1031,.1030,.0973));
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
float noise2(vec2 p){
    vec2 i=floor(p),f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(hash21(i),hash21(i+vec2(1.,0.)),f.x),
               mix(hash21(i+vec2(0.,1.)),hash21(i+vec2(1.,1.)),f.x),f.y);
}
void fragment(){
    vec2 p=world.xz;
    vec3 eye=CAMERA_POSITION_WORLD-world;
    float range=max(.01,length(eye));
    vec3 v=eye/range;
    float time=TIME*.44;
    vec2 wind=mat2(vec2(.91,.41),vec2(-.41,.91))*p;
    float q=noise2(wind*vec2(.61,2.18)+vec2(-.4,time));
    float wide=noise2(wind*vec2(.19,.52)-vec2(.17,.62)*time);
    float small=noise2((wind+vec2(0.,.12*q))*vec2(1.1,6.8)+vec2(time,-1.23*time));
    float grain=1.-smoothstep(.042,.38,length(fwidth(p)));
    float glint=noise2(wind*vec2(5.1,19.3)+vec2(-time*.72,time*.97))*grain;
    vec2 warp=vec2((q-.5)*.018+(small-.5)*.017,(wide-.5)*.022+(small-.5)*.036+(glint-.5*grain)*.014);
    vec3 n=normalize(vec3(warp.x*1.5,1.,warp.y*1.18));
    float f=.24+.65*pow(1.-max(0.,dot(n,v)),3.3);
    vec3 deep=mix(vec3(.030,.075,.045),vec3(.024,.033,.025),dusk);
    vec3 sky=mix(vec3(.21,.32,.33),vec3(.48,.26,.145),dusk);
    deep=mix(deep,vec3(.006,.014,.024),moonlight);
    sky=mix(sky,vec3(.029,.052,.095),moonlight);
    vec3 spec=sky;
    if(projection_active&&projected.w>0.){
        vec2 uv=projected.xy/projected.w*vec2(.5,-.5)+.5;
        vec2 b=smoothstep(vec2(.0),vec2(.049),min(uv,1.-uv));
        vec2 wobble=warp*(.52+.47*smoothstep(.11,.6,v.y));
        vec3 image=texture(mirror_map,clamp(uv+wobble,vec2(.002),vec2(.998))).rgb;
        spec=mix(sky,image*vec3(.85,.94,.70),b.x*b.y*(1.-smoothstep(140.,220.,range)));
    }
    float gleam=pow(max(0.,dot(normalize(sun_dir+v),n)),910.);
    vec3 light=mix(vec3(1.,.91,.68),vec3(1.,.53,.20),dusk);
    ALBEDO=mix(deep*(.86+q*.12+wide*.16),spec,.76*f)+gleam*light*mix(1.54,.097,moonlight);
}
