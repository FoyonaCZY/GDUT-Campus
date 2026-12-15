import * as T from 'three'
import {unzlibSync} from 'three/addons/libs/fflate.module.js'

// The browser uses a bounded pool. The original flat strip is actually
// removed from the index for each occupied opening. The surrounding wall
// keeps its original UVs, including the lighting coordinates.
export const bayLimit=198000
const maxBays=48,cellSize=20,cell=x=>Math.floor(x/cellSize)
const cellKey=(x,z)=>x*2048+z

export function readBayGeometry(bytes){
 const data=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength)
 if(data.getUint32(0)!==0x42415931)throw Error('Bad opening library')
 let p=4
 const result=[]
 for(let i=0;i<18;i++){
   const n=data.getUint32(p,true),count=data.getUint32(p+4,true)
   p+=8
   if(n>65535||count>300000||count%3||p+9*n+count*2>data.byteLength)throw Error('Bad opening range')
   const xyz=new Float32Array(n*3),rgb=new Uint8Array(n*3),indices=new Uint16Array(count)
   for(let j=0;j<xyz.length;j++,p+=2)xyz[j]=data.getInt16(p,true)*.001
   rgb.set(bytes.subarray(p,p+rgb.length));p+=rgb.length
   for(let j=0;j<count;j++,p+=2){
     const id=data.getUint16(p,true)
     if(id>=n)throw Error('Bad opening vertex')
     indices[j]=id
   }
   const g=new T.BufferGeometry()
   g.setAttribute('position',new T.BufferAttribute(xyz,3))
   g.setAttribute('color',new T.BufferAttribute(rgb,3,true))
   g.setIndex(new T.BufferAttribute(indices,1))
   g.computeVertexNormals()
   result.push(g)
 }
 if(p!==bytes.length)throw Error('Trailing opening data')
 return result
}

// Match the native bay grid. Unsupported short panels, mezzanines and
// oblique/cut strips keep their own authored geometry.
export function wallGrid(o){
 if(o.material.name!=='教室窗'&&o.material.name!=='宿舍窗及空调机')return null
 const g=o.geometry,pos=g.attributes.position,uv=g.attributes.uv
 if(!uv||!g.index||pos.count%4||g.index.count!==pos.count*1.5)return null
 const a=o.matrixWorld.elements
 if(Math.abs(a[0]-1)+Math.abs(a[5]-1)+Math.abs(a[10]-1)>.0001)return null
 const dorm=o.material.name==='宿舍窗及空调机'
 const lab=/工学|实验|理学|立德|创新|结构/.test(o.name+' '+o.parent?.name)
 const kind=dorm?0:lab?2:1
 const wall={object:o,base:g,parts:[],split:null,num:0}
 for(let k=0;k<pos.count;k+=4){
   for(let l=0;l<6;l++)if(g.index.getX(k/4*6+l)>>2!==k/4)return null
   const x=pos.getX(k)+a[12],y=pos.getY(k)+a[13],z=pos.getZ(k)+a[14]
   const dx=pos.getX(k+1)-pos.getX(k),dz=pos.getZ(k+1)-pos.getZ(k)
   const length=Math.hypot(dx,dz),dv=uv.getY(k)-uv.getY(k+2)
   const floors=Math.round(dv),units=Math.round(4*(uv.getX(k+1)-uv.getX(k)))
   const height=(pos.getY(k+2)-pos.getY(k))/floors,pitch=length/units
   const flag=floors>0&&Math.abs(dv-floors)<.008&&units>0&&units<=96&&length>=2.83&&pitch>2.73&&pitch<4.88
       &&Math.abs(pos.getY(k+1)-pos.getY(k))<.002&&Math.abs(pos.getY(k+3)-pos.getY(k+2))<.002
       &&Math.hypot(pos.getX(k+3)-pos.getX(k),pos.getZ(k+3)-pos.getZ(k))<.002
       &&y>=-.005&&(dorm?height>3.08&&height<3.92:height>3.57&&height<4.78)
   if(!flag){wall.parts.push({k,part:wall.num++,f:0,l:0,n:1,h:1});continue}
   for(let l=0;l<floors;l++)for(let f=0;f<units;f++){
     const t=(f+.5)/units,cx=x+dx*t,cy=y+height*l,cz=z+dz*t
     const seed=Math.abs(Math.round(cx*41+cz*29+cy*43))
     const corner=!f||f===units-1
     const variant=corner?0:(dorm&&f%3===1?2:seed%5<3?1:2)
     wall.parts.push({wall,k,f,l,n:units,h:floors,part:wall.num++,x:cx,y:cy,z:cz,
       sx:pitch/(dorm?3.85:3.55),sy:height/(dorm?3.32:4.15),
       sin:dz/length,cos:dx/length,id:kind*3+variant})
   }
 }
 return wall.parts.some(a=>a.wall)?wall:null
}

function splitWall(wall){
 const out=new T.BufferGeometry()
 for(const [name,attr]of Object.entries(wall.base.attributes)){
   const width=attr.itemSize,raw=attr.array,dst=new raw.constructor(4*width*wall.num)
   for(const p of wall.parts){
     for(let i=0;i<4;i++){
       const u=(p.f+(i===1||i===2?1:0))/p.n,v=(p.l+(i>=2?1:0))/p.h
       for(let d=0;d<width;d++){
         const start=p.k*width+d
         const b=raw[start]*(1-u)+raw[start+width]*u
         const t=raw[start+3*width]*(1-u)+raw[start+2*width]*u
         dst[(p.part*4+i)*width+d]=(1-v)*b+v*t
       }
     }
   }
   out.setAttribute(name,new T.BufferAttribute(dst,width,attr.normalized))
 }
 const Type=wall.num*4<65535?Uint16Array:Uint32Array
 out.setIndex(new T.BufferAttribute(new Type(wall.num*6),1).setUsage(T.DynamicDrawUsage))
 out.boundingSphere=wall.base.boundingSphere?.clone()||null
 return out
}

function reveal(wall,visible){
 if(!wall.parts.some(p=>visible.has(p))){
   wall.object.geometry=wall.base
   wall.split?.dispose()
   wall.split=null
   return
 }
 if(!wall.split)wall.split=splitWall(wall)
 const g=wall.split,indices=g.index.array
 let k=0
 for(const p of wall.parts)if(!visible.has(p)){
   for(let i=0;i<6;i++)indices[k++]=4*p.part+wall.base.index.getX(p.k/4*6+i)-p.k
 }
 g.setDrawRange(0,k);g.index.needsUpdate=true
 wall.object.geometry=g
}

export function windowBays(scene,eco,encoded){
 if(eco||!encoded)return null
 const grid=new Map(),trim=[],groups=[],matrix=new T.Matrix4()
 const prev=new T.Vector3(0,1e6,0)
 let taken=new Set(),casingChanged=false
 function add(o){
   const wall=wallGrid(o)
   if(!wall)return
   for(const part of wall.parts)if(part.wall){
     const k=cellKey(cell(part.x),cell(part.z))
     if(!grid.has(k))grid.set(k,[])
     grid.get(k).push(part)
   }
 }
 function register(label,ins,poses){
   if(!/近景件.*(dorm|classroom|fanlight)/.test(label))return false
   trim.push([ins,poses])
   return true
 }
 function bind(mats){
   const material=[...mats].find(m=>m.name==='立面与构件')
   const glass=[...mats].find(m=>m.name==='沿街清玻璃')
   if(!material||!glass)throw Error('Missing wall materials')
   const bytes=Uint8Array.fromBase64?Uint8Array.fromBase64(encoded):Uint8Array.from(atob(encoded),ch=>ch.charCodeAt(0))
   const shapes=readBayGeometry(unzlibSync(bytes))
   for(let i=0;i<shapes.length;i++){
     const mesh=new T.InstancedMesh(shapes[i],i%2?glass:material,maxBays)
     mesh.name='实体窗墙 '+i
     mesh.castShadow=i%2===0
     mesh.receiveShadow=true
     mesh.count=0
     mesh.instanceMatrix.setUsage(T.DynamicDrawUsage)
     groups.push(mesh)
     scene.add(mesh)
   }
 }
 function covers(x,y,z){
   for(const p of taken)if(Math.abs(y-p.y)<.14&&(x-p.x)**2+(z-p.z)**2<.78**2)return true
   return false
 }
 function update(eye){
   if(!groups.length||prev.distanceToSquared(eye)<.62)return false
   prev.copy(eye)
   const candidates=[]
   for(let i=cell(eye.x)-1;i<=cell(eye.x)+1;i++)for(let j=cell(eye.z)-1;j<=cell(eye.z)+1;j++){
     const bucket=grid.get(cellKey(i,j))
     if(!bucket)continue
     for(const p of bucket){
       const dx=eye.x-p.x,dz=eye.z-p.z,dy=eye.y-(p.y+1.93*p.sy)
       if(dx*p.sin-dz*p.cos<-.03)continue
       const d=dx*dx+dz*dz+dy*dy
       if(d<324){p.d=taken.has(p)?d*.83:d;candidates.push(p)}
     }
   }
   const selected=new Set()
   let budget=0
   candidates.sort((a,b)=>a.d-b.d)
   for(const p of candidates){
     const cost=(groups[p.id*2].geometry.index.count+groups[p.id*2+1].geometry.index.count)/3
     if(cost+budget>bayLimit)continue
     budget+=cost;selected.add(p)
     if(selected.size===maxBays)break
   }
   const changed=new Set()
   for(const p of selected)if(!taken.has(p))changed.add(p.wall)
   for(const p of taken)if(!selected.has(p))changed.add(p.wall)
   for(const wall of changed)reveal(wall,selected)
   if(changed.size){
     taken=selected
     for(const mesh of groups)mesh.count=0
     for(const p of selected){
       matrix.makeRotationY(-Math.atan2(p.sin,p.cos))
       matrix.scale(new T.Vector3(p.sx,p.sy,1)).setPosition(p.x,p.y,p.z)
       for(let id=2*p.id;id<=2*p.id+1;id++){
         const mesh=groups[id]
         mesh.setMatrixAt(mesh.count++,matrix)
       }
     }
     for(const mesh of groups){mesh.instanceMatrix.needsUpdate=true;mesh.boundingSphere=null}
   }
   // Retire only casings that now coincide with an actual opening.
   casingChanged=false
   for(const [mesh,all]of trim){
     let n=0
     for(const tr of all){
       const e=tr.elements
       if((e[12]-eye.x)**2+(e[14]-eye.z)**2+(e[13]-eye.y)**2>54**2||covers(e[12],e[13],e[14]))continue
       mesh.setMatrixAt(n++,tr)
     }
     casingChanged||=mesh.count!==n
     mesh.count=n;mesh.instanceMatrix.needsUpdate=true;mesh.boundingSphere=null
   }
   return Boolean(changed.size||casingChanged)
 }
 return {add,bind,register,update,covers,get count(){return taken.size}}
}
