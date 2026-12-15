// Local axes follow each surveyed wall. +Y is out, dimensions in metres.
// Native keeps the fixings and curved sheet hems. The web meshes use the same
// outlines with fewer samples and are only drawn in close-range instance pools.
import * as T from 'three'

const {PI,sin,cos}=Math
const sides=[-1,1]
const lacquer=0xa6aaa5,stainless=0xadb7be,tube=0x777b76,cement=0xcac7b9
export const galleryKinds=['EnamelRail','AlloyRail','DormRecess','DormLouvre','WashBasin','ClothesLine',
                           'HangingLinen','LabRecess','PleatedDrape','StudyCurtain','GalleryTray']

function sheet(k,u,v,at,col,rough=.79){
 const p=[],ix=[]
 for(let j=0;j<=v;j++)for(let i=0;i<=u;i++){
   const n=p.length/3
   p.push(...at(i/u,j/v))
   if(i&&j)ix.push(n-u-2,n-u-1,n,n,n-1,n-u-2)
 }
 const g=new T.BufferGeometry()
 g.setAttribute('position',new T.Float32BufferAttribute(p,3))
 g.setAttribute('uv',new T.BufferAttribute(new Float32Array(p.length/3*2),2))
 g.setIndex(ix)
 g.computeVertexNormals()
 k.paint(g,col)
 for(let i=0;i<p.length/3;i++)g.attributes.uv.setXY(i,rough,.014)
}

function rail(k,c){
 // The native renderer already substitutes complete aluminium profiles.
 // In the browser wrap the baked distant railing exactly at the mask rows.
 for(const j of [2,32,62,92,119]){
   const z=1-j/128,r=j===2?.035:.021
   k.rod([-2.751,0,z],[2.751,0,z],r,c,r,6)
 }
 for(let j=0;j<4;j++){
   const x=-2.72+j*1.375
   k.rod([x,0,.004],[x,0,.975],.04,c,.04,6)
   k.box([x,0,.018],[.112,.107,.032],tube)
 }
}
function cheeks(k,lab,native){
 // Deep mineral jamb, lipped lintel, shadow rebate, and a chamfered
 // stop against the frame. The existing casements swing within the opening.
 const a=lab?-1.748:-.687,b=lab?1.743:1.405
 const bottom=lab?.942:1.046,top=lab?3.737:3.005
 const high=lab?4.098:3.284,mid=(a+b)*.5
 const section=[[-.049,-.003],[-.049,.171],[-.033,.195],[.039,.195],
                [.05,.18],[.05,.121],[.031,.121],[.031,.031],[.05,.026],[.05,-.003]]
 for(const s of sides){
   const x=s===-1?a:b
   sheet(k,section.length-1,1,(u,t)=>{
     const [dx,y]=section[Math.round(u*(section.length-1))]
     return [x-s*dx,y,bottom+(top-bottom)*t]
   },lab?0xcecbbd:0xd1c9bb,.88)
   if(native){
     k.box([x-s*.021,.111,(top+bottom)*.5],[.015,.028,top-bottom],0x666561)
     for(const h of [bottom+.29,top-.31])k.rod([x,.19,h],[x,.199,h],.012,0x85837a,.012,6)
   }
 }
 k.box([mid,.084,top+.042],[b-a+.098,.193,.092],cement)
 k.box([mid,.18,top+.017],[b-a+.09,.06,.064],0xc4bfae)
 if(!native)return
 k.box([mid,.127,top-.019],[b-a+.024,.046,.018],0x7c7b71)
 for(let j=0;j<(lab?6:4);j++){
   const w=(b-a)/(lab?6:4)
   k.box([a+w*(j+.5),.025,(high+top+.098)*.5],[w-.008,.062,high-top-.098],j%2?0xc9c6bb:0xd1cdc0)
 }
 if(!lab){
   // Deep pressed door return. Keep the handle on the active jamb.
   k.box([-1.252,.061,3.051],[1.183,.146,.068],cement)
   k.box([-1.768,.074,1.574],[.064,.167,2.934],0xa1a092)
   k.rod([-.851,.112,1.5],[-.851,.174,1.5],.026,stainless,.016,10)
   k.rod([-.852,.174,1.5],[-1.001,.174,1.5],.016,stainless,.012,10)
   for(let j=0;j<3;j++)k.rod([-1.725,.092,.221+j*1.242],[-1.725,.092,.344+j*1.242],.017,tube,.017,10)
 }
}
function screen(k,native){
 const a=-.625,b=1.39,lo=1.103,hi=2.989
 const c=0x536061
 for(const x of [a,.385,b]){
   k.box([x,.164,(lo+hi)/2],[.048,.116,hi-lo],c)
   if(native)k.box([x,.229,(lo+hi)/2],[.023,.023,hi-lo],0x747877)
 }
 for(const z of [lo,hi])k.box([.383,.172,z],[2.076,.147,.044],c)
 // Open gaps between actual inclined blades. Folded hem gives a narrow
 // glint on each edge and a deep occlusion shadow on the return.
 const shape=native?[[.11,.049],[.115,.057],[.237,-.026],[.244,-.038],[.24,-.053],[.227,-.05],[.224,-.037],[.11,.049]]:
                        [[.107,.059],[.241,-.057]]
 const n=native?23:15
 for(let i=0;i<n;i++){
   sheet(k,1,shape.length-1,(s,t)=>{
     const [y,z]=shape[Math.round(t*(shape.length-1))]
     return [a+(b-a)*s,y,lo+(i+.5)*(hi-lo)/n+z]
   },i%4?0x596363:0x606764,.52)
 }
}
function basin(k,native){
 // Tile-lined wash stand with a real trough, rolled tap necks and waste.
 const c=0xd9d8cc,joint=0x9b9c92
 k.box([.412,.164,.654],[1.639,.124,.971],c)
 k.box([.412,.427,.581],[1.633,.548,.081],0xbdbfb6)
 k.box([.412,.702,.694],[1.642,.064,.304],c)
 for(const x of [-.37,1.193]){
   k.box([x,.444,.702],[.082,.469,.289],c)
   k.box([x,.423,.323],[.077,.438,.503],0xc3c4bc)
 }
 for(const x of [.029,.781]){
   k.tube([[x,.207,1.017],[x,.314,1.017],[x,.355,1.004],[x,.384,.951]],.018,stainless,11,6)
   if(native){
     k.rod([x,.289,1.021],[x,.289,1.073],.017,tube,.021,10)
     k.rod([x-.058,.289,1.073],[x+.058,.289,1.073],.011,stainless,.011,10)
     k.rod([x,.481,.616],[x,.481,.627],.038,0x626561,.038,14)
     k.tube([[x,.484,.566],[x,.484,.391],[x,.451,.342],[x,.117,.342]],.031,0xdadbd1,18,8)
   }
 }
 if(native){
   for(let j=0;j<15;j++){
     const x=-.372+.111*j
     for(const [y,z,h] of [[.227,.867,.534],[.735,.548,.3]])
       k.box([x,y,z+h*.5],[.004,.004,h],joint)
   }
   for(const z of [.621,.729,.836,.947,1.058])
     k.box([.412,z<.867?.735:.227,z],[1.639,.003,.004],joint)
 }
}
function clothes(k,native,variant){
 // Cantilever brackets turn down below the next slab. Hangers curve over
 // the pole and are carried at the shoulders, including the sleeve caps.
 for(const x of [-.483,1.27]){
   k.rod([x,.743,2.574],[x,.743,3.298],.012,tube,.012,8)
   if(native){
     k.rod([x,.743,3.109],[x,.743,3.142],.035,stainless,.035,10)
     k.rod([x,.747,2.58],[x,.156,2.923],.013,tube,.013,8)
   }
 }
 k.rod([-.633,.743,2.591],[1.413,.743,2.591],.019,stainless,.019,8)
 if(variant){
   for(const [x,w,h,c] of [[-.29,.448,.625,0xa3b8b1],[.659,.602,.834,0xb1a894]]){
     sheet(k,native?56:14,native?21:5,(u,v)=>{
       const t=v*PI*2,f=.5-.5*cos(t)
       return [x+u*w+.039*f*sin(t*.5),.743+.04*sin(t)+f*.037*sin(24*u+t*.4),
               2.617-f*(h+.022*cos(15*u))-.027*v]
     },c)
   }
 }
 const garments=variant?[[.375,0xe5dcca]]:[[-.179,0x59677a],[.352,0xbac3d4],[.913,0xd6d4c7]]
 for(const [i,[x,c]] of garments.entries()){
   const theta=[-.34,.18,-.47][i],a=cos(theta),b=sin(theta)
   const at=(dx,y,z)=>[x+a*dx-b*y,.743+b*dx+a*y,z]
   k.tube([at(-.031,0,2.566),at(-.035,0,2.601),at(0,0,2.628),at(.034,0,2.606),at(.005,0,2.547),at(0,0,2.512)],.005,stainless,13,5)
   k.rod(at(-.183,0,2.434),at(0,0,2.52),.008,0xc5aa7d,.007,6)
   k.rod(at(.183,0,2.434),at(0,0,2.52),.008,0xc5aa7d,.007,6)
   const len=.579+.047*(i%2)
   sheet(k,native?56:16,native?17:5,(u,t)=>{
     const th=u*2*PI,r=.191-.113*Math.exp(-t*38)+.038*t-.016*sin(t*PI)
     const fold=sin(7*th+t*3+i)*(.005+t*.019)+sin(11*th+i)*.008
     return at((r+fold)*cos(th)+.033*t*t,(.047+.039*t+fold)*sin(th),2.525-len*t-.046*Math.abs(cos(th))-.022*sin(th*3)*t)
   },c)
   for(const side of sides){
     sheet(k,native?18:7,native?6:2,(u,t)=>{
       const th=u*PI*2
       return at(side*(.135+.114*t+.046*sin(th)),(.073+.013*t)*cos(th),2.382-.14*t+.086*sin(th))
     },c)
   }
 }
}
function drape(k,native,open){
 // Pinch pleats tighten at the heading tape and release into a softly
 // scalloped hem. They sit between the backing and the real mullions.
 const fabric=open?[0x9daeb3,0x8b9b9e]:[0xa5b3c1,0xb4c1c7]
 for(const s of sides){
   const w=open?(s<0?.569:.84):(s<0?1.446:1.766)
   const pleats=Math.round(w/.151)
   const at=(u,v)=>{
     const t=u*pleats*2*PI+sin(v*PI*1.37+.21*u)*.79
     const f=sin(t)*.012+.004*sin(2*t+.58)
     const edge=1.674-w*u+.026*sin(v*4)*u
     return [s*edge,.024+f,3.635-2.485*v-.014*cos(t)*v-.021*v*u]
   }
   sheet(k,pleats*(native?12:4),native?18:5,at,fabric[s<0?0:1],.91)
   if(native){
     sheet(k,pleats*10,1,(u,v)=>{
       const a=at(u,.978+.022*v)
       a[1]+=.002
       return a
     },0x8b989e)
   }
 }
}
function services(k,native){
 // The suspended trunking follows the gallery axis at full bay length.
 const z=3.509
 k.box([0,.808,z],[3.55,.313,.076],0x909695)
 for(const y of [.646,.97])k.box([0,y,z+.046],[3.55,.014,.113],lacquer)
 k.rod([-1.775,1.103,3.58],[1.775,1.103,3.58],.038,0x7b5544,.038,native?12:6)
 for(const x of [-.887,.887]){
   for(const y of [.592,1.178])k.rod([x,y,3.403],[x,y,4.111],.008,tube,.008,5)
   k.box([x,.883,3.439],[.043,.668,.039],tube)
   if(native){
     for(const y of [.592,1.178])k.rod([x,y,3.412],[x,y,3.428],.019,tube,.019,6)
     k.rod([x-.027,1.103,3.58],[x+.027,1.103,3.58],.045,stainless,.045,12)
   }
 }
 if(native){
   for(let j=0;j<17;j++)
     k.box([-.749+j*.093,.649,z+.023],[.044,.006,.016],0x535960)
 }
}
export function galleryMeshes(make,native){
 if(!native){
   make('EnamelRail',k=>rail(k,0x527971))
   make('AlloyRail',k=>rail(k,0xa5afaf))
 }
 make('DormRecess',k=>cheeks(k,false,native))
 make('DormLouvre',k=>screen(k,native))
 make('WashBasin',k=>basin(k,native))
 make('ClothesLine',k=>clothes(k,native,false))
 make('HangingLinen',k=>clothes(k,native,true))
 make('LabRecess',k=>cheeks(k,true,native))
 make('PleatedDrape',k=>drape(k,native,false))
 make('StudyCurtain',k=>drape(k,native,true))
 make('GalleryTray',k=>services(k,native))
}
