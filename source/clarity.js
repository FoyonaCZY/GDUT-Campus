import * as T from 'three'
import {FullScreenQuad} from 'three/addons/postprocessing/Pass.js'
import {contacts} from './contact.js'

// Blend the *displayed* colour, not unclamped HDR values. The live frame
// and all idle samples use the very same camera -> linear scene -> display
// path. Switching scene render targets used to change the space in which
// three.js blended atmospheric fog and made the stationary campus turn pale.
const display=/* glsl */`
vec3 displayRGB(vec3 c){
    c=clamp(c,0.,1.);
    return mix(12.92*c,1.055*pow(c,vec3(1./2.4))-.055,step(.0031308,c));
}
`
export function createRefiner(renderer,scene,camera,eco=false,disabled=false){
 const direct=()=>{
   renderer.render(scene,camera)
   return {...renderer.info.render}
 }
 if(disabled||!renderer.extensions.has('EXT_color_buffer_float')){
   return {render:direct,settle:()=>{document.body.dataset.refined='true'},linear:false}
 }
 const depth=eco?null:new T.DepthTexture(1,1,T.UnsignedIntType)
 const multisample=!eco&&renderer.domElement.width*renderer.domElement.height<=2600000
 const target=new T.WebGLRenderTarget(1,1,{type:T.HalfFloatType,depthBuffer:true,depthTexture:depth,
   samples:multisample?Math.min(4,renderer.capabilities.maxSamples):0})
 const sum=new T.WebGLRenderTarget(1,1,{type:T.HalfFloatType,depthBuffer:false})
 const vertexShader='varying vec2 f; void main(){f=uv;gl_Position=vec4(position.xy,0.,1.);}'
 const add=new FullScreenQuad(new T.ShaderMaterial({
   uniforms:{src:{value:target.texture}},vertexShader,transparent:true,
   depthTest:false,depthWrite:false,blending:T.AdditiveBlending,premultipliedAlpha:true,
   fragmentShader:`uniform sampler2D src; varying vec2 f;
   ${display}
   void main(){gl_FragColor=vec4(displayRGB(texture2D(src,f).rgb),1.);}`
 }))
 const uniforms={src:{value:target.texture},count:{value:1},px:{value:new T.Vector2()},
   sceneDepth:{value:depth},farLog:{value:Math.log2(camera.far+1)},lens:{value:new T.Vector2()}}
 const output=new FullScreenQuad(new T.ShaderMaterial({
   uniforms,vertexShader,depthTest:false,depthWrite:false,blending:T.NoBlending,
   fragmentShader:`uniform sampler2D src;uniform vec2 px;uniform float count;varying vec2 f;
   ${display}
   ${eco?'float visibility(vec2 uv){return 1.;}':contacts}
   void main(){
      vec3 col=texture2D(src,f).rgb;
      if(count==1.){
         col=displayRGB(col);
      }else{
         col/=count;
         vec3 avg=(texture2D(src,f+vec2(px.x,0.)).rgb+texture2D(src,f-vec2(px.x,0.)).rgb+
           texture2D(src,f+vec2(0.,px.y)).rgb+texture2D(src,f-vec2(0.,px.y)).rgb)*.25/count;
         col+=clamp((col-avg)*.155,vec3(-.021),vec3(.021));
      }
      gl_FragColor=vec4(clamp(col*sqrt(visibility(f)),0.,1.),1.);
   }`
 }))
 let timer,epoch=0
 const passes=eco?4:16
 const offsets=[[1,1],[3,3],[0,2],[2,0],[3,1],[1,3],[0,0],[2,2],[0,3],[2,1],[1,0],[3,2],[0,1],[2,3],[3,0],[1,2]]
 function resolve(texture,n){
   const t=Math.tan(camera.fov*Math.PI/360)
   uniforms.lens.value.set(t*camera.aspect,t)
   uniforms.src.value=texture;uniforms.count.value=n
   uniforms.px.value.set(1/target.width,1/target.height)
   renderer.setRenderTarget(null)
   output.render(renderer)
 }
 function render(){
   const {width:w,height:h}=renderer.domElement
   target.setSize(w,h)
   renderer.setRenderTarget(target)
   renderer.render(scene,camera)
   const stats={...renderer.info.render}
   resolve(target.texture,1)
   return stats
 }
 function settle(suspend=false){
   clearTimeout(timer);document.body.dataset.refined='false'
   const id=++epoch
   if(suspend)return
   let n=0
   function sample(){
     if(id!==epoch)return
     const {width:w,height:h}=renderer.domElement
     if(!w||!h||target.width!==w||target.height!==h)return
     sum.setSize(w,h)
     const uv=offsets[n++],aspect=camera.aspect
     camera.setViewOffset(w,h,(uv[0]+.5)/4-.5,(uv[1]+.5)/4-.5,w,h)
     renderer.setRenderTarget(target)
     renderer.render(scene,camera)
     camera.aspect=aspect
     camera.clearViewOffset()
     renderer.setRenderTarget(sum)
     const auto=renderer.autoClear
     renderer.autoClear=false
     if(n===1){renderer.setClearColor(0x000000,0);renderer.clear(true,false,false)}
     add.render(renderer)
     renderer.setRenderTarget(null)
     renderer.autoClear=auto
     if(n===8||n===passes)resolve(sum.texture,n)
     if(n<passes)requestAnimationFrame(sample)
     else document.body.dataset.refined='true'
   }
   timer=setTimeout(sample,220)
 }
 return {render,settle,linear:true}
}
