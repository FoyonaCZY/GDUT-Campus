import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {setTimeout as delay} from 'node:timers/promises'
import {Vector3} from 'three'
import exterior from '../tools/exterior.cjs'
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
   ['西区东门棚下',-494.5,-408.22,.061,90,13,.061],
   ['西区东门宽道',-481.5,-405.3,.061,-90,13,.061],
   ['西区东门',-470.6,-406.5,.07,-90,111,.08],
   ['东一门廊进门',208.48,-508.73,.147,0,19,.613],
   ['东一门廊回程',208.48,-527.73,.613,180,19,.146],
   ['东一弧廊左侧',227.214,-506.88,.061,0,8,1.543],
   ['东一弧廊右侧',230.881,-506.88,.061,0,8,1.543],
   ['东一弧廊平台',228.982,-506.88,.061,0,8,1.543],
   ['东一弧廊下行',228.982,-514.88,1.543,180,8,.061],
   ['教三外廊',332.481,30.896,.146,-90,5.7,.146],
   ['东二入口至取餐台',-29.69,-345.54,.146,-90,20,.622],
   ['东二穿过餐厅出门',-49.14,-345.54,.622,90,20,.146],
   ['东二餐厅横向通道',-47.8,-352.34,.622,180,13,.622],
   ['西四平台',-981.41,-396.36,.146,90.,31,1.239],
   ['西四石球入口',-922.42,-397.639,.16,-90,15,1.239],
   ['西四转角坡道',-920.8,-390.853,.146,-90.,12,1.204],
   ['三饭绿棚坡道',-495.193,-389.217,.146,-178.298,51,5.322],
   ['三饭绿棚下行',-496.416,-339.011,5.322,1.702,49,.23],
   ['创新科技楼桥下东行',270.,-148.4,.061,90.,184,.061],
   ['创新科技楼桥下西行',454.,-151.431,.061,-90.,183,.061],
   ['创新科技楼中庭',357.837,-158.9,.155,0.,27,.157],
   ['三饭上层环廊',-495.84,-338.837,5.322,180.,16,5.322],
   ['三饭东侧步道',-489.07,-383.81,.17,-173.28,37,.094],
   ['三饭实拍北段',-490.974,-380.156,.153,176.643,23,.153],
   ['三饭实拍弯道',-489.6561,-356.794,.153,-171.683,14,.153],
   ['三饭实拍转角',-491.775,-342.297,.153,179.118,12,.153],
   ['西六全程西行',-607.25,-394.524,.779,-90,33,.648],
   ['西六下行',-607.25,-394.524,.779,-90,9,-.774],
   ['西六下行反向',-638.271,-394.524,.648,90,11,-.774],
   ['西六返程',-616.25,-394.524,-.774,90,9,.779],
   ['西六外侧',-607.5,-398.19,.648,-90,42,.648],
   ['连廊',-581.35,-406.5,.07,0,95,.09],
   ['西三',-581.35,-502.,.07,90,49,.14],
   ['教六花径',168.21,-36.8,.19,0,34,.17],
   ['北院',220.55,-12.35,3.35,0,95,3.32],
   ['白棚西线',214.297,11.67,3.32,0,64,3.32],
   ['白棚东线',224.21,11.67,3.32,0,64,3.32],
   ['南门中央梯',410.026,599.143,.19,0,29.9,5.55],
   ['南门东侧上行',433.29,599.28,.19,0,29.8,5.55],
   ['南门东侧下行',433.29,569.48,5.55,180,29.8,.19],
   ['图书馆',281,142.395,.18,-90,48,5.56],
   ['图书馆北侧下行',258.792,121.89,5.55,90,18,.18],
   ['图书馆南侧上行',276.813,162.96,.18,-90,18,5.55],
   ['图书馆中央梯下通行',263.04,133.925,.17,180,17,.18],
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
   ['西北门',-511.42,-214.23,.066,170.15,20,.066],
   ['环教西路',-508.52,-193.88,.066,180,116,.066],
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

test('One continuous walk from the southern stair past Fusion and Aurora to the north road',async()=>{
 const route=[
    [238,32.275,0.177],[240.34,32.275,0.18],[246.18,32.275,1.754],[246.18,35.081,1.754],
    [239.2,35.081,3.32],[237,34.92,3.32],[237,21.349,3.32],[236.851,12.93,3.32],
    [236.5,5,3.32],[235.88,5.89,3.32],[227.37,5.84,3.32],[224.26,3.71,3.32],
    [224.21,-19.04,3.32],[228.764,-19.04,3.32],[231.391,-21.36,3.32],[231.491,-32.255,3.32],
    [236.818,-32.255,3.32],[236.822,-38.383,3.32],[236.41,-57.1,3.32],[236.41,-64.8,3.32],
    [236.41,-76.48,3.32],[226.4,-77.158,3.32],[212.5,-77.16,3.32],[202.13,-77.16,3.32],
    [201.74,-84.78,3.32],[201.91,-98.43,3.32],[201.91,-110.087,3.32],[202.31,-116.03,3.32],
    [216,-116.08,3.32],[217,-129.41,3.32],[214.632,-134.21,3.32],[214.62,-137.85,3.32],
    [219.3,-141.25,3.32]]
 const g=await ground()
 const [x0,z0,h0]=route[0]
 await g.prepare(x0,z0)
 const foot=new Vector3(x0,g.floor(x0,h0,z0,.6,.4),z0)
 for(const [i,[x,z,h]] of route.entries()){
   if(!i)continue
   const dx=x-foot.x,dz=z-foot.z,n=Math.ceil(Math.hypot(dx,dz)/.046)
   for(let j=0;j<n;j++){
     g.update(foot)
     if(g.jobs.size)await flush(g)
     g.step(foot,dx/n,dz/n)
     if(i>4)assert.ok(foot.y>=3.23&&foot.y<3.46,'Left the shared level at '+foot.toArray())
   }
   assert.ok(Math.hypot(foot.x-x,foot.z-z)<.21,'Blocked at '+foot.toArray()+' approaching '+x+','+z)
   assert.ok(Math.abs(foot.y-h)<.12,'Unexpected landing '+foot.toArray())
 }
 g.clear()
})

test('West 3 is connected from the yellow line to the top gallery and back',async()=>{
 const g=await ground()
 await g.prepare(-568.54,-505.83)
 const foot=new Vector3(-568.54,g.floor(-568.54,.192,-505.83,.8,.4),-505.83)
 async function walkTo(x,z,h){
   const dx=x-foot.x,dz=z-foot.z
   const n=Math.ceil(Math.hypot(dx,dz)/.05)
   for(let i=0;i<n;i++){
     g.update(foot)
     if(g.jobs.size)await flush(g)
     g.step(foot,dx/n,dz/n)
   }
   assert.ok(Math.hypot(foot.x-x,foot.z-z)<.11,'Blocked at '+foot.toArray()+' approaching '+x+','+z)
   assert.ok(Math.abs(foot.y-h)<.08,'Unexpected step height '+foot.y+' at '+x+','+z)
 }
 await walkTo(-568.54,-526.686,.192)
 await walkTo(-565.11,-526.686,.192)
 const route=[[-565.11,-526.686,.192]]
 for(let i=0;i<6;i++){
   const lo=i===0 ? .192 : i*3.26+.069,hi=(i+1)*3.26+.069,mid=(lo+hi)/2
   route.push([-560.4,-526.686,mid],[-560.4,-529.296,mid],[-565.11,-529.296,hi])
   if(i!==5)route.push([-565.11,-526.686,hi])
 }
 for(const p of route.slice(1))await walkTo(...p)
 // A real return journey catches one-sided risers and walls across the landing.
 for(const p of route.slice(0,-1).reverse())await walkTo(...p)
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
test('West 6 terrace joins the top tread and allows retreat from the tree',async()=>{
 const g=await ground()
 await g.prepare(-602,-400)
 for(const x of [-600,-602,-604,-610,-618,-645]){
   for(let j=0;j<24;j++){
     const z=-399.46-j*.001
     assert.ok(Math.abs(g.floor(x,.648,z)-.648)<.012)
     const p=new Vector3(x,.648,-398.97+j*.001)
     const step=[.015,.041,.072][j%3]
     for(let k=0;k<1.75/step;k++)g.step(p,0,-step)
     if(x===-602){
       assert.ok(p.z> -400.5&&p.z< -399.95)
       for(let k=0;k<25;k++)g.step(p,-.062,0)
     }else assert.ok(p.z< -400.54,x+' '+p.z)
     for(let k=0;k<2/step;k++)g.step(p,0,step)
     assert.ok(p.z> -399.4&&p.y>.63,x+' '+p.toArray())
   }
 }
 for(const [x,sign] of [[-659.46,-1],[-598.136,1]])
   for(let i=0;i<=23;i++)assert.ok(g.floor(x+i*.001*sign,.648,-397)>.63)
 g.clear()
})

test('Roof perimeter omits internal diagonals, ground and thin slivers',()=>{
 const records=[{id:0,layer:'01 校园地标',placements:[['roof',[12,0,34],[0,0,0,1],[1,1,1]]]}]
 const gl={meshes:[{primitives:[{attributes:{POSITION:0},indices:1,material:0}]}]}
 function sample(z,width){
   const attrs=[[0,z,0,4,z,0,4,z,width,0,z,width],[2,1,0,3,2,0]]
   return exterior.exteriorDetails(gl,records,[{title:'屋面板'}],i=>attrs[i]).placed
 }
 const items=sample(11,4)
 assert.equal(items.length,4)
 assert.deepEqual(items.map(a=>a.slice(1,4)).sort(),[[1200,3600,1100],[1400,3400,1100],[1400,3800,1100],[1600,3600,1100]])
 assert.equal(sample(.1,4).length,0)
 assert.equal(sample(11,.15).length,0)
})

test('Both market flights, the shared landing and the upper gallery form one continuous route',async()=>{
 const g=await ground()
 try{
  await g.prepare(124.605,-511.23)
  const foot=new Vector3(124.605,.15,-511.23)
  // Follow the return of the projecting centre. The two wing rails are
  // set back 69 cm, so a straight chord would shave their corner posts.
  const route=[[124.605,-519.989,2.33],[122.155,-519.989,2.33],
              [122.155,-514.614,4.5],[127.03,-514.614,4.5],
              [127.03,-515.371,4.5],[129.24,-515.371,4.5]]
  const other=route.slice(3).map(([x,z,y])=>[2*123.38-x,z,y])
  const trip=[...route,...route.slice(2,-1).reverse(),...other,...other.slice(0,-1).reverse(),
              ...route.slice(0,3).reverse(),[124.605,-511.23,.15]]
  for(const [x,z,y] of trip){
    const dx=x-foot.x,dz=z-foot.z,n=Math.ceil(Math.hypot(dx,dz)/.044)
    for(let j=0;j<n;j++)g.step(foot,dx/n,dz/n)
    assert.ok(Math.hypot(foot.x-x,foot.z-z)<.104&&Math.abs(foot.y-y)<.105,
      'Market obstruction at '+foot.toArray()+' en route to '+[x,y,z])
  }
 }finally{g.clear()}
})

test('East 2 stair follows the wall to the right in both lanes and directions',async()=>{
 const g=await ground()
 const point=(s,w)=>new Vector3(-66.775+(39.2+w)*Math.cos(-.077-s/39.2),0,
    -349.337+(39.2+w)*Math.sin(-.077-s/39.2))
 try{
   await g.prepare(-26,-351)
   for(const w of [-1.42,-.84,.84,1.42]){
     const p=point(-1.2,w)
     p.y=g.floor(p.x,.156,p.z)
     for(const sign of [1,-1]){
       let prev=point(sign>0?-1.2:14.8,w)
       for(let j=1;j<=400;j++){
         const q=point(sign===1?-1.2+j*.04:14.8-j*.04,w)
         g.update(p);await flush(g)
         g.step(p,q.x-prev.x,q.z-prev.z)
         assert.ok(Math.hypot(p.x-q.x,p.z-q.z)<.02,'stuck at '+p.toArray())
         prev=q
       }
       assert.ok(Math.abs(p.y-(sign>0?5.29:.149))<.02)
     }
   }
   const p=point(14.58,1.15);p.y=5.29
   const delta=point(14.58,-.04).sub(point(14.58,0))
   for(let j=0;j<185;j++){g.update(p);await flush(g);g.step(p,delta.x,delta.z)}
   assert.ok(p.distanceTo(point(14.58,-6.25).setY(5.29))<.02)
 }finally{g.clear()}
})

test('Dining entrances and radial stair underpass',async()=>{
 const g=await ground()
 try{
   for(const [x,z,h,dx,dz,n,endHeight] of [
     [-32.60,-360.002,.15,.041,-.0128,200,.15],
     [-26,-345.54,.155,-.04,0,260,.622],
     [-938.86,-397.64,1.24,0,.04,124,1.697]
   ]){
     await g.prepare(x,z)
     const p=new Vector3(x,g.floor(x,h,z,.4,.32),z)
     for(let j=0;j<n;j++){g.update(p);await flush(g);g.step(p,dx,dz)}
     assert.ok(p.distanceTo(new Vector3(x+n*dx,endHeight,z+n*dz))<.08,p.toArray().join())
     for(let j=0;j<n;j++){g.update(p);await flush(g);g.step(p,-dx,-dz)}
     assert.ok(p.distanceTo(new Vector3(x,h,z))<.08,p.toArray().join())
   }
 }finally{g.clear()}
})
