// Compare the actual WebGL output at a fixed camera before and after
// temporal refinement, excluding all HTML controls and labels.
const fs=require('node:fs'),path=require('node:path'),{createServer}=require('node:http')
const {chromium}=require('playwright-core')
const assert=require('node:assert/strict')
const dir=path.resolve(process.argv[2]||'site')
const name=(process.argv[3]||'check').replace(/[^a-zA-Z0-9_-]/g,'-')
const software=process.argv.includes('--software'),quick=process.argv.includes('--quick')
const output=path.resolve('.work','colour-'+name)
fs.mkdirSync(output,{recursive:true})
const server=createServer((req,res)=>{
 const key=new URL(req.url,'http://localhost').pathname
 const file=path.resolve(dir,key==='/'?'index.html':'.'+key)
 if(!file.startsWith(dir+path.sep)||!fs.existsSync(file)||!fs.statSync(file).isFile())return res.writeHead(404).end()
 const type=file.endsWith('.js')?'application/javascript':file.endsWith('.html')?'text/html; charset=utf-8':'application/octet-stream'
 res.writeHead(200,{'Content-Type':type,'Content-Length':fs.statSync(file).size})
 fs.createReadStream(file).pipe(res)
})
async function test(){
 await new Promise(ok=>server.listen(0,'127.0.0.1',ok))
 const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||(process.platform==='win32'?'C:/Program Files/Google/Chrome/Application/chrome.exe':'/usr/bin/google-chrome'),headless:true,
   args:['--no-first-run','--ignore-gpu-blocklist','--disable-extensions','--enable-unsafe-swiftshader',...(software?['--use-angle=swiftshader','--disable-dev-shm-usage']:[])]})
 const report={}
 try{
  const mobile=process.argv.includes('--mobile')
  const page=await browser.newPage({viewport:software?{width:512,height:288}:mobile?{width:390,height:844}:{width:1152,height:648},
     isMobile:mobile,hasTouch:mobile,deviceScaleFactor:mobile?1.5:1})
  page.on('pageerror',e=>console.error(e.message))
  page.on('console',e=>{if(e.type()==='error')console.error(e.text().slice(0,380))})
  page.setDefaultTimeout(software?420000:180000)
  const root='http://127.0.0.1:'+server.address().port+'/'
  await page.goto(root+'#fast&view=南门'+(mobile?'':'&hd'),{waitUntil:'domcontentloaded'})
  async function pair(label){
    await page.waitForFunction(()=>document.body.dataset.refined==='true'&&document.body.dataset.streaming!=='true'&&document.body.dataset.painting!=='true')
    const row=await page.evaluate(async()=>{
      const canvas=document.getElementById('view'),d=document.body.dataset
      const copy=document.createElement('canvas')
      copy.width=canvas.width;copy.height=canvas.height
      const ctx=copy.getContext('2d',{willReadFrequently:true})
      const read=()=>{
        ctx.drawImage(canvas,0,0)
        return {rgb:ctx.getImageData(0,0,copy.width,copy.height).data,png:copy.toDataURL('image/png').split(',')[1]}
      }
      const tick=()=>new Promise(done=>requestAnimationFrame(done))
      const frame=d.frame
      window.dispatchEvent(new Event('resize'))
      do{await tick()}while(d.frame===frame)
      const live=read()
      while(d.refined!=='true')await tick()
      const still=read(),a=live.rgb,b=still.rgb
      let left=0,right=0,gain=0,loss=0,err=0,positive=0,n=0
      const hist=new Uint32Array(257)
      const l=(v,j)=>v[j]*.2126+v[j+1]*.7152+v[j+2]*.0722
      for(let j=0;j<a.length;j+=4){
         const x=l(a,j),y=l(b,j),diff=y-x
         left+=x;right+=y;err+=Math.abs(diff)
         gain+=Math.max(0,diff);loss+=Math.max(0,-diff)
         if(diff>8)positive++
         hist[Math.round(Math.abs(diff))]++
         n++
      }
      let p=0,c=0
      while(c<n*.95)c+=hist[p++]
      const values={live:left/n,still:right/n,shift:(right-left)/n,absolute:err/n,gain:gain/n,loss:loss/n,brighterPercent:positive*100/n,p95:p-1}
      return {values:Object.fromEntries(Object.entries(values).map(([k,v])=>[k,+v.toFixed(3)])),live:live.png,still:still.png}
    })
    report[label]=row.values
    console.log(label,JSON.stringify(row.values))
    for(const suffix of ['live','still'])fs.writeFileSync(path.join(output,label+'-'+suffix+'.png'),Buffer.from(row[suffix],'base64'))
  }
  await page.waitForSelector('body[data-ready=true]')
  if(!quick){
    await pair('gate')
    await page.locator('#walk').click()
    await page.waitForSelector('body[data-walk=true]')
    await page.waitForTimeout(560);await pair('walk')
    await page.keyboard.press('t')
    await page.waitForFunction(()=>document.getElementById('time').textContent==='傍晚')
    await page.waitForTimeout(360);await pair('dusk')
    if(!process.argv.includes('--legacy')){
      await page.keyboard.press('t')
      await page.waitForFunction(()=>document.body.dataset.period==='2')
      await page.waitForTimeout(360);await pair('night')
      await page.keyboard.press('t')
      await page.waitForFunction(()=>document.body.dataset.period==='0')
    }
    await page.keyboard.press('m')
    await page.waitForSelector('#walk-ui[hidden]',{state:'attached'})
  }
  for(const [id,selector] of quick?[['campus','#reset']]:[['campus','#reset'],['library',null]]){
     if(selector)await page.locator(selector).click()
     else await page.getByRole('button',{name:'图书馆',exact:true}).last().click()
     await page.waitForTimeout(520)
     await pair(id)
  }
  if(!process.argv.includes('--legacy')){
     await page.locator('#light').click()
     await page.waitForFunction(()=>document.body.dataset.period==='1')
     if(!quick){
       await page.waitForTimeout(310);await pair('library-dusk')
       await page.locator('#reset').click()
     }
     await page.waitForTimeout(310);await pair('campus-dusk')
  }
  if(process.argv.includes('--assert')){
     for(const [label,r]of Object.entries(report)){
        assert.ok(Math.abs(r.shift)<1.2,label+' exposure shift')
        assert.ok(r.absolute<6.1,label+' large global change')
     }
  }
 }finally{
    fs.writeFileSync(path.join(output,'report.json'),JSON.stringify(report,null,2))
    await browser.close();server.close()
 }
}
test().catch(err=>{server.close();console.error(err);process.exitCode=1})
