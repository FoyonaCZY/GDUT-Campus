const {chromium}=require('playwright-core')
const {pathToFileURL}=require('node:url')
const path=require('node:path')
const fs=require('node:fs')
const file=process.argv[2]||"校园地图.html"
let server
let base=file.startsWith('https://')?file:pathToFileURL(path.resolve(file)).href
async function serveSite(){
 const http=require('node:http')
 const bind=path.resolve('site')
 server=http.createServer((req,res)=>{
  const pathname=new URL(req.url,'http://127.0.0.1').pathname
  const s=path.resolve(bind,'.'+(pathname==='/'?'/index.html':pathname))
  if(!s.startsWith(bind+path.sep)||!fs.existsSync(s)||!fs.statSync(s).isFile()){res.writeHead(404);return res.end()}
  res.writeHead(200,{'Content-Type':s.endsWith('.js')?'application/javascript':s.endsWith('.html')?'text/html; charset=utf-8':'application/octet-stream'})
  fs.createReadStream(s).pipe(res)
 })
 await new Promise(r=>server.listen(0,'127.0.0.1',r))
 base='http://127.0.0.1:'+server.address().port+'/'
}
const errors=[]
const software=process.argv.includes('--software')
async function run(){
 if(file==='--serve')await serveSite()
 const ctx=await chromium.launchPersistentContext(path.resolve('.work/walk-profile'),{
  executablePath:process.env.CHROME_BIN||(process.platform==='win32'?'C:/Program Files/Google/Chrome/Application/chrome.exe':'/usr/bin/google-chrome'),headless:true,acceptDownloads:false,
  args:['--disable-background-networking','--no-first-run','--enable-webgl','--ignore-gpu-blocklist','--disable-sync','--disable-extensions','--enable-unsafe-swiftshader',...(software?['--use-angle=swiftshader','--disable-dev-shm-usage']:[])],
  viewport:software?{width:1000,height:650}:{width:1430,height:850},deviceScaleFactor:software?.625:1
 })
 try {
  const p=ctx.pages()[0]||await ctx.newPage()
  // Browser regression runs should never request a real pointer grab.
  await p.addInitScript(()=>{
     window.__pointerRequests=0
     Object.defineProperty(HTMLCanvasElement.prototype,'requestPointerLock',{
         configurable:true,value(){window.__pointerRequests++;return Promise.resolve()}
     })
  })
  p.setDefaultTimeout(software?150000:45000)
  p.on('pageerror',e=>{errors.push(e);console.error(e)})
  p.on('console',m=>{if(['error','warning'].includes(m.type()))console.log(m.type(),m.text().slice(0,480));if(m.type()==='error')errors.push(m.text().slice(0,300))})
  p.on('request',req=>{if(/^https?:/.test(req.url())&&new URL(req.url()).origin!==new URL(base).origin)throw new Error('unexpected network origin')})
  const response=await p.goto(base+(software?'#eco&fast&view=南门':'#fast&view=南门'),{waitUntil:'domcontentloaded'})
  if(base.startsWith('https://')) {
      const expected=JSON.parse(fs.readFileSync('.work/site-index.json','utf8')).entry
      if(!response?.ok()||await p.locator('script[src="./'+expected+'"]').count()!==1)throw Error('Public page does not match the release index')
      console.log('Verified hosted entry',expected,response.status())
  }
  let previousFrame=-1
  const shots={}
  const phase=i=>p.waitForFunction(i=>document.body.dataset.period===String(i),i,{timeout:135000})
  const shot=async key=>{
    // CPU-only runners exercise a real WebGL frame without the 16-pass still-image filter.
    if(software){
      await p.waitForFunction(frame=>Number(document.body.dataset.frame)>frame,previousFrame,{timeout:135000})
      previousFrame=Number(await p.locator('body').getAttribute('data-frame'))
    }else await p.waitForSelector('body[data-refined=true]',{timeout:90000})
    await p.waitForFunction(()=>document.body.dataset.streaming==='false',null,{timeout:135000})
    if(await p.locator('body').getAttribute('data-stream-errors')!=='0')throw Error('Scene streaming error: '+key)
    const bytes=await p.screenshot({path:'output/playwright/walk-'+key+'.png',timeout:135000})
    if(bytes.length<5000)throw Error('Empty render: '+key)
    if(key==='after'&&bytes.equals(shots.gate))throw Error('Walking did not move the view')
    if(key==='evening'&&bytes.equals(shots.after))throw Error('Light switch had no effect')
    shots[key]=bytes
    console.log('Rendered',key,bytes.length)
  }
  await p.waitForSelector('body[data-ready=true]',{timeout:190000})
  console.log((await p.locator('body').ariaSnapshot()).slice(0,620))
  await shot("menu")
  await p.getByRole("button",{name:"漫游",exact:true}).click()
  await p.waitForSelector('#walk-ui:not([hidden])')
  console.log((await p.locator('body').ariaSnapshot()).slice(0,300))
  await shot("gate")
  const mode=async name=>p.waitForFunction(name=>document.body.dataset.mode===name,name)
  await p.keyboard.press("v");await mode('follow')
  await shot('third')
  await p.keyboard.press("f");await mode('ride')
  const first=await p.locator('body').getAttribute('data-bicycle')
  await shot("bicycle")
  if(!software){
    await p.mouse.move(250,390)
    await p.mouse.down()
    await p.mouse.move(608,390,{steps:8})
    await p.mouse.up()
    await shot("bicycle-side")
    for(let j=0;j<7;j++)await p.keyboard.press('b')
    await p.waitForFunction(()=>document.body.dataset.bicycle.includes('2026'))
    await shot('suspension')
  }
  await p.keyboard.press("b")
  if(first===await p.locator('body').getAttribute('data-bicycle'))throw Error('Model selection')
  await p.keyboard.down("w");await p.waitForTimeout(790);await p.keyboard.up("w")
  await p.keyboard.down("s");await p.waitForTimeout(500);await p.keyboard.up("s")
  await p.keyboard.press("f");await mode('follow')
  await p.keyboard.press("v");await mode('walk')
  await p.keyboard.press("r")
  await p.keyboard.down("Shift")
  await p.keyboard.down("w")
  await p.waitForTimeout(1750)
  await p.keyboard.up("w");await p.keyboard.up("Shift")
  await p.waitForTimeout(700)
  await shot("after")
  await p.keyboard.press("t")
  await p.waitForTimeout(500)
  await phase(1)
  await shot("evening")
  await p.keyboard.press("m")
  await p.waitForSelector('#walk-ui[hidden]',{state:'attached'})
  await p.getByRole("button",{name:"图书馆",exact:true}).last().click()
  await p.keyboard.press("m")
  await p.waitForSelector('#walk-ui:not([hidden])')
  await shot("library")
  await p.keyboard.press("m")
  await p.waitForSelector('#walk-ui[hidden]',{state:'attached'})
  await shot("restored")
  if(process.argv.includes('--recent')||process.argv.includes('--survey')){
    await p.locator('#light').click()
    await phase(2)
    await shot('library-night-map')
    await p.keyboard.press('m')
    await p.waitForSelector('#walk-ui:not([hidden])')
    await shot('library-night')
    await p.keyboard.press('m')
    await p.waitForSelector('#walk-ui[hidden]',{state:'attached'})
    await p.locator('#light').click()
    await phase(0)
    for(const [name,key] of [['求是科技楼A座','qiushi'],['东二食堂','dining'],['东区商业中心','market'],['西四店门','terrace'],['东二餐厅','hall'],['商业中心二楼','market-upper'],
        ['图书馆侧梯','lib-side'],['东一弧廊','east-return'],['教三走廊','class-cut'],['东一栋外廊','res-cut'],
        ['文化活动中心','culture'],['教学六号楼','building6'],['勤奋广场','square'],['东一食堂','canteen1'],['团结湖','water']]){
      await p.locator('#query').fill(name)
      const result=p.locator('#results button').filter({hasText:name}).first()
      await result.click({timeout:software?120000:10000})
      await p.waitForTimeout(800)
      await shot(key)
      console.log('Photo target',name)
      if(['culture','qiushi','water','market','terrace','dining','hall','market-upper','lib-side','east-return','class-cut','res-cut'].includes(key)){
        await p.getByRole('button',{name:'漫游',exact:true}).click()
        await p.waitForSelector('#walk-ui:not([hidden])')
        await shot(key+'-walk')
        if(key==='water'){
          await p.keyboard.press('t')
          await p.waitForTimeout(520)
          await phase(1)
          await shot('water-dusk')
        }
        await p.keyboard.press('m')
        await p.waitForSelector('#walk-ui[hidden]',{state:'attached'})
      }
    }
  }
  if(process.argv.includes('--survey')){
    const rows=[['西三食堂','west-dining'],['西三宿舍','west-court'],['生活西区东门','west-gate'],
      ['教六天桥','junction'],['东一一楼入口','east-door'],['工大创谷','maker'],
      ['中轴白棚','canopy'],['教学楼中央庭院','north-yard'],['教六紫风铃花径','blossom'],
      ['体育馆北侧天桥','arena-bridge'],['湖西足球场','pitch'],['南门共享平台','palm-terrace'],
      ['西一沿街','shops'],['东一驿站','parcel'],['西七校园卡服务点','cardWest'],['东十校园卡服务点','cardEast'],
      ['西六打印店','print'],['阿里之门','shop6'],['西三 · 麦当劳','mc'],['排球场','volley'],
      ['东门','eastgate'],['西北门','nwgate'],['生活东区东门','residence-east'],
      ['生活东区西门','east-west'],['生活西区西门','west-west'],['生活西区北门','west-north'],
      ['篮球场','hoops'],['篮球场B区','hoops-b'],['湖西篮球场','hoops-lake'],
      ['西六下沉走道','arcade'],['可可零食','snacks'],['茶百道','chabaidao'],['CoCo鲜果','fruit'],
      ['西七图文与照相馆','seven'],['西七水果店','fresh'],['西三食堂东侧坡道','green'],
      ['西三内院楼梯','west-stair'],['西三食堂二号门','food2'],['西区教师宿舍沿街','bread'],['西四临街平台','mixue'],
      ['西区智能健身公园','workout'],['白棚采光井','well'],['创谷成果展','showcase'],
      ['创谷北入口','college'],['Aurora Coffee','coffee'],['融合中心','fusion-centre'],['教六玻璃栏杆','west-overlook']]
    for(const [name,key] of rows){
      await p.locator('#query').fill(name)
      await p.locator('#results button').filter({hasText:name}).first().click()
      await p.waitForTimeout(220)
      await shot(key+'-map')
      await p.keyboard.press('m')
      await p.waitForSelector('#walk-ui:not([hidden])')
      await p.waitForTimeout(320)
      await shot(key)
      await p.keyboard.press('t')
      await phase(2)
      await shot(key+'-night')
      await p.keyboard.press('t')
      await phase(0)
      await shot(key+'-day')
      await p.keyboard.press('t')
      await phase(1)
      await p.keyboard.press('m')
      await p.waitForSelector('#walk-ui[hidden]',{state:'attached'})
    }
  }
  const requests=await p.evaluate(()=>window.__pointerRequests)
  if(requests!==0)throw new Error('Unexpected pointer lock request while entering a walk')
  if(errors.length)throw new Error('JS errors: '+errors[0])
 }finally{await ctx.close();if(server)server.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
