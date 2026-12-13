// The reusable structural material also occurs in the streamed cells. A
// world-aligned aggregate sample keeps the grain continuous across their seams.
export function architecturalFinish(material,materials,eco){
 if(eco)return
 const surface=[...materials].find(m=>m.name==='柱廊饰面'&&m.map)
 if(!surface)return
 const coat=surface.map
 material.customProgramCacheKey=()=> 'gdut-aggregate-2'
 material.onBeforeCompile=shader=>{
   shader.uniforms.coatMap={value:coat}
   shader.vertexShader='varying vec3 campusPoint;\n'+shader.vertexShader.replace(
      '#include <project_vertex>',`
      #include <project_vertex>
      vec4 member=vec4(transformed,1.);
      #ifdef USE_INSTANCING
        member=instanceMatrix*member;
      #endif
      campusPoint=(modelMatrix*member).xyz;`)
   shader.fragmentShader='varying vec3 campusPoint; uniform sampler2D coatMap;\n'+shader.fragmentShader
      .replace('#include <color_fragment>',`
        #include <color_fragment>
        vec3 areaNormal=abs(cross(dFdx(campusPoint),dFdy(campusPoint)));
        vec2 tile=areaNormal.y>max(areaNormal.x,areaNormal.z)?campusPoint.xz:
             (areaNormal.x>areaNormal.z?campusPoint.zy:campusPoint.xy);
        float materialDetail=1.-smoothstep(58.,126.,length(vViewPosition));
        float granule=0.;
        vec2 tileDx=dFdx(tile),tileDy=dFdy(tile);
        if(materialDetail>.0001){
          float fine=textureGrad(coatMap,tile*.376,tileDx*.376,tileDy*.376).g;
          float mottling=textureGrad(coatMap,tile*.082,tileDx*.082,tileDy*.082).r;
          granule=clamp(fine*1.35+mottling*.55-.426,-.185,.181);
          float footprint=1.-smoothstep(.16,.69,campusPoint.y);
          diffuseColor.rgb*=1.+materialDetail*(granule-.085*footprint);
        }`)
      .replace('#include <roughnessmap_fragment>',`
        #include <roughnessmap_fragment>
        roughnessFactor=clamp(roughnessFactor-.084*materialDetail+granule*.421,.56,.974);`)
      .replace('#include <normal_fragment_maps>',`
        #include <normal_fragment_maps>
        vec3 sdX=dFdx(-vViewPosition),sdY=dFdy(-vViewPosition);
        vec3 r1=cross(sdY,normal),r2=cross(normal,sdX);
        float det=dot(sdX,r1);
        vec3 grad=(dFdx(granule)*r1+dFdy(granule)*r2)/max(abs(det),1.e-9);
        normal=normalize(normal-clamp(grad*.0026,vec3(-.11),vec3(.11))*materialDetail);`)
 }
}

// Colour is resolved in a single place. The extra headroom keeps highlights
// readable when looking from the shade towards the sun or illuminated signs.
export const response=`
vec3 displayRGB(vec3 c){
    c=max(c,vec3(0.));
    vec3 headroom=max(vec3(0.),c-.612);
    c=min(c,vec3(.612))+.388*(1.-exp(-headroom/.388));
    return mix(12.92*c,1.055*pow(c,vec3(1./2.4))-.055,step(.0031308,c));
}
`
