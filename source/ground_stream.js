import * as T from 'three'
import {MeshBVH} from 'three-mesh-bvh'
import {distance} from './stream_policy.js'

export async function collisionTree(bytes,expected=0){
 const raw=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
 if(!raw.byteLength||raw.byteLength%36||(expected&&expected!==raw.byteLength))throw Error('步行数据长度异常')
 const data=new Int32Array(raw),pos=new Float32Array(data.length),n=data.length/3
 for(let j=0;j<3;j++)for(let i=0;i<n;i++)pos[i*3+j]=data[i+n*j]/1000
 const g=new T.BufferGeometry()
 g.setAttribute('position',new T.BufferAttribute(pos,3))
 return new MeshBVH(g,{maxLeafTris:12,maxDepth:36})
}

// The common tree contains every triangle within one metre of a grid seam,
// including large ground slabs. Never move into a cell until it is ready.
export class LocalGround {
 constructor(provider){
   this.provider=provider
   this.entries=provider?Object.entries(provider.assets).filter(([,a])=>a.kind==='ground'):[]
   this.cells=new Map()
   this.jobs=new Map()
   this.retry=new Map()
   this.bvh=null
   this.last=new T.Vector3(0,1e7,0)
 }
 report(){
   if(typeof document==='undefined')return
   const stats=document.body.dataset
   stats.groundLoading=String(this.jobs.size)
   stats.groundCells=String(this.cells.size)
   stats.groundBytes=String(this.provider&&this.bvh?[...this.cells.keys()].reduce(
     (v,k)=>v+this.provider.assets[k].raw,this.provider.assets.walkdata.raw):0)
 }
 key(x,z){
   return this.entries.find(([,m])=>x>=m.x&&x<m.x+m.span&&z>=m.z&&z<m.z+m.span)?.[0]
 }
 ready(x,z){
   const k=this.key(x,z)
   return Boolean(this.bvh&&(!k||this.cells.has(k)))
 }
 async init(){
   if(this.bvh)return
   const node=document.getElementById('walkdata')
   const b=node.load?await node.load():node.bytes?node.bytes:Uint8Array.fromBase64?Uint8Array.fromBase64(node.textContent):Uint8Array.from(atob(node.textContent),a=>a.charCodeAt(0))
   this.bvh=await collisionTree(b,this.provider?.assets.walkdata.raw)
   if(!node.load)node.remove()
   node.bytes=null;node.textContent=''
   this.report()
 }
 async fetch(k){
   if(!k||this.cells.has(k))return
   const prior=this.jobs.get(k)
   if(prior)return prior.ready
   const ctrl=new AbortController()
   const job={ctrl}
   this.jobs.set(k,job)
   this.report()
   job.ready=(async()=>{
     const raw=await this.provider.load(k,ctrl.signal)
     ctrl.signal.throwIfAborted()
     const tree=await collisionTree(raw,this.provider.assets[k].raw)
     if(ctrl.signal.aborted){tree.geometry.dispose();ctrl.signal.throwIfAborted()}
     this.cells.set(k,tree)
     this.retry.delete(k)
   })().finally(()=>{
     if(this.jobs.get(k)===job)this.jobs.delete(k)
     this.report()
   })
   return job.ready
 }
 retain(keys){
   for(const [k,job] of this.jobs){
     if(keys.has(k))continue
     this.jobs.delete(k);job.ctrl.abort()
   }
   for(const [k,bvh] of this.cells){
     if(keys.has(k))continue
     this.cells.delete(k);bvh.geometry.dispose()
   }
   this.report()
 }
 async prepare(x,z){
   if(!this.provider)return
   const k=this.key(x,z)
   this.retain(new Set(k?[k]:[]))
   this.last.y=1e7
   await this.fetch(k)
 }
 update(point){
   if(!this.provider)return
   const now=performance.now()
   if(this.last.distanceToSquared(point)<3.1**2&&!this.retry.size)return
   if(this.last.distanceToSquared(point)<3.1**2&&now-this.lastTry<2000)return
   this.last.copy(point);this.lastTry=now
   const keys=new Set(this.entries.filter(([,r])=>distance(point,r)<32).map(([k])=>k))
   this.retain(keys)
   for(const k of keys){
     if(this.cells.has(k)||this.jobs.has(k)||now<(this.retry.get(k)||0))continue
     this.fetch(k).catch(e=>{
       if(e.name==='AbortError')return
       this.retry.set(k,performance.now()+3000)
       console.warn('相邻路段正在重试',k)
     })
   }
   for(const k of this.retry.keys())if(!keys.has(k))this.retry.delete(k)
 }
 clear(){
   this.retain(new Set())
   if(this.bvh)this.bvh.geometry.dispose()
   this.bvh=null
   this.retry.clear();this.last.y=1e7
   this.report()
 }
 raycast(ray,depth){
   const k=this.key(ray.origin.x,ray.origin.z)
   if(k&&!this.cells.has(k))return null
   const a=this.bvh.raycastFirst(ray,T.DoubleSide,0,depth)
   const b=this.cells.get(k)?.raycastFirst(ray,T.DoubleSide,0,depth)
   return b&&(!a||b.distance<a.distance)?b:a
 }
 touch(x,z,query){
   this.bvh.shapecast(query)
   this.cells.get(this.key(x,z))?.shapecast(query)
 }
}
