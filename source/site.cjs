// Public build: copy only the static runtime and content-addressed assets.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),zlib=require('node:zlib')
const {buildSync}=require('esbuild')
const {execFileSync}=require('node:child_process')
const python=process.env.PYTHON||'python'
execFileSync(python,['source/web_pack.py'],{stdio:'inherit'})
const out='site'
const sha=b=>crypto.createHash('sha256').update(b).digest('hex')
fs.mkdirSync(path.join(out,'assets'),{recursive:true})
function writeAsset(data,ext){
 const file='assets/'+sha(data).slice(0,24)+'.'+ext
 fs.writeFileSync(path.join(out,file),data)
 return file
}
const manifest={}
const web='.work/browser/'
const catalog=JSON.parse(fs.readFileSync(web+'catalog.json','utf8'))
const files={data:web+'base.glb',day:'data/pbr/sky.hdr',evening:'data/pbr/sunset.hdr'}
for(const key of Object.keys(catalog.assets))files[key]=web+key+'.bin'
for(const [key,file] of Object.entries(files)){
 const raw=fs.readFileSync(file)
 const {bytes,...meta}=catalog.assets[key]||{}
 const asset=manifest[key]={...meta,size:raw.length,chunks:[],digest:sha(raw)}
 let offset=0
 while(offset<raw.length){
  const input=raw.subarray(offset,Math.min(raw.length,offset+3*1024*1024))
  const gz=zlib.gzipSync(input,{level:6})
  const compress=gz.length<input.length*.965
  const chunk=compress?gz:input
  asset.chunks.push({path:writeAsset(chunk,'bin'),start:offset,compressed:compress,len:chunk.length})
  offset+=input.length
 }
}
const boot=fs.readFileSync('source/site-loader.js','utf8').replace('__MAP_MANIFEST__',JSON.stringify(manifest))
const bundle=buildSync({entryPoints:['source/view.js'],loader:{'.hlsl':'text'},define:{__BAY_SOLIDS__:JSON.stringify(fs.readFileSync('.work/browser/openings.bin').toString('base64')),__CAMPUS_TRIM__:JSON.stringify(require('../tools/exterior.cjs').browserDetails())},nodePaths:[path.resolve('node_modules')],bundle:true,minify:true,write:false,legalComments:'inline'}).outputFiles[0].text
// Keep all executable data in a same-origin, content-addressed script.
// No page-level inline script or CSP update is needed for future map revisions.
const dataFor=name=>JSON.stringify(JSON.parse(fs.readFileSync('data/'+name+'.json','utf8')))
const settings='const locations='+dataFor('locations')+',starts='+dataFor('startpoints')+',lamps='+dataFor('lamps')+';\n'
const runtime=settings+boot.replace('__CAMPUS_CODE__',()=>bundle)
const entry=writeAsset(Buffer.from(runtime),'js')
const icon=writeAsset(fs.readFileSync('source/campus.ico'),'ico')
const license=['Three','BVH'].map(s=>fs.readFileSync('preview/'+s+'-LICENSE.txt','utf8')).join('\n')+'\nExposed character mesh & skin derived from MakeHuman Community, CC0 https://github.com/makehumancommunity/makehuman/blob/master/LICENSE.ASSETS.md\nTextures & HDRIs from Poly Haven (CC0) https://polyhaven.com/license\nCampus reference: Guangdong University of Technology, January 2026 https://www.gdut.edu.cn/info/1715/23413.htm\nSite layout: Guangzhou planning notice 9930141 https://ghzyj.gz.gov.cn/attachment/7/7699/7699507/9930141.pdf\n'
fs.writeFileSync(path.join(out,'credits.txt'),license+'\n'+fs.readFileSync('data/NOTICE.md','utf8'))
let html=fs.readFileSync('source/view.html','utf8')
html=html.replace('<script>const locations=__PLACES__, starts=__STARTS__, lamps=__LAMPS__;</script>','')
if(/__PLACES__|__STARTS__|__LAMPS__/.test(html))throw new Error('Unexpected data script syntax')
const style='#load-wrap{width:min(310px,82vw)}#load-wrap header{font-size:23px;margin-bottom:7px}#load-wrap small{display:block;margin-bottom:26px}#load-wrap progress{display:block;height:6px;width:100%;appearance:none;border:none;accent-color:#195956;margin-bottom:15px}#load-wrap progress::-webkit-progress-bar{background:#d5dfdc;border-radius:8px}#load-wrap progress::-webkit-progress-value{background:#195956;border-radius:8px}#loading #message{font-weight:400;font-size:13px;color:#395556}#loading #message:before{display:none}#tryagain{margin-top:18px;background:#1f494a;color:white}'
html=html.replace('</head>','<link rel="icon" href="'+icon+'"><link rel="license" href="./credits.txt"><style>'+style+'</style></head>')
 .replace(/__BASE64__|__WALK__|__EVENING__|__DAY__/g,'')
 .replace('<span>正在载入校园模型</span>','<div id="load-wrap"><header>广东工业大学</header><small>大学城校区</small><progress id="meter" max="100" value="0"></progress><span id="message">正在载入校园模型</span><br><button id="tryagain" hidden>重新载入</button></div>')
 .replace('<script>__JS__</script>','<script defer src="./'+entry+'"></script>')
if(/<script(?:\s+[^>]*)?>\s*[^\s<]/i.test(html))throw new Error('Executable inline script in public page')
fs.writeFileSync(path.join(out,'index.html'),html)
fs.writeFileSync('.work/site-index.json',JSON.stringify({manifest,entry,icon},null,2))
execFileSync(python,['source/web_budget.py'],{stdio:'inherit'})
console.log('Release',sha(html).slice(0,12),Object.keys(manifest).length,'asset groups')
