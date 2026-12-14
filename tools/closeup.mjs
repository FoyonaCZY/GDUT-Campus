// Additive UE-only static library. Pivots and units match the original
// campus GLB. UV0 carries the roughness/metal pair for the detail material.
import * as T from 'three'
import fs from 'node:fs'
import {cycle,pose,rider,kit,disposeRig,bikes} from '../source/cycles.js'
const PI=Math.PI,{sin,cos}=Math,sides=[-1,1]
const TAU=2*PI,whitePaint=0xe6e6df
const black=0x202328,steel=0xadb7be,iron=0x52595d
const model={asset:{version:'2.0'},scene:0,scenes:[{nodes:[]}],nodes:[],meshes:[],
  materials:[{name:'CloseFinish',doubleSided:true,pbrMetallicRoughness:{metallicFactor:0,roughnessFactor:.55}}],
  bufferViews:[],accessors:[],buffers:[]}
let size=0
const chunks=[]
function append(bytes){
 chunks.push(bytes);size+=bytes.length
 if(size%4){const n=4-size%4;chunks.push(Buffer.alloc(n));size+=n}
}
function accessor(data,type,componentType,count,extra={}){
 const id=model.bufferViews.length
 model.bufferViews.push({buffer:0,byteOffset:size,byteLength:data.byteLength})
 append(Buffer.from(data.buffer,data.byteOffset,data.byteLength))
 model.accessors.push({bufferView:id,type,componentType,count,...extra})
 return id
}
let count=0
function save(name,group){
 const gs=group.children.map(o=>{o.updateMatrix();return o.geometry.applyMatrix4(o.matrix)})
 const n=gs.reduce((s,g)=>s+g.attributes.position.count,0)
 const positions=new Float32Array(n*3),normals=new Float32Array(n*3),uv=new Float32Array(n*2)
 const colors=new Uint8Array(n*4),indices=[]
 const bounds=new T.Box3(),p=new T.Vector3(),q=new T.Vector3()
 let v=0
 for(const g of gs){
   const a=g.attributes
   for(let i=0;i<g.index.count;i++)indices.push(v+g.index.getX(i))
   for(let i=0;i<a.position.count;i++,v++){
     p.set(a.position.getX(i),a.position.getZ(i),-a.position.getY(i))
     q.set(a.normal.getX(i),a.normal.getZ(i),-a.normal.getY(i)).normalize()
     if(!q.lengthSq())q.set(0,1,0)
     bounds.expandByPoint(p)
     p.toArray(positions,3*v);q.toArray(normals,3*v)
     for(let c=0;c<3;c++)colors[4*v+c]=Math.round(a.color.array[i*3+c]*255)
     colors[4*v+3]=255
     uv[2*v]=a.uv.getX(i);uv[2*v+1]=a.uv.getY(i)
   }
 }
 const attributes={POSITION:accessor(positions,'VEC3',5126,n,{min:bounds.min.toArray(),max:bounds.max.toArray()}),
   NORMAL:accessor(normals,'VEC3',5126,n),COLOR_0:accessor(colors,'VEC4',5121,n,{normalized:true}),
   TEXCOORD_0:accessor(uv,'VEC2',5126,n)}
 model.scenes[0].nodes.push(model.nodes.length)
 model.nodes.push({name,mesh:model.meshes.length})
 model.meshes.push({name,primitives:[{attributes,material:0,indices:accessor(Uint32Array.from(indices),'SCALAR',5125,indices.length)}]})
 count+=indices.length/3;disposeRig(group)
}

const person=rider(false)
for(const [id] of bikes.entries()){
 const b=cycle(id,true,true)
 pose(person,b,.48+1.73*id,.751*id,0,(id%5-2)*.037)
 const stand=kit(true)
 stand.rod([-.19,.071,.302],[-.332,.231,.018],.012,iron,.009)
 stand.rod([-.197,.067,.296],[-.224,.103,.223],.018,steel)
 stand.box([-.335,.232,.011],[.078,.044,.02],black,.008)
 stand.finish('stand')
 b.add(stand.parts.children[0])
 save('StreetCycle'+String(id).padStart(2,'0'),b)
}
disposeRig(person)
function make(name,draw){
 const k=kit(true)
 draw(k);k.finish(name);save(name,k.parts)
}
function bolt(k,x,y,z,r=.014){
 k.rod([x,y,z],[x,y,z+.003],r*1.4,steel)
 k.rod([x,y,z+.003],[x,y,z+.014],r,iron,r,6)
 k.rod([x,y,z+.014],[x,y,z+.021],r*.53,steel)
}
// The two luminaires keep their original emissive parts and clearance.
for(const tall of [true,false])make(tall?'StreetFlange':'PathFlange',k=>{
 const {box,rod}=k,r=tall?.206:.112
 const foot=tall?.496:.35
 box([0,0,.052],[foot,foot,.11],0x828580,.014)
 box([0,0,.118],[foot-.028,foot-.028,.028],iron,.009)
 for(const h of sides)for(const d of sides)bolt(k,h*foot*.405,d*foot*.405,.132,tall?.018:.012)
 const z=tall?.733:.36
 rod([0,0,.13],[0,0,z],r,0x68767a,r,36)
 for(const h of [.15,.196,z-.044,z]){
   rod([0,0,h],[0,0,h+.018],r+.008,iron,r+.008,36)
   rod([0,0,h+.018],[0,0,h+.021],r+.005,steel,r+.005,36)
 }
 const radius=tall?.101:.073
 const x=tall?.197:.083,h=tall?.454:.651
 box([x,0,h],[.033,radius*1.55,.31],iron,.015)
 box([x+.018,0,h],[.01,radius*1.39,.292],0x758186,.004)
 for(const side of sides){
   rod([x+.022,0,h+side*.118],[x+.027,0,h+side*.118],.009,steel,.009,6)
   box([x+.025,0,h+side*.118],[.007,.011,.002],black)
 }
 for(let i=0;i<5;i++)box([x+.024,0,h+.029-i*.014],[.003,radius,.005],black)
})
// Replacements preserve the footprint and the height of the old collision mesh.
make('StreetBench',k=>{
 const {box,tube,rod}=k
 for(const h of sides){
   const x=.721*h
   box([x,0,.018],[.19,.553,.036],iron,.011)
   for(const s of sides){
     bolt(k,x,s*.231,.036)
     tube([[x,.154*s,.034],[x,.177*s,.332],[x,.208*s,.423]],.044,iron)
   }
   box([x,0,.408],[.112,.557,.048],iron,.009)
   tube([[x,.227,.394],[x,.284,.564],[x,.33,.88]],.029,iron)
   tube([[x,-.149,.42],[x,-.175,.606],[x,-.122,.674],[x,.189,.675],[x,.311,.651]],.019,iron)
 }
 for(let j=0;j<8;j++){
   const back=j>=5,y=back?.314:.239-j*.12,z=back?.633+.117*(j-5):.459
   const wood=[0x996344,0xb17852,0xa97048,0x996546][j%4]
   box([0,y,z],[1.844,back?.056:.108,back?.102:.062],wood,.008)
   for(const h of sides){
     if(back)rod([.72*h,y-.029,z],[.72*h,y-.034,z],.009,steel,.008,8)
     else rod([.72*h,y,z+.031],[.72*h,y,z+.034],.009,steel,.008,8)
   }
   for(let i=0;i<23;i++){
     const f=.043*sin(i*26+j),mid=.682*sin(i*4.8-j),l=.041+.117*cos(i*5)**2
     const grain=i%3?0x825535:0xc2956b
     if(back)rod([mid-l,y-.028,z+f],[mid+l,y-.028,z+f+.002],.00087,grain,.00031,4)
     else rod([mid-l,y+f,z+.031],[mid+l,y+f+.001,z+.031],.00082,grain,.00042,4)
   }
 }
})
make('StreetBins',k=>{
 const {box,rod}=k
 for(const h of sides){
   const x=h*.275,c=h<0?0x356573:0x516c65
   box([x,0,.05],[.498,.468,.092],iron,.019)
   box([x,0,.45],[.485,.452,.74],c,.023)
   box([x,-.23,.443],[.421,.018,.658],black,.009)
   box([x,-.241,.444],[.41,.012,.647],c,.005)
   box([x,.09,.891],[.49,.29,.203],black,.014)
   for(const side of sides){
     box([x+.223*side,0,.899],[.048,.45,.21],iron,.008)
     for(const z of [.241,.636])box([x+.197*side,-.248,z],[.021,.023,.065],steel,.006)
   }
   box([x,0,1.017],[.526,.504,.057],0x838c88,.02)
   box([x,0,.817],[.499,.48,.041],steel,.008)
   box([x,-.243,.437],[.203,.01,.222],whitePaint,.005)
   for(let i=0;i<3;i++){
     const a=TAU*i/3,b=a+1.87
     rod([x+.08*sin(a),-.251,.442+.08*cos(a)],[x+.08*sin(b),-.251,.442+.08*cos(b)],.011,c)
   }
   for(let i=0;i<7;i++)box([x-.12+.04*i,-.253,.179],[.021,.012,.047],0x253233,.005)
   rod([x,-.247,.691],[x,-.261,.691],.012,steel)
 }
})
// Slotted iron inlets sit flush with the asphalt, never affect movement.
make('StreetGrate',k=>{
 const {box}=k
 box([0,0,.001],[.419,.723,.004],0x282d2b)
 for(const side of sides){
   box([.199*side,0,.003],[.022,.72,.007],iron,.003)
   box([0,.345*side,.003],[.4,.033,.007],iron,.003)
   for(const d of sides)k.rod([d*.161,.346*side,.006],[d*.161,.346*side,.009],.009,steel,.009,6)
 }
 for(const x of [-.111,0,.111])box([x,0,.004],[.014,.687,.006],0x595b58,.002)
 for(let j=-9;j<=9;j++)box([0,j*.035,.004],[.39,.018,.008],j%4?0x555957:0x605b52,.003)
})
let state=7313
function random(){state=state*16807%2147483647;return state/2147483647}
for(let kind=0;kind<4;kind++)make('LeafDrift'+kind,k=>{
 // Cupped fallen leaves, not an alpha card. Use warm dry and olive tones.
 const colors=[0x93713f,0x8a5429,0x9a7836,0x8c8142,0x72633a,0x675431,0x907138,0xa08436]
 for(let j=0;j<6+kind*2;j++){
   const u=(random()-.5)*.82,v=(random()-.5)*.6,a=random()*TAU
   const length=.068+random()*.083,width=length*(.16+random()*.13)
   const positions=[],ids=[]
   for(let n=0;n<7;n++){
     const f=n/6,t=sin(PI*f)
     for(let i=-1;i<=1;i++){
       const x=f*length,y=i*t*width+.006*t
       positions.push(u+x*cos(a)-y*sin(a),v+x*sin(a)+y*cos(a),.002+.003*(1-t)+.004*i*i*t+.005*f*f)
       const m=positions.length/3-1
       if(n&&i>-1)ids.push(m-4,m-1,m,m-4,m,m-3)
     }
   }
   const g=new T.BufferGeometry()
   g.setAttribute('position',new T.Float32BufferAttribute(positions,3))
   g.setAttribute('uv',new T.Float32BufferAttribute(new Float32Array(positions.length/3*2),2))
   g.setIndex(ids);g.computeVertexNormals()
   k.paint(g,colors[Math.floor(random()*8)])
   k.rod([u-.025*cos(a),v-.025*sin(a),.002],[u,v,.005],.00126,0x775637,.001,4)
 }
})
// Surveyed north counter of the West 4 terrace. Local X east, Y out,
 // Z measured from the landing. Small props follow the existing two counters.
make('WestFourFit',k=>{
 const {rod,box,tube,oval}=k
 for(let i=0;i<3;i++){
   const y=1.149-.331*i,z=-.457+.152*(i+1)
   box([-1.631,y+.177,z-.006],[8.6,.016,.016],steel,.006)
   for(let b=0;b<3;b++)box([-1.631,y+.127-b*.013,z+.003],[8.58,.006,.004],0x736d64)
   for(let j=0;j<13;j++)box([-5.61+j*.661,y+.19,z-.074],[.004,.004,.127],0x7c7161)
 }
 for(const side of sides){
   const x=side>0?1.883:-1.808
   // Stainless skirting, recessed fronts, counter seam and drawer pulls.
   box([x,-.253,.121],[1.563,.034,.084],steel,.004)
   box([x,-.187,.909],[1.641,.011,.012],steel)
   for(let j=0;j<3;j++){
     const a=x+(j-1)*.505
     box([a,-.259,.504],[.495,.016,.652],0x862822,.006)
     box([a,-.246,.504],[.466,.012,.614],0xaa3731,.006)
     tube([[a-.066,-.239,.763],[a-.065,-.217,.762],[a+.065,-.217,.762],[a+.066,-.239,.763]],.005,steel)
   }
   // Stacked paper cups, rolled rims, lids and a pump tray under the boards.
   for(let j=0;j<3;j++){
     const a=x-.544+.106*j
     const n=9+3*j
     rod([a,-.281,.937],[a,-.281,1.054+n*.007],.032,0xeae1d4,.047,24)
     for(let b=0;b<n;b++)rod([a,-.281,1.054+b*.007],[a,-.281,1.057+b*.007],.048,0xf8f1e8,.048,24)
     rod([a,-.281,1.057+n*.007],[a,-.281,1.058+n*.007],.042,0x867467,.042,20)
     rod([a,-.281,.977],[a,-.281,1.022],.041,0xbe2429,.042)
     oval([a,-.24,.998],[.013,.002,.014],whitePaint)
   }
   box([x+.351,-.769,.95],[.67,.207,.026],steel,.009)
   for(let j=0;j<5;j++){
     const a=x+.119+j*.113
     rod([a,-.76,.963],[a,-.76,1.189],.048,[0x8e411d,0xdaa252,0xbf662c,0x924824,0xd89b45][j],.048)
     rod([a,-.76,1.19],[a,-.76,1.222],.048,black,.023)
     rod([a,-.76,1.007],[a,-.76,1.135],.049,whitePaint)
     tube([[a,-.76,1.217],[a,-.76,1.274],[a,-.684,1.272],[a,-.68,1.263]],.007,black)
   }
   for(const z of [.246,1.851]){
     box([.897*side,.097,z],[.082,.031,.115],iron,.006)
     for(const dh of [-.029,.029])rod([.897*side,.112,z+dh],[.897*side,.119,z+dh],.007,steel,.007,6)
   }
 }
 for(let j=0;j<21;j++){
   const x=-2.658+j*.264
   box([x,.034,2.264],[.245,.953,.01],0xcfc5af,.002)
 }
 for(let j=0;j<6;j++){
   const x=-2.24+j*.89
   rod([x,.196,2.258],[x,.196,2.244],.069,iron)
   rod([x,.196,2.244],[x,.196,2.241],.057,0xfff7dc)
 }
})
model.buffers.push({byteLength:size})
const raw=Buffer.from(JSON.stringify(model))
const json=Buffer.alloc(Math.ceil(raw.length/4)*4,32)
raw.copy(json)
const words=(...a)=>Buffer.from(new Uint32Array(a).buffer)
const target='Unreal/GDUTWalk/SourceArt/Closeup.glb'
const file=Buffer.concat([words(0x46546c67,2,28+json.length+size,json.length,0x4e4f534a),json,words(size,0x004e4942),...chunks])
fs.writeFileSync(target,file)
console.log(target,model.meshes.length,'meshes',count,'triangles',file.length,'bytes')
