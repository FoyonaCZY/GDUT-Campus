import * as T from 'three'
import {architecturalFinish} from './finishes.js'
import limits from './web_limits.json' with {type:'json'}
import {desiredLayers} from './stream_policy.js'

const magic=(a,s)=>a[0]===s.charCodeAt(0)&&a[1]===s.charCodeAt(1)&&a[2]===s.charCodeAt(2)&&a[3]===s.charCodeAt(3)

function detail(buffer,record,material,scene){
 if(!magic(buffer,'LOD1')||buffer.length<16)throw Error('Invalid detail header')
 const [n,count]=new Uint32Array(buffer.buffer,buffer.byteOffset+4,2)
 if(count!==3*record.triangles||buffer.length!==16+16*n+4*count)throw Error('Invalid cell length')
 const g=new T.BufferGeometry(),at=buffer.byteOffset+16
 g.setAttribute('position',new T.BufferAttribute(new Float32Array(buffer.buffer,at,n*3),3))
 g.setAttribute('color',new T.BufferAttribute(new Uint8Array(buffer.buffer,at+n*12,n*4),4,true))
 g.setIndex(new T.BufferAttribute(new Uint32Array(buffer.buffer,at+16*n,count),1))
 g.computeBoundingSphere()
 const mesh=new T.Mesh(g,material)
 mesh.castShadow=true;mesh.receiveShadow=true
 mesh.name='近景 '+record.x+' '+record.z
 mesh.matrixAutoUpdate=false
 scene.add(mesh)
 return ()=>{scene.remove(mesh);g.dispose()}
}

async function paintSurface(raw,record,materials,signal){
 const mats=[...materials].filter(m=>m.name===record.material&&m.normalMap&&m.map&&m.roughnessMap)
 if(!mats.length||!magic(raw,'HD01')||raw.length<16)throw Error('Invalid HD material')
 const lengths=new Uint32Array(raw.buffer,raw.byteOffset+4,3)
 if(lengths[0]+lengths[1]+lengths[2]+16!==raw.byteLength)throw Error('Invalid HD payload')
 const images=[],newMaps=[],previous=[]
 function release(){
   for(const [m,key,texture] of previous)m[key]=texture
   for(const t of newMaps)t.dispose()
   for(const bitmap of images)bitmap.close()
 }
 try{
   let offset=16
   for(const size of lengths){
     if(signal.aborted){release();return}
     const img=new Blob([raw.subarray(offset,offset+size)],{type:'image/jpeg'})
     images.push(await createImageBitmap(img,{colorSpaceConversion:'none',premultiplyAlpha:'none'}))
     offset+=size
   }
   if(signal.aborted){release();return}
   const basis=[mats[0].map,mats[0].normalMap,mats[0].roughnessMap]
   for(let i=0;i<3;i++){
     const t=basis[i].clone()
     t.source=new T.Source(images[i])
     t.flipY=false;t.needsUpdate=true
     newMaps.push(t)
   }
   // Contact occlusion on UV1 is independent of the tiled ARM map.
   for(const m of mats){
     for(const [key,index] of [['map',0],['normalMap',1],['metalnessMap',2],['roughnessMap',2],['aoMap',2]]){
       if(!m[key]||m[key].channel!==0)continue
       previous.push([m,key,m[key]])
       m[key]=newMaps[index]
     }
   }
   return release
 }catch(error){release();throw error}
}

export function createStream({provider,scene,materials,eco,draw}){
 const stats=document.body.dataset
 stats.streaming='false';stats.streamErrors='0'
 stats.resident=stats.nearTriangles=stats.hdBytes=stats.nearCells=stats.surfaces='0'
 if(!provider)return ()=>{}
 const {assets,load}=provider
 const cap=eco?limits.eco:limits.desktop
 const base=new T.MeshStandardMaterial({vertexColors:true,roughness:.89,metalness:0,flatShading:true})
 architecturalFinish(base,materials,eco)
 const live=new Map(),jobs=new Map(),skipped=new Map()
 const lastEye=new T.Vector3(0,1e6,0),lastTarget=lastEye.clone()
 let desired=new Set(),timer=0,lastRange=1e6,wasWalking=false
 function report(){
   let bytes=0,gpu=0,count=0,tri=0,hd=0
   for(const key of live.keys()){
     const r=assets[key]
     if(r.kind==='detail'){bytes+=r.size;count++;tri+=r.triangles}
     else{gpu+=r.gpu;hd++}
   }
   stats.resident=String(bytes);stats.nearTriangles=String(tri)
   stats.hdBytes=String(gpu);stats.nearCells=String(count);stats.surfaces=String(hd)
   stats.streaming=String(Boolean(timer||jobs.size))
 }
 function pump(){
   if(timer)return
   for(const key of desired){
     if(jobs.size>=cap.concurrency)break
     if(live.has(key)||jobs.has(key)||(skipped.get(key)||0)>performance.now())continue
     const controller=new AbortController()
     jobs.set(key,controller)
     visit(key,controller.signal)
   }
   const busy=stats.streaming==='true'
   report()
   if(busy&&!jobs.size&&!timer)draw(false)
 }
 async function visit(key,signal){
   try{
     const r=assets[key],bytes=await load(key,signal)
     if(signal.aborted||!desired.has(key))return
     const cleanup=r.kind==='detail'?detail(bytes,r,base,scene):await paintSurface(bytes,r,materials,signal)
     if(!cleanup)return
     if(signal.aborted||!desired.has(key)){cleanup();return}
     live.set(key,cleanup)
     draw(r.kind==='detail')
   }catch(error){
     if(!signal.aborted){
       // A broken optional cell must never strand the visitor on a loader.
       skipped.set(key,performance.now()+15000)
       stats.streamErrors=String(+stats.streamErrors+1)
       console.warn('近景暂不可用',key,error.message)
     }
   }finally{
     jobs.delete(key)
     pump()
   }
 }
 return (eye,target,d,walking)=>{
   const diff=Math.abs(d-lastRange)
   if(walking===wasWalking&&lastEye.distanceToSquared(eye)<5**2&&lastTarget.distanceToSquared(target)<5**2&&
      diff<12&&(lastRange<=96)===(d<=96)&&(lastRange<=cap.far)===(d<=cap.far))return
   lastEye.copy(eye);lastTarget.copy(target)
   wasWalking=walking;lastRange=d
   const next=desiredLayers(assets,cap,eye,target,d,walking,typeof createImageBitmap==='function',live)
   if(next.size===desired.size&&[...next].every(k=>desired.has(k)&&!skipped.has(k)))return
   desired=next
   let changed=false
   for(const [k,abort] of jobs)if(!next.has(k))abort.abort()
   for(const [k,dispose] of live){
     if(!next.has(k)){dispose();live.delete(k);changed=true}
   }
   if(changed)draw(true)
   clearTimeout(timer);timer=0
   if(next.size&& !walking)timer=setTimeout(()=>{timer=0;pump()},145)
   else pump()
   report()
 }
}
