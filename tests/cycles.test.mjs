import {test} from 'node:test'
import assert from 'node:assert/strict'
import {Vector3} from 'three'
import {cycle,rider,bikes,pose,disposeRig} from '../source/cycles.js'

test('baked rig order, wheel contacts and pedal linkage for all designs',()=>{
 const avatar=rider(true)
 assert.equal(avatar.children.length,15)
 assert.deepEqual(avatar.children.slice(0,5).map(o=>o.name),['body','head','tail','skirt','seated'])
 pose(avatar,null,0,0,0)
 assert.equal(avatar.getObjectByName('skirt').visible,true)
 assert.equal(avatar.getObjectByName('seated').visible,false)
 for(const o of avatar.children){
   o.geometry.computeBoundingSphere()
   assert.ok(Number.isFinite(o.geometry.boundingSphere.radius))
 }
 assert.ok(avatar.getObjectByName('head').geometry.index.count>90000)
 assert.equal(bikes.length,12)
 const profiles=new Set()
 for(const i of bikes.keys()){
   const bike=cycle(i,true,true)
   const {L,R}=bike.userData
   for(const mesh of bike.children){
     const {position,normal}=mesh.geometry.attributes
     assert.ok(position.array.every(Number.isFinite))
     assert.ok(normal.array.every(Number.isFinite))
   }
   const frame=bike.getObjectByName('frame').geometry
   frame.computeBoundingBox()
   assert.ok(frame.boundingBox.max.z>.84&&frame.boundingBox.max.z<.91)
   assert.ok(frame.boundingBox.min.x< -L-R)
   const fork=bike.getObjectByName('fork').geometry
   fork.computeBoundingBox()
   assert.ok(fork.boundingBox.max.y>.3&&fork.boundingBox.min.y<-.3)
   const preview=cycle(i,false)
   assert.equal(preview.children.length,bike.children.length)
   disposeRig(preview)
   assert.deepEqual(bike.children.map(x=>x.name),['rear','front','crank','pedalR','pedalL','fork','frame'])
   profiles.add(JSON.stringify(bikes[i].slice(3)))
   const count=bike.children.reduce((v,x)=>v+x.geometry.index.count/3,0)
   assert.ok(count>140000&&count<180000)
   for(const tire of bike.children.slice(0,2)){
     tire.geometry.computeBoundingBox()
     assert.ok(Math.abs(tire.geometry.boundingBox.min.z+R)<.001)
   }
   for(let j=0;j<64;j++){
     const phase=Math.PI*j/32
     pose(avatar,bike,phase,2*phase,1,.42*Math.cos(phase))
     assert.equal(avatar.getObjectByName('seated').visible,true)
     assert.equal(avatar.getObjectByName('skirt').visible,false)
     for(const item of [...bike.children,...avatar.children]){
       item.updateMatrix()
       assert.ok(item.matrix.elements.every(Number.isFinite))
     }
     for(const side of ['L','R']){
       const foot=avatar.getObjectByName('shoe'+side)
       const pedal=bike.getObjectByName('pedal'+side)
       assert.ok(foot.position.clone().add(new Vector3(.071,0,-.09)).distanceTo(pedal.position)<1e-6)
     }
     assert.equal(bike.getObjectByName('front').position.x,L)
   }
   disposeRig(bike)
 }
 disposeRig(avatar)
 assert.equal(profiles.size,12)
})
