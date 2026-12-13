import * as T from 'three'

// A single lake-height mirror. Reproject the cached image in world space
// between updates. The CPU profile and distant aerial views use no mirror.
const level=-.74
const probes=[[287,327],[301,277],[217,269],[155,245],[247,440],[270,492],[305,551],
 [303,599],[95,182],[-25,542],[48,587],[142,576],[-306,-393],[-277,-542]]
const vertexShader=/* glsl */`
 #include <common>
 #include <logdepthbuf_pars_vertex>
 #include <fog_pars_vertex>
 uniform mat4 mirrorVP;
 varying vec4 projected;
 varying vec3 world;
 void main(){
    world=(modelMatrix*vec4(position,1.)).xyz;
    projected=mirrorVP*vec4(world,1.);
    vec4 mvPosition=viewMatrix*vec4(world,1.);
    gl_Position=projectionMatrix*mvPosition;
    #include <logdepthbuf_vertex>
    #include <fog_vertex>
 }
`
const fragmentShader=/* glsl */`
 #include <common>
 #include <logdepthbuf_pars_fragment>
 #include <fog_pars_fragment>
 varying vec4 projected;
 varying vec3 world;
 uniform sampler2D reflected;
 uniform float seconds,dusk,night,enabled;
 uniform vec3 sunlight;
 float rand2(vec2 p){
    vec3 s=fract(p.xyx*vec3(.1031,.103,.0973));
    s+=dot(s,s.yzx+33.33);
    return fract((s.x+s.y)*s.z);
 }
 float noise2(vec2 p){
    vec2 i=floor(p),f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(rand2(i),rand2(i+vec2(1.,0.)),f.x),
        mix(rand2(i+vec2(0.,1.)),rand2(i+vec2(1.,1.)),f.x),f.y);
 }
 void main(){
    #include <logdepthbuf_fragment>
    vec3 ray=cameraPosition-world;
    float dist=max(.01,length(ray));
    vec3 v=ray/dist;
    vec2 p=world.xz;
    vec2 wind=mat2(.91,.41,-.41,.91)*p;
    float t=seconds*.44;
    float q=noise2(wind*vec2(.61,2.18)+vec2(-.4,t));
    float slow=noise2(wind*vec2(.19,.52)-vec2(.17,.62)*t);
    float small=noise2((wind+vec2(0.,.12*q))*vec2(1.1,6.8)+vec2(t,-1.23*t));
    float high=1.-smoothstep(.042,.38,length(fwidth(p)));
    float trace=noise2(wind*vec2(5.1,19.3)+vec2(-t*.72,t*.97))*high;
    vec2 warp=vec2((q-.5)*.018+(small-.5)*.017,(slow-.5)*.022+(small-.5)*.036+(trace-.5*high)*.014);
    vec3 N=normalize(vec3(warp.x*1.5,1.,warp.y*1.18));
    float f=.28+.64*pow(1.-max(0.,dot(N,v)),3.2);
    vec3 deep=mix(vec3(.027,.072,.047),vec3(.03,.045,.034),dusk);
    vec3 spec=mix(vec3(.22,.31,.35),vec3(.48,.28,.21),dusk);
    deep*=mix(1.,.124,night);
    spec*=mix(vec3(1.),vec3(.086,.131,.22),night);
    if(enabled>.5&&projected.w>0.){
        vec2 uv=projected.xy/projected.w*.5+.5;
        vec2 e=smoothstep(vec2(0.),vec2(.045),min(uv,1.-uv));
        vec3 reflectedColor=texture2D(reflected,clamp(uv+warp*.63,vec2(.002),vec2(.998))).rgb;
        spec=mix(spec,min(reflectedColor,vec3(.92))*vec3(.88,.94,.78),
                 e.x*e.y*(1.-smoothstep(148.,262.,dist)));
    }
    float glint=pow(max(0.,dot(normalize(sunlight+v),N)),920.);
    vec3 col=mix(deep*(.86+q*.12+slow*.16),spec,.78*f)+glint*(1.-.94*night)*mix(vec3(.86,.77,.61),vec3(.76,.43,.18),dusk);
    gl_FragColor=vec4(col,1.);
    #include <colorspace_fragment>
    #include <fog_fragment>
 }
`

export function createReflection({scene,renderer,camera,dome,sunDir,eco,model}){
 const plane=new T.Matrix4(),mirror=new T.PerspectiveCamera()
 const mobile=window.matchMedia('(pointer:coarse)').matches
 const target=eco?null:new T.WebGLRenderTarget(2,2,{minFilter:T.LinearFilter,magFilter:T.LinearFilter,depthBuffer:true})
 const uniforms={
   ...T.UniformsUtils.clone(T.UniformsLib.fog),
   mirrorVP:{value:plane},reflected:{value:target?.texture||null},sunlight:{value:sunDir},
   enabled:{value:0},dusk:{value:0},night:{value:0},seconds:{value:0}
 }
 const water=new T.ShaderMaterial({name:'团结湖倒影',vertexShader,fragmentShader,uniforms,fog:true})
 camera.layers.enable(2)
 const exclude=[]
 model.traverse(o=>{
   if(!o.isMesh)return
   if(o.material.name==='湖水'&&!o.userData.offsite){
     o.material=water
     o.castShadow=false
     o.layers.set(2)
   }
   if(o.userData.offsite||/校区地块|人行道|楼前铺装/.test(o.name))exclude.push(o)
 })
 scene.traverse(o=>{if(o.isInstancedMesh&&!o.castShadow&&o.name!=='冠层 · 远景')exclude.push(o)})
 const origin=new T.Vector3(0,1e6,0),dir=new T.Vector3(),previous=new T.Vector3()
 const close=new T.Vector3(),goal=new T.Vector3(),oldSky=new T.Vector3(),size=new T.Vector2()
 const look=new T.Frustum(),vp=new T.Matrix4()
 let lastDusk=-1,lastFov=-1,lastAspect=-1,last=0
 return ()=>{
   const now=performance.now()
   const period=+document.body.dataset.period||0,dusk=period===1?1:0
   uniforms.night.value=Number(period===2)
   uniforms.seconds.value=now/1000
   uniforms.dusk.value=dusk
   const p=camera.position
   camera.updateMatrixWorld()
   look.setFromProjectionMatrix(vp.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse))
   const behindLibrary=p.y<16&&p.x>220&&p.x<413&&p.z>92&&p.z<183&&Math.abs(camera.getWorldDirection(dir).z)<.36
   const visible=!eco&&!behindLibrary&&p.y<165&&probes.some(([x,z])=>{
      close.set(x,level,z)
      const r=p.distanceToSquared(close)
      return r<60*60||(r<250*250&&look.containsPoint(close))
   })
   uniforms.enabled.value=visible?1:0
   if(!visible)return
   camera.getWorldDirection(dir)
   const nearSame=p.distanceToSquared(origin)<.12 && dir.dot(previous)>.996
   if(nearSame && lastDusk===period && lastAspect===camera.aspect && lastFov===camera.fov &&
      (now-last<(mobile?125:55)||(p.distanceToSquared(origin)<.0003&&dir.dot(previous)>.999997)))return
   last=now;lastDusk=period;lastFov=camera.fov;lastAspect=camera.aspect
   origin.copy(p);previous.copy(dir)
   mirror.copy(camera,false)
   mirror.layers.set(0)
   mirror.clearViewOffset()
   mirror.position.y=2*level-p.y
   dir.y=-dir.y
   mirror.lookAt(goal.copy(mirror.position).add(dir))
   mirror.updateMatrixWorld()
   plane.multiplyMatrices(mirror.projectionMatrix,mirror.matrixWorldInverse)
   renderer.getDrawingBufferSize(size)
   const width=Math.min(mobile?544:848,size.x),height=Math.min(1024,Math.max(180,Math.round(width/camera.aspect)))
   if(target.width!==width||target.height!==height)target.setSize(width,height)
   const active=renderer.getRenderTarget(),shadow=renderer.shadowMap.needsUpdate
   const visibility=exclude.map(o=>o.visible)
   oldSky.copy(dome.position)
   try{
      for(const o of exclude)o.visible=false
      dome.position.copy(mirror.position)
      renderer.shadowMap.needsUpdate=false
      renderer.setRenderTarget(target)
      renderer.render(scene,mirror)
   }finally{
      exclude.forEach((o,i)=>o.visible=visibility[i])
      dome.position.copy(oldSky)
      renderer.setRenderTarget(active)
      renderer.shadowMap.needsUpdate=shadow
   }
 }
}
