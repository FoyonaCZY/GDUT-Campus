import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {setTimeout as delay} from 'node:timers/promises'
import {Scene,Vector3} from 'three'
import {desiredLayers} from '../source/stream_policy.js'
import {createStream} from '../source/streaming.js'
import limits from '../source/web_limits.json' with {type:'json'}
const {manifest}=JSON.parse(readFileSync('.work/site-index.json'))
const catalog=JSON.parse(readFileSync('.work/browser/catalog.json'))
const MiB=1024**2

test('every packed near cell has aligned colours, positions and valid indices',()=>{
 let n=0
 for(const [key,row] of Object.entries(manifest)){
   if(row.kind!=='detail')continue
   const buf=readFileSync('.work/browser/'+key+'.bin')
   const count=buf.readUInt32LE(4),ic=buf.readUInt32LE(8)
   assert.equal(buf.subarray(0,4).toString(),'LOD1')
   assert.equal(buf.length,16+count*16+ic*4)
   assert.equal(ic,row.triangles*3)
   const pos=new Float32Array(buf.buffer,buf.byteOffset+16,count*3)
   const indices=new Uint32Array(buf.buffer,buf.byteOffset+16+count*16,ic)
   assert.ok(pos.every(Number.isFinite))
   assert.ok(indices.every(x=>x<count))
   n+=ic/3
 }
 assert.equal(n,catalog.nearTriangles)
 assert.equal(catalog.nearTriangles+catalog.baseTriangles,catalog.sourceTriangles)
})

test('each authored instance is preserved in a compact prototype table',()=>{
 const data=readFileSync('.work/browser/base.glb')
 const g=JSON.parse(data.subarray(20,20+data.readUInt32LE(12)))
 let n=0
 for(const o of g.nodes){
    if(o.mesh===undefined)continue
    const a=o.extras?.copies
    if(!a){n++;continue}
    assert.equal(a.length%7,0)
    assert.ok(a.every(Number.isFinite))
    for(let i=0;i<a.length;i+=7){
      assert.ok(Math.abs(a[i+3]**2+a[i+4]**2-1)<.00001)
      assert.ok(a[i+5]>0&&a[i+6]>0)
    }
    n+=a.length/7
 }
 assert.equal(n,catalog.instances)
 assert.ok(g.nodes.length<n/10)
})

test('walking across every cell respects hard bounds and keeps the local mesh',()=>{
 for(const budget of [limits.desktop,limits.eco]){
   let live=new Set()
   for(const [id,r] of Object.entries(manifest)){
     if(r.kind!=='detail')continue
     const eye={x:r.x+r.span/2,y:1.8,z:r.z+r.span/2}
     live=desiredLayers(manifest,budget,eye,eye,12,true,true,live)
     assert.ok(live.has(id))
     let bytes=0,faces=0,surfaces=0
     for(const key of live){
       const a=manifest[key]
       if(a.kind==='surface')surfaces+=a.gpu
       else{bytes+=a.size;faces+=a.triangles}
     }
     assert.ok(bytes<=budget.detailMiB*MiB&&faces<=budget.detailTriangles)
     assert.ok(surfaces<=budget.surfaceMiB*MiB)
     assert.equal(desiredLayers(manifest,budget,eye,eye,2040,false,true,live).size,0)
   }
 }
})

test('teleport cancels a stale request, frees GPU buffers and clears residency',async()=>{
 const f=Object.entries(manifest).filter(([,v])=>v.kind==='detail')
 const [a,b]=[f[0],f.at(-1)]
 const assets=Object.fromEntries([a,b])
 const point=([,r])=>new Vector3(r.x+24,1.75,r.z+24)
 let cancelled=false,disposed=false
 const provider={assets,load:async(key,signal)=>{
   if(key===a[0]){
      await new Promise((_,reject)=>signal.addEventListener('abort',()=>{cancelled=true;reject(new Error('stale'))},{once:true}))
   }
   return new Uint8Array(readFileSync('.work/browser/'+key+'.bin'))
 }}
 globalThis.document={body:{dataset:{}}}
 try{
   const scene=new Scene()
   const update=createStream({provider,scene,materials:[],eco:true,draw:()=>{}})
   update(point(a),point(a),12,true)
   update(point(b),point(b),12,true)
   await delay(25)
   assert.ok(cancelled)
   assert.equal(scene.children.length,1)
   assert.equal(document.body.dataset.streamErrors,'0')
   assert.equal(Number(document.body.dataset.resident),b[1].size)
   scene.children[0].geometry.addEventListener('dispose',()=>{disposed=true})
   update(point(b),point(a),2100,false)
   assert.ok(disposed)
   assert.equal(scene.children.length,0)
   assert.equal(document.body.dataset.resident,'0')
   assert.equal(document.body.dataset.streaming,'false')
 }finally{delete globalThis.document}
})
