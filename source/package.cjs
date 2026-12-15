const fs=require("node:fs"),path=require('node:path')
const {buildSync}=require('esbuild')
let body=fs.readFileSync("source/view.html","utf8")
const code=buildSync({entryPoints:['source/view.js'],loader:{'.hlsl':'text'},define:{__CAMPUS_TRIM__:JSON.stringify(require('../tools/exterior.cjs').browserDetails())},nodePaths:[path.resolve('node_modules')],bundle:true,minify:true,write:false,legalComments:'inline'}).outputFiles[0].text
body=body.replace('__PLACES__',()=>fs.readFileSync('data/locations.json','utf8')).replace('__JS__',()=>code.replaceAll('</script','<\\/script')).replace('__BASE64__',()=>fs.readFileSync('model/GDUT.glb').toString('base64'))
body=body.replace('__DAY__',()=>fs.readFileSync('data/pbr/sky.hdr').toString('base64')).replace('__EVENING__',()=>fs.readFileSync('data/pbr/sunset.hdr').toString('base64'))
body=body.replace('__WALK__',()=>fs.readFileSync('data/Walking.bin.gz').toString('base64')).replace('__STARTS__',()=>fs.readFileSync('data/startpoints.json','utf8')).replace('__LAMPS__',()=>fs.readFileSync('data/lamps.json','utf8'))
fs.writeFileSync(process.argv[2]||'校园地图.html',body)
console.log('Packed',body.length)
