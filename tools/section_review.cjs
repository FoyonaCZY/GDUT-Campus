// Read the actual geometry sent to UE's importer. No re-modelling, textures
// or in-browser placeholders. Positions retain the original float precision.
const fs=require('node:fs')
const path=require('node:path')
const zlib=require('node:zlib')
const {buildSync}=require('esbuild')
const ROOT=path.resolve(__dirname,'..')
const arg=(k,other)=>{const i=process.argv.indexOf(k);return i<0?other:process.argv[i+1]}
const art=path.resolve(arg('--art',path.join(ROOT,'Unreal/GDUTWalk/SourceArt')))
const dest=path.resolve(arg('--out',path.join(ROOT,'views/建筑剖面.html')))
const evidence=process.argv.includes('--evidence')
const read=name=>JSON.parse(fs.readFileSync(path.join(art,name),'utf8'))
const meta=read('placements.json'),manifest=read('materials.json')
if(meta.source_model!=='GDUT-UE.glb')throw Error('Build the native source kit first')
function library(file){
const fd=fs.openSync(path.join(art,file),'r')
function bytes(offset,size){
 const out=Buffer.alloc(size)
 if(fs.readSync(fd,out,0,size,offset)!==size)throw Error('Short asset read')
 return out
}
const size=bytes(12,4).readUInt32LE(0)
const doc=JSON.parse(bytes(20,size).toString())
function attr(k){
 const a=doc.accessors[k],v=doc.bufferViews[a.bufferView]
 const Type=({5123:Uint16Array,5125:Uint32Array,5126:Float32Array})[a.componentType]
 if(v.byteStride||!Type)throw Error('Expected a packed source view')
 const b=bytes(28+size+(v.byteOffset||0)+(a.byteOffset||0),a.count*(a.type==='VEC3'?3:1)*Type.BYTES_PER_ELEMENT)
 return new Type(b.buffer,b.byteOffset,b.length/Type.BYTES_PER_ELEMENT)
}
return {doc,attr,close:()=>fs.closeSync(fd)}
}
const main=library('Library.glb'),trim=library('Precinct.glb'),addition=read('precinct.json')
if(addition.sha256!==meta.sha256)throw Error('Different campus revisions')
const views=[]
function build(name,ref,alternate,description,objects,view,keep){
 const bins=[[],[]]
 let total=0
 for(const [id,xf,src=main] of objects){
   const {doc,attr}=src
   for(const p of doc.meshes[id].primitives){
     const plate=src===main&&manifest[p.material].title==='沿街清玻璃'
     const pos=attr(p.attributes.POSITION),idx=attr(p.indices),tri=[],vert=[]
     const seen=new Map()
     for(let i=0;i<idx.length;i+=3){
       if(keep&&!keep(pos,idx,i,xf))continue
       for(let j=0;j<3;j++){
         const a=idx[i+j]
         if(!seen.has(a)){
           seen.set(a,vert.length/3)
           vert.push(...xf(pos[3*a],pos[3*a+1],pos[3*a+2]))
         }
         tri.push(seen.get(a))
       }
     }
     if(!tri.length)continue
     total+=tri.length/3
     bins[Number(plate)].push([new Float32Array(vert),new Uint32Array(tri)])
   }
 }
 if(!total)throw Error('Missing geometry '+name)
 const chunks=[]
 for(const bin of bins){
   const vs=[],fs=[]
   let n=0
   for(const [v,t] of bin){
     vs.push(Buffer.from(v.buffer))
     for(let j=0;j<t.length;j++)t[j]+=n
     fs.push(Buffer.from(t.buffer));n+=v.length/3
   }
   chunks.push(Buffer.from(Uint32Array.of(n,fs.reduce((a,b)=>a+b.length/4,0)).buffer),...vs,...fs)
 }
 const data=zlib.deflateSync(Buffer.concat(chunks),{level:9}).toString('base64')
 views.push({name,ref,alternate,description,total,view,data})
 console.log(name,total,'triangles')
}
function room(name,ref,alt,tip,center){
 const objects=[]
 for(const layer of ['22','23','24']){
   let found
   for(const rec of meta.meshes){
     if(!rec.layer.startsWith(layer+' '))continue
     const row=rec.placements.find(r=>r[1].every((x,j)=>Math.abs(x-center[j])<.003))
     if(!row)continue
     const [sx,sy,sz]=row[3]
     found=[rec.id,(x,y,z)=>[-sx*x,sy*y,-sz*z]]
     break
   }
   if(!found)throw Error('No physical bay '+name+' '+layer)
   objects.push(found)
 }
 const dorm=ref==='res'
 build(name,ref,alt,tip,objects,dorm?{eye:[4.4,3.6,5.9],at:[0,1.62,-.61]}:
    {eye:[4.96,4.18,6.42],at:[0,2.08,-.81]})
}
room('宿舍窗墙','res','sill','东区 1 栋',[367.04927,9.78,-326.44])
room('教室窗墙','class',null,'教学三号楼',[333.20499,.029,28.87])
room('实验室窗墙','lab',null,'工学三号馆',[592.56589,4.12,286.57999])
const outer=(title,transform)=>meta.meshes.filter(m=>m.name.startsWith(title)).map(m=>{
 if(m.placements.length!==1)throw Error('Expected one structural assembly')
 const [a,b,c]=m.placements[0][1]
 return [m.id,(x,y,z)=>transform(x+a,y+b,z+c)]
})
// Use physical returns and paving. Background foliage and parked bikes are
// omitted here to keep the wall and suspended components visible in section.
function detail(names,xf){
 return names.map(name=>{
   const id=trim.doc.meshes.findIndex(m=>m.name===name)
   const record=addition.objects.find(o=>o.name===name)
   if(id<0||!record||record.poses.length!==1||record.poses[0].length!==3)throw Error('Expected one fixed part '+name)
   const [a,b,c]=record.poses[0]
   return [id,(x,h,y)=>xf(x+a,h+c,y+b),trim]
 })
}
const libraryAxis=(x,h,y)=>[142.395-y,h,x-219.5],eastAxis=(x,h,y)=>[x-210,h,y+530]
const lib='图书馆 · 校史馆 · 外廊与楼梯'
build('图书馆侧梯','sideStair','gateL','东立面 · 南侧梯段',
 outer(lib,(x,h,y)=>[161.77-y,h,x-267.91]),
 {eye:[19.8,8.5,11.21],at:[0,2.72,0]},(p,ix,i,tr)=>{
  for(let j=0;j<3;j++){
    const k=3*ix[i+j],[x,y,z]=tr(p[k],p[k+1],p[k+2])
    if(Math.abs(x)>4.263||y>6.79||z< -7.45||z>7.61)return false
  }
  return true
 })
build('图书馆外廊','corner','cliff','四面外廊 · 转角挑空',
 [...outer(lib,libraryAxis),...detail(['BookReturn','ReadingSoffit','ReadingFloor'],libraryAxis)],
 {eye:[-102,49,116],at:[0,17,0]})
build('东一弧廊','drum','eastone','东一食堂 · 南翼',
 [...outer('东一食堂 · 弧形南翼',eastAxis),...detail(['EastCurb','EastPaving','CopperLeader','DiningRoom','LandingRack'],eastAxis)],
 {eye:[61,21,52],at:[6,5,1]})
main.close();trim.close()
const runtime=buildSync({entryPoints:[path.join(ROOT,'source/section_view.js')],bundle:true,
 minify:true,legalComments:'inline',write:false}).outputFiles[0].text
const markup=fs.readFileSync(path.join(ROOT,'source/section_view.html'),'utf8')
const state=JSON.stringify({evidence,hash:meta.sha256.slice(0,12),views})
const notice=fs.readFileSync(path.join(ROOT,'node_modules/three/LICENSE'),'utf8').trim()
fs.mkdirSync(path.dirname(dest),{recursive:true})
fs.writeFileSync(dest,markup.replace('/*__CONTENT__*/',()=>('/*! '+notice+' */\nwindow.sectionData='+state+';\n'+runtime).replaceAll('</script','<\\/script')))
console.log('Standalone section review',fs.statSync(dest).size,'bytes')
