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
 const opts=new URLSearchParams(location.hash.slice(1))
 const initial=['data',opts.has('sunset')?'evening':'day']
 const total=initial.reduce((n,id)=>n+assets[id].chunks.reduce((a,b)=>a+b.len,0),0)
 let loaded=0
 let previous=-1
 function update(n){
   loaded+=n
   const percent=Math.min(99,Math.floor(100*loaded/total))
   if(percent!==previous){
     meter.value=percent
     status.textContent='载入校园模型　'+percent+'%'
     previous=percent
   }
 }
 async function download(block,size,output,signal,progress){
   for(let trial=0;trial<3;trial++){
     const ctrl=new AbortController()
     const stop=()=>ctrl.abort()
     const clock=setTimeout(stop,120000)
     signal.addEventListener('abort',stop,{once:true})
     let read=0
     try{
       signal.throwIfAborted()
       const r=await fetch('./'+block.path,{cache:trial?'reload':'default',signal:ctrl.signal})
       if(!r.ok)throw Error('HTTP '+r.status)
       const stream=r.body.getReader(),bytes=new Uint8Array(block.len)
       while(true){
         const {value,done}=await stream.read()
         if(done)break
         bytes.set(value,read);read+=value.length
         if(progress)update(value.length)
       }
       if(read!==block.len)throw Error('Incomplete asset')
       const raw=block.compressed?new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()):bytes
       signal.throwIfAborted()
       if(raw.length!==size)throw Error('Wrong asset length')
       output.set(raw,block.start)
       return
     }catch(error){
       if(progress)update(-read)
       if(trial===2||signal.aborted)throw error
     }finally{
       clearTimeout(clock)
       signal.removeEventListener('abort',stop)
     }
     await new Promise(done=>setTimeout(done,trial?1200:375))
   }
 }
 async function load(id,signal=new AbortController().signal,progress=false){
   const item=assets[id]
   if(!item)throw Error('Unknown asset')
   const output=new Uint8Array(item.size)
   let cursor=0
   async function next(){
     while(cursor<item.chunks.length){
       const block=item.chunks[cursor++]
       const end=item.chunks[cursor]?.start??item.size
       await download(block,end-block.start,output,signal,progress)
     }
   }
   await Promise.all(Array.from({length:Math.min(item.chunks.length,4)},next))
   signal.throwIfAborted()
   if(window.crypto?.subtle){
     const digest=await crypto.subtle.digest('SHA-256',output)
     const hex=Array.from(new Uint8Array(digest),x=>x.toString(16).padStart(2,'0')).join('')
     if(hex!==item.digest)throw Error('Asset check failed: '+id)
   }
   return output
 }
 const byID=id=>document.getElementById(id)
 for(const id of ['walkdata','day','evening'])byID(id).load=()=>load(id)
 byID('data').stream={assets,load}
 await Promise.all(initial.map(async id=>{byID(id).bytes=await load(id,undefined,true)}))
 meter.value=100
 status.textContent='正在构建场景';
 __CAMPUS_CODE__
}catch(e){failure('校园模型载入失败');console.error(e)}
})()
