// Fit non-colliding dressing to actual planar surfaces in the UE source.
import * as T from 'three'
import {MeshBVH} from 'three-mesh-bvh'
import exterior from './exterior.cjs'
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
 return new Type(data.buffer,data.byteOffset+offset,a.count*(a.type==='VEC3'?3:a.type==='VEC2'?2:1))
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
// Locate each complete architectural bay from the source wall quad and
// its atlas coordinates. Do not put a second frame over hand-built windows.
const occupied=new Set(),seen=new Set(),blocks=new Set()
const cell=(x,y,z)=>[Math.round(x*2),Math.round(y*2),Math.round(z*2)].join('/')
for(const r of meta.meshes)if(['近景件 · dorm','近景件 · classroom'].includes(r.name)){
 for(const [,[x,z,y]]of r.placements)
   for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++)occupied.add(cell(x+i*.35,y+j*.35,z))
}
for(const rec of meta.meshes){
 if(Number(rec.layer.slice(0,2))>8||rec.placements.length!==1)continue
 // The two rebuilt halls carry their own curved and stepped mullion system.
 if(['东二食堂','西四食堂'].includes(rec.name))continue
 const [,[tx,tz,ty],q,s]=rec.placements[0]
 if(Math.abs(q[3])<.9999||s.some(x=>Math.abs(x-1)>.001))continue
 for(const p of gl.meshes[rec.id].primitives){
   const title=material[p.material]?.title
   const type={'教室窗':'StudioBay','宿舍窗及空调机':'DormBay','玻璃幕墙':'CurtainBay'}[title]
   if(!type)continue
   const verts=array(p.attributes.POSITION),uv=array(p.attributes.TEXCOORD_0),normals=array(p.attributes.NORMAL),ix=array(p.indices)
   for(let i=0;i+5<ix.length;i+=6){
     const ids=[...new Set(ix.subarray(i,i+6))]
     if(ids.length!==4)continue
     const z=Math.min(...ids.map(k=>verts[3*k+1]))
     const h=Math.max(...ids.map(k=>verts[3*k+1]))-z
     const low=ids.filter(k=>Math.abs(verts[k*3+1]-z)<.003).sort((a,b)=>uv[2*a]-uv[2*b])
     if(low.length!==2||h<2.7||h>42)continue
     const [a,b]=low,x=verts[a*3]+tx,y=verts[a*3+2]+ty
     const dx=verts[3*b]-verts[3*a],dy=verts[3*b+2]-verts[3*a+2]
     const span=Math.hypot(dx,dy),du=uv[2*b]-uv[2*a]
     if(span<3.15||du<=0||dy*normals[a*3]-dx*normals[a*3+2]<.992*span)continue
     const curtain=type==='CurtainBay'
     const width=curtain?3.6:type==='StudioBay'?3.55:3.85,unit=curtain?3.6:type==='StudioBay'?4.15:3.32
     const n=Math.round(du*4),floors=curtain?Math.round(h/3.67):1
     if(!n||Math.abs(4*du-n)>.028||span/n<2.55||span/n>4.96||h/floors>5.1)continue
     for(let j=0;j<n;j++)for(let l=0;l<floors;l++){
       const f=(j+.5)/n,cx=x+f*dx,cy=y+f*dy,base=z+tz+h*l/floors
       const key=cell(cx,cy,base)
       if(occupied.has(key)||seen.has(key))continue
       seen.add(key);blocks.add(rec.id)
       const transform=[cx*100,cy*100,base*100,Math.atan2(dy,dx)*180/Math.PI,span/n/width,h/floors/unit]
       placements.push([type,...transform])
       const variant=Math.abs(Math.round(cx*37+cy*17+base*73))%19
       if(type==='StudioBay'&&variant%4===0)placements.push(['ClassVent',...transform])
       if(type==='StudioBay'&&variant%4!==0&&base>3.1&&variant%3===0)placements.push(['SunBlade',...transform])
       if(type==='DormBay'){
         placements.push(['RainElbow',...transform])
         const screened=rec.name.startsWith('东区')&&rec.layer.startsWith('05')&&
            n>=4&&Math.abs(dx)>=.93*span&&j%3===1
         if(!screened&&variant%5===0)placements.push(['DormVent',...transform])
       }
       if(curtain&&variant%5===0&&base>3.1)placements.push(['LobbyVent',...transform])
     }
   }
 }
}
console.log('Added',seen.size,'facade profiles across',blocks.size,'source meshes')
for(const type of ['StudioBay','DormBay','CurtainBay'])console.log(type,placements.filter(p=>p[0]===type).length)
// The native compiler replaces whole strips, including their UVs. The
// outer equipment is still indexed by the corresponding physical window.
const hardware=new Set(['DormLouvre','ClothesLine','HangingLinen','WashBasin','GalleryTray'])
for(const row of meta.meshes){
 if(!row.layer.startsWith('23 '))continue
 for(const [tag,[x,z,y],q,s] of row.placements){
   const name=tag.split('|')[1]
   if(!name)continue
   if(!hardware.has(name))throw Error('Unrecognised gallery anchor '+name)
   placements.push([name,100*x,100*y,100*z,-360*Math.atan2(q[1],q[3])/Math.PI,s[0],s[1]])
 }
}
const edges=exterior.exteriorDetails(gl,meta.meshes,material,array)
for(const p of edges.placed)placements.push(p)
console.log('Detailed',edges.blocks.length,'building meshes with',edges.placed.length,'profiles')
fs.writeFileSync(dir+'street-anchors.json',JSON.stringify({sha256:meta.sha256,profileMeshes:edges.blocks,placements}))
