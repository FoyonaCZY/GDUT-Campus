// Reproducible real WebGL run over loopback. This measures the browser,
// separately from the native game benchmarks. No developer protocol needed.
const {chromium}=require('playwright-core')
const {createServer}=require('node:http')
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const dir=path.resolve('site')
const origin=createServer((req,res)=>{
  const url=new URL(req.url,'http://localhost/')
  const file=path.resolve(dir,'.'+(url.pathname==='/'?'/index.html':url.pathname))
  if(!file.startsWith(dir+path.sep)||!fs.existsSync(file)||!fs.statSync(file).isFile()){
    res.writeHead(404);res.end();return
  }
  res.writeHead(200,{'Content-Type':file.endsWith('.js')?'application/javascript':file.endsWith('.html')?'text/html; charset=utf-8':'application/octet-stream','Content-Length':fs.statSync(file).size})
  fs.createReadStream(file).pipe(res)
})
const index=JSON.parse(fs.readFileSync('.work/site-index.json','utf8'))
const budgets=JSON.parse(fs.readFileSync('source/web_limits.json','utf8'))
const assetGroups=new Map()
for(const [key,asset] of Object.entries(index.manifest)){
 for(const block of asset.chunks)assetGroups.set(block.path,key)
}
const tag=(process.argv[2]||'reference').replaceAll(/[^a-zA-Z0-9_-]/g,'')
const software=process.argv.includes('--software')
async function run(){
 await new Promise(f=>origin.listen(0,'127.0.0.1',f))
 const root='http://127.0.0.1:'+origin.address().port+'/'
 const report={}
 const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||(process.platform==='win32'?'C:/Program Files/Google/Chrome/Application/chrome.exe':'/usr/bin/google-chrome'),headless:true,
  args:['--no-first-run','--ignore-gpu-blocklist','--disable-extensions','--enable-precise-memory-info','--enable-unsafe-swiftshader',...(software?['--use-angle=swiftshader']:[])]})
 try{
  for(const label of ['desktop','eco']){
   if(software && label==='desktop')continue
   const eco=label==='eco'
   const ctx=await browser.newContext({viewport:eco?{width:390,height:844}:{width:1430,height:850},hasTouch:eco,isMobile:eco,deviceScaleFactor:eco?1.25:1})
   const page=await ctx.newPage(),errors=[],seen=new Set()
   const result={};report[label]=result
   const cap=budgets[eco?'eco':'desktop']
   const groups=()=>new Set([...seen].map(f=>assetGroups.get(f)).filter(Boolean))
   const waitStable=async()=>{
     await page.waitForFunction(()=>document.body.dataset.ready==='true'&&
       document.body.dataset.streaming==='false'&&document.body.dataset.painting==='false'&&
       document.body.dataset.refined==='true'&&!(+document.body.dataset.groundLoading))
   }
   page.on('pageerror',e=>{console.warn(e.message);errors.push(e.message)})
   page.on('console',e=>{if(/warning|error/.test(e.type()))console.log(e.type(),e.text().slice(0,173))})
   page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,160))})
   page.on('request',req=>{if(req.url().startsWith(root))seen.add(new URL(req.url()).pathname.slice(1)||'index.html')})
   page.setDefaultTimeout(software?185000:85000)
   const measure=async kind=>{
     const numbers=await page.evaluate(()=>({
        ms:Math.round(performance.now()),
        jsHeap:performance.memory?.usedJSHeapSize||null,
        triangles:Number(document.body.dataset.triangles)||null,
        drawCalls:Number(document.body.dataset.calls)||null,
        resident:+document.body.dataset.resident,
        cells:+document.body.dataset.nearCells,nearTriangles:+document.body.dataset.nearTriangles,
        groundBytes:+document.body.dataset.groundBytes||0,walkingCells:+document.body.dataset.groundCells||0,
        hdBytes:+document.body.dataset.hdBytes,hdLayers:+document.body.dataset.surfaces,
        quality:document.body.dataset.quality,streamErrors:+document.body.dataset.streamErrors
     }))
     const bytes=[...seen].reduce((n,v)=>n+(fs.existsSync(path.join(dir,v))?fs.statSync(path.join(dir,v)).size:0),0)
     result[kind]={...numbers,bytes,requests:seen.size}
     console.log(tag,label,kind,JSON.stringify(result[kind]))
     assert.equal(numbers.streamErrors,0)
     assert.ok(numbers.groundBytes<=budgets.build.collisionMiB*1024**2&&numbers.walkingCells<=4)
     assert.ok(numbers.resident<=cap.detailMiB*1024**2)
     assert.ok(numbers.nearTriangles<=cap.detailTriangles)
     assert.ok(numbers.hdBytes<=cap.surfaceMiB*1024**2)
     if(eco)assert.ok(![...groups()].some(k=>k.startsWith('hd_')))
   }
   await page.goto(root+'#fast&view=南门',{waitUntil:'domcontentloaded'})
   await page.waitForSelector('body[data-ready=true]')
   await measure('first')
   await waitStable()
   await page.waitForTimeout(900)
   await measure('settled')
   assert.equal(result.settled.quality,eco?'eco':'hd')
   assert.ok(!groups().has('walkdata')&&!groups().has('evening'))
   assert.ok(result.settled.bytes<budgets.build.startupMiB*1024**2)
   assert.ok(result.settled.cells>0)
   assert.ok(![...groups()].some(k=>k.startsWith('walk_')))
   assert.ok(result.settled.triangles<(eco?1600000:2450000))
   await page.locator('#walk').click()
   await page.waitForSelector('body[data-walk=true]')
   await page.waitForTimeout(700)
   await waitStable()
   await measure('walk')
   assert.ok(groups().has('walkdata')&&!groups().has('evening'))
   if(!eco)assert.ok(result.walk.hdLayers>0)
   assert.ok(result.walk.groundBytes>0&&result.walk.walkingCells>0)
   console.log('walk mode active',label)
   if(!software){
     await page.keyboard.down('w')
     const sampling=await page.evaluate(()=>new Promise(done=>{
       const samples=[]
       let t=performance.now()
       function tick(now){
         const delta=now-t;t=now
         if(delta>1)samples.push(delta)
         if(samples.length<75)requestAnimationFrame(tick)
         else done(samples.slice(15).sort((a,b)=>a-b))
       }
       requestAnimationFrame(tick)
     }))
     await page.keyboard.up('w')
     result.movement={medianMs:+sampling[29].toFixed(2),p95Ms:+sampling[56].toFixed(2)}
     console.log('motion',label,result.movement)
   }
   if(!eco)await page.keyboard.press('t')
   else await page.locator('#walksun').tap()
   await page.waitForFunction(()=>document.getElementById('time').textContent==='傍晚')
   await page.waitForTimeout(650)
   await waitStable()
   await measure('sunset')
   assert.ok(groups().has('evening'))
   await page.keyboard.press('t')
   await page.waitForFunction(()=>document.body.dataset.period==='2')
   await waitStable()
   await measure('night')
   assert.equal(result.night.bytes,result.sunset.bytes)
   await page.keyboard.press('m')
   await page.waitForSelector('#walk-ui[hidden]',{state:'attached'})
   for(const name of ['西三食堂','团结湖','求是科技楼A座','南门']){
      await page.locator('#query').fill(name)
      await page.locator('#results button').filter({hasText:name}).first().click()
      await page.waitForTimeout(460)
      await waitStable()
      if(name==='西三食堂')await measure('west')
   }
   await measure('tour')
   await page.locator('#reset').click()
   await page.waitForTimeout(350)
   await waitStable()
   await measure('overview')
   assert.equal(result.overview.resident,0)
   assert.equal(result.overview.walkingCells,0)
   assert.ok(result.overview.triangles<(eco?1450000:2800000))
   assert.equal(result.overview.hdBytes,0)
   result.files=[...seen].sort()
   assert.deepEqual(errors,[])
   await ctx.close()
  }
 }finally{
   fs.writeFileSync('.work/performance-'+tag+'.json',JSON.stringify(report,null,2))
   await browser.close();origin.close()
 }
}
run().catch(e=>{origin.close();console.error(e);process.exitCode=1})
