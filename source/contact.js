// Static frames already contain a depth buffer for the subpixel pass. Reuse it
// for contact shading. No extra geometry render, normal target or ray tracing.
export const contacts=/* glsl */`
uniform sampler2D sceneDepth;
uniform float farLog;
uniform vec2 lens;
vec3 viewPos(vec2 screen){
    float d=textureLod(sceneDepth,screen,0.).r;
    float z=exp2(d*farLog)-1.;
    return vec3((2.*screen-1.)*lens,-1.)*z;
}
float visibility(vec2 uv){
    vec3 p=viewPos(uv);
    float z=-p.z;
    if(z<.06||z>420.)return 1.;
    vec3 l=p-viewPos(uv-vec2(px.x,0.)),r=viewPos(uv+vec2(px.x,0.))-p;
    vec3 b=p-viewPos(uv-vec2(0.,px.y)),t=viewPos(uv+vec2(0.,px.y))-p;
    vec3 n=cross(abs(l.z)<abs(r.z)?l:r,abs(b.z)<abs(t.z)?b:t);
    n*=inversesqrt(max(1.e-17,dot(n,n)));
    float pixel=max(.0001,2.*z*px.y*lens.y);
    float occ=0.;
    vec2 dir=vec2(.958244,.285952);
    // Deterministic, paired directions avoid noise when a view is restored.
    for(int i=0;i<10;i++){
        float ratio=(float(i)+1.)/10.;
        float radius=clamp(ratio*ratio*1.55/pixel,1.35,64.);
        vec2 reach=dir*radius*px;
        for(int j=0;j<2;j++){
            vec3 d=viewPos(uv+reach)-p;
            float length2=max(.000001,dot(d,d));
            float angle=(dot(n,d)-.28*pixel)*inversesqrt(length2);
            occ+=clamp(angle-.075,0.,1.)/(1.+length2*.847);
            reach=-reach;
        }
        dir=mat2(.362374,.932033,-.932033,.362374)*dir;
    }
    return 1.-min(.44,.105*occ)*(1.-smoothstep(140.,420.,z));
}
`
