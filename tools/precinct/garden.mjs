// The canopy follows the actual two radii of the dining wing. Vegetation
// grows from planting pockets, with individually oriented, folded leaves.
import {rng,pt,sin,cos,tau,mesh,tint,spin,arc,element} from './profiles.mjs'

function shrubs(k,random,pockets){
 const colors=[0x426626,0x477527,0x759431,0x547720,0x92a633,0x3c5e31,0x6f932d,0x999734]
 const groups=colors.map(()=>[[],[],[]])
 for(const {p,r,h,light=1} of pockets){
   const [x,y,z]=p
   // Dense lateral shoots support the mantle. A closely clipped hedge has
   // open shadows through it, including a few exposed woody forks.
   const count=Math.round(74*r+17)
   for(let i=0;i<count;i++){
     const a=i*2.39996+random()*.42,rho=(.12+.89*Math.sqrt((i+.6)/count))*r
     const stemH=h*(1.084-.273*(rho/r)**3)*(.57+.595*random())
     const bend=rx=>.41+.59*Math.pow(rx,1.12)
     const stem=t=>[x+cos(a)*rho*bend(t),y+sin(a)*rho*bend(t),z+t*stemH+.052*sin(t*3)]
     k.rod(stem(0),stem(.58),.011,0x70533a,.006,5)
     k.rod(stem(.58),stem(1),.006,0x637333,.0026,5)
     const levels=Math.round(8+stemH*6)
     for(let j=0;j<levels;j++){
       const d=.105+.895*j/(levels-1)
       const l1=stem(d),t=a+2.39996*j+.72*random()
       const L=(.079+.079*random())*(1.12-.33*d),w=L*(.147+.114*random())
       const slope=.42+random()*.92-d*.78
       const id=Math.floor(random()*4+(d>.84?2:0)+random()*1.5)
       const [v,f,s]=groups[id]
       const n=v.length/3
       const C=cos(t),S=sin(t),tilt=.78*random()-.39
       function p(u,b,height,gain){
         v.push(l1[0]+C*L*u-S*b*w,l1[1]+S*L*u+C*b*w,l1[2]+L*(slope*u+height)+b*w*tilt)
         s.push(Math.min(1.54,gain*light*(.55+.49*d)))
       }
       p(0,0,0,.73);p(.39,-.92,.194,.96);p(.415,0,.135,.84);p(.4,1,.213,1.09)
       p(.73,-.75,.149,1.13);p(.754,0,.082,.94);p(.76,.77,.116,1.1);p(1,0,-.055,1.24)
       for(const q of [0,1,2,0,2,3,1,4,2,4,5,2,2,5,6,2,6,3,4,7,5,5,7,6])f.push(n+q)
     }
   }
 }
 groups.forEach(([v,f,s],i)=>mesh(k,v,f,colors[i],.74,.012,s))
}
function flax(k,p,r,n,seed){
 const random=rng(seed),col=[0x405d2c,0x749235,0x547632,0x9aac43]
 for(let j=0;j<4;j++){
  const v=[],f=[],s=[]
  for(let i=j;i<n;i+=4){
   const theta=i*2.4,d=r*(.48+.71*random()),h=r*(.52+.89*random())
   for(let l=0;l<=11;l++){
    const t=l/11,L=d*t**1.39,w=(.019+r*.041)*(1.07-t**2.7)
    const x=p[0]+cos(theta)*L,y=p[1]+sin(theta)*L,z=p[2]+h*(1.12*t-.96*t**3)
    const b=v.length/3
    for(let side=-1;side<=1;side++){
     v.push(x-sin(theta)*w*side,y+cos(theta)*w*side,z+w*.387*side*side)
     s.push((side===0?.61:.84)+.35*t)
    }
    if(l)f.push(b-3,b,b+1,b-3,b+1,b-2,b-2,b+1,b+2,b-2,b+2,b-1)
   }
  }
  mesh(k,v,f,col[j],.7,.01,s)
 }
}
export function planting(k){
 const random=rng(60641),pockets=[]
 // Mounded shrubs, low grasses and cascading leaves on the raised wall.
 for(let i=0;i<37;i++){
   const a=-1.521+i*.0471
   if(i%5===1||i%9===0)flax(k,pt(14.42,a,1.991),.57,37,25121+i)
   else pockets.push({p:pt(14.364+.079*random(),a,1.989),r:.36+.106*random(),h:.39+.188*random(),light:1.11})
 }
 for(let i=0;i<31;i++){
   const a=-1.16+i*.02989,r=19.37+random()*.41
   const h=.469+.082*sin(i*.556)+random()*.097
   if(i%12===2)flax(k,pt(r,a,.399),.634,47,i+4541)
   else pockets.push({p:pt(r,a,.403),r:.527+.079*random(),h,light:1.04})
 }
 for(let i=0;i<12;i++){
   const t=i*tau/12
   flax(k,[17.928+cos(t)*.7,-17.8+sin(t)*.7,.055],.34+.119*random(),21,i+712)
 }
 // Low crowns in the existing non-walkable pocket next to the two flights.
 for(let i=0;i<6;i++)pockets.push({p:[.074+.703*i,-18.918-.348*sin(i*.487),.507],r:.58,h:.423+.255*random()})
 for(let i=0;i<11;i++)flax(k,[.5+.307*i,-20.241+.083*sin(i),.509],.424,36,3216+i)
 shrubs(k,random,pockets)
}
export function bedding(k){
 // Small turf clumps. Follow the walkway, preserve a pedestrian opening
 // where the second flight meets the pavement.
 const random=rng(8330),groups=Array.from({length:7},()=>[[],[],[]])
 for(let i=0;i<4650;i++){
   const a=-1.123+random()*1.16,r=20.24+random()*5
   const [x,y]=pt(r,a,0)
   if(y<-20.92||hypot2(x-17.928,y+17.8)<1.4||x>23.09)continue
   const big=i%13===0
   for(let j=0;j<(big?16:7);j++){
     const d=random()*tau,L=(.014+.101*random())*(big?1.73:1),h=L*(.63+random()*.78)
     const C=cos(d),S=sin(d),w=.006+random()*.008
     const [v,f,s]=groups[Math.floor(random()*groups.length)],b=v.length/3
     const px=x+(random()-.5)*.124,py=y+(random()-.5)*.124
     v.push(px-S*w,py+C*w,.014, px+S*w,py-C*w,.014,
       px+C*L*.54-S*w*.61,py+S*L*.54+C*w*.61,.02+h*.84,
       px+C*L*.54+S*w*.61,py+S*L*.54-C*w*.61,.02+h*.84,
       px+C*L,py+S*L,.02+h)
     f.push(b,b+1,b+2,b+1,b+3,b+2,b+2,b+3,b+4)
     s.push(.29,.36,.81,.97,1.21)
   }
 }
 groups.forEach(([v,f,s],i)=>mesh(k,v,f,[0x788b37,0x7b8d40,0x526e32,0x7b963a,0x6a7337,0xa3a04b,0x526e2e][i],.88,.01,s))
}
function hypot2(x,y){return x*x+y*y}
