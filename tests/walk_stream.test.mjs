import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {setTimeout as delay} from 'node:timers/promises'
import {Vector3} from 'three'
import {Ground} from '../source/walk.js'
import {collisionTree} from '../source/ground_stream.js'
const {manifest}=JSON.parse(readFileSync('.work/site-index.json'))
const budget=JSON.parse(readFileSync('.work/web-budget.json'))
function load(key){
 const meta=manifest[key]
 return new Uint8Array(Buffer.concat(meta.chunks.map(q=>{
    const b=readFileSync('site/'+q.path)
    return q.compressed?gunzipSync(b):b
 })))
}
const provider={assets:manifest,load:async key=>load(key)}
async function ground(p=provider){
 const g=new Ground(p)
 g.bvh=await collisionTree(load('walkdata'),manifest.walkdata.raw)
 return g
}
async function flush(g){
 while(g.jobs.size)await Promise.all([...g.jobs.values()].map(job=>job.ready))
 const memory=[...g.cells.keys()].reduce((v,key)=>v+manifest[key].raw,manifest.walkdata.raw)
 assert.ok(g.cells.size<=4&&memory<budget.limits.build.collisionMiB*1024**2)
}

test('all 20 starts have a walkable floor after lazy preparation',async()=>{
 const g=await ground()
 const starts=JSON.parse(readFileSync('data/startpoints.json'))
 assert.equal(Object.keys(starts).length,20)
 for(const [name,[x,z,y,heading]] of Object.entries(starts)){
   await g.prepare(x,z)
   assert.ok(g.ready(x,z))
   const h=g.floor(x,y,z,.8,.41)
   assert.ok(Math.abs(h-y)<.325,name+' height '+h)
   const foot=new Vector3(x,h,z)
   g.update(foot);await flush(g)
   const a=heading*Math.PI/180
   for(let j=0;j<20;j++)g.step(foot,.05*Math.sin(a),-.05*Math.cos(a))
   assert.ok(Math.hypot(foot.x-x,foot.z-z)>.63,name+' blocked at start')
 }
 g.clear()
 assert.equal(g.cells.size,0)
})

test('the corridor and stairs remain traversable across regions',async()=>{
 const g=await ground()
 const paths=[
   ['西区东门',-470.6,-406.5,.07,-90,111,.08],
   ['连廊',-581.35,-406.5,.07,0,95,.09],
   ['西三',-581.35,-502.,.07,90,49,.14],
   ['教六花径',168.21,-36.8,.19,0,34,.17],
   ['北院',220.55,11.65,3.35,0,119,.17],
   ['白棚东线',224.21,11.67,3.32,0,64,3.32],
   ['图书馆',281,142.395,.18,-90,48,5.56],
   ['馆内北梯',212.17,132.708,5.58,90,15,11.87],
   ['馆内折返',226.81,135.24,11.87,-90,15,16.66],
   ['广工通道',96,-185,.19,0,58,.061],
   ['体育馆连桥',-313.8,-175.59,5.46,0,91,6.4],
   ['篮球场A区',-221.5,26.4,.16,180.,102.,.164],
   ['篮球场B区',-334.5,5.65,.164,180.,102.,.165],
   ['湖西篮球场',-24.87,115.8,.16,180.,97.,.171],
   ['独立球场',16.4,97.6,.16,180,108,.175],
   ['排球场',-443.535,34.51,.146,180,57,.174],
   ['排球场横道',-461.86,61.473,.168,90.,51,.168],
   ['教学区东门',842,63.72,.07,-94.78,44,.066],
   ['生活东区东门',292.275,-528.153,.066,-133.0444,28,.066],
   ['东苑三横路',257.47,-503.02,.066,-90,106,.066],
   ['生活东区西门',-184.66,-406.5,.065,90,66,.066],
   ['生活西区西门',-1040.32,-406.5,.066,90,68,.066],
   ['生活西区北门',-581.39,-611.87,.066,180,56,.066],
   ['西北门',-529.,-202.02,.066,123.02,19,.066],
   ['西六沿街',-588.,-406.5,.07,-90,168,.066],
   ['长距离通行',95.8,59,.061,0,191,.08]
 ]
 for(const [title,x,z,y,heading,len,end] of paths){
   await g.prepare(x,z)
   const foot=new Vector3(x,g.floor(x,y,z,.8,.4),z),a=heading*Math.PI/180
   for(let i=0;i<len*20;i++){
     g.update(foot)
     if(g.jobs.size)await flush(g)
     g.step(foot,.05*Math.sin(a),-.05*Math.cos(a))
   }
   assert.ok(Math.hypot(foot.x-x,foot.z-z)>len-.52,title+' blocked at '+foot.toArray())
   assert.ok(Math.abs(foot.y-end)<.33,title+' wrong landing '+foot.toArray())
 }
 g.clear()
})

test('delayed adjacent geometry never permits a blind step across a seam',async()=>{
 let resume
 const wait=new Promise(f=>{resume=f})
 const g=await ground({...provider,load:async(k,signal)=>{
   if(k===g.key(95.8,-57.))await wait
   signal.throwIfAborted()
   return load(k)
 }})
 const foot=new Vector3(95.8,.06,-55.55)
 await g.prepare(foot.x,foot.z)
 g.update(foot)
 for(let i=0;i<29;i++)g.step(foot,0,-.05)
 assert.ok(foot.z>=-56.&&foot.y>-.1)
 resume()
 await flush(g)
 for(let i=0;i<43;i++)g.step(foot,0,-.05)
 assert.ok(foot.z< -57.74)
 g.clear()
 await delay(1)
 assert.equal(g.jobs.size,0)
})
