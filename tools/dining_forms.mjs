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

 // Pavement board at the pillar, on the landing rather than the steps.
 box([2.17,.201,.738],[.665,.098,1.367],frame,.014)
 box([2.17,.258,.746],[.626,.038,1.312],0x1570b7,.004)
 for(let j=0;j<3;j++){
   const x=1.971+j*.19
   rod([x,.289,.372],[x,.289,.665],.071,[0x5c2c1e,0xf6e5c1,0xf0bc41][j],.085,15)
   rod([x,.289,.665],[x,.289,.68],.091,white)
 }
 for(const [z,w] of [[1.252,.51],[1.124,.381],[1,.442],[.857,.486]])box([2.18,.282,z],[w,.007,.051],white)
}
function eastOne(k){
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
 printMark(k,'KFC',(u,v)=>[15.95*cos(t)-1.154*(u-.5)*sin(t),15.95*sin(t)+1.154*(u-.5)*cos(t),5.024+v*.491],0xc92b29)
 for(let j=0;j<19;j++)arc(k,R+.309,a,b,.266+j*.1,.021,.009,0xa29584)
 // A narrow curved planting trough, clear of the ground-floor entrance.
 arc(k,14.44,-1.39,-.24,1.026,.736,1.866,cream)
 arc(k,14.44,-1.39,-.24,1.988,.799,.093,white)
 arc(k,14.427,-1.39,-.24,2.04,.64,.042,0x54412e)
 let state=897
 const rand=()=>{state=state*16807%2147483647;return state/2147483647}
 for(const col of [0x456721,0x658440,0x374f26,0x858e2d]){
   const points=[],faces=[]
   for(let i=0;i<490;i++){
     const a=-1.38+1.132*rand(),r=14.416+.41*(rand()-.5)
     const height=(.18+.359*(.5+.5*cos(a*43)))*(.55+.47*rand())
     const x=r*cos(a),y=r*sin(a),slope=.18*(rand()-.5)
     rod([x,y,2.04],[x+slope,y,2.04+height],.006,0x46522a,.002,4)
     for(let j=0;j<9;j++){
       const u=rand()*6.283,c=cos(u),s=sin(u),f=.07+j*.11
       const X=x+slope*f,Y=y,Z=2.04+height*f
       const l=.063+.084*rand(),w=.015+.031*rand(),p=points.length/3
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
 for(let j=0;j<156;j++){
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
     box([.574,y,1.306],[.109,.751,2.144],frame,.042)
     box([.644,y,1.364],[.031,.69,1.901],j?0xe7cfaa:0xa43735,.008)
     for(let r=0;r<5;r++)box([.667,y,2.115-r*.103],[.011,.515-r*.027,.023],j?red:white)
     rod([.665,y,1.08],[.683,y,1.08],.293,white,.29,34)
     rod([.683,y,1.08],[.694,y,1.08],.262,0xaf6131,.26,32)
     for(const h of sides)box([.572,y+h*.322,.214],[.577,.066,.089],frame,.006)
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
 const {box,rod}=k
 // The measured centre projects roughly a metre beyond the two wings.
 for(const h of sides){
   const x=h*11.525
   for(const z of [2.206,6.252]){
     box([x,.787,z],[12.799,.121,3.897],0xc2beb0)
     box([x,.688,z],[7.219,.111,1.73],frame)
     for(let i=0;i<5;i++)block(k,[x+(i-2)*1.397,.614,z],[1.348,.078,1.623],
       z>4&&h>0?0x857547:glass,0,.328)
     for(let i=0;i<57;i++)box([x-6.216+i*.222,.719,z+1.492],[.008,.009,.894],0x999689)
   }
   for(const z of [4.241,8.473]){
     box([x,-.253,z],[12.987,2.957,.543],cream)
     for(const r of [.44,.711,1.017])trim(k,[x-6.458,-1.651],[x+6.458,-1.651],z+r,white)
     for(let j=0;j<7;j++)rod([x-6.41+j*2.139,-1.651,z+.231],[x-6.41+j*2.139,-1.651,z+1.056],.043,white)
   }
   const y=-1.946
   box([4.726*h,y,2.037],[.686,.735,3.877],0xcd8b13,.029)
   rod([h*6.03,.34,.189],[h*6.03,.34,7.94],.071,0x9e4235)
   rod([h*15.82,.46,.189],[h*15.82,.46,8.104],.086,white)
   for(const z of [.45,2.82,5.1,7.497])rod([h*6.03,.34,z],[h*6.03,.34,z+.113],.087,0x853835)
 }
 // Existing shell remains the backdrop. Nothing obstructs the actual path.
 for(const side of sides){
   for(const z of [4.577,4.853,5.162])trim(k,[side*4.982,-2.318],[side*4.982,-1.612],z,white)
   box([side*4.94,-.917,2.027],[.172,2.159,3.866],0x947346)
 }
 box([0,-.794,4.169],[10.19,3.216,.511],cream)
 box([0,-2.429,3.862],[10.155,.211,1.113],0xd19419,.041)
 sign(k,'东区商业中心',0,-2.557,3.848,8.15,.755,white,true)
 // A dogleg flight within the central recess. Each tread bears on the
 // inclined stringer. The upper return disappears behind the fascia.
 box([0,-.23,1.892],[8.937,.08,3.574],0x716964)
 box([-.553,-.295,2.117],[5.981,.072,3.576],0x45423e)
 box([-.53,-.48,1.915],[5.907,.753,.154],0x999792,.016)
 const post=(x,y,z)=>rod([x,y,z],[x,y,z+.897],.018,steel,.018,9)
 for(let i=0;i<10;i++){
   const y=-2.74+.208*i,z=.305+.184*i
   box([1.061,y,z-.069],[2.586,.22,.138],0x827e78,.005)
   box([1.061,y-.09,z+.001],[2.578,.033,.009],0xb4b1a9)
   box([1.061,y+.098,z-.194],[2.578,.039,.118],0x706c65)
   if(i%2===0)for(const h of [-.203,2.326])post(h,y,z)
 }
 for(const x of [-.202,2.326]){
   for(const d of [.34,.62,.914])
     rod([x,-2.775,.289+d],[x,-.774,2.044+d],d>.8?.026:.011,steel)
   rod([x,-2.74,.15],[x,-.844,1.784],.09,0x8e8980)
 }
 for(let i=0;i<10;i++){
   const x=-.269-i*.258,z=2.052+i*.184
   box([x,-.548,z-.067],[.271,.554,.134],0x958e84,.007)
   box([x+.118,-.548,z-.094],[.034,.55,.211],0x87817b)
   if(i%2===0)post(x,-.831,z)
 }
 for(const dz of [.313,.593,.909])rod([-.182,-.83,1.998+dz],[-2.691,-.83,3.817+dz],.016,steel)
 box([-3.554,-.324,1.381],[1.027,.173,2.505],frame,.014)
 box([-3.557,-.418,1.396],[.898,.028,2.385],0x4d5555)
 box([-3.887,-.462,1.348],[.036,.044,.426],steel,.008)
 box([3.508,-.536,1.165],[1.181,.619,2.059],0x912939,.034)
 for(let i=0;i<4;i++){
   box([3.507,-.85,1.801-.327*i],[.887,.027,.186],0xb96d5e)
   for(let j=0;j<5;j++)box([3.21+j*.147,-.872,1.8-.327*i],[.066,.008,.144],white)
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

 for(const z of [4.725,5.015,5.304,8.956,9.261,9.52])trim(k,[-5.073,-2.305],[5.073,-2.305],z,white)
 for(let j=0;j<=5;j++)rod([-5.05+2.021*j,-2.305,4.476],[-5.05+2.021*j,-2.305,5.342],.044,white)
 box([0,-.684,8.518],[10.163,3.263,.421],cream)
 const shops=[[-10.32,5.933,'飞达眼镜  101 快印',0x1e608b],[-5.308,3.921,'图文广告',0xa54848],[-1.295,3.891,'布克造型',0x2d6393],
   [2.824,4.07,'电脑手机维修中心',0xa52a32],[11.391,12.857,'SUNSHINE  西亚兴安生活超市',0xb77d42]]
 for(const [x,w,name,c] of shops){
   const y=Math.abs(x)>6?-1.866:-2.423
   box([x,y,8.159],[w,.263,.971],white,.018)
   box([x,y-.132,8.159],[w-.076,.038,.874],c)
   sign(k,name,x,y-.17,8.164,w*.897,.521,white,true)
 }
}
export function addFacades(make){
 for(const [name,build] of Object.entries({CoffeeCorner:coffee,EastArcade:eastOne,EastTwoDoor:second,EastTwoFlight:flight,EastMarket:market}))make(name,build)
}
