// Additive UE-only static library. Pivots and units match the original
// campus GLB. UV0 carries the roughness/metal pair for the detail material.
import {exteriorMeshes} from '../source/building_profiles.js'
import * as T from 'three'
import fs from 'node:fs'
import {addFacades,sites} from './dining_forms.mjs'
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
// Sweep folded and radiused sections along a local axis, retaining the
// recessed rebates at the joints. The same die is shared by all the bays.
function section(k,path,length,c,origin,vertical=false){
 const profile=new T.Shape()
 for(const [i,p] of path.entries()){
   if(i===0)profile.moveTo(...p)
   else if(p.length===4)profile.quadraticCurveTo(...p)
   else profile.lineTo(...p)
 }
 profile.closePath()
 const g=new T.ExtrudeGeometry(profile,{depth:length,steps:1,bevelEnabled:false,curveSegments:5})
 if(!vertical)g.rotateY(PI/2).rotateX(PI/2)
 k.paint(g,c,origin)
}
for(const style of ['StudioBay','DormBay','CurtainBay'])make(style,k=>{
 const {box,rod}=k
 const trim=style==='CurtainBay'?0x435363:0x788486,gasket=0x333b41
 const vert=(x,z,h,w=.045)=>{
   const r=w*.5
   section(k,[[-r,.008],[r,.008],[r,.041],[r+.008,.041],[r+.008,.058],[r-.008,.058],
     [r-.008,.082],[r+.006,.082],[r+.006,.104,r-.003,.104],
     [-r+.003,.104],[-r-.006,.104,-r-.006,.082],[-r+.008,.082],[-r+.008,.058],
     [-r-.008,.058],[-r-.008,.041],[-r,.041]],h,trim,[x,0,z],true)
   for(const side of sides)rod([x+side*(r+.008),.034,z],[x+side*(r+.008),.034,z+h],.008,gasket,.008,6)
 }
 const rail=(x,z,w)=>{
   section(k,[[.006,-.024],[.042,-.024],[.048,-.017],[.065,-.017],[.07,-.022],
     [.091,-.022],[.098,-.022,.098,-.014],[.098,.011],[.098,.019,.089,.02],
     [.023,.025],[.023,.019],[.006,.019]],w,trim,[x-w/2,0,z])
   rod([x-w/2,.019,z-.025],[x+w/2,.019,z-.025],.007,gasket,.007,6)
 }
 const sill=(x,z,w)=>{
   // Sloped precast stool, rolled flashing and a recessed drip groove.
   section(k,[[0,-.033],[.183,-.033],[.19,-.021,.198,-.033],[.231,-.033],
     [.249,-.033,.249,-.018],[.249,.012],[.249,.025,.232,.026],[.013,.045],[0,.045]],
     w,0xbdbaab,[x-w/2,0,z])
   section(k,[[.037,.047],[.245,.03],[.254,.029,.254,.02],[.254,-.004],[.248,-.012],
     [.248,.021],[.037,.041]],w-.014,steel,[x-w/2+.007,0,z])
   for(const d of sides){
     box([x+d*(w*.5-.024),.133,z+.053],[.044,.226,.026],trim,.004)
     box([x+d*(w*.5-.172),.25,z+.011],[.046,.007,.012],gasket)
   }
 }

 if(style==='StudioBay'){
   for(let i=-2;i<=2;i++)vert(i*.86,1.006,2.68,i%2?.041:.061)
   for(const z of [1.01,1.89,2.791,3.697])rail(0,z,3.432)
   sill(0,.936,3.526)
   box([-1.686,.013,2.146],[.097,.081,3.816],0xb8b5a7)
 }else if(style==='DormBay'){
   for(const x of [-1.78,-.73])vert(x,.095,2.91)
   for(const z of [1.697,3.007])rail(-1.255,z,1.064)
   for(let i=0;i<4;i++)vert(-.637+i*.668,1.092,1.882)
   for(const z of [1.09,2.027,2.967])rail(.365,z,2.013)
   sill(.37,1.022,2.124)
   rod([1.704,.078,.012],[1.704,.078,3.31],.047,0xc4c2b8,.047,9)
   for(const z of [.486,2.67]){
     rod([1.704,.078,z],[1.704,.078,z+.059],.058,0x879190,.058,9)
     box([1.704,.046,z+.022],[.169,.074,.033],iron)
   }
 }else{
   for(let i=-1;i<=1;i++)vert(-.6+1.2*i,.018,3.564,.047)
   for(const z of [1.197,2.397,3.573])rail(0,z,3.594)
   box([0,.063,3.546],[3.589,.129,.044],trim)
 }
})
// Surveyed north counter of the West 4 terrace. Local X east, Y out.
// Projected panes pivot under a head flashing. Side scissors, frame
// returns and the lower pull channel are visible in profile.
for(const [name,width,head,height,cx,dx] of [
  ['ClassVent',.803,3.668,.793,-.426,.341],
  ['DormVent',.614,2.927,.873,.364,.223],
  ['LobbyVent',1.123,3.529,1.036,.001,.295]
])make(name,k=>{
 const {rod,box}=k
 const toe=head-Math.sqrt(height*height-dx*dx)
 const top=.112,bottom=dx+top,finish=0x69787a
 for(const s of sides){
   const x=cx+s*width/2
   rod([x,top,head],[x,bottom,toe],.022,finish,.022,8)
   rod([x-s*.021,top,head],[x-s*.021,bottom,toe],.008,0x292f32,.008,5)
   const pivot=[x-s*.014,bottom-.12,toe+.079]
   rod([x,.061,toe+.324],pivot,.01,steel,.01,6)
   rod(pivot,[x,bottom-.011,toe+.036],.011,steel,.011,6)
   rod([pivot[0]-.017,pivot[1],pivot[2]],[pivot[0]+.017,pivot[1],pivot[2]],.014,iron,.014,6)
   box([x-s*.101,top,head],[.146,.053,.034],iron,.006)
 }
 section(k,[[bottom-.041,toe-.019],[bottom+.018,toe-.019],[bottom+.033,toe-.019,bottom+.033,toe],
   [bottom+.014,toe+.031],[bottom-.029,toe+.023]],width,finish,[cx-width/2,0,0])
 const pane=new T.PlaneGeometry(width-.025,height-.02)
 pane.rotateX(Math.PI/2+Math.asin(dx/height))
 k.paint(pane,0x587487,[cx,(top+bottom)*.5,(head+toe)*.5])
 // Glazing has a smoother finish than the painted frame.
 const uv=pane.attributes.uv
 for(let j=0;j<uv.count;j++)uv.setXY(j,.152,.368)
})
// Shade a window recess from its actual aperture, including the underside
// channels and the bent clips supporting the outward fold of the canopy.
make('SunBlade',k=>{
 const {rod,box}=k
 for(const s of sides){
   const x=s*1.361
   rod([x,.05,4.076],[x,.417,3.858],.017,steel,.017,8)
   rod([x,.032,3.848],[x,.436,3.848],.022,iron,.022,8)
   box([x,.059,3.929],[.093,.052,.359],iron,.009)
 }
 for(let i=0;i<4;i++){
   const y=.091+i*.097,z=3.925-.016*i
   section(k,[[y-.034,z],[y-.023,z+.017,y+.002,z+.014],[y+.058,z],
     [y+.063,z-.016],[y+.04,z-.01],[y-.019,z-.006]],3.414,0xb8bdb6,[-1.707,0,0])
 }
})
make('RainElbow',k=>{
 const {tube,rod}=k
 tube([[1.704,.078,2.742],[1.704,.078,2.898],[1.65,.083,2.965],
   [1.488,.083,3.011],[1.409,.083,3.024],[1.363,.014,3.034]],.021,0xaca89f,15,8)
 for(const x of [1.461,1.594]){
   rod([x,.021,2.982],[x,.112,2.982],.007,iron)
   rod([x,.112,2.948],[x,.112,3.052],.009,steel)
 }
})


make('WestFourFit',k=>{
 const {rod,box,tube,oval}=k
 for(let i=0;i<3;i++){
   const y=1.828-.331*i,z=-.457+.152*(i+1)
   section(k,[[-.154,.004],[.176,.004],[.202,.004,.202,-.014],
     [.202,-.029],[.191,-.029],[.184,-.018],[.154,-.018],[.154,-.011],[-.154,-.011]],
     8.598,0xbcb4a4,[-5.93,y,z])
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
 // Folded flashings, silicone joints, reveal depth and a glazed return.
 for(let j=0;j<=6;j++){
   if(j===3)continue
   const x=-2.737+j*5.474/6
   section(k,[[-.024,.041],[.024,.041],[.024,.077],[.016,.077],[.016,.086],
     [.027,.086],[.027,.106,.019,.106],[-.019,.106],[-.027,.106,-.027,.086],[-.016,.086],[-.016,.077],[-.024,.077]],
     2.222,steel,[x,0,.045],true)
   for(const h of sides)box([x+h*.033,.055,1.158],[.01,.032,2.205],0x24282a)
   for(const z of [.146,1.991])rod([x,.097,z],[x,.103,z],.006,iron,.006,6)
 }
 for(const h of sides){
   const x=h*1.826
   for(const z of [.092,2.196]){
     box([x,.056,z],[1.761,.067,.045],iron,.003)
     box([x,.094,z+.012],[1.756,.013,.012],steel)
   }
   for(let j=0;j<6;j++)box([x-.749+j*.301,.06,1.234],[.236,.006,.023],0xc7d4d1,.002)
 }
 for(let j=0;j<=19;j++){
   const x=-5.878+.446*j
   box([x,.079,-.001],[.005,.538,.005],0x958f82)
   for(let h=0;h<3;h++)box([x,1.829-.331*h,-.303+h*.152],[.004,.319,.003],0x857c70)
 }
 for(let j=0;j<9;j++)box([-2.67+j*.67,.451,2.344],[.004,.009,.122],0x811420)
 section(k,[[.287,2.292],[.481,2.292],[.507,2.292,.507,2.314],
   [.507,2.341],[.482,2.341],[.474,2.324],[.287,2.324]],5.58,0x961323,[-2.79,0,0])
 section(k,[[-.297,2.258],[.501,2.258],[.528,2.258,.528,2.27],
   [.528,2.293],[.504,2.293],[.504,2.281],[-.297,2.281]],5.64,0x787674,[-2.82,0,0])
 box([0,.469,3.128],[5.6,.061,.039],0xbd232a,.006)
 // An original raised cone pictogram on the round panel.
 const sign=1.943
 rod([sign,.495,2.716],[sign,.523,2.716],.248,0xb91825,.248,60)
 rod([sign, .536,2.542],[sign,.536,2.708],.007,0xffc875,.069,16)
 tube([[sign-.086,.54,2.703],[sign+.093,.54,2.727],[sign-.066,.54,2.777],[sign+.046,.54,2.814],[sign,.54,2.87]],.028,0xfff5da,28,10)
 // Timber reveals belong to the two displays. Keep the aisle open.
 for(const x of [-2.68,-1.13,1.135,2.682]){
   box([x,-1.003,1.329],[.038,.048,1.974],0x704535,.008)
   for(let j=0;j<6;j++)rod([x,-.979,.541+j*.295],[x,-.973,.541+j*.295],.006,steel,.006,6)
 }
 for(const x of [-2.024,1.971]){
   box([x,-.356,1.003],[.153,.117,.134],0x883727,.012)
   for(let i=0;i<21;i++){
     const a=x-.062+.006*i
     rod([a,-.36,1.049],[a+.013*cos(i),-.36+.032*sin(i),1.16+.019*cos(3*i)],.0037,i%3?0xf9ecdf:0xaf2032,.0037,6)
   }
 }
})
// Lit signs are a separate material so that only the lamps and menus emit.
// The x-axis runs east and positive y faces the street.
make('WestFourLights',k=>{
 const {box,rod,oval}=k
 box([0,.454,2.742],[5.521,.008,.737],0xf1112d)
 box([-2.615,.393,1.797],[.413,.245,.416],0xd81020,.022)
 for(const h of sides){
   const x=h>0?1.883:-1.808
   box([x,-.966,1.667],[1.47,.026,.679],0xffefa5)
   for(let j=0;j<3;j++){
     const a=x-.495+j*.495
     box([a,-.948,1.664],[.46,.012,.646],[0xf1be31,0xd63731,0x5dbda3][(j+(h>0?0:1))%3])
     for(let b=0;b<4;b++)box([a,-.938,1.924-b*.031],[.328-.028*(b%2),.009,.013],0xfff5ca)
     rod([a,-.92,1.41],[a,-.92,1.712],.073,0xffebc4,.112,16)
     rod([a,-.92,1.72],[a,-.92,1.747],.116,0xfaf4ef,.116,16)
     rod([a,-.922,1.74],[a+.038,-.922,1.833],.014,0xbf1f34)
     oval([a,-.818,1.611],[.043,.011,.045],0xdc2039)
   }
   box([x,-.234,.499],[1.452,.016,.537],0xfee8a3)
   for(let j=0;j<3;j++){
     const a=x-.459+j*.459
     box([a,-.221,.496],[.444,.013,.514],[0x51cbc7,0xf59d36,0xd13b44][(j+(h<0?1:0))%3])
     for(let m=0;m<2;m++){
       const b=a-.106+.16*m
       rod([b,-.209,.304],[b,-.209,.559+.047*m],.052,0xfcd779,.082,16)
       rod([b,-.209,.553+.047*m],[b,-.209,.581+.047*m],.085,0xfdf1d5,.085,16)
     }
     box([a,-.205,.681],[.313,.013,.03],0xfff5d3)
   }
   for(let j=0;j<2;j++)box([x,-.283-j*.361,2.22],[1.532,.052,.032],0xffeba8)
 }
 for(let j=0;j<6;j++){
   rod([-2.24+j*.89,.196,2.242],[-2.24+j*.89,.196,2.23],.056,0xffefd8)
 }
 for(let j=0;j<4;j++){
   const x=-3.32-1.414*j
   rod([x,.608,2.612],[x,.608,2.603],.118,0xcce5ff,.118,24)
   box([x,-.545,2.164],[1.126,.062,.045],0xffefd6)
 }
})
make('WestVestibule',k=>{
 const {box,tube,rod}=k
 // Full depth of the adjoining metal reveals, panic rails and transoms.
 for(let i=0;i<6;i++){
   const x=-2.858-i*1.172
   section(k,[[-.04,-.488],[.04,-.488],[.04,-.371],[.03,-.356,.014,-.356],
     [.014,-.336],[-.014,-.336],[-.014,-.356],[-.04,-.356,-.04,-.378]],
     3.085,0x636a6f,[x,0,-.443],true)
   box([x,-.339,1.092],[.036,.016,3.04],steel,.003)
   for(const h of sides)box([x+.052*h,-.426,1.092],[.021,.064,3.06],black)
   for(const z of [.07,.749,1.371,2.25])rod([x,-.333,z],[x,-.323,z],.009,iron,.009,6)
   for(const z of [1.871,2.589,-.395])box([x-.548,-.402,z],[1.092,.111,.069],0x596469,.005)
   if(i<4)tube([[x-.128,-.345,.441],[x-.128,-.209,.441],[x-.128,-.209,1.159],[x-.128,-.345,1.159]],.019,steel)
 }
 for(let i=0;i<4;i++){
   const x=-3.32-1.414*i
   rod([x,.608,2.648],[x,.608,2.61],.137,iron,.137,24)
 }
 // Wall brackets, perimeter trim and a return edge under the canopy.
 box([-2.611,.084,1.792],[.114,.472,.102],black,.009)
 box([-2.615,.393,1.797],[.442,.186,.443],black,.015)
 for(let j=0;j<9;j++)box([-3.361-j*.646,.132,2.666],[.642,1.398,.065],0xd1cebc)
 for(const x of [-2.76,2.76]){
   box([x,.466,2.712],[.028,.041,.821],0x931718,.006)
   box([x,0,1.201],[.097,.132,2.311],0x414247,.008)
 }
 for(const h of sides){
   const x=h>0?1.883:-1.808
   box([x,-.994,1.661],[1.548,.059,.746],0x4c4139,.014)
   box([x,-.228,.501],[1.504,.014,.592],black)
   box([x,-.186,.174],[1.523,.126,.086],iron,.01)
   for(let j=0;j<9;j++){
     const a=x-.658+j*.165
     box([a,-.988,1.158],[.162,.079,.214],0xffebcf,.005)
     for(let r=0;r<3;r++)box([a,-.946,1.098+r*.061],[.138,.011,.006],0xb4a78d)
   }
   for(let j=0;j<6;j++){
     const a=x-.676+j*.26
     box([a,-.665,2.094],[.017,.407,.013],steel)
   }
 }
})

exteriorMeshes(make,true)
addFacades(make)
fs.writeFileSync('Unreal/GDUTWalk/SourceArt/dining-anchors.json',JSON.stringify(sites))
model.buffers.push({byteLength:size})
const raw=Buffer.from(JSON.stringify(model))
const json=Buffer.alloc(Math.ceil(raw.length/4)*4,32)
raw.copy(json)
const words=(...a)=>Buffer.from(new Uint32Array(a).buffer)
const target='Unreal/GDUTWalk/SourceArt/Closeup.glb'
const file=Buffer.concat([words(0x46546c67,2,28+json.length+size,json.length,0x4e4f534a),json,words(size,0x004e4942),...chunks])
fs.writeFileSync(target,file)
console.log(target,model.meshes.length,'meshes',count,'triangles',file.length,'bytes')
