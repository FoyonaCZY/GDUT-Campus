import * as T from 'three'
import {FullScreenQuad} from 'three/addons/postprocessing/Pass.js'
export function createRefiner(renderer,scene,camera){
 const floatOK=renderer.extensions.has('EXT_color_buffer_float')
 if(!floatOK)return ()=>{document.body.dataset.refined='true'}
 const target=new T.WebGLRenderTarget(1,1,{type:T.HalfFloatType,depthBuffer:true})
 const sum=new T.WebGLRenderTarget(1,1,{type:T.HalfFloatType,depthBuffer:false})
 const vertexShader='varying vec2 f; void main(){f=uv;gl_Position=vec4(position.xy,0.,1.);}'
 const add=new FullScreenQuad(new T.ShaderMaterial({
   uniforms:{src:{value:target.texture}},vertexShader,transparent:true,
   depthTest:false,depthWrite:false,blending:T.AdditiveBlending,premultipliedAlpha:true,
   fragmentShader:'uniform sampler2D src;varying vec2 f;void main(){gl_FragColor=vec4(texture2D(src,f).rgb,1.);}'
 }))
 const result=new FullScreenQuad(new T.ShaderMaterial({
   uniforms:{src:{value:sum.texture},count:{value:1},px:{value:new T.Vector2()}},
   depthTest:false,depthWrite:false,vertexShader,
   fragmentShader:`uniform sampler2D src;uniform vec2 px;uniform float count;varying vec2 f;
   void main(){
      vec3 col=texture2D(src,f).rgb/count;
      vec3 avg=(texture2D(src,f+vec2(px.x,0.)).rgb+texture2D(src,f-vec2(px.x,0.)).rgb+
      texture2D(src,f+vec2(0.,px.y)).rgb+texture2D(src,f-vec2(0.,px.y)).rgb)*.25/count;
      col+=clamp((col-avg)*.18,vec3(-.023),vec3(.023));
      gl_FragColor=vec4(max(col,vec3(0.)),1.);
      #include <colorspace_fragment>
   }`
 }))
 let timer,epoch=0
 const offsets=[[1,1],[3,3],[0,2],[2,0],[3,1],[1,3],[0,0],[2,2],[0,3],[2,1],[1,0],[3,2],[0,1],[2,3],[3,0],[1,2]]
 return function refine(suspend=false){
   clearTimeout(timer);document.body.dataset.refined='false'
   const id=++epoch
   if(suspend)return
   let n=0
   function sample(){
     if(id!==epoch)return
     const {width:w,height:h}=renderer.domElement
     if(!w||!h)return
     target.setSize(w,h);sum.setSize(w,h)
     const uv=offsets[n++]
     camera.setViewOffset(w,h,(uv[0]+.5)/4-.5,(uv[1]+.5)/4-.5,w,h)
     renderer.setRenderTarget(target)
     renderer.render(scene,camera)
     camera.clearViewOffset()
     renderer.setRenderTarget(sum)
     const auto=renderer.autoClear
     renderer.autoClear=false
     if(n===1){renderer.setClearColor(0x000000,0);renderer.clear(true,false,false)}
     add.render(renderer)
     renderer.setRenderTarget(null)
     renderer.autoClear=auto
     if(n===8||n===16){
       result.material.uniforms.count.value=n
       result.material.uniforms.px.value.set(1/w,1/h)
       result.render(renderer)
     }
     if(n<offsets.length)requestAnimationFrame(sample)
     else document.body.dataset.refined='true'
   }
   timer=setTimeout(sample,220)
 }
}
