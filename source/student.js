import * as T from 'three'
import {unzlibSync} from 'three/addons/libs/fflate.module.js'
import skinData from './student_data.js'

const {sin,cos,PI,max,min,abs,sqrt}=Math,TAU=PI*2
const V=(...p)=>new T.Vector3(...p)
const white=0xf5f4f1,hem=0xe7e5e4,red=0xc41630,merlot=0x871a33,navy=0x1c2845
const color=(a,b,t)=>new T.Color(a).lerp(new T.Color(b),t)
const sides=[-1,1]

// Each baked cut retains the facial landmarks, palm and finger topology
// and measured proportions of its MakeHuman source.
function anatomy(name,paint){
 const [count,blob]=skinData[name]
 const bytes=unzlibSync(Uint8Array.from(atob(blob),s=>s.charCodeAt(0)))
 const input=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength)
 const xyz=new Float32Array(count*3),col=new Float32Array(count*3)
 const lut=Array.from({length:256},(_,i)=>new T.Color(i/255,0,0).convertSRGBToLinear().r)
 for(let i=0;i<count;i++)for(let j=0;j<3;j++){
   const k=j*count+i
   xyz[3*i+j]=input.getInt16(2*k,true)/32000
   col[3*i+j]=lut[bytes[6*count+k]]
 }
 const ids=[]
 for(let i=count*9;i<bytes.length;i+=2)ids.push(input.getUint16(i,true))
 const g=new T.BufferGeometry()
 g.setAttribute('position',new T.BufferAttribute(xyz,3))
 g.setAttribute('uv',new T.BufferAttribute(new Float32Array(count*2),2))
 g.setIndex(ids);g.computeVertexNormals()
 paint(g,white)
 g.setAttribute('color',new T.BufferAttribute(col,3))
}

export function student(k,fine){
 const {rod,oval,tube,box,loft,finish,paint}=k
 let seed=726
 function random(){seed=seed*16807%2147483647;return seed/2147483647}
 // Parametric surfaces are indexed before joining so highlights still
 // follow the folds when the sun or camera moves.
 function sheet(n,m,at,c,reverse=false){
   const pos=[],idx=[],tint=[]
   for(let j=0;j<=m;j++)for(let i=0;i<=n;i++){
     const t=i/n,u=j/m,a=pos.length/3
     pos.push(...at(t,u))
     if(typeof c==='function')tint.push(...c(t,u).toArray())
     if(i&&j){
       const b=a-n-1
       idx.push(b-1,b,a,a,a-1,b-1)
     }
   }
   const g=new T.BufferGeometry()
   g.setAttribute('position',new T.Float32BufferAttribute(pos,3))
   g.setAttribute('uv',new T.Float32BufferAttribute(new Float32Array(pos.length/3*2),2))
   g.setIndex(reverse?idx.reverse():idx);g.computeVertexNormals()
   paint(g,typeof c==='number'?c:white)
   if(tint.length)g.setAttribute('color',new T.Float32BufferAttribute(tint,3))
 }
 function form(rings,t){
   const h=t*(rings.length-1),j=Math.min(rings.length-2,Math.floor(h)),f=h-j
   return rings[j].map((b,i)=>{
     const a=rings[max(0,j-1)][i],c=rings[j+1][i],d=rings[min(j+2,rings.length-1)][i]
     return b+.5*f*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a)))
   })
 }
 // The vest is cut across the shoulders, loose above the ribbing and
 // gathered below the waist. Each pucker is displaced along its normal.
 const sections=[[-.022,0,.117,.165],[.024,0,.12,.163],[.051,.002,.134,.168],
   [.109,.008,.118,.156],[.196,.018,.104,.142],[.257,.017,.111,.15],
   [.341,.017,.121,.163],[.382,.012,.115,.164],[.424,.006,.105,.164],
   [.466,.002,.094,.168],[.488,-.004,.074,.144],[.505,-.006,.059,.074]]
 function vest(f,t){
   const [z,x,rx,ry]=form(sections,t),a=f*TAU
   const fold=.0038*sin(12*a+sin(t*11)*1.4)+.002*cos(21*a-t*6)
   const pinch=.008*sin(z*145+4*sin(a*3)+cos(5*a))*Math.exp(-((z-.085)**2)/.0038)
   const r=(fold+pinch)*Math.min(1,Math.max(0,(z-.014)*28))
   return [x+(rx+r)*cos(a),(ry+r)*sin(a),z+.006*sin(3*a+.5)*cos(5*t)]
 }
 sheet(fine?136:72,54,vest,(f,t)=>color(white,0xb6b6c0,.15+.085*cos(14*f*TAU+5*t)-.09*sin(t*PI)))
 sheet(fine?240:100,5,(f,t)=>{
   const [x,y,z]=vest(f,t*.093)
   return [1.011*x,y*1.011,z]
 },(f,t)=>color(white,0xc9c3be,.31+.28*cos(f*TAU*(fine?120:50))))
 // Two pressed collar panels with a narrow scalloped inset.
 for(const h of sides){
   const collar=(f,t)=>{
     const width=.061-.027*t+.032*sin(PI*t),a=f*width
     return [.079+.048*t-.018*f*f+.007*sin(f*PI),h*(a+.003+.006*t),.526-.069*t+.018*f-.006*sin(f*PI)]
   }
   sheet(23,16,collar,(f,t)=>color(0xd51e39,0xa31132,.36*t+.1*sin(f*11)),h>0)
   tube(Array.from({length:19},(_,j)=>collar(j/18,1)),.0039,white,20,6)
   const bow=(f,t)=>[.158-.009*t+.012*sin(t*PI)+.006*sin(f*TAU),h*(.003+.074*t),.437+.008*t+(.021+.051*t)*(f-.5)-.008*sin(t*PI)]
   sheet(20,15,bow,(f,t)=>color(0xbd2942,0x65142a,.22+.34*sin(f*PI)**2+.17*cos(t*TAU)),h<0)
   const ribbon=(f,t)=>[.153+.016*sin(t*PI)+.006*t+.003*sin(f*4),h*(.013+t*.032+(f-.5)*.041),.431-.096*t+.015*t*f]
   sheet(10,12,ribbon,merlot,h>0)
   for(const t of [.86,.923])tube([ribbon(0,t),ribbon(.5,t),ribbon(1,t)],.00125,white,6,5)
 }
 loft([[.465,-.006,.087,.103],[.492,-.006,.084,.109],[.516,-.004,.076,.088],[.528,0,.058,.061]],red)
 oval([.172,0,.432],[.009,.021,.021],white)
 for(const h of sides)tube([[.181,.009*h,.439],[.181,.01*h,.431],[.181,0,.426]],.0016,red,8,5)
 rod([.181,0,.419],[.181,0,.444],.0016,red)
 finish('body')

 anatomy('head',paint)
 // The sclera sits inside the orbital opening; iris and catchlights follow
 // the corneal curvature. The lashes use the measured eyelid arc.
 for(const h of sides){
   const y=h*.0316,z=.6903,x=.0895
   oval([x,y,z],[.01525,.01545,.0147],0xede4de)
   const iris=(a,t)=>[x+.01553-.00155*t*t,y+.00648*t*cos(a*TAU),z+.00648*t*sin(a*TAU)]
   sheet(44,13,iris,(a,t)=>{
     if(t<.48)return new T.Color(0x22181d)
     if(t>.91)return new T.Color(0x381826)
     return color(0x9e4040,0x49212a,.41+.33*sin(a*TAU)+.125*sin(a*116))
   },true)
   oval([x+.01556,y-.0026,z+.0023],[.00065,.00103,.00105],white)
   oval([x+.0153,y+.0025,z-.0017],[.00037,.00045,.00053],0xffcbab)
   const lash=t=>[.1051-.006*t*t+.0021*sin(PI*t),h*(.0177+.0312*t),.6877+.0068*sin(t*PI)**.84+.0034*t]
   tube(Array.from({length:13},(_,i)=>lash(i/12)),.00078,0x412930,18,5)
   for(let i=0;i<16;i++){
     const t=.085+.89*i/15,[a,b,c]=lash(t)
     rod([a,b,c],[a+.0017,b+h*.0028*t,c+.0016+.0014*t],.00032,0x372729,.00006,4)
   }
   const brow=(f,t)=>[.112-.011*f*f,h*(.015+f*.041),.701+.006*sin(PI*f)+.004*(t-.5)*(1-.68*f)]
   sheet(24,4,brow,(f,t)=>color(0x6c5051,0xa78276,f),h<0)
 }
 // The bob has a continuous underneath layer and sweeping, tapered locks.
 // Follow each lock with a family of offset filaments instead of a solid shell.
 const ice=0xf5f4f5,ash=0xb5b5c4
 function lock(path,w,d,normal,amount=4){
   const curve=new T.CatmullRomCurve3(path.map(p=>V(...p)))
   const tint=.16+.26*random()
   const n=fine?19:12,m=fine?10:7
   const knots=Array.from({length:n+1},(_,i)=>{
     const t=i/n,Z=curve.getTangent(t),B=Z.clone().cross(V(...normal)).normalize()
     const A=B.clone().cross(Z).normalize()
     const envelope=(.34+.66*sin(PI*t**.77)**.67)*(1-t**5)
     return {a:A,b:B,p:curve.getPoint(t),s:envelope}
   })
   function point(i,u,r){
     const {a,b,p,s}=knots[i]
     return p.clone().addScaledVector(a,w*s*cos(u)*r).addScaledVector(b,d*s*sin(u)*r)
   }
   sheet(m,n,(f,t)=>point(Math.round(n*t),TAU*f,1).toArray(),
     (f,t)=>color(ice,ash,tint+.095*cos(f*TAU*4)+.32*t*t-.1*sin(t*PI)))
   const rows=fine?amount:Math.floor(amount*.38)
   for(let j=0;j<rows;j++){
     const a=random()*TAU,r=1.03+random()*.26,flutter=(random()-.5)*.014
     const c=color(0xffffff,0x8f8f9f,.12+.62*random())
     sheet(3,n,(f,t)=>{
       const id=Math.round(n*t)
       const p=point(id,a+t*.29,r)
       p.x+=flutter*t*t;p.y+=flutter*.62*sin(t*PI);p.z+=flutter*t
       const {a:A,b:B}=knots[id],s=.00061*(1-t*.8)
       return p.addScaledVector(A,s*cos(TAU*f)).addScaledVector(B,s*sin(TAU*f)).toArray()
     },()=>c)
   }
 }
 sheet(72,23,(f,t)=>{
   const a=f*TAU,b=t*(2.74-1.57*max(0,cos(a))**1.33)
   return [.014+.118*sin(b)*cos(a),.100*sin(b)*sin(a),.695+.12*cos(b)]
 },(f,t)=>color(ice,ash,.21+.63*t*t),true)
 sheet(56,12,(f,t)=>{
   const a=.737+f*(TAU-1.474)
   return [.01+.117*cos(a)+.012*t*t,(.098-.013*t*t)*sin(a),.70-.17*t-.011*t*cos(a)]
 },(f,t)=>color(ash,0x83819a,.27*t),true)
 for(let i=0;i<29;i++){
   const a=.726+i*(TAU-1.452)/28,x=cos(a),y=sin(a)
   const z=.493-.009*x+.041*random()
   lock([[.01+.015*x,.012*y,.809],[.017+.087*x,.077*y,.787],
     [.014+.119*x,.102*y,.695],[.022+.118*x,.103*y,.601],[.018+.104*x,.092*y,z]],
     .017+.015*random(),.011+random()*.009,[-y,x,0],8)
 }
 for(const h of sides){
   for(let i=0;i<6;i++){
     const t=i/5
     lock([[.03,.005*h,.811],[.097,.038*h,.781],
       [.121-.018*t,(.054+.027*t)*h,.716],[.111-.024*t,(.078+.016*t)*h,.629+.034*t]],
       .017,.007,[0,1,0],5)
   }
   for(let i=0;i<4;i++)lock([[.076,h*.056,.78],[.092,h*(.082+i*.003),.692],
     [.09,h*(.093+i*.003),.611],[.078+.008*i,h*(.071+.005*i),.548+random()*.018]],
     .014,.009,[1,0,0],5)
 }
 for(let j=-4;j<=4;j++){
   const t=j/4
   lock([[.021+.01*t,.006*t,.811],[.104,.028*t,.772],
     [.127-.007*abs(t),.047*t,.73],[.118,.044*t+.01,.681+.035*abs(t)+random()*.006]],
     .012+.009*random(),.007,[0,1,0],4)
 }
 for(let j=0;j<4;j++)lock([[0,0,.806],[-.027,.006,.836],[.004,.004,.864+j*.002],[.049,.015,.848+j*.003]],.0028,.002,[0,1,0],1)
 for(const dz of [0,.012])rod([.088,-.093,.726+dz],[.115,-.067,.721+dz],.0026,red)
 function flower(cx,cy,cz,size){
   for(let j=0;j<6;j++){
     const a=j*TAU/6
     sheet(12,9,(f,t)=>{
       const r=.004+t*size,w=size*.49*(2*f-1)*sin(t*PI)**.49
       const u=cos(a)*r-sin(a)*w,h=sin(a)*r+cos(a)*w
       const lift=.012*t*t+.004*sin(f*TAU)
       return [cx+u*.85+lift*.55,cy-u*.55+lift*.85,cz+h]
     },(f,t)=>color(0x991529,0xff2745,t),false)
   }
   for(let j=0;j<8;j++)oval([cx+.008,cy+.009+.004*cos(j*TAU/8),cz+.004*sin(j*TAU/8)],[.0023,.0023,.0023],0xf7b650)
 }
 flower(.041,.113,.737,.032);flower(.061,.108,.709,.018)
 finish('head')
 for(let i=0;i<17;i++){
   const a=i*TAU/17,x=cos(a),y=sin(a)
   lock([[0,0,0],[-.023+.028*x,.041+.023*y,.01],[-.051+.051*x,.055+.039*y,-.088],
     [-.059+.045*x,.047+.035*y,-.167],[-.084+.03*x,.026+.019*y,-.248],
     [-.104+.041*x,.044+.017*y,-.276-.03*y-.034*random()]],.023,.013,[-y,x,0],8)
 }
 oval([0,.005,0],[.021,.016,.019],red)
 finish('tail')
 // Separate standing and seated patterns with knife pleats and a folded hem.
 for(const seated of [false,true]){
   function pleats(f,t){
     const a=TAU*f,front=max(0,cos(a)),fall=t**1.16
     const angle=18*a+.59*t+.12*sin(6*a)
     const folds=.012*fall*(sin(angle)-.42*sin(2*angle)+.16*sin(3*angle))
     const x=seated?.141+.048*t+.282*front*t:.123+.142*t
     const y=.164+(seated?.078:.082)*t
     const z=seated?-.236*t+.086*front*front*t:-.39*t
     return [(x+folds)*cos(a),(.006+y+folds)*sin(a),.023+z+.004*sin(4*a)*t]
   }
   const n=fine?216:108
   sheet(n,13,pleats,(f,t)=>color(0x293853,0x0e182b,.3+.34*cos(18*TAU*f+.59*t)+.25*(1-t)),true)
   sheet(n,1,(f,t)=>pleats(f,.984+t*.007).map((x,i)=>i<2?x*1.004:x),0x364361,true)
   sheet(n,2,(f,t)=>{const [x,y,z]=pleats(f,1);return [x*t,y*t,z+.006*(1-t)]},navy,false)
   finish(seated?'seated':'skirt')
 }
 for(const h of sides){
   const s=h>0?'L':'R'
   anatomy('thigh'+s,paint);finish('thigh'+s)
   anatomy('shin'+s,paint);oval([.001,0,0],[.038,.039,.042],0xeae8e9);finish('shin'+s)
   // Rounded toe, vamp, heel and a raised welt.
   const outline=[[-.072,0,.007,.009],[-.058,-.007,.034,.049],[-.014,-.009,.039,.05],
     [.04,-.015,.041,.041],[.102,-.024,.045,.032],[.145,-.029,.039,.025],[.173,-.031,.006,.011]]
   sheet(30,24,(f,t)=>{
     const [x,z,a,b]=form(outline,t)
     return [x,a*cos(f*TAU),max(-.058,z+b*sin(f*TAU))]
   },0x30292b)
   sheet(30,20,(f,t)=>{
     const [x,z,a,b]=form(outline,t)
     return [x,1.075*a*cos(f*TAU),-.061+.01*sin(f*TAU)]
   },0x19171a)
   oval([-.022,0,.001],[.055,.042,.04],0x342929)
   box([-.032,0,-.069],[.067,.068,.017],0x211d21,.005)
   tube([[.059,-.041,-.015],[.052,0,.027],[.059,.041,-.015]],.007,0x1b161b)
   box([.054,0,.032],[.011,.027,.004],0x99734a,.002)
   for(const side of sides)tube([[.045,side*.039,-.012],[.115,side*.036,-.004],[.154,side*.021,-.018],[.165,0,-.023]],.0016,0x563c36,10,5)
   finish('shoe'+s)
   const sleeve=[[-.056,0,.011,.009],[-.034,0,.057,.056],[.015,0,.073,.068],
     [.067,0,.069,.065],[.12,0,.062,.061],[.143,0,.047,.046],[.158,0,.041,.038]]
   sheet(fine?68:36,24,(f,t)=>{
     const a=f*TAU,[z,x,rx,ry]=form(sleeve,t)
     const fold=(.004*sin(11*a+4*t)+.003*sin(19*a-t))*abs(cos(PI*t))
     return [(rx+fold)*cos(a),(ry+fold)*sin(a),z+.003*sin(9*a+t)]
   },(f,t)=>color(0xe92b41,0x8a0c27,.23+.16*cos(11*TAU*f+4*t)+.24*t))
   rod([0,0,.147],[0,0,.173],.054,white,.051,32)
   loft([[.14,0,.042,.041],[.17,.002,.041,.038],[.234,0,.036,.033],[.294,0,.031,.031],[.314,0,.026,.024]],0xe0b094)
   finish('arm'+s)
   anatomy('hand'+s,paint);oval([0,0,0],[.03,.029,.029],0xdba68a)
   if(h===1){
     rod([0,0,.188],[0,0,.196],.029,red)
     rod([0,0,.198],[0,0,.203],.028,0xefbb6a)
   }
   finish('hand'+s)
 }
 return k.parts
}
