// One stream per bicycle. Keep inactive models out of the resident set.
import {mkdirSync,writeFileSync} from 'node:fs'
import {bikes,cycle,rider,pose,disposeRig} from '../source/cycles.js'

const dir='Unreal/GDUTWalk/Content/Cycles'
mkdirSync(dir,{recursive:true})
const person=rider(true)
const frames=64
for(let i=-1;i<bikes.length;i++){
 const bike=i<0?null:cycle(i,true,true)
 const pieces=bike?bike.children:person.children
 const chunks=[]
 function put(...floats){chunks.push(Buffer.from(new Float32Array(floats).buffer))}
 const name=Buffer.from(i<0?'步行':bikes[i][0])
 put(7413,pieces.length,name.length,bike?.userData.R||0);chunks.push(name)
 let tris=0
 for(const {geometry:g} of pieces){
   const {position:p,normal:n,color:c,uv}=g.attributes
   const verts=new Float32Array(p.count*11)
   for(let j=0;j<p.count;j++){
     // Metres to centimetres, reflect the lateral axis into Unreal.
     verts.set([p.getX(j)*100,-p.getY(j)*100,p.getZ(j)*100,
       n.getX(j),-n.getY(j),n.getZ(j),c.getX(j),c.getY(j),c.getZ(j),uv.getX(j),uv.getY(j)],j*11)
   }
   put(p.count,g.index.count)
   chunks.push(Buffer.from(verts.buffer),Buffer.from(new Int32Array(g.index.array).buffer))
   tris+=g.index.count/3
 }
 // Idle/walk or left/straight/right. Wheels rotate independently in game.
 put(frames)
 for(const steer of [-.42,0,.42]){
   for(let j=0;j<frames;j++){
     pose(person,bike,2*Math.PI*j/frames,0,steer===-.42?0:1,steer)
     for(const mesh of [...person.children,...(bike?.children||[])]){
       const {position:p,quaternion:q,scale:s}=mesh
       put(p.x*100,-p.y*100,p.z*100,-q.x,q.y,-q.z,q.w,s.x,s.y,s.z)
     }
   }
 }
 const data=Buffer.concat(chunks)
 writeFileSync(dir+'/'+(i<0?'walk':i)+'.bin',data)
 console.log(i,tris,data.length)
 disposeRig(bike)
}
disposeRig(person)
