// The detail anchors share the surveyed bases in SourceArt. Local axes
// are east, north, up. All dimensions are in metres.
import * as T from 'three'
import stair from '../source/east_flight.json' with {type:'json'}
import {printMark,finish} from '../source/precision.js'
const {cos,sin,PI}=Math
const frame=0x282f35,glass=0x394d60,steel=0xadb7be,white=0xf1efe5,cream=0xd2c6ad
const mint=0x5e9f98,green=0x275746,yellow=0xe9a213,red=0xc52335
const sides=[-1,1]
export const sites={
  CoffeeCorner:[-938.862,-394.873,1.696,0],
  EastArcade:[232.38,-529.92,0,0],
  EastTwoDoor:[-32.2,-345.54,0,0],
  EastTwoFlight:[stair.center[0]+stair.radius*cos(stair.footAngle),
                 stair.center[1]+stair.radius*sin(stair.footAngle),0,0],
  EastMarket:[123.38,-516.34,0,0]
}
function block(k,p,d,c,yaw=0,r=0){
 const g=new T.BoxGeometry(...d)
 g.rotateZ(yaw)
 k.paint(g,c,p)
 if(c===glass||r)finish(g,r||.216,c===glass?.51:.16)
}
function strip(k,a,b,w,h,c){
 const dx=b[0]-a[0],dy=b[1]-a[1]
 block(k,[(a[0]+b[0])/2,(a[1]+b[1])/2,a[2]],[Math.hypot(dx,dy),w,h],c,Math.atan2(dy,dx))
}
function col(k,x,y,z,H,r,c){
 k.rod([x,y,z],[x,y,z+H],r,c,r,48)
 for(const [a,b] of [[0,.062],[H-.115,H]])k.rod([x,y,z+a],[x,y,z+b],r+.022,cream,r+.022,42)
}
function sign(k,text,x,y,z,w,h,c,back=false){
 printMark(k,text,(a,b)=>[x+(a-.5)*w*(back?1:-1),y,z+(b-.5)*h],c)
}
function arc(k,r,a,b,z,w,h,c,cx=0,cy=0){
 const n=Math.ceil((b-a)*r/.38)

 // Generate the curved fascia in Z-up coordinates, including
 // both faces and the horizontal returns of the fascia.
 const pos=[],ix=[]
 for(let j=0;j<=n;j++){
   const t=a+(b-a)*j/n
   for(const [dr,dz] of [[-1,-1],[1,-1],[1,1],[-1,1]]){
     pos.push(cx+(r+dr*w/2)*cos(t),cy+(r+dr*w/2)*sin(t),z+h*dz/2)
   }
   if(!j)continue
   for(let m=0;m<4;m++){
     const l=(j-1)*4+m,q=(j-1)*4+(m+1)%4
     ix.push(l,q,q+4,q+4,l+4,l)
   }
 }
 const surface=new T.BufferGeometry()
 surface.setAttribute('position',new T.Float32BufferAttribute(pos,3))
 surface.setAttribute('uv',new T.Float32BufferAttribute(new Float32Array(pos.length/3*2),2))
 surface.setIndex(ix);surface.computeVertexNormals();k.paint(surface,c)

}
function trim(k,a,b,z,c,r=.042){
 k.rod([...a,z],[...b,z],r,c,r,12)
}
function coffee(k){
 const {box,rod}=k
 // Only joinery on the two sets of hinges. The corner pier, floor,
 // return and actual glass leaves now live in the shared structure.
 for(const h of sides){
   const hinge=[.904*h,.075],end=[.745*h,.923]
   for(const z of [.091,2.172])strip(k,[...hinge,z],[...end,z],.044,.065,frame)
   const x=.767*h
   for(const z of [.495,1.725])rod([x,.789,z],[.87*h,.789,z],.011,steel)
 }
 for(let j=0;j<5;j++)box([-2.68+1.34*j,.118,3.632],[.012,.012,.962],0x978e81)
 for(const z of [4.232,5.11,7.714,8.69])box([-.076,.059,z],[5.291,.055,.063],frame)
 for(const z of [3.672,4.388,6.884]){
   for(let j=0;j<5;j++)box([-3.439-j*1.375,-.347,z],[1.358,.035,.043],frame)
 }

 // Mitred return and rubber feet of the pavement display.
 for(const s of sides){
   box([2.17+s*.333,.218,.751],[.018,.107,1.394],frame,.004)
   rod([2.17+s*.243,.184,.061],[2.17+s*.243,.297,.019],.014,steel,.015,10)
 }
}
function eastOne(k,native=true){
 const {rod,box}=k
 const a=-1.523,b=.78,R=13.85
 // Continuous curved lintels, ribbon windows and rolled balcony returns.
 for(const [r,z,w,h,c] of [[R,1.113,.531,1.94,cream],[R+.45,5.19,2.1,.462,0xcf6950],
    [R+.479,10.999,2.119,.578,cream],[R+.094,2.102,.619,.117,white]])arc(k,r,a,b,z,w,h,c)
 for(let j=0;j<22;j++){
   const t=a+(b-a)*j/22,t2=a+(b-a)*(j+1)/22
   const point=(t,z)=>[R*cos(t),R*sin(t),z]
   for(const [z,h]of [[3.526,2.82],[8.068,5.11]]){
     strip(k,point(t,z),point(t2,z),.054,h,glass)
     rod(point(t,z-h/2),point(t,z+h/2),.044,frame)
   }
   if(j%4===0)col(k,(R+.488)*cos(t),(R+.488)*sin(t),.11,10.612,.304,0xaa3a27)
   if(j%2===0)for(let d=0;d<2;d++){
     const z=d?11.294:5.426,x=15.427*cos(t),y=15.427*sin(t)
     rod([x,y,z],[x,y,z+1.074],.04,d?0x7a635e:mint)
   }
 }
 for(const z of [2.971,4.055,6.91,8.137,9.412])arc(k,R+.037,a,b,z,.093,.079,frame)
 for(const z of [5.682,5.946,6.198,6.458,11.52,11.907,12.301])arc(k,15.431,a,b,z,.079,.073,z<7?mint:0x695e55)
 // Face towards the bend in the road, with lettering following the radius.
 arc(k,15.525,-1.154,-.458,5.194,.108,.513,0xf0bb51)
 printMark(k,'广工东一（1）楼食堂',(u,v)=>{
   const t=-1.128+u*.641
   return [15.607*cos(t),15.607*sin(t),5.016+v*.338]
 },0xb92825)
 const t=-1.216
 block(k,[15.786*cos(t),15.786*sin(t),5.27],[.292,1.416,1.71],white,t)
 for(const s of sides){
   block(k,[15.936*cos(t)-s*.564*sin(t),15.936*sin(t)+s*.564*cos(t),5.72],[.018,.171,.678],0xc3282c,t)
 }
 for(const z of [4.691,5.828])block(k,[15.632*cos(t),15.632*sin(t),z],[.363,1.184,.057],frame,t)
 printMark(k,'KFC',(u,v)=>[15.95*cos(t)-1.154*(u-.5)*sin(t),15.95*sin(t)+1.154*(u-.5)*cos(t),5.024+v*.491],0xc92b29)
 if(native)for(let j=0;j<19;j++)arc(k,R+.309,a,b,.266+j*.1,.021,.009,0xa29584)
 // A narrow curved planting trough, clear of the ground-floor entrance.
 arc(k,14.44,-1.39,-.24,1.026,.736,1.866,cream)
 arc(k,14.44,-1.39,-.24,1.988,.799,.093,white)
 arc(k,14.427,-1.39,-.24,2.04,.64,.042,0x54412e)
 if(native){
   // Carry the porcelain grid around the curved planter visible below KFC.
   for(let i=0;i<10;i++)arc(k,14.813,-1.39,-.24,.218+.181*i,.014,.01,0x998e7e)
   for(let i=0;i<94;i++){
     const t=-1.39+i*1.15/94
     rod([14.812*cos(t),14.812*sin(t),.124],[14.812*cos(t),14.812*sin(t),1.941],.005,0xa09786,.005,4)
   }
 }
 let state=897
 const rand=()=>{state=state*16807%2147483647;return state/2147483647}
 for(const col of [0x456721,0x658440,0x374f26,0x858e2d]){
   const points=[],faces=[]
   for(let i=0;i<(native?490:39);i++){
     const a=-1.38+1.132*rand(),r=14.416+.41*(rand()-.5)
     const height=(.18+.359*(.5+.5*cos(a*43)))*(.55+.47*rand())
     const x=r*cos(a),y=r*sin(a),slope=.18*(rand()-.5)
     if(native)rod([x,y,2.04],[x+slope,y,2.04+height],.006,0x46522a,.002,4)
     for(let j=0;j<9;j++){
       const u=rand()*6.283,c=cos(u),s=sin(u),f=.07+j*.11
       const X=x+slope*f,Y=y,Z=2.04+height*f
       const l=(.063+.084*rand())*(native?1:1.93),w=(.015+.031*rand())*(native?1:2.38),p=points.length/3
       points.push(X,Y,Z,X+c*l*.5-s*w,Y+s*l*.5+c*w,Z+.041,
         X+c*l*.54,Y+s*l*.54,Z+.032,X+c*l*.5+s*w,Y+s*l*.5-c*w,Z+.042,
         X+c*l,Y+s*l,Z+.062-l*.27)
       faces.push(p,p+2,p+1,p,p+3,p+2,p+2,p+4,p+1,p+2,p+3,p+4)
     }
   }
   const g=new T.BufferGeometry()
   g.setAttribute('position',new T.Float32BufferAttribute(points,3))
   g.setAttribute('uv',new T.Float32BufferAttribute(new Float32Array(points.length/3*2),2))
   g.setIndex(faces);g.computeVertexNormals();k.paint(g,col)
 }
 if(native)for(let j=0;j<156;j++){
   const t=a+(b-a)*j/156
   rod([(R+.304)*cos(t),(R+.304)*sin(t),.181],[(R+.304)*cos(t),(R+.304)*sin(t),1.997],.0045,0x968d81,.0045,4)
 }
}
function second(k){
 const {box,rod}=k
 // Concentric soffit blades follow the east wall, not a second facade.
 // The origin is the door at (-32.20, -345.54); +Y here points north.
 const center=[-34.575,3.797]
 const point=(a,r,z)=>[center[0]+r*cos(a),center[1]+r*sin(a),z]
 const along=(v,r,z)=>point(Math.asin((v-center[1])/r),r,z)
 for(const [z,r]of [[4.762,36.682],[10.595,37.447]]){
   for(let i=-61;i<123;i++){
     const a=i*.00568
     const p=point(a,34.079,z),q=point(a,r,z)
     const a0=p[1]>-4.73&&p[1]<4.73?point(a,35.77,z):p
     strip(k,a0,q,.062,.086,i%17?0x8b9294:0x936b55)
     if(i%7===0)strip(k,[a0[0],a0[1],z-.051],[q[0],q[1],z-.051],.071,.017,white)
   }
 }
 // Keep the return behind the stair clear, including its headroom.
 for(let i=0;i<16;i++){
   const v=-6.9+i*1.397
   if(v>14.2&&v<18.34)continue
   const a=along(v,34.189,5.315),b=along(v,34.189,10.57)
   rod(a,b,.033,frame,.033,10)
 }
 printMark(k,'welcome',(u,v)=>along(-3.916+u*5.22,34.272,7.239+.674*v),white)
 printMark(k,'东二二楼食堂欢迎您',(u,v)=>along(-4.372+u*8.745,34.262,6.593+.358*v),white)
 for(const s of sides){
   // Anchored, outward opening handles and two wide brass reveals.
   for(const gap of [4.59,3.816]){
     box([1.026,s*gap,2.066],[.23,.13,2.873],0x805e46,.013)
     box([1.15,s*gap,2.064],[.027,.033,2.856],0xffddac)
   }
   for(const y of [2.711,3.43]){
     rod([.313,y*s,1.306],[.313,y*s,2.41],.023,steel)
     for(const h of [1.425,2.281])rod([.207,y*s,h],[.313,y*s,h],.018,steel)
   }
   for(let j=0;j<2;j++){
     const y=s*(5.38+j*.807)
     for(const d of [-1,1]){
       box([.673,y+d*.353,1.338],[.035,.019,1.938],steel,.005)
       rod([.654,y+d*.352,.181],[.654,y+d*.352,.425],.017,steel,.017,10)
     }
   }
 }
 for(const w of [9.31,7.741])box([1.138,0,3.539],[.053,w,.052],0xefbd8d,.01)
}

function flight(k){
 // Sketch the trim in the same radial coordinate system as the collision
 // mesh. The placement is the centre of the first nosing; local Y is north.
 const {radius,footAngle,halfWidth,tread,rest,foot,floor,flights}=stair
 const at=(s,w,z)=>{
   const a=footAngle-s/radius
   return [(radius+w)*cos(a)-radius*cos(footAngle),radius*sin(footAngle)-(radius+w)*sin(a),z]
 }
 const rise=(floor-foot)/flights.reduce((a,b)=>a+b,0)
 let s=0,z=foot
 for(const [i,n] of flights.entries()){
   if(i)s+=rest
   for(let j=0;j<n;j++){
     z+=rise
     for(const d of [.068,.083]){
       strip(k,at(s+d,-halfWidth+.085,z+.002),at(s+d,halfWidth-.085,z+.002),.008,.005,0x777d7a)
     }
     if(j===0||j===n-1)for(let l=-4;l<=4;l++){
       strip(k,at(s+.114,l*.472-.029,z+.002),at(s+.114,l*.472+.029,z+.002),.021,.005,0xf2ca65)
     }
     s+=tread
   }
   for(const h of sides){
     const w=h*(halfWidth+.121)
     k.rod(at(s-.044,w,z+.887),at(s-.044,w+h*.009,z+.887),.033,steel,.029,8)
     k.rod(at(s-.044,w,z),at(s-.044,w,z+.864),.005,0xb58c2b,.005,6)
   }
 }
}

function market(k){
 // The shared mesh owns the stair, balcony, commercial signs and posts.
 // These are the curved pipe returns, grilles and vending machine hardware.
 const {box,rod,tube}=k
 for(const side of sides){
   const x=side*6.07
   for(const z of [1.123,4.847]){
     tube([[x,.85,z+.175],[x,.85,z+.043],[x-side*.061,.85,z],[x-side*.487,.85,z],
        [x-side*.559,.932,z],[x-side*.559,1.102,z]],.04,0x9c4842,19,10)
     for(const h of [.092,.429])
       rod([x-h*side,.85,z],[x-(h+.053)*side,.85,z],.052,steel,.052,10)
   }
   for(let j=0;j<79;j++){
     const a=side*(5.24+j*.157)
     for(const h of [.695,3.377,5.087,7.55])
       box([a,1.017,h],[.012,.021,.597],0xa9a799)
   }
   for(const z of [4.54,8.755]){
     for(let n=0;n<8;n++){
       const a=side*(5.141+12.656*n/7)
       rod([a,-1.632,z-.032],[a,-1.632,z+.023],.076,0xaea894,.058,12)
     }
   }
 }
 box([3.56,.072,.477],[.692,.026,.034],0x272c2e,.004)
 for(let j=0;j<6;j++){
   const x=3.18+j*.154
   rod([x,.092,.519],[x,.059,.519],.019,steel,.019,12)
 }
 // Painted concrete stops immediately in front of the commercial centre.
 for(const x of [-15.6,-10.7,-5.2,5.2,10.6,15.7]){
   for(let i=0;i<6;i++){
     const outline=new T.Shape([[-.19,.145],[.19,.145],[.134,.51],[.094,.54],[-.094,.54],[-.134,.51]].map(p=>new T.Vector2(...p)))
     const g=new T.ExtrudeGeometry(outline,{depth:.172,bevelEnabled:false})
     g.rotateY(PI/2).rotateX(PI/2)
     k.paint(g,i%2===0?0x3c4140:0xd8ad35,[x-.516+i*.172,-4.063,0])
   }
 }

}
export function addFacades(make,native=true){
 const parts={CoffeeCorner:coffee,EastArcade:k=>eastOne(k,native),EastTwoDoor:second,EastTwoFlight:flight,EastMarket:market}
 for(const [name,build] of Object.entries(parts))make(name,build)
}
