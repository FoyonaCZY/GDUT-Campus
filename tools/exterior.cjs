// Find exposed edges and round columns from the exact source triangles.
// All dimensions below are metres. Keep the native and browser attachments
// in the same world basis, regardless of how many objects an importer merges.
const fs=require('node:fs')
const gallery=require('./gallery.cjs')

function exteriorDetails(gl,records,material,read){
 const placed=[],blocks=new Set(),keys=new Set()
 function add(type,x,y,z,angle,scale=1,vertical=1){
   const key=[type,Math.round(100*x),Math.round(100*y),Math.round(100*z)].join('/')
   if(keys.has(key))return
   keys.add(key)
   placed.push([type,x*100,y*100,z*100,angle*180/Math.PI,scale,vertical])
 }
 for(const rec of records){
   if(!rec||!/^0[1-7]/.test(rec.layer)||rec.placements.length!==1)continue
   const [,[tx,tz,ty],q,s]=rec.placements[0]
   if(Math.abs(q[3])<.99999||s.some(v=>Math.abs(v-1)>.0001))continue
   const edges=new Map(),verticals=new Set(),posts=new Map()
   const before=placed.length
   const planarKey=(x,y)=>Math.round(500*x)+':'+Math.round(500*y)
   const point=(v,i)=>[v[i*3]+tx,v[i*3+2]+ty,v[i*3+1]+tz]
   const tag=([x,y,z])=>planarKey(x,y)+':'+Math.round(z*500)
   const edgeKey=(a,b)=>a<b?a+'/'+b:b+'/'+a
   for(const p of gl.meshes[rec.id].primitives){
     const mat=material[p.material].title
     gallery.bays(rec,mat,p,read,point,add)
     if(!['屋面板','立面与构件','柱廊饰面','浅石材挂板','清水混凝土','门廊细面砖','室外机百叶','混凝土人行砖','花岗岩铺地'].includes(mat))continue
     const v=read(p.attributes.POSITION),idx=read(p.indices)
     // Extract the actual front of each condenser, not the printed
     // appliance on the repeating dormitory wall texture.
     if(mat==='室外机百叶'){
       const n=p.attributes.NORMAL===undefined?null:read(p.attributes.NORMAL)
       for(let j=0;j+5<idx.length;j+=6){
         const ids=[...new Set(idx.slice(j,j+6))]
         if(ids.length!==4)continue
         const pts=ids.map(i=>point(v,i)),k=ids[0]*3
         const low=Math.min(...pts.map(p=>p[2])),high=Math.max(...pts.map(p=>p[2]))
         const bottom=pts.filter(p=>p[2]-low<.01)
         if(bottom.length!==2||high-low<.47||high-low>.84||low<.18)continue
         const [[x,y],[x1,y1]]=bottom
         const width=Math.hypot(x1-x,y1-y)
         if(width<.75||width>1.35)continue
         add('CondenserFace',(x+x1)*.5,(y+y1)*.5,low,n?Math.atan2(n[k],-n[k+2]):Math.atan2(y-y1,x-x1),width/.98,(high-low)/.652)
       }
       continue
     }
     for(let j=0;j<idx.length;j+=3){
       const pts=[point(v,idx[j]),point(v,idx[j+1]),point(v,idx[j+2])]
       const [a,b,c]=pts
       const lo=Math.min(a[2],b[2],c[2]),hi=Math.max(a[2],b[2],c[2])
       if(hi<2.65)continue
       if(hi-lo>.15){
         for(let k=0;k<3;k++){
           const u=pts[k],w=pts[(k+1)%3]
           if(Math.abs(u[2]-w[2])>.002)continue
           const d=Math.hypot(u[0]-w[0],u[1]-w[1])
           if(d>1.49&&hi-lo>=.192&&Math.abs(u[2]-hi)<.002)verticals.add(edgeKey(tag(u),tag(w)))
           if(hi-lo<2.52||d<.022||d>.8||u[2]!==hi)continue
           // A ring of short top edges and a vertical generator identify
           // cylindrical supports. Rectangular posts do not pass the fit.
           const zkey=Math.round(lo*1000)+':'+Math.round(hi*1000)
           if(!posts.has(zkey))posts.set(zkey,[])
           posts.get(zkey).push([u,w,lo])
         }
         continue
       }
       if(hi-lo>.002)continue
       const twice=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
       if(twice>=-.001)continue
       for(let k=0;k<3;k++){
         const u=pts[(k+1)%3],w=pts[k],d=Math.hypot(u[0]-w[0],u[1]-w[1])
         if(d<1.5)continue
         const key=edgeKey(tag(u),tag(w))
         // Cancel diagonal edges shared by adjacent top triangles.
         edges.set(key,edges.has(key)?null:{u,w,d,depth:-twice/d,roof:mat==='屋面板'})
       }
     }
   }
   for(const [key,e]of edges){
     if(!e)continue
     const {u,w,d,roof}=e
     if(!roof&&(!verticals.has(key)||e.depth<.82))continue
     if(d<2.05||d>210||e.depth<.22)continue
     const angle=Math.atan2(w[1]-u[1],w[0]-u[0]),n=Math.ceil(d/4.6)
     for(let j=0;j<n;j++){
       const t=(j+.5)/n
       add(roof?'RoofFold':'SlabDrip',u[0]+t*(w[0]-u[0]),u[1]+t*(w[1]-u[1]),u[2],angle,d/(n*3.6))
     }
   }
   for(const group of posts.values()){
     const nodes=new Map(),adj=new Map()
     for(const [p,q]of group){
       const a=tag(p),b=tag(q)
       nodes.set(a,p);nodes.set(b,q)
       for(const [u,w]of [[a,b],[b,a]]){
         if(!adj.has(u))adj.set(u,new Set())
         adj.get(u).add(w)
       }
     }
     const visited=new Set()
     for(const id of nodes.keys()){
       if(visited.has(id))continue
       const stack=[id],ring=[]
       while(stack.length){
         const next=stack.pop()
         if(visited.has(next))continue
         visited.add(next);ring.push(nodes.get(next))
         for(const v of adj.get(next))if(!visited.has(v))stack.push(v)
       }
       if(ring.length<8||ring.length>72||ring.some(p=>adj.get(tag(p)).size!==2))continue
       const avg=f=>ring.reduce((a,b)=>a+f(b),0)/ring.length
       const x=avg(p=>p[0]),y=avg(p=>p[1]),rad=p=>Math.hypot(p[0]-x,p[1]-y)
       const r=avg(rad)
       if(r<.145||r>1.4||ring.some(p=>Math.abs(rad(p)-r)>.002))continue
       add('PierReturn',x,y,ring[0][2],0,r/.35,Math.min(1.35,r/.35))
     }
   }
   if(placed.length>before)blocks.add(rec.id)
 }
 return {placed,blocks:[...blocks]}
}

const kinds=['RoofFold','SlabDrip','PierReturn','CondenserFace',...gallery.names]
function browserDetails(file='model/GDUT.glb'){
 const buf=fs.readFileSync(file),n=buf.readUInt32LE(12),gl=JSON.parse(buf.subarray(20,20+n).toString())
 const records=[]
 for(const group of gl.nodes){
   if(!group.children)continue
   for(const index of group.children){
     const node=gl.nodes[index]
     if(node.mesh===undefined)continue
     const id=node.mesh
     const row=records[id]??={id,name:gl.meshes[id].name,layer:group.name,placements:[]}
     row.placements.push([node.name,node.translation,node.rotation||[0,0,0,1],node.scale||[1,1,1]])
   }
 }
 function read(id){
   const a=gl.accessors[id],v=gl.bufferViews[a.bufferView],T=({5123:Uint16Array,5125:Uint32Array,5126:Float32Array})[a.componentType]
   return new T(buf.buffer,buf.byteOffset+28+n+(v.byteOffset||0)+(a.byteOffset||0),a.count*(a.type==='VEC3'?3:a.type==='VEC2'?2:1))
 }
 // Not all common-model normals are precomputed. Use the same face winding
 // for exterior appliance grilles in both exports.
 const {placed,blocks}=exteriorDetails(gl,records,gl.materials.map(m=>({title:m.name})),read)
 // Group like spans, then walk along and up the building. Delta encoding
 // avoids transmitting a full world transform for every repeated bay.
 const grid=placed.map(([name,x,y,z,yaw,s,h])=>[kinds.indexOf(name),Math.round(10*x),Math.round(10*y),
   Math.round(z*5),Math.round(yaw*100),Math.round(s*10000),Math.round(h*10000)])
 grid.sort((a,b)=>a[0]-b[0]||a[4]-b[4]||a[6]-b[6]||a[5]-b[5]||a[2]-b[2]||a[1]-b[1]||a[3]-b[3])
 const out=Buffer.alloc(placed.length*17)
 for(let i=0;i<placed.length;i++){
   const [id,x,y,z,yaw,s,h]=grid[i],o=i*17
   if(id<0||z<0||z>65535||s<=0||h<=0||s>65535||h>65535)throw Error('Invalid exterior attachment '+grid[i])
   out[o]=id
   out.writeInt32LE(x,o+1);out.writeInt32LE(y,o+5)
   out.writeUInt16LE(z,o+9);out.writeInt16LE(yaw,o+11)
   out.writeUInt16LE(s,o+13);out.writeUInt16LE(h,o+15)
 }
 require('../source/profile_codec.cjs').differences(out,false)
 console.log('Exterior profiles',blocks.length,'meshes',kinds.map(k=>[k,placed.filter(r=>r[0]===k).length]))
 return require('node:zlib').deflateSync(out,{level:9}).toString('base64')
}
module.exports={exteriorDetails,browserDetails}
