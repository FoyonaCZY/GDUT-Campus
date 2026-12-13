import {foliageDetail} from './foliage.js'
import {createReflection} from './reflections.js'
import {setupWalking} from './walk.js'
import {daylight} from './sun.js'
import {createRefiner} from './clarity.js'
import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
const $=id=>document.getElementById(id)
let updateLake=()=>{}
const opts=new URLSearchParams(location.hash.slice(1))
const eco=opts.has('eco')
const scene=new T.Scene()
const crowns=foliageDetail(scene,eco)
const camera=new T.PerspectiveCamera(40,innerWidth/innerHeight,.3,7700)
const canvas=$('view')
const renderer=new T.WebGLRenderer({canvas,antialias:!eco,alpha:false,logarithmicDepthBuffer:true,preserveDrawingBuffer:true,powerPreference:'high-performance'})
renderer.setSize(innerWidth,innerHeight)
const nativeRatio=()=>Math.min(window.devicePixelRatio||1,Math.sqrt((eco?850000:11000000)/(innerWidth*innerHeight)))
renderer.setPixelRatio(nativeRatio())
const refine=eco?()=>{}:createRefiner(renderer,scene,camera)
renderer.shadowMap.enabled=!eco;renderer.shadowMap.type=T.PCFSoftShadowMap
renderer.shadowMap.autoUpdate=false
renderer.toneMapping=T.NoToneMapping
const sky=new T.Color(0xd9e8ed)
scene.background=sky
scene.fog=new T.FogExp2(0xc9dde4,.000155)
const dome=new T.Mesh(new T.SphereGeometry(5300,32,20),new T.ShaderMaterial({
 side:T.BackSide,depthWrite:false,depthTest:false,
 vertexShader:'varying vec3 v; void main(){v=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:'varying vec3 v; void main(){vec3 p=normalize(v);float alt=smoothstep(-.04,.65,p.y);vec3 horizon=mix(vec3(.79,.855,.889),vec3(.92,.92,.903),smoothstep(-.22,.0,p.y));vec3 c=mix(horizon,vec3(.19,.48,.78),sqrt(alt)); gl_FragColor=vec4(c,1.);'+ '\n#include <colorspace_fragment>\n}'
}))
dome.renderOrder=-50;scene.add(dome)
const ambient=new T.HemisphereLight(0xe3efff,0xe4d8c8,1.46)
const light=new T.DirectionalLight(0xffefd8,2.73)
const sunDir=new T.Vector3(-.68,1,.51).normalize()
scene.add(ambient,light,light.target);light.castShadow=!eco
const shadow=light.shadow,shCam=shadow.camera
shadow.mapSize.setScalar(Math.min(renderer.capabilities.maxTextureSize,4096))
shadow.normalBias=.11;shadow.bias=-.00006;shadow.radius=1.9
const control=new OrbitControls(camera,canvas)
control.enableDamping=false;control.enablePan=true;control.screenSpacePanning=false
control.minDistance=4;control.maxDistance=5200;control.zoomToCursor=true
control.maxPolarAngle=Math.PI/2-.009;control.rotateSpeed=.69;control.zoomSpeed=1.14
let walker=null,beforeWalk=null,groups=[]
let current='',task=0,show=true,loaded=false,freeze=false,pending=false
const presets=[
 ['全校',-12,71,0,2040,-.19,.92],['教学区',216,172,8,1120,-.48,.79],
 ['生活东区',108,-453,9,612,.1,.84],['生活西区',-716,-376,8,639,.18,.81],
 ['体育区',-408,-32,3,720,-.27,.87]]
const views=presets.map(([name,x,y,h,r,az,el])=>({name,x,y,h,r,az,el,cat:'全景'})).concat(locations)
const find=n=>views.find(p=>p.name===n)
const nav=['全校','南门','图书馆','团结湖','教学区','体育区','生活东区','生活西区']
function aim(v){
 const c=Math.cos(v.el)
 camera.position.set(v.x+v.r*c*Math.sin(v.az),v.h+v.r*Math.sin(v.el),v.y+v.r*c*Math.cos(v.az))
 control.target.set(v.x,v.h,v.y)
 control.update()
}
function values(){
 const t=control.target
 return {x:t.x,y:t.z,h:t.y,el:Math.PI/2-control.getPolarAngle(),az:control.getAzimuthalAngle(),r:camera.position.distanceTo(t)}
}
function jump(v,duration=760){
 if(!v)return
 const origin=values(),i=++task,init=performance.now(),dest={...v}
 if(v.name){
  current=v.name
  if(v.name==='全校')dest.r*=Math.max(1,1.68/camera.aspect)
  else dest.r*=Math.max(1,1.27/camera.aspect)
 }
 for(const b of $('nav').children){
   const selected=b.textContent===current
   b.classList.toggle('active',selected)
   if(selected && $('nav').scrollWidth>$('nav').clientWidth)
       b.scrollIntoView({block:'nearest',inline:'nearest'})
 }
 $('results').hidden=true
 $('query').value=nav.includes(current)?'':current
 if(opts.has('fast'))duration=0
 const delta=dest.az-origin.az
 dest.az=origin.az+Math.atan2(Math.sin(delta),Math.cos(delta))
 function move(now){
  if(i!==task)return
  let t=duration?Math.min(1,Math.max(0,(now-init)/duration)):1
  const e=t*t*(3-2*t),out={}
  for(const k of ['x','y','h','el','az','r'])out[k]=origin[k]+(dest[k]-origin[k])*e
  out.r+=Math.sin(e*Math.PI)*.3*Math.hypot(dest.x-origin.x,dest.y-origin.y)
  aim(out)
  if(t<1)requestAnimationFrame(move)
  else {focusShadow(true);paint()}
 }
 move(init)
}
let prevRadius=0,anchor=new T.Vector3(9000,0,0)
function focusShadow(force=false){
 const t=control.target,d=camera.position.distanceTo(t),radius=Math.max(66,Math.min(1290,d*.84))
 if(!force&&Math.abs(radius-prevRadius)<prevRadius*.27&&anchor.distanceTo(t)<.24*radius)return
 prevRadius=radius;anchor.copy(t)
 light.position.copy(t).addScaledVector(sunDir,1700)
 light.target.position.copy(t)
 Object.assign(shCam,{left:-radius,right:radius,top:radius,bottom:-radius,near:Math.max(1,1700-1.45*radius-85),far:1700+radius*1.5+90})
 shCam.updateProjectionMatrix()
 shadow.normalBias=Math.min(.34,.012+radius*.00042)
 renderer.shadowMap.needsUpdate=true
}
// In battery-saving mode prune only distant instanced props. The walk
// collider, building meshes, navigation and user-selected camera stay intact.
const nearPoint=new T.Vector3()
function reduceProps(distance){
 const range=Math.max(138,distance*1.12)
 for(const [mesh,all] of groups){
  let n=0
  const stride=distance>700?5:distance>390?2:1
  for(let j=0;j<all.length;j+=stride){
    if(nearPoint.setFromMatrixPosition(all[j]).distanceToSquared(control.target)<range*range)mesh.setMatrixAt(n++,all[j])
  }
  mesh.count=n;mesh.instanceMatrix.needsUpdate=true;mesh.boundingSphere=null
 }
}
const tags=[]
const important=['图书馆','南门','教学五号楼','工学一号馆','实验四号楼','求是科技楼B座','团结湖','中心田径场','体育馆','板球场','文化活动中心','东一食堂','东二食堂','西三食堂','西四食堂','行政楼','勤奋广场','湖西田径场']
for(const p of [...views.slice(1,5),...important.map(find).filter(Boolean),...locations.filter(p=>!important.includes(p.name))]){
 const btn=document.createElement('button');btn.className='pin';btn.textContent=p.name;btn.hidden=true
 btn.onclick=()=>jump(p)
 $('pins').append(btn);tags.push([btn,p])
}
const project=new T.Vector3()
function overlay(){
 let d=control.getDistance(),a=control.getAzimuthalAngle(),occupied=[]
 $('north').firstElementChild.style.transform='rotate('+a+'rad)'
 let metres=2*d*Math.tan(camera.fov*Math.PI/360)/innerHeight
 let value=[.1,.2,.5,1,2,5,10,20,50,100,200,500,1000].filter(x=>x/metres<=114).pop()||.1
 $('scale').firstElementChild.textContent=value+' m';$('bar').style.width=(value/metres)+'px'
 for(const [b,p] of tags){
  const isDistrict=p.cat==='全景'
  let visible=show&&(isDistrict?d>1250:(important.includes(p.name)?d<1510||p.name==='图书馆'||p.name==='南门'||p.name==='团结湖':d<850))
  if(visible){
   project.set(p.x,p.h*1.95+9,p.y).project(camera)
   const x=(project.x+1)*.5*innerWidth,y=(1-project.y)*innerHeight*.5
   visible=project.z<1&&project.z>0&&y>69&&y<innerHeight-68&&x>51&&x<innerWidth-58&&!(x<336&&y<176)
   if(visible&&!occupied.some(o=>Math.abs(x-o[0])<113&&Math.abs(y-o[1])<40)){
    occupied.push([x,y])
    b.style.transform='translate(-50%,-100%) translate('+x+'px,'+y+'px)'
   }else visible=false
  }
  b.hidden=!visible
 }
}
function paint(){
 if(!loaded||pending)return
 pending=true
 requestAnimationFrame(()=>{
  pending=false
  if(freeze)return
  focusShadow()
  const d=control.getDistance()
  scene.fog.density=walker?.active?.00166:Math.min(.00112,.36/(d+84))
  dome.position.copy(camera.position)
  if(eco&&!walker?.active)reduceProps(d)
  crowns.update(camera.position,control.target,d,Boolean(walker?.active))
  updateLake()
  renderer.render(scene,camera);if(!walker?.active)overlay()
  document.body.dataset.frame=String(renderer.info.render.frame)
  document.body.dataset.ready='true';refine()
 })
}
control.addEventListener('change',paint)
control.addEventListener('start',()=>{task++;$('results').hidden=true})
control.addEventListener('end',()=>{focusShadow(true);paint()})
window.addEventListener('resize',()=>{
 camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix()
 renderer.setPixelRatio(nativeRatio());renderer.setSize(innerWidth,innerHeight);paint()
})
for(const name of nav){
 const b=document.createElement('button');b.textContent=name;b.onclick=()=>jump(find(name));$('nav').append(b)
}
const query=$('query'),res=$('results')
function results(){
 const q=query.value.trim().toLowerCase().replace(/\s/g,'')
 res.hidden=false;res.replaceChildren()
 for(const p of views)if(!q||(p.name+p.cat+(p.alias||'')).toLowerCase().replace(/\s/g,'').includes(q)){
  const b=document.createElement('button'),tag=document.createElement('b')
  b.textContent=p.name;tag.textContent=p.cat;b.append(tag);b.onclick=()=>jump(p);res.append(b)
 }
 if(!res.children.length)res.innerHTML='<div>没有匹配的地点</div>'
}
query.oninput=results;query.onfocus=()=>{query.select();results()};query.onclick=()=>{if(res.hidden)results()}
query.onkeydown=e=>{if(e.key==='Enter')res.querySelector('button')?.click();if(e.key==='Escape'){res.hidden=true;query.blur()}}
$('clear').onclick=()=>{if(res.hidden){query.value='';results()}else res.hidden=true}
$('label').onclick=()=>{show=!show;$('label').classList.toggle('active',show);paint()}
$('screen').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()
$('north').onclick=()=>jump({...values(),az:0},420)
$('reset').onclick=()=>jump(views[0])
$('top').onclick=()=>jump({...values(),az:0,el:Math.PI/2-.0002},430)
$('plus').onclick=()=>jump({...values(),r:Math.max(5,control.getDistance()*.65)},280)
$('minus').onclick=()=>jump({...values(),r:Math.min(4900,control.getDistance()*1.55)},280)
document.addEventListener('pointerdown',e=>{if(!$('search').contains(e.target))res.hidden=true})
window.onkeydown=e=>{
 if(e.target===query)return
 if(e.key==='h'||e.key==='H')$(walker?.active?'walk-ui':'ui').classList.toggle('off')
 if(e.key==='t'||e.key==='T')$('light').click()
 if(!walker?.active&&e.key==='Home')jump(views[0])
}
async function start(){
 const elm=$('data')
 const buffer=elm.bytes?elm.bytes:Uint8Array.fromBase64?Uint8Array.fromBase64(elm.textContent):Uint8Array.from(atob(elm.textContent),s=>s.charCodeAt(0))
 elm.remove()
 const model=await new GLTFLoader().parseAsync(buffer.buffer,'')
 const batches=new Map()
 model.scene.updateMatrixWorld()
 model.scene.traverse(o=>{
  if(!o.isMesh)return
  const offsite=o.name.includes('校外')||o.parent?.name.startsWith('12_')||o.parent?.name.startsWith('12 ')
  o.castShadow=!offsite;o.receiveShadow=true
  if(offsite)o.userData.offsite=true
  if(!o.geometry.attributes.normal){o.geometry.computeVertexNormals();o.material.flatShading=true}
  if(!o.material.userData.applied){
    for(const texture of [o.material.map,o.material.normalMap,o.material.roughnessMap])if(texture)texture.anisotropy=Math.min(renderer.capabilities.getMaxAnisotropy(),eco?2:16)
    if(['花岗岩铺地','柱廊饰面','混凝土人行砖'].includes(o.material.name))o.material.color.setRGB(2.18,2.55,3.03)
    if(o.material.name==='草坪与落叶')o.material.color.setRGB(1.12,1.13,.95)
    if(o.material.name==='小叶榕枝叶')o.material.alphaTest=.49
    if(o.material.aoMap?.channel===1){
      o.material.onBeforeCompile=shader=>{
        shader.fragmentShader=shader.fragmentShader.replace('#include <aomap_fragment>',`#include <aomap_fragment>
          #ifdef USE_AOMAP
          reflectedLight.directDiffuse*=mix(1.0,ambientOcclusion,.72);
          #endif`)
      }
    }
    o.material.userData.applied=true
  }
  let key=o.geometry.id+'-'+o.material.id
  if(!batches.has(key))batches.set(key,[])
  batches.get(key).push(o)
 })
 for(const group of batches.values()){
  if(group.length<4)continue
  const base=group[0],ins=new T.InstancedMesh(base.geometry,base.material,group.length)
  ins.castShadow=base.castShadow;ins.receiveShadow=true
  group.forEach((o,i)=>{ins.setMatrixAt(i,o.matrixWorld);o.removeFromParent()})
  scene.add(ins)
  const matrices=group.map(o=>o.matrixWorld.clone())
  if(crowns.add(base,ins,matrices))continue
  groups.push([ins,matrices,eco?128:(/树|花木|棕榈|乔木/.test(base.name)?420:290)])
 }
 scene.add(model.scene)
 updateLake=createReflection({scene,renderer,camera,dome,sunDir,eco,model:model.scene})
 daylight(scene,dome,ambient,light,sunDir,()=>{focusShadow(true);paint()})
 walker=setupWalking({
    camera,canvas,control,scene,groups,starts,lamps,focus:()=>find(current)||views[0],
    enter:()=>{task++;beforeWalk=values();refine(true);$('results').hidden=true;$('walk-ui').classList.remove('off')},
    exit:()=>{document.body.dataset.walk='false';jump(beforeWalk||views[0],0)},
    draw:paint,updateAnchor:()=>focusShadow(true)
 })
 loaded=true
 if(opts.has('bare'))$('ui').classList.add('off')
 if(opts.has('clean'))$('label').click()
 const dest=find(opts.get('view'))||views[0]
 jump(dest,0)
 if(opts.has('camera')){
  const [x,y,h,r,az,el]=opts.get('camera').split(',').map(Number)
  jump({x,y,h,r,az,el},0)
 }
 $('loading').hidden=true
}
start().catch(e=>{$('loading').textContent='模型未能载入 · '+e.message;console.error(e)})
