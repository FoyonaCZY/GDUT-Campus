const {chromium}=require('playwright-core')
const {pathToFileURL}=require('node:url')
const path=require('node:path')
const fs=require('node:fs')
const base=pathToFileURL(path.resolve('校园地图.html')).href
let args=process.argv.slice(2)
const errors=[]
async function run(){
 const ctx=await chromium.launchPersistentContext(path.resolve('.work/check-profile'),{
  executablePath:process.env.CHROME_BIN||(process.platform==='win32'?'C:/Program Files/Google/Chrome/Application/chrome.exe':'/usr/bin/google-chrome'),headless:true,acceptDownloads:false,
  args:['--disable-background-networking','--no-first-run','--enable-webgl','--ignore-gpu-blocklist','--disable-sync','--disable-extensions','--disable-dev-shm-usage','--enable-unsafe-swiftshader'],
  viewport:{width:+process.env.W||1440,height:+process.env.H||900},deviceScaleFactor:1
 })
 try{
  const p=ctx.pages()[0]||await ctx.newPage()
  p.on('pageerror',e=>{errors.push(e);console.error(e)})
  p.on('console',m=>{if(['error','warning'].includes(m.type()))console.log(m.type(),m.text().slice(0,360))})
  p.on("request",req=>{if(/^https?:/.test(req.url()))throw new Error('offline violation')})
  let i=0
  for(const arg of args){
   const [name,q]=arg.split('~')
   await p.goto(base+'#fast&'+(q||''),{waitUntil:'domcontentloaded'})
   if(i++>0)await p.reload({waitUntil:'domcontentloaded'})
   await p.waitForSelector('body[data-ready=true]',{timeout:40000})
   await p.waitForSelector('body[data-refined=true]',{timeout:45000})
   const snapshot=await p.locator('body').ariaSnapshot()
   console.log(name,snapshot.slice(0,180))
   await p.screenshot({path:(process.env.OUT||'output/playwright')+'/'+name+'.png',timeout:45000})
   if(name==='ui'){
    await p.getByRole('button',{name:'南门',exact:true}).last().click()
    await p.getByRole('searchbox').fill('东区3栋')
    await p.getByRole('searchbox').press('Enter')
    await p.waitForTimeout(400)
    await p.getByRole('button',{name:'俯视',exact:true}).click()
    await p.screenshot({path:'output/playwright/test-select.png'})
    await p.getByRole('button',{name:'返回全校'}).click()
    await p.getByRole('button',{name:'地名',exact:true}).click()
    await p.setViewportSize({width:412,height:860})
    await p.getByRole('button',{name:'返回全校'}).click()
    await p.screenshot({path:'output/playwright/narrow.png'})
   }
  }
  if(errors.length)throw new Error('JS errors')
 }finally{await ctx.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
