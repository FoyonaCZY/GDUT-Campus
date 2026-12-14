import * as T from 'three'
import {bikes,cycle,rider,pose,disposeRig} from './cycles.js'

const forward=a=>new T.Vector3(Math.sin(a),0,-Math.cos(a))
const $=id=>document.getElementById(id)
const basis=new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(
  new T.Vector3(0,0,-1),new T.Vector3(-1,0,0),new T.Vector3(0,1,0)))
const up=new T.Vector3(0,1,0)

// Local contact occlusion stays attached to the tyre patches even on
// devices without dynamic shadows. A single procedural map serves all feet.
function contactShadow(){
 const pixels=new Uint8Array(64*64*4)
 for(let y=0;y<64;y++)for(let x=0;x<64;x++){
   const weight=Math.max(0,1-((x-31.5)**2+(y-31.5)**2)/992.25)
   pixels[4*(y*64+x)+3]=Math.round(170*weight**3)
 }
 const map=new T.DataTexture(pixels,64,64)
 map.magFilter=T.LinearFilter;map.needsUpdate=true
 const mat=new T.MeshBasicMaterial({map,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1})
 const plane=new T.PlaneGeometry(1,1)
 return [0,1,2].map(()=>new T.Mesh(plane,mat))
}

export function mobility(scene,ground,foot,camera,eco){
 const rig=new T.Group(),boom=new T.Ray(),probe=new T.Vector3()
 const shadows=contactShadow();rig.add(...shadows)
 const state={third:false,bike:null,speed:0,steer:0,heading:0}
 let person,index=0,wasThird=false,spin=0,crank=0,arm=0
 rig.visible=false;scene.add(rig)
 function display(){
   const name=state.bike?bikes[index][0]:''
   $('cycle').textContent=name?'下车':'骑车'
   $('cycleNext').hidden=!name
   $('third').textContent=state.third?'第一人称':'第三人称'
   $('third').hidden=!!name
   $('walkcross').hidden=state.third
   document.body.dataset.mode=name?'ride':state.third?'follow':'walk'
   document.body.dataset.bicycle=name
   $('walkhint').textContent=name?name+'　W 骑行　A/D 转向　S 刹车　B 换车　F 下车':
      matchMedia('(pointer:coarse)').matches?'左侧移动　右侧环顾':'WASD 移动　拖动环顾　V 视角　F 骑车　M 地图'
 }
 function third(value,yaw){
   if(value&&!person){person=rider(!eco);rig.add(person)}
   rig.visible=state.third=value
   state.heading=yaw;arm=0;display()
 }
 function remove(){
   if(state.bike){rig.remove(state.bike);disposeRig(state.bike)}
   state.bike=null;state.speed=state.steer=spin=crank=0
 }
 function change(next){
   remove();index=next%bikes.length
   state.bike=cycle(index,!eco)
   rig.add(state.bike);display()
 }
 function clear(){
   remove();third(false,0)
   if(person){rig.remove(person);disposeRig(person);person=null}
 }
 function clearWheel(a,distance){
   probe.copy(foot).addScaledVector(forward(a),distance)
   if(!ground.ready(probe.x,probe.z))return false
   const h=ground.floor(probe.x,foot.y,probe.z,.14,.14)
   if(Math.abs(h-foot.y)>.14)return false
   probe.y=h;const x=probe.x,z=probe.z
   ground.resolve(probe)
   return Math.hypot(probe.x-x,probe.z-z)<.01
 }
 function action(key,yaw){
   if(key==='KeyB'){if(state.bike)change(index+1);return}
   if(state.bike){remove();third(wasThird,yaw);return}
   if(key==='KeyV'){third(!state.third,yaw);return}
   if(!clearWheel(yaw,.56)||!clearWheel(yaw,-.56)){
     $('walkhint').textContent='请到平坦空地取车';return
   }
   wasThird=state.third
   third(true,yaw);change(index)
 }
 function drive(dt,turn,throttle,fast,brake){
   const s=state
   const stop=brake||throttle<-.08
   const target=stop?0:Math.max(0,throttle)*(fast?8.6:5.9)
   const rate=dt*(stop?6.3:target>0?2.18:.62)
   s.speed+=T.MathUtils.clamp(target-s.speed,-rate,rate)
   s.steer=T.MathUtils.damp(s.steer,turn,7,dt)
   const angle=s.steer*Math.min(1.5,s.speed*.358)*dt
   s.heading+=angle
   const dir=forward(s.heading),steps=Math.ceil(s.speed*dt/.067)
   const step=steps?s.speed*dt/steps:0
   let d=0
   for(let k=0;k<steps;k++){
     if(!clearWheel(s.heading,s.bike.userData.L+step)){s.speed=0;break}
     const delta=ground.step(foot,dir.x*step,dir.z*step)
     if(!delta){s.speed=0;break}
     d+=delta
   }
   spin+=d/s.bike.userData.R
   if(target>0)crank+=d*Math.PI*2/4.85
   return angle
 }
 function follow(dt,yaw,pitch,phase,vel,eye){
   const {bike,speed,steer}=state
   if(!bike)state.heading=yaw+(vel.lengthSq()>.01?Math.atan2(vel.x,vel.y):0)
   rig.position.copy(foot)
   rig.quaternion.setFromAxisAngle(up,-state.heading).multiply(basis)
   if(bike){
     rig.rotateX(-steer*speed*.021)
     for(const shadow of shadows)shadow.rotation.x=steer*speed*.021
   }else for(const shadow of shadows)shadow.rotation.x=0
   pose(person,bike,bike?crank:phase,spin,Math.min(1,vel.length()/1.6),-steer*.42)
   shadows[0].scale.set(bike?2.9:1.18,bike?1.25:1.08,1)
   shadows[0].position.z=.008
   for(const h of [-1,1]){
     const point=shadows[h>0?1:2]
     const shoe=person.getObjectByName(h>0?'shoeL':'shoeR').position
     point.scale.set(bike?.56:.46,bike?.21:.27,1)
     point.position.set(bike?h*bike.userData.L:shoe.x+.043,bike?0:shoe.y,.009)
     point.visible=!!bike||shoe.z<.149
   }
   const aim=T.MathUtils.clamp(pitch-.21,-1.18,.61)
   camera.rotation.set(aim,-yaw,0,'YXZ')
   boom.origin.set(foot.x,eye-.41,foot.z)
   camera.getWorldDirection(boom.direction).negate()
   const length=bike?3.65:3.08
   let range=length
   for(const s of [0,-.14,.14]){
     boom.origin.x=foot.x+s*Math.cos(yaw);boom.origin.z=foot.z+s*Math.sin(yaw)
     const hit=ground.raycast(boom,length)
     if(hit)range=Math.min(range,Math.max(.02,hit.distance-.19))
   }
   arm=arm?Math.min(range,T.MathUtils.damp(arm,range,10,dt)):range
   camera.position.set(foot.x,eye-.41,foot.z).addScaledVector(boom.direction,arm)
   rig.visible=arm>.55
   return range-arm>.003
 }
 return {state,action,follow,drive,clear,display}
}
