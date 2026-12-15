// Build geometry for street-level inspection. Reuse the existing street,
// concrete and food-hall materials. No captures or photographs get packed.
import fs from 'node:fs'
import {kit,disposeRig} from '../../source/cycles.js'
import {buildCorner} from './corner.mjs'
import {buildLibrary} from './reading.mjs'
import {buildOutside} from './streets.mjs'
import {buildRows} from './rows.mjs'
const root='Unreal/GDUTWalk/SourceArt/'
const meta=JSON.parse(fs.readFileSync(root+'placements.json'))
const doc={asset:{version:'2.0',generator:'Campus precincts'},buffers:[],scenes:[{nodes:[]}],
 scene:0,nodes:[],meshes:[],accessors:[],bufferViews:[],materials:[{name:'Structure',doubleSided:true}]}
const inventory={sha256:meta.sha256,objects:[]}
let size=0,total=0
const chunks=[]
function accessor(data,type,componentType,n,fields={}){
 const id=doc.bufferViews.length
 doc.bufferViews.push({buffer:0,byteOffset:size,byteLength:data.byteLength})
 const bytes=Buffer.from(data.buffer,data.byteOffset,data.byteLength)
 chunks.push(bytes);size+=bytes.length
 if(size%4){const pad=4-size%4;chunks.push(Buffer.alloc(pad));size+=pad}
 doc.accessors.push({bufferView:id,componentType,type,count:n,...fields})
 return id
}
function add(name,poses,finish,draw,{collision=false,cast=true,range=84}={}){
 if(!/^[A-Za-z][A-Za-z0-9]+$/.test(name)||inventory.objects.some(m=>m.name===name))throw Error('Invalid precinct name '+name)
 if(!Array.isArray(poses[0]))poses=[poses]
 if(poses.some(p=>![3,4,7].includes(p.length)||!p.every(Number.isFinite)))throw Error('Invalid pose in '+name)
 const k=kit(true)
 draw(k);k.finish(name)
 const geo=k.parts.children[0].geometry,a=geo.attributes
 const n=a.position.count
 if(!n||!geo.index?.count||geo.index.count%3)throw Error('Empty geometry '+name)
 const v=new Float32Array(n*3),ns=new Float32Array(n*3),t=new Float32Array(n*2),c=new Uint8Array(n*4)
 const min=[Infinity,Infinity,Infinity],max=[-Infinity,-Infinity,-Infinity]
 for(let i=0;i<n;i++){
   for(let j=0;j<3;j++){
     const index=3*i+[0,2,1][j],sign=j===2?-1:1
     const p=a.position.array[index]*sign
     if(!Number.isFinite(p))throw Error('Bad point '+name)
     v[i*3+j]=p;ns[i*3+j]=a.normal.array[index]*sign
     min[j]=Math.min(min[j],p);max[j]=Math.max(max[j],p)
     c[4*i+j]=Math.round(Math.min(1,Math.max(0,a.color.array[i*3+j]))*255)
   }
   const len=Math.hypot(ns[i*3],ns[i*3+1],ns[i*3+2])
   if(!(len>.00001))ns.set([0,1,0],i*3)
   else for(let j=0;j<3;j++)ns[i*3+j]/=len
   c[i*4+3]=255
   t[2*i]=a.uv.getX(i);t[2*i+1]=a.uv.getY(i)
   if(!Number.isFinite(t[2*i]+t[2*i+1]))throw Error(name+' parameter')
 }
 const clean=[]
 for(let i=0;i<geo.index.count;i+=3){
   const x=geo.index.getX(i),y=geo.index.getX(i+1),z=geo.index.getX(i+2)
   if(x>=n||y>=n||z>=n)throw Error(name+' face index')
   const ax=v[y*3]-v[x*3],ay=v[y*3+1]-v[x*3+1],az=v[y*3+2]-v[x*3+2]
   const bx=v[z*3]-v[x*3],by=v[z*3+1]-v[x*3+1],bz=v[z*3+2]-v[x*3+2]
   if((ay*bz-az*by)**2+(az*bx-ax*bz)**2+(ax*by-ay*bx)**2>1e-18)clean.push(x,y,z)
 }
 const attributes={POSITION:accessor(v,'VEC3',5126,n,{min,max}),NORMAL:accessor(ns,'VEC3',5126,n),
   TEXCOORD_0:accessor(t,'VEC2',5126,n),COLOR_0:accessor(c,'VEC4',5121,n,{normalized:true})}
 const indices=accessor(Uint32Array.from(clean),'SCALAR',5125,clean.length)
 doc.scenes[0].nodes.push(doc.nodes.length)
 doc.nodes.push({name,mesh:doc.meshes.length})
 doc.meshes.push({name,primitives:[{attributes,material:0,indices}]})
 total+=clean.length/3
 inventory.objects.push({name,poses,finish,range,collision,cast,triangles:clean.length/3})
 console.log(name,clean.length/3,poses.length)
 disposeRig(k.parts)
}
add.reference=(name,poses)=>inventory.objects.push({name,poses,finish:'Cycle',range:112,collision:false,cast:true})
buildCorner(add)
buildLibrary(add)
buildRows(add,meta)
buildOutside(add,inventory,meta)
doc.buffers.push({byteLength:size})
const text=Buffer.from(JSON.stringify(doc))
const json=Buffer.alloc((text.length+3)&~3,32);text.copy(json)
const word=(...n)=>Buffer.from(new Uint32Array(n).buffer)
fs.writeFileSync(root+'Precinct.glb',Buffer.concat([word(0x46546c67,2,28+json.length+size,json.length,0x4e4f534a),json,word(size,0x004e4942),...chunks]))
fs.writeFileSync(root+'precinct.json',JSON.stringify(inventory))
console.log('Built',total,'triangles in',doc.meshes.length,'shared assemblies')
