import {arc,stone,rng,sin,cos,pt,tint,spin,element,mesh,sweep,tau,between} from './profiles.mjs'

const steel=0x606460
function band(k,r,a,b,d,z,c=0xb0aa9b){
 const n=Math.ceil((b-a)*r/.736)
 for(let j=0;j<n;j++){
   const u=a+(b-a)*j/n,v=a+(b-a)*(j+1)/n
   stone(k,u+.0002,v-.0002,r,r+d,z-.064,.066,tint(c,.966+.023*((j*11)%4)),.007)
 }
}

export function hardscape(k){
 const a=-1.455,b=.442
 // The last red pier is over the lower promenade, 389 mm below the
 // level of the other bases. Give it the returned stone shoe.
 spin(k,2.07,-17.21,[[.005,.116],[.537,.116],[.554,.182],[.55,.217],[.513,.245],
  [.492,.496],[.491,.524],[.486,.553],[.454,.588],[.406,.588],[.406,.142]],0xbaae98,44,.7,.025)
 spin(k,2.07,-17.21,[[.408,.542],[.476,.542],[.476,.556],[.46,.597],[.411,.597]],0x9a4135,36)
 // The side return is seen from below on the lower promenade; stitch its
 // bottom support to the existing stair and cap both stage edges.
 for(const x of [-5.762,-1.01]){
    const wall=[[-18.098,.114],[-13.773,.114],[-13.773,.733],[-18.098,.654]]
    sweep(k,wall,1,(u,y,z)=>[x+.004+u*.18,y,z],0xd2c6af)
    for(let j=0;j<4;j++)element(k,[x+.094,-15.917,.167+.121*j],[.187,4.201,.008],0x928572)
 }
 // The garden is on uneven ground. A returned plinth and a divided cap
 // continue underneath the outer edge following the existing alignment.
 const corners=[[-.351,-18.026],[-.351,-20.08]]
 for(let i=1;i<=12;i++){
   const a=i*Math.PI/24
   corners.push([-.351+1.294*(1-cos(a)),-20.08-1.294*sin(a)])
 }
 corners.push([4.652,-21.374],[4.652,-17.74],[-.351,-17.74],[-.351,-18.026])
 for(let i=1;i<corners.length;i++){
   const v=corners[i-1],w=corners[i]
   between(k,[...v,.224],[...w,.224],.162,.443,0x979080)
   between(k,[...v,.462],[...w,.462],.159,.109,0xaea287)
   if(i>=15){
    between(k,[...v,.552],[...w,.552],.19,.078,0xd7cfbb,.012)
    const segs=Math.max(1,Math.round(Math.hypot(w[0]-v[0],w[1]-v[1])/.232))
    for(let j=1;j<segs;j++){
     const x=v[0]+(w[0]-v[0])*j/segs,y=v[1]+(w[1]-v[1])*j/segs
     element(k,[x,y,.316],[.007,.166,.383],0x68615b,Math.atan2(w[1]-v[1],w[0]-v[0]))
    }
   }
 }
 // The outer kerb includes a dropped nose. The drainage channel follows
 // the different radius of the wing, not the outline of the road.
 arc(k,[[18.383,.026],[18.695,.017],[18.686,.121],[18.673,.132],[18.382,.141]],a,b,0x88867d)
 arc(k,[[14.78,.121],[18.569,.123],[18.569,.148],[14.78,.148]],a,b,0x817f74)
 band(k,18.45,a,b,.244,.154)
 // Soil and continuous wall behind the articulated stone coping.
 const f=-1.185,g=-.201
 for(const r of [18.908,20.061]){
   arc(k,[[r,-.004],[r+.163,-.004],[r+.163,.451],[r,.451]],f,g,0xa69e8d)
   band(k,r-.031,f,g,.226,.49,0xc0b8a4)
   arc(k,[[r-.014,.391],[r+.172,.391],[r+.182,.431],[r-.014,.431]],f,g,0x68645a)
 }
 arc(k,[[19.029,.017],[20.08,.017],[20.08,.408],[19.029,.408]],f,g,0x564a34)
 for(const t of [f,g]){
   between(k,pt(18.923,t,.231),pt(20.208,t,.231),.176,.441,0xada695,.019)
   between(k,pt(18.89,t,.459),pt(20.239,t,.459),.236,.071,0xd4cebc,.014)
 }
 // The existing tree is outside the arc and has its own octagonal kerb.
 const x=17.928,y=-17.8
 for(let j=0;j<12;j++){
   const path=[[.99,.006],[1.166,.006],[1.166,.098],[1.151,.116],[.997,.116],[.99,.107]]
   sweep(k,path,3,(t,r,z)=>[x+r*cos((j+.009+t*.982)*tau/12),y+r*sin((j+.009+t*.982)*tau/12),z],0x9c9d8f)
 }
 spin(k,x,y,[[.21,.018],[.986,.018],[.986,.057],[.19,.057]],0x493e31,36,.86,.01)
}
export function pavements(k){
 const a=-1.455,b=.442,random=rng(55113)
 // Individual voussoirs. The middle course is turned half a pitch, and
 // the last two courses sit either side of a 124 mm stainless slot drain.
 for(let j=0;j<7;j++){
   const r=14.832+j*.47
   const n=Math.ceil((b-a)*(r+.23)/.716)
   const step=(b-a)/n
   for(let i=0;i<n+(j%2);i++){
     const u=Math.max(a,a+step*(i-(j%2)*.5)),v=Math.min(b,a+step*(i+1-(j%2)*.5))
     if(v-u<.003)continue
     const c=tint(j===0||j===6?0x95978e:0xc8c5b7,.895+.147*random())
     stone(k,u+.00016,v-.00016,r+.004,r+.468,.148,.013+random()*.003,c,.004)
   }
 }
 band(k,18.255,a,b,.184,.159,0x95948b)
 arc(k,[[18.135,.145],[18.249,.145],[18.249,.153],[18.135,.153]],a,b,0x333934)
 for(const r of [18.132,18.25])arc(k,[[r-.004,.145],[r+.007,.145],[r+.007,.164],[r-.004,.164]],a,b,steel,.39,.72)
 const bars=Array.from({length:923},(_,i)=>i)
 for(const j of bars){
   const t=a+(b-a)*j/bars.length
   element(k,pt(18.189,t,.158),[.109,j%18?.014:.037,.012],j%18?0x80837c:0x4c5554,t,0,.41,.73)
   if(!(j%18))for(const r of [18.157,18.226]){
     const [x,y]=pt(r,t,0)
     k.rod([x,y,.163],[x,y,.168],.008,0x939485,.007,6)
   }
 }
 // Recessed expansion joints, a folded base and a continuous upper return.
 arc(k,[[14.795,.138],[14.86,.138],[14.86,.334],[14.845,.352],[14.795,.352]],-1.568,.647,0x686458)
 arc(k,[[14.79,.357],[14.804,.357],[14.804,1.937],[14.79,1.937]],-1.568,.647,0x8b7d69)
 for(let i=0;i<154;i++){
   const u=-1.568+i*2.215/154,v=-1.568+(i+1)*2.215/154
   for(let j=0;j<8;j++){
     const z=.36+.197*j
     const C=tint(0xdfd3bc,(.93+.077*random())*(j===0?.88:1))
     arc(k,[[14.798,z],[14.816,z],[14.821,z+.004],[14.821,z+.188],
            [14.816,z+.192],[14.798,z+.192]],u+.00018,v-.00018,C,.62,.032,.04)
   }
 }
 band(k,14.54,-1.566,.647,.326,2.038,0xe1dbc8)
 for(let j=0;j<10;j++){
   const w=-1.49+j*.196,p=pt(14.85,w,.42)
   k.rod(pt(14.808,w,.419),pt(14.858,w,.419),.041,0x746d5f,.051,12)
   k.rod(p,pt(14.863,w,.42),.039,0x2d302b,.04,12)
 }
}
export function servicework(k){
 const pipe=0x9ea7ab,strap=0x777770
 // A rectangular rain leader bends around the deep canopy, changes
 // direction on two mitred offsets, then returns to the service wall.
 function duct(xy,route,width,depth,angle){
   const u=[cos(angle),sin(angle)],v=[-u[1],u[0]]
   const d=width/2,e=depth/2,r=.057
   const corners=[]
   for(let j=0;j<4;j++){
    for(let i=0;i<=5;i++){
     const a=(j+i/5)*tau/4
     corners.push([(j===0||j===3?1:-1)*(d-r)+r*cos(a),(j<2?1:-1)*(e-r)+r*sin(a)])
    }
   }
   const ring=(j,t)=>corners.map(([a,b])=>{
     const [l,z,tilt]=route[j]
     const q=a*cos(tilt),s=a*sin(tilt)
     return [xy[0]+u[0]*(l+q)+v[0]*b*t,xy[1]+u[1]*(l+q)+v[1]*b*t,z+s]
   })
   const pos=[],ix=[]
   for(let j=0;j<route.length;j++){
     const row=ring(j,1)
     for(let a=0;a<row.length;a++){
       const cur=pos.length/3,prev=cur-row.length
       pos.push(...row[a])
       if(j){
         const b=(a+1)%row.length-a
         ix.push(prev,prev+b,cur,prev+b,cur+b,cur)
       }
     }
     if(j&&j<route.length-1&&route[j][3]){
       const loop=ring(j,1.042)
       k.tube([...loop,loop[0]],.014,strap,32,6)
     }
   }
   mesh(k,pos,ix,pipe,.435,.68)
 }
 const th=-.176
 duct(pt(15.81,th,0),[[.04,11.51,0],[1.72,11.51,-1.32],[2.22,11.44,-.71],[2.54,11.19,-.31],[2.578,10.879,0,1],[2.578,9.881,0,1],[2.578,8.716,0,1],[2.578,7.338,0,1],[2.578,6.072,0,1],[2.578,5.562,0,1],[2.577,4.831,0],[2.424,4.613,-.457],[2.133,4.432,-1.157],[1.366,4.414,-1.569,1],[.654,4.406,-1.57,1],[-1.304,4.399,-1.57]],.404,.538,th)
 for(const z of [5.341,10.855]){
   for(const d of [-.024,.024]){
     const a=th+d
     k.rod(pt(17.923,a,z),pt(18.469,a,z),.031,strap,.031,10)
   }
 }
 // Secondary carrier channels, edge strips and expansion seals under the
 // round slab, with suspended hangers behind the fascia.
 for(const h of [4.994,10.524]){
   const upper=h>6,inner=upper?15.629:13.925
   for(let i=0;i<15;i++){
     const rad=inner+(17.67-inner)*(i+.5)/15.
     const w=upper?.049:.065
     arc(k,[[rad-w,h-.047],[rad+w,h-.047],[rad+w,h-.009],[rad-w,h-.009]],-1.56,.84,i%5===4?0xb1ac9e:0xd8d3c4,.56,.26,.026)
   }
   for(let i=0;i<98;i++){
     const t=-1.538+i*.0244
     const r=17.628
     element(k,pt(r,t,h-.111),[.047,.04,.221],0x666e6c,t)
     if(i%7===5){
       const p=pt(17.045,t,0)
       spin(k,p[0],p[1],[[.094,h-.058],[.12,h-.07],[.118,h-.104],[.087,h-.104],[.083,h-.078]],0x97978b,26)
       k.rod([p[0],p[1],h-.104],[p[0],p[1],h-.094],.083,0xeee7d2,.083,24)
     }
   }
 }
}
