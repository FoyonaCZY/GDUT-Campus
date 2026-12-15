// Tuanjie Lake. Fit the high-detail edging and plants on the same
// shoreline parameter as the stone seats in the shared mesh.
import {sin,cos,tau,PI,element,spin,mesh,pt,slot,rng,tint,sweep,between} from './profiles.mjs'

function coping(k){
 const stone=0xbab0a0
 for(let i=0;i<3;i++){
   const a=-1.003+i*.67
   const profile=[[-.202,-.214],[.177,-.214],[.19,-.134],[.192,-.012],[.178,.009],
     [.162,.014],[-.181,.014],[-.208,.006],[-.214,-.006],[-.214,-.103],[-.202,-.126]]
   sweep(k,profile,1,(t,y,z)=>[a+.663*t,y,z],tint(stone,.929+.053*i),.738)
   for(let j=0;j<3;j++)
     element(k,[a+.331,.024+j*.026,.014],[.657,.008,.004],0x837e6f)
 }
 // Occasional expansion cap and the dark waterline shadow.
 element(k,[0,-.194,-.249],[2.004,.036,.079],0x6d7463)
}
function reeds(k){
 const random=rng(21721)
 const bins=Array.from({length:6},()=>[[],[],[]])
 for(let i=0;i<168;i++){
   const x=random()*1.471-.735,y=(random()-.5)*.601,t=random()*tau
   const h=.227+.541*random()+.147*cos(3.047*x)
   if(i%9===6){
     const p=[x+.113*cos(t),y+.113*sin(t),h+.19]
     k.rod([x,y,-.08],p,.0065,0x878636,.0045,6)
     k.rod(p,[p[0]+.02*cos(t),p[1]+.023*sin(t),p[2]+.126],.012,0x967140,.012,7)
   }
   for(let j=0;j<5;j++){
     const [v,f,s]=bins[Math.floor(random()*6)]
     const a=t+2.39*j,C=cos(a),S=sin(a),w=.012+.014*random(),H=h*(.62+random()*.405),d=random()*.383
     for(let m=0;m<=5;m++){
       const u=m*.2,l=d*u*u,h=H*(u+.27*u*u-.276*u**6)-.024
       const n=v.length/3,W=w*(1.128-u**3)
       v.push(x+C*l-S*W,y+S*l+C*W,h,x+C*l+S*W,y+S*l-C*W,h)
       s.push(.472+.461*u,.658+.516*u)
       if(m)f.push(n-2,n-1,n,n,n-1,n+1)
     }
   }
 }
 bins.forEach(([p,f,s],j)=>mesh(k,p,f,[0x8b9141,0x6d823b,0x637331,0x616323,0x939146,0x93964e][j],.753,.029,s))
}
function seat(k){
 // The lower block already carries the walk collision. Radius the nosing
 // and tuck the two downward returns on the sides of the slab.
 slot(k,0,0,.499,2.299,.628,.034,.049,0xc4bcad)
 for(const s of [-1,1]){
   element(k,[0,.298*s,.456],[2.25,.029,.112],0x998d80,0,.012)
   element(k,[0,.313*s,.468],[2.133,.009,.014],0x776d5e)
   slot(k,s*.66,0,-.001,.361,.561,.076,.042,0x726d62)
   for(const b of [-1,1]){
     const x=.66*s+.087*b
     k.rod([x,.207,.048],[x,.207,.086],.017,0x74736d,.017,6)
   }
 }
}
function blossoms(k){
 const rand=rng(177)
 const groups=Array.from({length:7},()=>[[],[],[]])
 for(let j=0;j<36;j++){
   const a=j*2.398,r=.44+.265*rand(),h=.411+.492*rand()
   const stem=pt(r*.681,a,.021)
   const to=pt(r,a,h)
   k.rod(stem,to,.015,0x634431,.007,5)
   for(let i=0;i<12;i++){
     const t=.312+.666*(i/11)
     const az=a+2.396*i,c=cos(az),s=sin(az)
     const [x,y,z]=stem.map((f,idx)=>f+(to[idx]-f)*t)
     const w=.041,l=.122+rand()*.056
     const [P,F,S]=groups[Math.floor(rand()*4)]
     const n=P.length/3
     P.push(x,y,z,x+l*.5*c-s*w,y+l*.5*s+c*w,z+.076,x+l*.53*c,y+l*.53*s,z+.051,
         x+l*.46*c+s*w,y+l*.46*s-c*w,z+.065,x+l*c,y+l*s,z+.074)
     F.push(n,n+2,n+1,n+1,n+2,n+4,n,n+3,n+2,n+2,n+3,n+4)
     S.push(.711,.924,.858,1.039,1.215)
   }
   for(let i=0;i<5;i++){
     const [x,y,z]=to.map((q,j)=>q+(rand()-.5)*.138)
     for(let m=0;m<3;m++){
       const [p,f,s]=groups[4+Math.floor(rand()*3)]
       const a=i*2.3+2.094*m
       const b=p.length/3
       const l=.038+rand()*.027
       p.push(x,y,z,x+l*cos(a-.61),y+l*sin(a-.61),z+.041,x+l*.96*cos(a),y+l*.96*sin(a),z+.047,
         x+l*cos(a+.59),y+l*sin(a+.59),z+.043,x+l*1.4*cos(a),y+l*1.4*sin(a),z+.078)
       f.push(b,b+1,b+2,b+1,b+4,b+2,b,b+2,b+3,b+3,b+2,b+4)
       s.push(.652,.924,1.023,1.041,1.205)
     }
   }
 }
 groups.forEach(([p,f,s],i)=>mesh(k,p,f,[0x456624,0x6a8133,0x55702b,0x68823b,0xc53143,0xe35537,0xc84331][i],.769,.024,s))
}

export function shores(add,p){
 add('QuayStone',p.QuayStone,'Mineral',coping,{range:112})
 add('QuayBench',p.QuayBench,'Mineral',seat,{range:76})
 add('PoolBloom',p.PoolBloom,'Plain',blossoms,{range:76})
 add('Reed',p.Reed,'Plain',reeds,{range:67})
}
