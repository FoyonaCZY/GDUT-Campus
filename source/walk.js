import * as T from 'three'
import {MeshBVH} from 'three-mesh-bvh'

const R=.28, STEP=.335, DROP=.505, HEIGHT=1.66
const $=id=>document.getElementById(id)
const unit=(angle)=>new T.Vector3(Math.sin(angle),0,-Math.cos(angle))
const keys=new Set()
const lookCodes=['KeyA','KeyW','KeyS','KeyD','ArrowUp','ArrowLeft','ArrowRight','ArrowDown','ShiftLeft','ShiftRight']
const delta=new T.Vector3(),normal=new T.Vector3(),tn=new T.Vector3()
const cap=new T.Line3(),box=new T.Box3(),t0=new T.Vector3(),t1=new T.Vector3()
const ray=new T.Ray(new T.Vector3(),new T.Vector3(0,-1,0))
class Ground {
 async init(){
  const node=$('walkdata')
  const b=node.bytes?node.bytes:Uint8Array.fromBase64?Uint8Array.fromBase64(node.textContent):Uint8Array.from(atob(node.textContent),a=>a.charCodeAt(0))
  const data=new Int32Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer())
  const pos=new Float32Array(data.length),n=data.length/3
  for(let j=0;j<3;j++)for(let i=0;i<n;i++)pos[i*3+j]=data[i+n*j]/1000
  const g=new T.BufferGeometry()
  g.setAttribute('position',new T.BufferAttribute(pos,3))
  this.bvh=new MeshBVH(g,{maxLeafTris:12,maxDepth:36})
  node.remove()
 }
 floor(x,y,z,down=DROP,up=STEP){
  ray.origin.set(x,y+up,z)
  const hit=this.bvh.raycastFirst(ray,T.DoubleSide,0,down+up)
  return hit&&hit.point.y>=-.16&&Math.abs(hit.face.normal.y)>.6?hit.point.y:-9999
 }
 resolve(p){
  const y=p.y
  cap.start.set(p.x,y+STEP+R,p.z)
  cap.end.set(p.x,y+1.79-R,p.z)
  box.makeEmpty().expandByPoint(cap.start).expandByPoint(cap.end).expandByScalar(R+.021)
  this.bvh.shapecast({
   intersectsBounds:b=>b.intersectsBox(box),
   intersectsTriangle:tri=>{
    if(Math.max(tri.a.y,tri.b.y,tri.c.y)<y+STEP-.001)return false
    tri.getNormal(tn)
    if(Math.abs(tn.y)>.71)return false
    const distance=tri.closestPointToSegment(cap,t0,t1)
    if(distance<R-.0001){
      normal.subVectors(t1,t0);normal.y=0
      if(normal.lengthSq()<1e-10)return false
      normal.normalize().multiplyScalar(R-distance+.0002)
      cap.start.add(normal);cap.end.add(normal)
    }
    return false
   }
  })
  p.x=cap.start.x;p.z=cap.start.z
  return p
 }
 step(foot,dx,dz){
  delta.copy(foot);delta.x+=dx;delta.z+=dz
  this.resolve(delta)
  const dist=foot.distanceTo(delta)
  if(dist<.00005||dist>.21)return 0
  const y=this.floor(delta.x,foot.y,delta.z)
  if(y<-1||this.floor(delta.x+.17*(delta.x-foot.x)/dist,y,delta.z+.17*(delta.z-foot.z)/dist)<-1)return 0
  foot.set(delta.x,y,delta.z)
  return dist
 }
}

export function setupWalking({camera,canvas,control,scene,groups,focus,exit,enter,draw,updateAnchor,starts,lamps}){
 const geo=new Ground()
 const p=new T.Vector3(),vel=new T.Vector2(),heading=new T.Vector3()
 let playing=false,busy=false,yaw=0,pitch=0,eyeY=HEIGHT,previous=0,phase=0,spawn,drag=null,touch=null
 let joystick=new T.Vector2(),lastView=new T.Vector3(0,-999,0)
 const map=$('ui'),hud=$('walk-ui'),hint=$('walkhint')
 const isTouch=matchMedia('(pointer:coarse)').matches
 const sources=Array.from({length:6},()=>{const lamp=new T.PointLight(0xffd097,0,16,2);scene.add(lamp);return lamp})
 let visibleLamps=false
 function refreshProps(force,mapMode=false){
    const evening=$('time').textContent==='傍晚'
    if(!force&&lastView.distanceToSquared(p)<18**2&&evening===visibleLamps)return
    lastView.copy(p);visibleLamps=evening
    const trs=new T.Vector3()
    for(const [ins,orig,max] of groups){
      let n=0
      for(let i=0;i<orig.length;i++){
         const mat=orig[i]
         if(mapMode||trs.setFromMatrixPosition(mat).distanceToSquared(p)<max*max)ins.setMatrixAt(n++,mat)
      }
      ins.count=n;ins.instanceMatrix.needsUpdate=true
      ins.boundingSphere=null
    }
    const closest=evening&&!mapMode?lamps.map(q=>new T.Vector3(...q)).filter(a=>a.distanceToSquared(p)<2500)
      .sort((a,b)=>a.distanceToSquared(p)-b.distanceToSquared(p)):[]
    sources.forEach((o,i)=>{o.intensity=closest[i]?93:0;if(closest[i])o.position.copy(closest[i])})
    updateAnchor()
 }
 function place(s){
   spawn=s
   const [x,z,h,a,b]=s
   yaw=a*Math.PI/180;pitch=b*Math.PI/180
   const y=geo.floor(x,h,z,.8,.41)
   p.set(x,y<-.2?h:y,z);eyeY=p.y+HEIGHT
   vel.set(0,0);phase=0
   refreshProps(true)
   dirty=true
 }
 function choose(v){
   if(starts[v.name])return starts[v.name]
   const alias={'全校':'南门','工大广场':'南门','体育区':'中心田径场','教学区':'教学楼','南门广场':'南门','创新大道':'图书馆'}
   if(alias[v.name])return starts[alias[v.name]]
   // Pick a standing point clear of walls. A distant facade can still be
   // selected in the map even when its centroid is inside an atrium.
   for(const d of [Math.max(17,v.r*.32),v.r*.45,22,14,9]){
     for(const offset of [0,.44,-.44,1,-1,Math.PI*1.5,Math.PI]){
       const a=v.az+offset
       const x=v.x+d*Math.sin(a),z=v.y+d*Math.cos(a)
       const y=geo.floor(x,0,z,.2,.315)
       if(y<-.17)continue
       const zero=new T.Vector3(x,y,z)
       const test=geo.resolve(zero.clone())
       if(test.distanceTo(zero)>.01)continue
       // Reject roofed-over or interior positions.
       ray.origin.set(x,65,z)
       const hit=geo.bvh.raycastFirst(ray,T.DoubleSide,0,63.2)
       if(hit)continue
       return [x,z,y,-a*180/Math.PI,Math.min(14,Math.atan2(v.h,d)*35)]
     }
   }
   return Object.values(starts).sort((a,b)=>Math.hypot(v.x-a[0],v.y-a[1])-Math.hypot(v.x-b[0],v.y-b[1]))[0]
 }
 function look(dx,dy){
   yaw+=dx*.0022;pitch=T.MathUtils.clamp(pitch-dy*.0022,-1.46,1.46);dirty=true
 }
 function unlock(){
   if(!playing)return
   playing=false;keys.clear();drag=null;touch=null;joystick.set(0,0)
   if(document.pointerLockElement===canvas)document.exitPointerLock()
   hud.hidden=true;map.hidden=false;control.enabled=true
   refreshProps(true,true)
   camera.fov=40;camera.near=.3;camera.updateProjectionMatrix()
   exit()
 }
 function capture(){
   if(isTouch||!canvas.requestPointerLock||document.pointerLockElement)return
   try{const p=canvas.requestPointerLock();p?.catch(()=>{hint.textContent='按住左键环顾　WASD 移动　M 地图'})}catch{hint.textContent='按住左键环顾　WASD 移动　M 地图'}
 }
 let dirty=true
 async function walk(){
   if(playing||busy)return
   busy=true
   const msg=$('loading')
   try{
     if(!geo.bvh){
       msg.querySelector('span').textContent='正在准备步行路线'
       msg.hidden=false
       await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))
       await geo.init()
     }
     const dest=choose(focus())
     enter()
     map.hidden=true;hud.hidden=false;msg.hidden=true
     control.enabled=false
     playing=true
     $('walkname').textContent=focus().name==='全校'?'南门':focus().name
     document.body.dataset.walk='true'
     camera.fov=67;camera.near=.045;camera.updateProjectionMatrix()
     camera.clearViewOffset()
     keys.clear();place(dest);canvas.focus({preventScroll:true})
     previous=performance.now()
     hint.textContent=isTouch?'左侧移动　右侧环顾':'WASD 移动　Shift 快走　鼠标环顾　T 光照　M 地图'
     requestAnimationFrame(loop)
     capture()
   }catch(err){
     console.error(err);msg.hidden=true;unlock()
     $('walk').textContent='请使用新版浏览器'
   }finally{busy=false}
 }
 function loop(now){
   if(!playing)return
   let dt=T.MathUtils.clamp((now-previous)*.001,.001,.085)
   previous=now
   const down=k=>Number(keys.has(k))
   let dx=down('ArrowRight')-down('ArrowLeft'),dy=down('ArrowDown')-down('ArrowUp')
   if(dx||dy)look(dx*dt*704,dy*dt*595)
   let speed=down('ShiftLeft')||down('ShiftRight')?5.85:2.08
   const wish=new T.Vector2(down('KeyD')-down('KeyA')+joystick.x,down('KeyW')-down('KeyS')+joystick.y).clampLength(0,1).multiplyScalar(speed)
   if(wish.lengthSq()>0||vel.lengthSq()>.00002){
     const change=wish.clone().sub(vel).clampLength(0,17.5*dt)
     vel.add(change)
     const tick=Math.ceil(Math.max(.001,vel.length()*dt/.074))
     let d=0
     for(let k=0;k<tick;k++)d+=geo.step(p,(vel.x*Math.cos(yaw)+vel.y*Math.sin(yaw))*dt/tick,
        (vel.x*Math.sin(yaw)-vel.y*Math.cos(yaw))*dt/tick)
     phase+=d*3.57;dirty=true
   }
   let aim=p.y+HEIGHT+.016*Math.sin(phase*2)*Math.min(1,vel.length()/1.8)
   if(Math.abs(aim-eyeY)>.0003){eyeY+=(aim-eyeY)*(1-Math.exp(-dt*16));dirty=true}
   if(dirty){
     dirty=false
     camera.position.set(p.x,eyeY,p.z)
     camera.rotation.set(pitch,-yaw,0,'YXZ')
     control.target.copy(camera.position).addScaledVector(heading.copy(unit(yaw)),12)
     refreshProps(false)
     $('walkcompass').style.transform='rotate('+(-yaw)+'rad)'
     draw()
   }
   requestAnimationFrame(loop)
 }
 document.addEventListener('keydown',e=>{
   if(e.target===$('query'))return
   if(!playing){
     if(e.code==='KeyM'&&!e.repeat)walk()
     return
   }
   if(lookCodes.includes(e.code)){keys.add(e.code);e.preventDefault()}
   if(e.code==='Escape'||e.code==='KeyM'){if(!e.repeat)unlock();return}
   if(e.code==='KeyR')place(spawn)
   if(e.code==='KeyT'){setTimeout(()=>{if(playing){refreshProps(true);dirty=true}},0)}
 })
 document.addEventListener('keyup',e=>keys.delete(e.code))
 window.addEventListener('blur',()=>{keys.clear();vel.set(0,0);drag=null;touch=null;joystick.set(0,0)})
 document.addEventListener('pointerlockchange',()=>{
    if(!document.pointerLockElement&&playing)hint.textContent='单击画面环顾　WASD 移动　M 地图'
 })
 document.addEventListener('mousemove',e=>{
    if(playing&&document.pointerLockElement===canvas)look(e.movementX,e.movementY)
 })
 canvas.addEventListener('pointerdown',e=>{
   if(!playing)return
   if(document.pointerLockElement)return
   canvas.setPointerCapture(e.pointerId)
   if(e.pointerType==='touch'&&e.clientX<innerWidth*.4){
      touch={id:e.pointerId,x:e.clientX,y:e.clientY};return
   }
   drag={id:e.pointerId,x:e.clientX,y:e.clientY,travel:0}
 })
 canvas.addEventListener('pointermove',e=>{
    if(!playing||document.pointerLockElement)return
    if(touch?.id===e.pointerId){joystick.set((e.clientX-touch.x)/44,(touch.y-e.clientY)/44);return}
    if(drag?.id!==e.pointerId)return
    const f=e.pointerType==='touch'?2.55:1.75
    look((e.clientX-drag.x)*f,(e.clientY-drag.y)*f)
    drag.travel+=Math.hypot(e.clientX-drag.x,e.clientY-drag.y)
    drag.x=e.clientX;drag.y=e.clientY
 })
 function up(e){
    if(touch?.id===e.pointerId){joystick.set(0,0);touch=null}
    if(drag?.id===e.pointerId){if(e.type==='pointerup'&&drag.travel<4&&e.pointerType==='mouse')capture();drag=null}
 }
 canvas.addEventListener('pointerup',up);canvas.addEventListener('pointercancel',up)
 $('walk').onclick=walk
 $('walkexit').onclick=unlock
 $('walkreset').onclick=()=>place(spawn)
 $('walksun').onclick=()=>{$('light').click();refreshProps(true);dirty=true}
 return {get active(){return playing}}
}
