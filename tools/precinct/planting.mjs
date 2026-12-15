// Terrain-level planting. Each blade has a bend and a tapered tip. All
// anchors are generated from exported lawn masks, not the foliage texture.
import {element,pt,tint,mesh,spin,rng,PI,sin,cos,tau,between,sweep,slot} from './profiles.mjs'
function grass(k,style){
 const rand=rng([7524,661184,12151][style])
 const groups=Array.from({length:8},()=>[[],[],[]])
 const spread=style===2
 const palette=[0x83a64d,0x95ad59,0xa1b863,0x8ca959,0x99ae65,0x90aa5c,0xa9b75e,0x97a85b]
 for(let i=0;i<(spread?83:1451);i++){
   const x=spread?rand()-.5:rand()*4-2,y=spread?(rand()-.5)*.251:rand()*4-2
   const H=(spread?.047:style===1?.031:.028)+(.008+.035*rand())*(.86+.25*cos(5*x+3*y)+.19*sin(4*y+17*x))
   for(let j=0;j<(spread?4:3);j++){
     const [pos,ix,m]=groups[Math.floor(rand()*7.91)]
     const b=pos.length/3,ang=tau*rand(),C=cos(ang),S=sin(ang)
     const h=H*(.48+rand()*.73),L=h*(.73+rand()*.681)
     const w=(.0063+rand()*.0061)*(spread?.568:1)
     const px=x+S*.031*(rand()-.5),py=y+C*.054*(rand()-.5)
     // Taper to a point on a triangular stem. A single card can expose
     // its flipped back normal to more than half the first-person view.
     const put=(u,v,z)=>pos.push(px+C*u-S*v,py+S*u+C*v,z)
     put(0,w,-.008);put(0,-w,-.008);put(-w*.64,0,-.008)
     put(L*.41,w*.57,h*.73);put(L*.41,-w*.57,h*.73);put(L*.41-w*.39,0,h*.71)
     put(L,0,h)
     for(let q=0;q<3;q++){
        const a=b+q,d=b+(q+1)%3
        ix.push(a,a+3,d,d,a+3,d+3,a+3,b+6,d+3)
     }
     const gain=.819+.287*rand()
     m.push(.675,.724,.731,.99*gain,1.018*gain,.946*gain,1.24*gain)
   }
 }
 groups.forEach(([p,i,s],j)=>{
   const g=mesh(k,p,i,palette[j],.89,.004,s)
   // As in a groom, use the normal of the underlying slope to keep the
   // two sides of a thin blade coherent. Retain some of the blade bend.
   const n=g.attributes.normal
   for(let t=0;t<n.count;t++){
     const x=n.getX(t)*.138,y=n.getY(t)*.138
     n.setXYZ(t,x,y,Math.sqrt(1-x*x-y*y))
   }
 })
}
function bed(k){
 const rand=rng(712617)
 const N=32
 const pos=[0,0,-.003],ix=[],shade=[.5]
 for(let i=0;i<N;i++){
   const a=i*tau/N
   pos.push(...pt(.418+.055*rand(),a,.026+.026*rand()),...pt(.715+.219*rand(),a,-.011))
   const b=1+i*2,j=1+((i+1)%N)*2
   ix.push(0,b,j,b,b+1,j+1,j+1,j,b)
   shade.push(.51+.39*rand(),.94+.4*rand())
 }
 mesh(k,pos,ix,0x6a5535,.946,0,shade)
 const groups=Array.from({length:5},()=>[[],[],[]])
 for(let i=0;i<46;i++){
   const a=rand()*tau,r=.446+.364*rand(),[x,y]=pt(r,a,0)
   for(let j=0;j<4;j++){
     const [p,f,s]=groups[Math.floor(rand()*5)]
     const b=p.length/3,t=a+j*2.389,C=cos(t),S=sin(t)
     const w=.016+rand()*.021,l=.065+rand()*.124,h=.079+.135*rand()
     const z=.023+rand()*.009
     p.push(x,y,z,x+C*l*.44-S*w,y+S*l*.44+C*w,z+h*.726,
        x+C*l*.49,y+S*l*.49,z+h*.666,x+C*l*.44+S*w,y+S*l*.44-C*w,z+h*.742,
        x+C*l,y+S*l,z+h*.7)
     f.push(b,b+2,b+1,b+1,b+2,b+4,b+2,b+3,b+4,b,b+3,b+2)
     s.push(.38,.874,.744,1.039,1.135)
   }
 }
 groups.forEach(([p,f,s],i)=>mesh(k,p,f,[0x6c8435,0x838c37,0x4e743d,0x9faa5d,0x596b2c][i],.662,.016,s))
 // Buttress roots have a tapered elliptical section rather than a
 // constant diameter. Sink their ends into the ground.
 for(let i=0;i<6;i++){
   const a=i*tau/6,L=.728+rand()*.129
   const P=[],I=[],S=[]
   for(let j=0;j<=8;j++){
     const u=j/8,d=(.084+L*u),t=a+.136*sin(u*6+i),z=.317*(1-u)**3-.003
     const r=.113*(1-u*.931)
     for(let m=0;m<10;m++){
       const v=tau*m/10
       const id=P.length/3
       P.push(d*cos(t)-r*sin(t)*cos(v),d*sin(t)+r*cos(t)*cos(v),z+r*1.264*sin(v))
       S.push(.64+.405*Math.max(0,sin(v)))
       const d1=m===9?-9:1
       if(j)I.push(id-10,id-10+d1,id,id,id-10+d1,id+d1)
     }
   }
   mesh(k,P,I,i%2?0x5f4d36:0x695643,.907,.02,S)
 }
}
function prop(k){
 const y=1.948
 for(let i=0;i<3;i++){
   const a=i*tau/3+.139
   const base=pt(1.133,a,.03),top=pt(.284,a,y)
   k.rod(base,top,.057,0x2f6956,.044,12)
   k.rod(pt(1.144,a,-.032),pt(1.037,a,.241),.071,0x3d5450,.073,12)
   for(let j=0;j<2;j++){
     const u=1.064-j*.107,h=.185+j*.232
     k.rod(pt(u,a,h),pt(u-.017,a,h+.043),.067,0xc7b26b,.065,12)
   }
   k.rod(pt(.344,a,y-.102),pt(.261,a,y+.069),.064,0x596456,.054,12)
   const [X,Y]=top
   element(k,[X,Y,y],[.102,.284,.141],0x74613a,a,.016)
   k.rod(pt(.317,a,y),pt(.399,a,y),.039,0x838883,.034,8)
 }
 for(const z of [y-.05,y+.05])spin(k,0,0,[[.212,z-.024],[.334,z-.024],[.343,z-.018],[.343,z+.018],[.213,z+.018]],0xb99a4e,30,.61,.421)
}
function ironTreeWell(k){
 // Four frame sections, radial gap left for growth, open slots for drainage.
 spin(k,0,0,[[.221,-.011],[.853,-.011],[.853,.016],[.219,.016]],0x58452f,34,.94,.01)
 for(const r of [.342,.504,.673,.838]){
   spin(k,0,0,[[r-.016,.014],[r+.016,.014],[r+.016,.033],[r+.01,.038],[r-.014,.038]],0x53544b,53,.648,.46)
 }
 for(let i=0;i<88;i++){
   const a=i*tau/88
   between(k,pt(.348,a,.025),pt(.845,a,.025),.015,.022,0x54574e)
 }
 for(let j=0;j<4;j++){
   const a=j*PI/2
   const p=pt(.892,a,.029)
   element(k,p,[.162,1.738,.064],0xaaa496,a,.009)
 }
}
export function buildPlanting(add,p){
 add('WildEdge',p.WildEdge,'Plain',k=>grass(k,2),{cast:false,range:19})
 add('SwardA',p.SwardA,'Plain',k=>grass(k,0),{cast:false,range:17})
 add('SwardB',p.SwardB,'Plain',k=>grass(k,1),{cast:false,range:17})
 add('RootBed',p.RootBed,'Plain',bed,{range:36,cast:false})
 add('TreeSupport',p.TreeSupport,'Plain',prop,{range:57})
 add('TreeGrill',p.TreeGrill,'Plain',ironTreeWell,{range:41})
}
