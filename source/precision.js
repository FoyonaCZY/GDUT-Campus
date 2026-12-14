// 2026 reference study. Work in metres in the steering or frame space.
// Each turned surface has its own radial profile rather than intersecting
// constant-diameter pipes. Gloss and metal content travel with the mesh.
import * as T from 'three'
import marks from './inscriptions.js'
const {sin,cos,PI,sqrt,abs,exp}=Math,TAU=2*PI,sides=[-1,1]
const V=(...p)=>new T.Vector3(...p),Y=V(0,1,0),Z=V(0,0,1)
const smooth=(x,a,b)=>T.MathUtils.smoothstep(x,a,b)
const rubber=0x29292a,chrome=0xd6d5d0,pewter=0xbcb7ad,paint=0xffc312,black=0x262527
const spow=(x,n)=>Math.sign(x)*abs(x)**n
export function finish(g,r,m){
 const u=g.attributes.uv
 for(let i=0;i<u.count;i++)u.setXY(i,r,m)
 return g
}
export function printMark(k,label,at,c){
 const [points,indices]=marks[label]
 const g=new T.BufferGeometry()
 g.setAttribute('position',new T.Float32BufferAttribute(points.flatMap(([x,y])=>at(x,y)),3))
 g.setAttribute('uv',new T.Float32BufferAttribute(new Float32Array(points.length*2),2))
 g.setIndex(indices);g.computeVertexNormals()
 k.paint(g,c);finish(g,.47,.045)
}
function turn(shape,a,b,section,c,gloss,metal,n=32){
 const dir=b.clone().sub(a).normalize()
 const t=abs(dir.y)>.91?Z:Y
 const v=dir.clone().cross(t).normalize(),u=v.clone().cross(dir)
 const pos=(s,f,r)=>a.clone().lerp(b,s).addScaledVector(u,cos(f*TAU)*r).addScaledVector(v,sin(f*TAU)*r).toArray()
 const g=shape.grid(n,section.length-1,(t,f)=>{
   const [s,r]=section[Math.round(t*(section.length-1))]
   return pos(s,f,r)
 },c)
 finish(g,gloss,metal)
 return pos
}
export function suspension(k,shape,R,fine){
 const {rod,tube}=k
 const n=fine?42:20
 for(const h of sides){
   const foot=V(.002,h*.063,R),crown=V(-.134,h*.063,.775)
   const p=t=>foot.clone().lerp(crown,t).toArray()
   const lathe=(section,c,r,m)=>turn(shape,foot,crown,section,c,r,m,n)
   lathe([[.019,.013],[.031,.016],[.047,.0203],[.054,.0206],[.41,.0206],[.448,.021],
     [.491,.024],[.506,.0246],[.565,.0246],[.58,.024],[.584,.0215],[.584,.017]],pewter,.235,.81)
   lathe([[.581,.016],[.581,.0215],[.583,.023],[.59,.0234],[.592,.0223],[.595,.0223],
     [.597,.0234],[.599,.0234],[.601,.0221],[.607,.022],[.612,.019],[.612,.016]],rubber,.53,.03)
   lathe([[.608,.0166],[.895,.0166]],chrome,.118,.96)
   lathe([[.882,.0163],[.882,.022],[.886,.024],[.949,.0255],[.968,.0245],[.973,.02],
     [.974,.013],[.974,.002]],pewter,.207,.78)
   lathe([[.964,.011],[.979,.0125],[.981,.011],[.981,.0001]],chrome,.22,.95)
   // Pressed axle plate, recessed eyelet and cap nut.
   shape.sweep([[.018,.063*h,R-.015,.005,.007],[.005,.063*h,R-.006,.014,.024],
     [0,.063*h,R+.017,.015,.026],[-.023,.063*h,R+.063,.017,.023]],pewter)
   const hub=V(0,.067*h,R),cap=V(0,h*.095,R)
   turn(shape,hub,cap,[[0,.018],[.4,.018],[.45,.016],[.45,.012]],chrome,.192,.91)
   turn(shape,hub,cap,[[.42,.014],[.81,.014],[.93,.012],[.93,0]],pewter,.28,.77,6)
   rod([.011,h*.076,R+.032],[.011,h*.08,R+.032],.0046,black,.0046,9)
   // The label conforms to the outer cylinder, including the curved edges.
   const uv=lathe([[.11,.02074],[.38,.02074]],paint,.38,.1)
   if(fine){
     const decal=(u,t)=>uv(.36-.236*u,(h>0?0:.5)+(t-.5)*.175,.0213)
     printMark(k,'减震单车',decal,black)
     for(let i=0;i<5;i++){
       const line=Array.from({length:12},(_,j)=>uv(.132+.052*i+.009*sin(PI*j/11),
         (h>0?0:.5)+.11+j*.015,.02088))
       tube(line,.00056,0xe2a113,12,4)
     }
   }
   // Arch bases spread into the lower castings below the wiper.
   const anchor=p(.451)
   shape.sweep([[anchor[0]+.013,h*.064,anchor[2],.009,.012],
     [-.04,h*.064,.578,.017,.025],[-.014,h*.065,.657,.014,.017],
     [.007,h*.055,.698,.013,.013],[.014,h*.032,.711,.013,.013],[.014,0,.712,.013,.013]],pewter)
 }
 shape.sweep([[-.124,-.07,.744,.02,.016],[-.12,-.04,.747,.026,.021],[-.121,0,.75,.034,.023],
   [-.12,.04,.747,.026,.021],[-.124,.07,.744,.02,.016]],pewter,V(1,0,0))
 rod([.011,0,.712],[.031,0,.712],.0075,chrome,.0075,6)
 rod([.031,0,.712],[.033,0,.712],.003,black,.003,6)
 shape.shell(0,R,true,paint)
}
export function handle(k,shape,reach,hb,h,fine){
 const {tube,rod,oval}=k
 const a=V(reach+.046,.158*h,hb-.008),b=V(reach-.003,.331*h,hb)
 turn(shape,a,b,[[.002,.016],[.012,.02],[.025,.022],[.094,.022],[.106,.019],[.118,.019],
   [.132,.03],[.15,.032],[.2,.031],[.274,.023],[.293,.021]],paint,.36,.08)
 turn(shape,a,b,[[.27,.021],[.289,.023],[.304,.023],[.307,.018]],0xf3f2ed,.41,.07)
 // Finger relief on the bell collar and recessed slots on its flange.
 for(let i=0;i<14;i++){
   const t=i*TAU/14
   const at=(f,r)=>a.clone().lerp(b,f).add(V(.965*r*cos(t),.265*h*r*cos(t),r*sin(t))).toArray()
   rod(at(.17,.0306),at(.276,.022),.002,0xffd343,.00084,5)
   if(i%2===0)rod(at(.139,.032),at(.16,.032),.00187,0x996514,.002,7)
 }
 const g=(t,f)=>{
   const angle=f*TAU,flank=cos(angle),s=sin(angle)
   const wing=smooth(t,.22,.66)*(1-.33*smooth(t,.87,1))
   const edge=1+.184*smooth(t,.83,.96)
   const r=.018*edge*(1+.065*cos(PI*t*2))*(1-.18*smooth(t,.968,1))
   const x=r*flank-.039*wing*Math.max(0,-flank)**1.3
   return [reach+.032*(1-t)+x,h*(.208+.124*t+.21*x),hb+r*s+.055*x+.004*t]
 }
 finish(shape.grid(fine?56:24,fine?46:22,g,0xa39c92,h<0),.53,.23)
 // The palm wing and end cap share the same non-circular boundary.
 const tip=(t,u)=>{
   const [x,y,z]=g(1,u)
   return [reach-.012+(x-reach+.012)*t,y+h*.004*(1-t*t),hb+.003+(z-hb-.003)*t]
 }
 finish(shape.grid(56,9,tip,0xa39c92,h<0),.52,.23)
 const trim=Array.from({length:41},(_,j)=>g(.951,j/40))
 tube(trim,.00086,0x918a7d,46,5)
 if(fine){
   for(let j=0;j<27;j++){
     const t=.31+.58*j/26
     const rail=Array.from({length:15},(_,i)=>{
       const [x,y,z]=g(t,.186+i*.019)
       return [x,y,z+.00023]
     })
     tube(rail,.00049,0x827d74,14,4)
   }
   printMark(k,'美团',(u,v)=>{
     const [x,y,z]=g(.638+(u-.5)*.169*h,.24+(v-.5)*.068)
     return [x,y,z+.0013]
   },0x605d56)
 }
 // Cap the brake tip and the bearing boss where the tapered lever ends.
 oval([reach+.065,.311*h,hb-.02],[.0061,.0066,.0066],paint)
 const pin=[reach+.052,h*.166,hb-.003]
 oval(pin,[.021,.022,.02],paint)
 for(const dz of [-.013,.013])rod([pin[0]-.015,pin[1],pin[2]+dz],
     [pin[0]-.018,pin[1],pin[2]+dz],.005,0x795121,.005,6)
 shape.sweep([[reach+.056,.17*h,hb,.01,.012],[reach+.096,.195*h,hb-.01,.01,.014],
   [reach+.092,.233*h,hb-.018,.007,.009],[reach+.074,.301*h,hb-.023,.006,.007],
   [reach+.065,.311*h,hb-.02,.005,.005]],paint,Z)
}
export function saddle(k,shape,width,fine){
 // The nose and rear support pads share one continuous cover. A dedicated
 // underside follows the same edge so the yellow trim never floats.
 const skin=0xaaa397
 function at(t,f){
   const a=TAU*f,cs=spow(cos(a),.67),sn=spow(sin(a),.71)
   const r=width*.5-(width*.5-.031)*smooth(t,.23,.74)
   const tail=sqrt(Math.max(0,1-(1-Math.min(1,t/.27))**4))
   const nose=sqrt(Math.max(0,1-smooth(t,.861,1)**2))
   const end=tail*nose
   const rise=.011*exp(-(((t-.31)/.31)**2))
   const z=.834+.012*t+.005*(1-t)**3
   const groove=rise*exp(-((cs/.25)**2))*Math.max(0,sn)
   return [-.343+.276*t,end*r*cs,z+end*(sn*(.041-.019*smooth(t,.35,.87))-groove)]
 }
 finish(shape.grid(fine?92:44,fine?98:40,at,skin),.53,.16)
 for(const h of sides){
   const side=(t,f)=>at(t,.25+h*f)
   const welting=(f,r,c)=>k.tube(Array.from({length:41},(_,i)=>side(i/40,f)),r,c,53,6)
   welting(.402,.003,paint)
   welting(.39,.0011,0x696258)
   // Twin embossed grip fields, rounded at all four corners.
   const pad=(u,v)=>{
     const m=.106*sqrt(Math.max(.001,1-abs(v*2-1)**5))
     const p=side(.089+.546*v,.137+m*(u*2-1))
     p[2]+=.00082
     return p
   }
   finish(shape.grid(18,32,(v,u)=>pad(u,v),0xb3aca0,h<0,false),.63,.07)
   if(fine){
     for(let i=1;i<45;i++){
       const line=Array.from({length:11},(_,j)=>pad(.047+j*.09,i/45))
       k.tube(line,.00057,0x999287,10,4)
     }
     for(const f of [0,1])k.tube(Array.from({length:23},(_,j)=>pad(f,j/22)),.00089,0x736e68,28,5)
   }
   k.tube([[-.292,h*.051,.81],[-.26,h*.04,.785],[-.198,h*.035,.778],[-.116,h*.02,.824]],.005,black)
   k.rod([-.224,h*.029,.784],[-.224,h*.053,.784],.013,black,.012,6)
 }
 // Rear pressure-relief tab, following the camber of the tail.
 const badge=(t,f)=>{
   const x=(f-.5)*.129,z=(t-.5)*.021
   return [-.3435+.0019*(x/.0645)**4+.0013*(z/.011)**2,x,.838+z]
 }
 finish(shape.grid(28,9,badge,paint,false,false),.41,.06)
 for(const f of [0,1]){
   shape.grid(8,9,(t,s)=>{const p=badge(t,f);p[0]+=.003*s;return p},paint,f===0,false)
   shape.grid(28,8,(s,t)=>{const p=badge(f,t);p[0]+=.003*s;return p},paint,f===1,false)
 }
 if(fine){
   printMark(k,'云感舒压',(u,v)=>{const p=badge(.18+v*.69,.87-.52*u);p[0]-=.00036;return p},0x433a32)
   printMark(k,'Max',(u,v)=>{const p=badge(.24+v*.47,.295-.19*u);p[0]-=.00036;return p},0x433a32)
   printMark(k,'Ag+ 银离子抗菌',(u,v)=>{
     const p=at(.25+u*.229,.25+(v-.5)*.011);p[2]+=.00031;return p
   },0x777269)
 }
}
