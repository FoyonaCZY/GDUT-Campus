import {research} from './research.mjs'
// Cross-sections of the as-modelled path boundaries. Street-side units are
// four granite setts per run. Their tangents follow the real triangulation.
import {sweep,element,slot,mesh,rng,spin,sin,cos,PI,tau,pt,tint,between,lettering} from './profiles.mjs'
import {south} from './south.mjs'
import {shores} from './shores.mjs'
import {buildPlanting} from './planting.mjs'
import {entranceWork} from './entrance_work.mjs'
import fs from 'node:fs'

export function curb(k,blue=false,garden=false){
 const c=blue?0xb1b4ad:garden?0xaaa993:0xb2b0a8
 const base=blue?-.045:-.063
 const section=[[-.151,-.037],[-.151,.006],[-.144,.016],[-.025,.016],
   [-.014,.015],[-.006,.012],[.002,.003],[.009,-.016],[.011,base-.011],[-.142,base-.018]]
 if(garden){section[8][1]=-.144;section[9][1]=-.144}
 const piece=(profile,a,b,color,rough=.652)=>sweep(k,profile,1,(t,y,h)=>[a+(b-a)*t,y,h],color,rough,.03)
 for(let i=0;i<4;i++){
   const a=-.5+i*.25,b=a+.25
   const left=a+.00085,right=b-.00085
   const ratio=[1.,.964,.971,1.02][i]
   piece(section.slice().reverse(),left,right,tint(c,ratio))
   piece([[-.148,.009],[-.021,.009],[.002,-.016],[.001,base-.006],[-.148,base-.006]].reverse(),b-.001,b+.001,0x716e62)
   if(garden)continue
   // Slight crossfall into the drain, salt lines and returns at the kerb.
   piece([[.011,base-.012],[.258,base-.012],[.25,base+.004],[.116,base+.003],
        [.062,base+.004],[.037,base+.006],[.012,base+.017]],left,right,blue?0x565d60:0x62625d,.849)
   piece([[.006,base+.002],[.012,base+.002],[.026,base+.01],[.018,base+.017],[.011,base+.019]],left,right,0x4f504d)
   piece([[.245,base+.001],[.259,base+.001],[.258,base+.006],[.25,base+.008]],left,right,0x4c504d)
 }
}
function drain(k){
 // Recessed twin combs. The apertures show the darker lowered gutter
 // between tapered cast bars, not a black patch on top of the road.
 const c=0x434744,edge=0x6f716b
 slot(k,0,0,.002,.702,.363,.013,.029,0x363830)
 slot(k,0,0,.014,.674,.327,.004,.022,0x20241f)
 for(const s of [-1,1]){
   element(k,[.329*s,0,.022],[.049,.363,.026],edge,0,.005)
   element(k,[0,.159*s,.021],[.672,.031,.023],edge,0,.003)
   for(const x of [-.327,.327]){
     k.rod([x,.123*s,.029],[x,.123*s,.041],.014,c,.011,6)
     k.rod([x,.123*s,.041],[x,.123*s,.043],.006,0x212427,.005,6)
   }
 }
 for(let j=0;j<15;j++){
   const a=-.292+.0417*j
   element(k,[a,0,.023],[.021,.299,.026],j%3?0x565b56:0x595d58,0,.004)
 }
 for(const y of [-.052,.052])element(k,[0,y,.025],[.653,.012,.024],0x474c46)
}
function paving(k){
 // Rebated edges between successive paving courses.
 for(let i=0;i<6;i++){
   const x=-.5+(i+.5)/6
   element(k,[x,-.011,.002],[.00186,1.071,.005],i%4?0x817e72:0x918f85)
   if(i%2)element(k,[x+.002,0,.003],[.001,1.054,.004],0xc0bfaf)
 }
 for(const y of [-.51,.19,.511]){
   element(k,[0,y,.002],[.996,.009,.005],0x939087)
 }
 // Formed granite strips vary in length with the measured road segment.
 for(let i=0;i<3;i++){
   const x=-.5+i/3+.0011
   sweep(k,[[-.509,.0],[-.361,.0],[-.366,.007],[-.376,.012],[-.502,.012],[-.509,.008]],
    1,(t,y,h)=>[x+t*.331,y,h],[0xa8a497,0xa19d96,0x9c9a8d][i],.752,.019)
 }
}
function leaves(k){
 const random=rng(742)
 for(const col of [0x988054,0x6e5839,0x604835,0xbc8c49,0x84804f,0x4f5934]){
   const p=[],f=[],shades=[]
   for(let j=0;j<5;j++){
     const a=random()*tau,x=.718*(random()-.5),y=.148*(random()-.5),l=.034+.09*random()
     const b=p.length/3,w=l*(.124+random()*.159),u=cos(a),v=sin(a),H=.003+random()*.006
     for(const [t,s,h]of [[-.47,0,.001],[-.18,-.91,.009],[-.09,0,.003],[-.26,1,.003],[.17,-.57,.015],[.191,.61,.008],[.5,0,.003]]){
        p.push(x+t*u*l-s*v*w,y+t*v*l+s*u*w,h+H)
        shades.push(.828+.305*random())
     }
     for(const k of [0,1,2,0,2,3,1,4,2,4,5,2,2,5,3,4,6,5])f.push(b+k)
   }
   mesh(k,p,f,col,.835,.017,shades)
 }
}
export function inspection(k){
 // Interlocking hoop, rounded rib, compression slots and radial cast tread.
 const iron=0x494d4e,iron2=0x67665d
 spin(k,0,0,[[.006,.001],[.394,.001],[.404,.017],[.404,.025],[.391,.032],[.366,.032],
   [.35,.02],[.341,.023],[.337,.036],[.02,.035]],iron,53,.618,.31)
 for(const r of [.061,.104,.281,.33,.376]){
   spin(k,0,0,[[r-.004,.033],[r+.004,.032],[r+.005,.038],[r,.043],[r-.004,.039]],iron2,42,.437,.46)
 }
 const xyz=[],ix=[]
 for(let i=0;i<7;i++){
   const r=.125+i*.0272,n=15+i*6
   for(let j=0;j<n;j++){
     const a=tau*(j+.5*(i%2))/n
     const b=xyz.length/3
     for(const [d,R,Z]of [[-.03,0,.035],[0,-.009,.035],[.03,0,.035],[0,.009,.035],[-.019,0,.041],
         [0,-.006,.041],[.019,0,.041],[0,.006,.041]])xyz.push(...pt(r+R,a+d,Z))
     for(let u=0;u<4;u++){
       const a=b+u,c=b+(u+1)%4
       ix.push(a,c,c+4,a,c+4,a+4)
     }
     ix.push(b+4,b+5,b+6,b+4,b+6,b+7)
   }
 }
 mesh(k,xyz,ix,0x60645f,.547,.431)
 for(const s of [-1,1])slot(k,0,.308*s,.033,.075,.016,.003,.007,0x242622)
}
function mature(meta,data){
 const retired=[]
 for(const m of meta.meshes){
   if(!/^灌木原型[0-3]$/.test(m.name))continue
   retired.push(m.id)
   for(const [i,[,[x,z,y],q,s]]of m.placements.entries()){
     const a=(i+m.id)%2?'GreenA':'GreenB'
     data.poses[a].push([x,y,z,-360*Math.atan2(q[1],q[3])/PI,s[0]*1.34,s[2]*1.44,s[1]*1.12])
   }
 }
 data.hidden.push(...retired)
}
export function buildOutside(add,inventory,meta){
 const data=JSON.parse(fs.readFileSync('.work/outdoor.json','utf8'))
 if(meta.sha256!==data.sha256)throw Error('Outdoor coordinates are for a different model')
 mature(meta,data)
 inventory.hidden=data.hidden
 inventory.site=data.stats
 const p=data.poses
 for(const [key,source]of Object.entries(data.native)){
   const tree=/^Trunk|^Crown/.test(key)
   const range=tree?0:key==='Meadow'?39:key==='Tuft'?51:124
   inventory.objects.push({name:key,source,poses:p[key],range,finish:'Source',cast:key!=='Meadow',
     collision:key.startsWith('Trunk')})
 }
 for(const key of ['CurbBlue','CurbLane','CurbGarden'])
   add(key,p[key],'Mineral',k=>curb(k,key==='CurbBlue',key==='CurbGarden'),{range:80,cast:false})
 add('Paving',p.Paving,'Mineral',paving,{range:50,cast:false})
 add('Manhole',p.Manhole,'Plain',inspection,{range:46,cast:false})
 add('Intake',p.Intake,'Plain',drain,{range:43,cast:false})
 add('DryLeaves',p.DryLeaves,'Plain',leaves,{range:19,cast:false})
 buildPlanting(add,p)
 entranceWork(add,p)
 south(add)
 shores(add,p)
 research(add,p)
}
