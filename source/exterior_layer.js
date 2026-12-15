import * as T from 'three'
import {unzlibSync} from 'three/addons/libs/fflate.module.js'
import codec from './profile_codec.cjs'
import {kit} from './cycles.js'
import {exteriorMeshes,skinKinds} from './building_profiles.js'

// Only populate nearby instance slots. The wide campus map does not draw
// the small hardware, and mobile keeps its lower geometry budget.
export function exteriorLayer(scene,eco,encoded){
 if(eco||!encoded)return ()=>{}
 const bytes=Uint8Array.fromBase64?Uint8Array.fromBase64(encoded):Uint8Array.from(atob(encoded),ch=>ch.charCodeAt(0))
 const data=unzlibSync(bytes)
 const index=codec.differences(data,true)
 const cells=new Map(),groups=[]
 const cell=x=>Math.floor(x/48)
 const key=(x,z)=>x*1024+z
 for(let i=0;i<data.length;i+=17){
   const x=index.getInt32(i+1,true)*.001,z=index.getInt32(i+5,true)*.001
   const id=key(cell(x),cell(z))
   if(!cells.has(id))cells.set(id,[])
   cells.get(id).push(i)
 }
 // Limit these independently. The mobile and map tiers never draw the
 // hardware. Dense glazed courtyards cannot evict nearer handrails.
 const ranges=[67,42,38,23,33,33,34,46,23,31,31,35,42,42,31]
 const caps=[280,340,124,58,103,103,116,66,16,24,24,99,54,54,75]
 if(ranges.length!==skinKinds.length||caps.length!==skinKinds.length)
   throw Error('Missing exterior profile budget')
 exteriorMeshes((name,build)=>{
   const id=skinKinds.indexOf(name),k=kit(false)
   build(k);k.finish(name)
   const source=k.parts.children[0]
   source.geometry.rotateX(-Math.PI/2)
   const instance=new T.InstancedMesh(source.geometry,source.material,caps[id])
   instance.name=name;instance.count=0;instance.receiveShadow=true
   instance.instanceMatrix.setUsage(T.DynamicDrawUsage)
   groups[id]=instance;scene.add(instance)
 },false)
 const prev=new T.Vector3(0,1e6,0),m=new T.Matrix4()
 return (eye,covers,changed)=>{
   if(!changed&&prev.distanceToSquared(eye)<3.24)return
   prev.copy(eye)
   const take=groups.map(()=>[])
   for(let a=cell(eye.x)-2;a<=cell(eye.x)+2;a++)for(let b=cell(eye.z)-2;b<=cell(eye.z)+2;b++){
     const ids=cells.get(key(a,b))
     if(!ids)continue
     for(const i of ids){
       const x=index.getInt32(i+1,true)*.001,z=index.getInt32(i+5,true)*.001
       const y=index.getUint16(i+9,true)*.002,id=data[i]
       const d=(eye.x-x)**2+(eye.y-y)**2+(eye.z-z)**2
       if(d>=ranges[id]**2)continue
       if(covers&&(id===6||id===11||id===12||id===13)&&covers(x,y,z))continue
       take[id].push({i,x,y,z,d})
     }
   }
   for(const [id,mesh] of groups.entries()){
     const candidates=take[id]
     if(candidates.length>caps[id])candidates.sort((a,b)=>a.d-b.d)
     mesh.count=Math.min(caps[id],candidates.length)
     for(let j=0;j<mesh.count;j++){
       const {i,x,y,z}=candidates[j],scale=index.getUint16(i+13,true)*.0001
       m.makeRotationY(-index.getInt16(i+11,true)*Math.PI/18000)
       m.scale(new T.Vector3(scale,index.getUint16(i+15,true)*.0001,id===2?scale:1))
       mesh.setMatrixAt(j,m.setPosition(x,y,z))
     }
     mesh.instanceMatrix.needsUpdate=true;mesh.boundingSphere=null
   }
 }
}
