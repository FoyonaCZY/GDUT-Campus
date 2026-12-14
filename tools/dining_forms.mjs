// The detail anchors share the surveyed bases in SourceArt. Local axes
// are east, north, up. All dimensions are in metres.
import * as T from 'three'
import {printMark,finish} from '../source/precision.js'
const {cos,sin,PI}=Math
const frame=0x282f35,glass=0x394d60,steel=0xadb7be,white=0xf1efe5,cream=0xd2c6ad
const mint=0x5e9f98,green=0x275746,yellow=0xe9a213,red=0xc52335
const sides=[-1,1]
export const sites={
  CoffeeCorner:[-938.862,-394.873,1.696,0],
  EastArcade:[232.38,-529.92,0,0],
  EastTwoDoor:[-32.2,-345.54,0,0],
  EastTwoFlight:[-19.15,-356.30,0,0],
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
 col(k,2.91,.093,-.456,9.48,.396,cream)
 // Black-framed double leaves swing out. The handles sit inside the rails.
 for(const h of sides){
   const hinge=[.904*h,.075],end=[.745*h,.923]
   for(const z of [.091,2.172])strip(k,[...hinge,z],[...end,z],.041,.079,frame)
   for(const q of [hinge,end])box([...q,1.13],[.052,.055,2.17],frame,.004)
   const x=.799*h
   rod([x+.078*h,.798,.403],[x+.078*h,.798,1.84],.014,steel)
   for(const z of [.495,1.725])rod([x,.769,z],[x+.078*h,.798,z],.011,steel)
 }
 box([0,.123,3.731],[5.52,.258,1.18],0xf1efec)
 for(let j=0;j<5;j++)box([-2.68+1.34*j,.254,3.732],[.013,.009,1.166],0x978e81)
 // Recessed upper cafe, turning the corner into the projecting gallery.
 for(let j=0;j<6;j++){
   const x=2.56-(j+.5)*.865
   block(k,[x,.026,6.504],[.863,.036,4.464],j%3===0?0x475970:glass,0,.212)
   box([x+.43,.057,6.505],[.052,.057,4.498],frame)
 }
 for(const z of [4.33,5.109,7.715,8.672])box([-.063,.059,z],[5.33,.081,.063],frame)
 box([-.066,.091,8.135],[5.327,.087,.735],0x1a2338)
 sign(k,'luckin coffee',.231,.147,8.132,3.809,.432,white)
 sign(k,'瑞幸咖啡',-2.18,.147,8.132,.738,.173,white)
 for(const x of [-2.78,-3.71,-4.65,-5.57,-6.48,-7.39,-8.31]){
   block(k,[x,-.116,6.5],[.925,.048,4.415],glass,0,.257)
   box([x+.457,-.058,6.508],[.052,.095,4.477],frame)
 }
 for(const z of [4.33,6.278,7.916,8.66])box([-5.55,-.054,z],[6.535,.062,.059],frame)
 for(const z of [3.442,3.719,4.002,4.294]){
   trim(k,[-2.71,.094],[-2.71,1.34],z,green)
   trim(k,[-2.71,1.34],[-9.39,1.34],z,green)
 }
 for(let j=0;j<=5;j++)rod([-2.71-j*1.327,1.34,3.209],[-2.71-j*1.327,1.34,4.323],.046,green)
 box([-5.997,.57,3.034],[6.738,1.578,.583],0xe2dfd5)
 box([-2.667,.594,3.018],[.105,1.59,.612],white)
 box([-3.2,.146,8.994],[12.14,2.71,.41],cream)
 for(const z of [9.391,9.684,9.984])trim(k,[2.8,1.313],[-9.2,1.313],z,green)
 for(let j=0;j<=8;j++)rod([2.8-j*1.5,1.313,9.181],[2.8-j*1.5,1.313,9.985],.034,green)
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
 // Tangent at the eastern public door. The opening and player route are
 // independent of the external stair flight further north.
 const C=-31.6,R=32.05
 for(const z of [4.769,10.609]){
   const span=z<6?.257:.394,reach=z<6?2.18:2.83
   for(let i=-Math.floor(span*149);i<=Math.floor(span*149);i++){
     const t=i/149
     const a=[C+R*cos(t),R*sin(t),z],b=[C+(R+reach)*cos(t),(R+reach)*sin(t),z]
     strip(k,a,b,.077,.113,i%11===0?0x9b6048:0x817f77)
     if(i%6===0)strip(k,[a[0],a[1],z-.063],[b[0],b[1],z-.063],.075,.021,white)
   }
   arc(k,R+reach,-span,span,z-.012,.099,.166,0xa6a49e,C)
 }
 for(const z of [5.464,5.767,6.057,6.356]){
   arc(k,34.184,-.24,.25,z,.078,.077,0x25423b,C)
 }
 for(let j=-4;j<=4;j++){
   const t=j*.057
   rod([C+34.184*cos(t),34.184*sin(t),5.203],[C+34.184*cos(t),34.184*sin(t),6.38],.034,green)
 }
 const curve=(t,z,r=R)=>[C+r*cos(t),r*sin(t),z]
 for(let i=-6;i<6;i++){
   const t=i*.047
   strip(k,curve(t,7.976),curve(t+.047,7.976),.043,5.268,i%4?glass:0x33445b,.194)
   rod(curve(t,5.327,R+.034),curve(t,10.614,R+.034),.047,frame)
 }
 for(const z of [6.492,7.536,8.768,9.777])arc(k,R+.052,-.282,.282,z,.117,.079,frame,C)
 printMark(k,'welcome',(u,v)=>curve(-.117+.15*u,7.584+.696*v,R+.205),white)
 printMark(k,'东二二楼食堂欢迎您',(u,v)=>curve(-.132+.252*u,6.63+.433*v,R+.204),white)
 box([1.164,0,4.082],[.261,9.688,1.156],0x554238,.036)
 printMark(k,'东二一楼食堂  ②号门',(u,v)=>[1.308,(u-.5)*6.445,3.813+.537*v],white)
 for(const side of sides){
   // Paired rippled brass reveals with warm strip inserts.
   for(const gap of [4.615,3.818]){
     box([1.156,side*gap,1.952],[.37,.252,3.35],0x785439,.017)
     box([1.352,side*gap,1.952],[.027,.068,3.35],0xffe2ab)
   }
   for(const y of [2.733,3.414])rod([1.025,y*side,1.092],[1.025,y*side,2.36],.024,steel)
 }
 for(const [w,z] of [[9.295,3.58],[7.672,3.281]]){
   box([1.142,0,z],[.406,w,.175],0x6e4537)
   box([1.358,0,z-.014],[.012,w,.049],0xffedc6)
 }
 // The slim reveal stops before the existing broad doorway.
 for(const h of sides)for(let j=0;j<2;j++){
   const y=h*(5.06+j*.795)
   box([1.088,y,1.379],[.095,.756,2.19],frame,.044)
   box([1.144,y,1.379],[.018,.721,2.15],j%2?0x972437:0xe6d6b2,.009)
   for(let r=0;r<5;r++)box([1.159,y,2.247-r*.103],[.011,.528-r*.031,.03],j%2?white:red)
   rod([1.147,y,1.08],[1.166,y,1.08],.317,white,.309,32)
   rod([1.166,y,1.08],[1.174,y,1.08],.279,0xb5692e,.274,32)
 }
}
function flight(k){
 const {rod,box}=k
 // Keep the real stair collision in the original map. The ochre side
 // panels follow the surveyed 10.04 m run and the landing at 5.28 m.
 for(const h of sides){
   const points=[[0,.18],[0,1.04],[-3.25,2.721],[-3.79,2.721],[-7.04,4.404],
     [-7.52,4.404],[-10.04,5.92],[-12.69,5.92],[-12.69,4.762],[-10.04,4.762],[-.79,.18]]
   const shape=new T.Shape(points.map(p=>new T.Vector2(...p)))
   const side=new T.ExtrudeGeometry(shape,{depth:.162,bevelEnabled:true,bevelSize:.014,bevelThickness:.012,bevelSegments:3})
   side.rotateX(PI/2)
   k.paint(side,0xf0a20a,[0,h*2.416+.081,0])
   for(let j=1;j<8;j++)rod([points[j][0],h*2.416,points[j][1]+.027],
     [points[j+1][0],h*2.416,points[j+1][1]+.027],.044,0x393b41,.044,12)
 }
 for(let j=0;j<32;j++){
   const x=-.31375*j,z=.18+5.1*(j+1)/32+.016
   box([x-.045,0,z],[.024,4.59,.006],0x898884)
   box([x-.092,0,z],[.026,4.59,.006],0xb3ada1)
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
