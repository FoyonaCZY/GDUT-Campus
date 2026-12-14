import {mobility} from './mobility.js'
import * as T from 'three'
import {LocalGround} from './ground_stream.js'

import westStreet from './west_street.json' with {type:'json'}

const [shopX0,shopZ0,shopX1,shopZ1]=westStreet.cut
const minFloor=(x,z)=>x>=shopX0&&x<=shopX1&&z>=shopZ0&&z<=shopZ1?westStreet.lower-.055:-.16
const MISSING=-9999
const R=.28, STEP=.335, DROP=.505, HEIGHT=1.66
const $=id=>document.getElementById(id)
const unit=(angle)=>new T.Vector3(Math.sin(angle),0,-Math.cos(angle))
const keys=new Set()
const lookCodes=['Space','KeyA','KeyW','KeyS','KeyD','ArrowUp','ArrowLeft','ArrowRight','ArrowDown','ShiftLeft','ShiftRight']
const delta=new T.Vector3(),normal=new T.Vector3(),tn=new T.Vector3()
const cap=new T.Line3(),box=new T.Box3(),t0=new T.Vector3(),t1=new T.Vector3()
const ray=new T.Ray(new T.Vector3(),new T.Vector3(0,-1,0))
export class Ground extends LocalGround {
 floor(x,y,z,down=DROP,up=STEP){
  ray.origin.set(x,y+up,z)
  const hit=this.raycast(ray,down+up)
  return hit&&hit.point.y>=minFloor(x,z)&&Math.abs(hit.face.normal.y)>.6?hit.point.y:MISSING
 }
 resolve(p){
  const y=p.y
  cap.start.set(p.x,y+STEP+R,p.z)
  cap.end.set(p.x,y+1.79-R,p.z)
  box.makeEmpty().expandByPoint(cap.start).expandByPoint(cap.end).expandByScalar(R+.021)
  this.touch(p.x,p.z,{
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
  if(!this.ready(delta.x,delta.z))return 0
  this.resolve(delta)
  const dist=foot.distanceTo(delta)
  if(dist<.00005||dist>.21)return 0
  const y=this.floor(delta.x,foot.y,delta.z)
  if(y===MISSING||this.floor(delta.x+.17*(delta.x-foot.x)/dist,y,delta.z+.17*(delta.z-foot.z)/dist)===MISSING)return 0
  // A missed tread can expose the lower pavement through a hairline
  // seam. Reject a drop that embeds the capsule in the adjacent riser.
  if(foot.y-y>STEP){
   const landing=this.resolve(new T.Vector3(delta.x,y,delta.z))
   if(Math.hypot(landing.x-delta.x,landing.z-delta.z)>.02)return 0
  }
  foot.set(delta.x,y,delta.z)
  return dist
 }
}

export function setupWalking({camera,canvas,control,scene,groups,focus,exit,enter,draw,updateAnchor,starts,lamps,eco,provider}){
 const geo=new Ground(provider)
 const p=new T.Vector3(),vel=new T.Vector2(),heading=new T.Vector3()
 let playing=false,busy=false,yaw=0,pitch=0,eyeY=HEIGHT,previous=0,phase=0,spawn,drag=null,touch=null
 let joystick=new T.Vector2(),lastView=new T.Vector3(0,-999,0)
 const ride=mobility(scene,geo,p,camera,eco)
 function mode(key){
   if(!playing||busy)return
   ride.action(key,yaw)
   vel.set(0,0);phase=0;dirty=true
 }
 const map=$('ui'),hud=$('walk-ui'),hint=$('walkhint')
 const isTouch=matchMedia('(pointer:coarse)').matches
 const lampPoints=lamps.map(([x,y,z,entrance])=>({p:new T.Vector3(x,y,z),entrance,hall:x>199&&x<259&&z>125&&z<160}))
 const sources=Array.from({length:eco?4:8},()=>{const lamp=new T.PointLight(0xffd097,0,16,2);scene.add(lamp);return lamp})
 let visibleLamps=-1,unloadTimer=0
 function reading(p){return Math.abs(p.x-224)<46&&Math.abs(p.z-142)<32}
 function refreshProps(force,mapMode=false){
    const period=+document.body.dataset.period||0
    const inside=reading(p),distance=lastView.distanceToSquared(p)
    if(!force&&distance<(inside||period>0?3.5:6)**2&&period===visibleLamps)return
    lastView.copy(p);visibleLamps=period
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
    const closest=!mapMode?lampPoints.filter(a=>(period>0||a.hall||a.entrance)&&a.p.distanceToSquared(p)<(a.entrance?529:2500))
      .sort((a,b)=>a.p.distanceToSquared(p)-b.p.distanceToSquared(p)):[]
    sources.forEach((o,i)=>{
      const q=closest[i]
      if(!q){o.intensity=0;return}
      const y=q.p.y
      o.position.copy(q.p)
      o.position.y-=q.hall?.12:y<4.65?.385:.29
      const style=q.entrance?[q.entrance==='warm'?0xffdea5:0xe4efff,5.8,3.95]:q.hall?(q.p.x>237?[0xffdfa9,9.1,9.25]:[0xe5f3ff,12.2,11.8])
        :y<2.35?[0xffefba,5.44,3.6]:y<2.46?[0xffd695,7.1,6.7]
        :y<3?[0xe8fff6,7.5,6.14]:y<3.61?[0xffe8bf,9.4,9.7]
        :y<4.65?[0xe6f8ff,10,11.2]:[0xffda9d,17.7,59.7]
      o.color.set(style[0]);o.distance=style[1]
      o.intensity=style[2]*(period===1&&!q.hall?.73:1)
    })
    updateAnchor()
 }
 function place(s){
   ride.clear();spawn=s
   const [x,z,h,a,b]=s
   yaw=a*Math.PI/180;pitch=b*Math.PI/180
   const y=geo.floor(x,h,z,.8,.41)
   p.set(x,y===MISSING?h:y,z);eyeY=p.y+HEIGHT
   vel.set(0,0);phase=0
   refreshProps(true)
   dirty=true
 }
 function fixedStart(v){
   if(v.arrival)return v.arrival
   if(starts[v.name])return starts[v.name]
   if(v.name==='中轴白棚')return [224.21,10.91,3.324,-7.3,3.]
   if(v.name==='教学楼中央庭院')return [219.25,-88.11,3.32,0.,7.4]
   if(v.name==='体育馆北侧天桥')return [-313.83,-218.32,6.401,0.,1.]
   if(v.name==='东门')return [843.81,63.405,.067,-96.,3.]
   if(v.name==='西北门')return [-511.42,-214.23,.069,170.15,3.]
   if(v.name==='西一沿街')return [-531.17,-406.35,.062,-3.,5.]
   if(v.name==='东一驿站')return [313.19,-314.93,.082,9.2,4.4]
   if(v.name==='东十校园卡服务点')return [-13.39,-337.14,.083,91.,2.1]
   if(v.name==='排球场')return [-452.26,84.94,.17,1.,3.2]
   if(v.name==='篮球场')return [-221.5,31.64,.17,143.4,2.]
   if(v.name==='篮球场B区')return [-334.5,9.76,.17,141.,2.]
   if(v.name==='湖西篮球场')return [-24.87,118.74,.17,145.5,2.]
   if(v.name==='湖西足球场')return [16.4,99.75,.16,180.,1.]
   if(v.name==='南门共享平台')return [399.1,361.51,5.55,171.34,7.74]
   const alias={'工大创谷':'教学楼','西区3栋':'西三宿舍','教六紫风铃花径':'教六花径','东一一楼入口':'东一正门','广工通道南口':'教六天桥','全校':'南门','工大广场':'南门','体育区':'中心田径场','教学区':'教学楼','南门广场':'南门','创新大道':'图书馆'}
   if(alias[v.name])return starts[alias[v.name]]
 }
 function choose(v){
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
       const hit=geo.raycast(ray,63.2)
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
   ride.clear();playing=false;keys.clear();drag=null;touch=null;joystick.set(0,0)
   if(document.pointerLockElement===canvas)document.exitPointerLock()
   hud.hidden=true;map.hidden=false;control.enabled=true
   refreshProps(true,true)
   camera.fov=40;camera.near=.3;camera.updateProjectionMatrix()
   if($('walkdata')?.load){
      clearTimeout(unloadTimer)
      geo.retain(new Set())
      unloadTimer=setTimeout(()=>{if(!playing&&!busy){geo.clear();document.body.dataset.collider='idle'}},eco?30000:90000)
   }
   exit()
 }
 // Claim the pointer only on a deliberate primary click inside the scene.
 // A deep link, keyboard shortcut or delayed load must never grab it.
 function capture(e){
   if(!e.isTrusted||e.button!==0||!document.hasFocus()||isTouch||!canvas.requestPointerLock||document.pointerLockElement)return
   try{const p=canvas.requestPointerLock();p?.catch(()=>{hint.textContent='按住左键环顾　WASD 移动　M 地图'})}catch{hint.textContent='按住左键环顾　WASD 移动　M 地图'}
 }
 let dirty=true
 async function walk(){
   if(playing||busy)return
   busy=true
   clearTimeout(unloadTimer)
   const msg=$('loading')
   try{
     const chosen=focus(),fixed=fixedStart(chosen)
     if(!geo.bvh||provider){
       msg.querySelector('span').textContent='正在准备步行路线'
       msg.hidden=false
       await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))
       await geo.init()
       await geo.prepare(fixed?fixed[0]:chosen.x,fixed?fixed[1]:chosen.y)
       document.body.dataset.collider='ready'
     }
     const dest=fixed||choose(chosen)
     if(!geo.ready(dest[0],dest[1]))await geo.prepare(dest[0],dest[1])
     enter()
     map.hidden=true;hud.hidden=false;msg.hidden=true
     control.enabled=false
     playing=true
     $('walkname').textContent=chosen.name==='全校'?'南门':chosen.name
     document.body.dataset.walk='true'
     camera.fov=67;camera.near=.045;camera.updateProjectionMatrix()
     camera.clearViewOffset()
     keys.clear();place(dest);canvas.focus({preventScroll:true})
     previous=performance.now()
     ride.display()
     requestAnimationFrame(loop)
   }catch(err){
     console.error(err);msg.hidden=true;unlock()
     $('walk').textContent='重试漫游'
   }finally{busy=false}
 }
 async function resetPosition(){
   if(!playing||busy)return
   busy=true
   keys.clear()
   try{
     if(!geo.ready(spawn[0],spawn[1]))await geo.prepare(spawn[0],spawn[1])
     if(playing)place(spawn)
   }catch(e){if(playing)hint.textContent='起点载入失败，请重试'}
   finally{busy=false;geo.last.y=1e7;dirty=true}
 }
 function loop(now){
   if(!playing)return
   if(busy){previous=now;requestAnimationFrame(loop);return}
   geo.update(p)
   let dt=T.MathUtils.clamp((now-previous)*.001,.001,.085)
   previous=now
   const down=k=>Number(keys.has(k))
   let dx=down('ArrowRight')-down('ArrowLeft'),dy=down('ArrowDown')-down('ArrowUp')
   if(dx||dy)look(dx*dt*704,dy*dt*595)
   let speed=down('ShiftLeft')||down('ShiftRight')?5.85:2.08
   const wish=new T.Vector2(down('KeyD')-down('KeyA')+joystick.x,down('KeyW')-down('KeyS')+joystick.y).clampLength(0,1).multiplyScalar(speed)
   if(ride.state.bike){
     if(wish.lengthSq()||ride.state.speed||Math.abs(ride.state.steer)>.001){
       yaw+=ride.drive(dt,wish.x/speed,wish.y/speed,speed>5,down('Space'))
       dirty=true
     }
   }else if(wish.lengthSq()>0||vel.lengthSq()>.00002){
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
     if(ride.state.third)dirty=ride.follow(dt,yaw,pitch,phase,vel,eyeY)
     else {
       camera.position.set(p.x,eyeY,p.z)
       camera.rotation.set(pitch,-yaw,0,'YXZ')
     }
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
   if(!e.repeat&&['KeyV','KeyF','KeyB'].includes(e.code)){e.preventDefault();mode(e.code)}
   if(e.code==='KeyR')resetPosition()

 })
 document.addEventListener('keyup',e=>keys.delete(e.code))
 window.addEventListener('blur',()=>{keys.clear();ride.state.speed=0;vel.set(0,0);drag=null;touch=null;joystick.set(0,0)})
 document.addEventListener('pointerlockchange',()=>{
    if(!document.pointerLockElement&&playing)ride.display()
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
    if(drag?.id===e.pointerId){if(e.type==='pointerup'&&drag.travel<4&&e.pointerType==='mouse')capture(e);drag=null}
 }
 canvas.addEventListener('pointerup',up);canvas.addEventListener('pointercancel',up)
 $('third').onclick=()=>mode('KeyV')
 $('cycle').onclick=()=>mode('KeyF')
 $('cycleNext').onclick=()=>mode('KeyB')
 $('walk').onclick=walk
 $('walkexit').onclick=unlock
 $('walkreset').onclick=resetPosition
 $('walksun').onclick=()=>$('light').click()
 document.addEventListener('daylightchange',()=>{if(playing){refreshProps(true);dirty=true}})
 return {get active(){return playing}}
}
