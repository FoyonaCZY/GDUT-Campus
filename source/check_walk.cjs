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
  const shot=async key=>{
    // CPU-only runners exercise a real WebGL frame without the 16-pass still-image filter.
    if(software){
      await p.waitForFunction(frame=>Number(document.body.dataset.frame)>frame,previousFrame,{timeout:135000})
      previousFrame=Number(await p.locator('body').getAttribute('data-frame'))
    }else await p.waitForSelector('body[data-refined=true]',{timeout:90000})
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
  await p.keyboard.down("Shift")
  await p.keyboard.down("w")
  await p.waitForTimeout(1750)
  await p.keyboard.up("w");await p.keyboard.up("Shift")
  await p.waitForTimeout(700)
  await shot("after")
  await p.keyboard.press("t")
  await p.waitForTimeout(500)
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
  if(process.argv.includes('--recent')){
    await p.locator('#light').click()
    for(const [name,key] of [['求是科技楼A座','qiushi'],['东二食堂','dining'],['文化活动中心','culture'],['教学六号楼','building6'],['勤奋广场','square'],['东一食堂','canteen1'],['团结湖','water']]){
      await p.locator('#query').fill(name)
      const result=p.locator('#results button').filter({hasText:name}).first()
      await result.click({timeout:software?120000:10000})
      await p.waitForTimeout(800)
      await shot(key)
      console.log('Photo target',name)
      if(key==='culture'||key==='qiushi'||key==='water'){
        await p.getByRole('button',{name:'漫游',exact:true}).click()
        await p.waitForSelector('#walk-ui:not([hidden])')
        await shot(key+'-walk')
        if(key==='water'){
          await p.keyboard.press('t')
          await p.waitForTimeout(520)
          await shot('water-dusk')
        }
        await p.keyboard.press('m')
        await p.waitForSelector('#walk-ui[hidden]',{state:'attached'})
      }
    }
  }
  if(errors.length)throw new Error("JS errors")
 }finally{await ctx.close();if(server)server.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
