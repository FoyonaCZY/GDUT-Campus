(async()=>{
const assets=__MAP_MANIFEST__
const status=document.getElementById('message')
const meter=document.getElementById('meter')
const retry=document.getElementById('tryagain')
retry.onclick=()=>location.reload()
function failure(text){
  status.textContent=text
  retry.hidden=false
}
try{
 if(!window.DecompressionStream)return failure('需要支持解压缩的新版浏览器')
 const test=document.createElement('canvas').getContext('webgl2')
 if(!test)return failure('需要启用 WebGL 2 图形加速')
 test.getExtension('WEBGL_lose_context')?.loseContext()
 const list=[]
 let total=0,loaded=0
 for(const [id,item] of Object.entries(assets)){
   const target=document.getElementById(id)
   target.bytes=new Uint8Array(item.size)
   for(const block of item.chunks){list.push({...block,target});total+=block.len}
 }
 const update=()=>{
   const percent=Math.min(99,Math.floor(100*loaded/total))
   meter.value=percent
   status.textContent='载入校园模型　'+percent+'%'
 }
 async function download(block){
    for(let trial=0;trial<3;trial++){
       let read=0
       try{
           const r=await fetch('./'+block.path,{cache:trial?'reload':'default',signal:AbortSignal.timeout(120000)})
           if(!r.ok)throw Error('HTTP '+r.status)
           const stream=r.body.getReader()
           const bytes=new Uint8Array(block.len)
           while(true){
              const {value,done}=await stream.read()
              if(done)break
              bytes.set(value,read);read+=value.length;loaded+=value.length
              update()
           }
           if(read!==block.len)throw Error('Incomplete asset')
           const raw=block.compressed?new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()):bytes
           block.target.bytes.set(raw,block.start)
           return
       }catch(err){
          loaded-=read
          if(trial===2)throw err
          await new Promise(r=>setTimeout(r,trial?1600:520))
       }
    }
 }
 async function worker(){while(list.length)await download(list.shift())}
 await Promise.all(Array.from({length:5},worker))
 if(window.crypto?.subtle){
   for(const [id,item]of Object.entries(assets)){
     const digest=await crypto.subtle.digest('SHA-256',document.getElementById(id).bytes)
     const hex=Array.from(new Uint8Array(digest),x=>x.toString(16).padStart(2,'0')).join('')
     if(hex!==item.digest)throw Error('Asset check failed: '+id)
   }
 }
 meter.value=100
 status.textContent='正在构建场景';
 __CAMPUS_CODE__
}catch(e){failure('校园模型载入失败');console.error(e)}
})()
