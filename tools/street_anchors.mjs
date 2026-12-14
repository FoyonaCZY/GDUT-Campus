// Fit non-colliding dressing to actual planar surfaces in the UE source.
import * as T from 'three'
import {MeshBVH} from 'three-mesh-bvh'
import fs from 'node:fs'
const dir='Unreal/GDUTWalk/SourceArt/'
const read=f=>JSON.parse(fs.readFileSync(dir+f))
const meta=read('placements.json'),material=read('materials.json')
const data=fs.readFileSync(dir+'Library.glb'),size=data.readUInt32LE(12)
const gl=JSON.parse(data.subarray(20,20+size).toString())
function array(id){
 const a=gl.accessors[id],b=gl.bufferViews[a.bufferView],offset=28+size+(b.byteOffset||0)+(a.byteOffset||0)
 const Type=({5126:Float32Array,5125:Uint32Array,5123:Uint16Array,5121:Uint8Array})[a.componentType]
 if(!Type||b.byteStride)throw Error('Unexpected vertex format')
 return new Type(data.buffer,data.byteOffset+offset,a.count*(a.type==='VEC3'?3:1))
}
const pieces=[],roads=[]
for(const rec of meta.meshes){
 for(const p of gl.meshes[rec.id].primitives){
   const title=material[p.material]?.title
   if(!/沥青|花岗岩|人行砖|草坪与落叶|草地|步道砖|西苑红砖|混凝土$/.test(title))continue
   const attr=array(p.attributes.POSITION),ix=array(p.indices)
   for(const [,xyz,q,s] of rec.placements){
     const g=new T.BufferGeometry()
     g.setAttribute('position',new T.BufferAttribute(attr.slice(),3))
     g.applyMatrix4(new T.Matrix4().compose(new T.Vector3(...xyz),new T.Quaternion(...q),new T.Vector3(...s)))
     const vertices=g.attributes.position
     const points=new Float32Array(ix.length*3)
     for(let i=0;i<ix.length;i++)points.set(vertices.array.subarray(ix[i]*3,ix[i]*3+3),3*i)
     pieces.push(points)
     if(title.includes('沥青'))roads.push(points)
   }
 }
}
function tree(list){
 const g=new T.BufferGeometry(),v=new Float32Array(list.reduce((n,x)=>n+x.length,0))
 let off=0
 for(const part of list){v.set(part,off);off+=part.length}
 g.setAttribute('position',new T.BufferAttribute(v,3))
 return new MeshBVH(g)
}
const all=tree(pieces),asphalt=tree(roads),ray=new T.Ray(new T.Vector3(),new T.Vector3(0,-1,0))
const placements=[]
for(const rec of meta.meshes){
 const grate=rec.name==='双臂路灯'
 if(!grate&&!/乔木原型|· 干枝/.test(rec.name))continue
 for(const [i,[,[x,z,y],q]] of rec.placements.entries()){
   if(grate?i%2:(i+rec.id)%3)continue
   const a=-2*Math.atan2(q[1],q[3]),dist=grate?1.15:.64+((i*13)%92)/100
   const cx=x+dist*Math.cos(a),cy=y+dist*Math.sin(a)
   const span=grate?.36:.46
   const heights=[]
   for(const dx of [-span,0,span])for(const dy of [-span,0,span]){
     ray.origin.set(cx+dx,z+.18,cy+dy)
     const hit=all.raycastFirst(ray,T.DoubleSide,0,.41)
     if(hit)heights.push(hit.point.y)
   }
   if(heights.length!==9||Math.max(...heights)-Math.min(...heights)>.004)continue
   if(grate){
     ray.origin.set(cx,z+.18,cy)
     const road=asphalt.raycastFirst(ray,T.DoubleSide,0,.41)
     if(!road||Math.abs(road.point.y-heights[4])>.005)continue
   }
   placements.push([grate?'StreetGrate':'LeafDrift'+((i+rec.id)%4),cx*100,cy*100,Math.max(...heights)*100+.13,a*180/Math.PI])
 }
}
console.log('Fitted',placements.length,'ground details,',placements.filter(r=>r[0]==='StreetGrate').length,'grates')
if(placements.length<100)throw Error('Check ground mesh and pivots')
fs.writeFileSync(dir+'street-anchors.json',JSON.stringify({sha256:meta.sha256,placements}))
