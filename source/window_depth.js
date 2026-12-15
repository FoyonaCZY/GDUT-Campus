import depth from './window_depth.hlsl'

// Keep a single ray/room definition shared with the editor material. The
// native basis is X east, Y south, Z above grade. Three.js is X, Z, Y.
const source=depth.replace(/\bfloat([234])\b/g,'vec$1')
  .replace(/\blerp\b/g,'mix').replace(/\bfrac\b/g,'fract')
const styles=new Map([['玻璃幕墙',0],['教室窗',1],['宿舍窗及空调机',2]])
export function windowDepth(mat,eco){
 const style=styles.get(mat.name)
 if(eco||style===undefined||!mat.map)return
 const original=mat.onBeforeCompile
 mat.customProgramCacheKey=()=> 'campus-inset-1-'+style
 mat.onBeforeCompile=function(shader,renderer){
   original.call(this,shader,renderer)
   shader.fragmentShader='vec4 campusWindow(vec2 BayUV,vec3 Viewer,vec3 PaneNormal,vec3 Tint,float Style,float Metres){\n'+
     source+'\n}\n'+shader.fragmentShader.replace('#include <emissivemap_fragment>',
     '#include <emissivemap_fragment>\n'+
     'vec4 throughGlass=campusWindow(vMapUv,inverseTransformDirection(normalize(vViewPosition),viewMatrix).xzy,'+
     'inverseTransformDirection(normal,viewMatrix).xzy,diffuseColor.rgb,'+style+'.0,length(vViewPosition));\n'+
     'diffuseColor.rgb=throughGlass.rgb;\n totalEmissiveRadiance*=throughGlass.a;')
 }
}
