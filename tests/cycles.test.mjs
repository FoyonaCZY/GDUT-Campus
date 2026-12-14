import {test} from 'node:test'
import assert from 'node:assert/strict'
import {Vector3} from 'three'
import {cycle,rider,bikes,pose,disposeRig} from '../source/cycles.js'

test('baked rig order, wheel contacts and pedal linkage for all designs',()=>{
 const avatar=rider(true)
 assert.equal(avatar.children.length,11)
 assert.equal(bikes.length,12)
 const profiles=new Set()
 for(const i of bikes.keys()){
   const bike=cycle(i,true)
   const {L,R}=bike.userData
   assert.deepEqual(bike.children.map(x=>x.name),['rear','front','crank','pedalR','pedalL','fork','frame'])
   profiles.add(JSON.stringify(bikes[i].slice(3)))
   const count=bike.children.reduce((v,x)=>v+x.geometry.index.count/3,0)
   assert.ok(count>60000&&count<110000)
   for(const tire of bike.children.slice(0,2)){
     tire.geometry.computeBoundingBox()
     assert.ok(Math.abs(tire.geometry.boundingBox.min.z+R)<.001)
   }
   for(let j=0;j<64;j++){
     const phase=Math.PI*j/32
     pose(avatar,bike,phase,2*phase,1,.42*Math.cos(phase))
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
