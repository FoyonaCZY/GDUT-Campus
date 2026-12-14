// Shared-bike studies from the supplied three-view and component references.
// Dimensions not shown in the photographs are fitted to the wheelbase.
import * as T from 'three'
import {suspension,handle,saddle} from './precision.js'
const {PI,sin,cos,abs,sqrt}=Math,tau=PI*2
const sides=[-1,1]
const yellow=0xffbd05,ink=0x1f2124,white=0xeeeae0,steel=0xadb7be,silver=0xc9c5bb
export const special=id=>id===4||id===5||id===7
const cubic=(a,b,v)=>T.MathUtils.smoothstep(v,a,b)
const pow=(x,n)=>Math.sign(x)*abs(x)**n
export function castWheel(k,shape,R){
 const {rod,arc}=k
 const r=R-.044
 arc(0,0,0,r-.005,.014,yellow)
 // Five hollow cast blades with a web at each end of the opening.
 for(let i=0;i<5;i++){
   const a=tau*i/5
   for(const h of sides){
     const pt=(s,w)=>[s*cos(a)-w*h*sin(a),0,s*sin(a)+w*h*cos(a)]
     shape.sweep([[...pt(.031,.012),.021,.015],[...pt(.072,.014),.012,.009],
        [...pt(r-.034,.018),.009,.0065],[...pt(r-.008,.019),.014,.011]],yellow)
   }
   for(const d of [.059,r-.012])rod([d*cos(a)+.016*sin(a),0,d*sin(a)-.016*cos(a)],
     [d*cos(a)-.016*sin(a),0,d*sin(a)+.016*cos(a)],.008,yellow,.009,9)
 }
 rod([0,-.034,0],[0,.034,0],.053,yellow,.053,36)
}
export function openPedal(k,id){
 const c=id===5?ink:0x918e85
 for(const h of sides){
   k.box([.045*h,0,0],[.012,.104,.025],c,.004)
   k.box([0,.046*h,0],[.092,.012,.021],c,.004)
   k.box([.052*h,0,0],[.004,.071,.014],0xdc8922)
   for(let j=0;j<5;j++)k.box([h*.045,.018*j-.036,.013],[.011,.008,.006],c)
 }
 k.rod([0,-.052,0],[0,.052,0],.011,c)
}
function basket(k,shape,id,base,depth){
 const {tube,rod,box}=k,c=id===4?ink:yellow
 const w=id===4?.161:.181,l=id===4?.114:.131,cx=.055
 // The rolled corners are continuous quarter-circles. The thick mounting
 // plate on the steering side replaces the wire grid across the centre.
 function at(x,y,t){
   return [cx+x*(.875+t*.125),y*(.9+.1*t),base+depth*t]
 }
 function rim(t,r){
   const corners=[[1,1],[-1,1],[-1,-1],[1,-1]],b=.027
   for(let j=0;j<4;j++){
     const [sx,sy]=corners[j],x=sx*(l-b),y=sy*(w-b)
     const pts=Array.from({length:7},(_,i)=>at(x+b*cos((j+i/6)*PI/2),y+b*sin((j+i/6)*PI/2),t))
     tube(pts,r,c,8,8)
     if(j%2===0)rod(at(sx*l,-sy*(w-b),t),at(sx*l,sy*(w-b),t),r,c,r,8)
     if(j%2===0)rod(at(sx*(l-b),sy*w,t),at(-sx*(l-b),sy*w,t),r,c,r,8)
   }
 }
 rim(0,.008);rim(1,.01)
 for(let i=1;i<=3;i++)rim(i/4,.0047)
 for(const h of sides){
   for(let j=-2;j<=2;j++){
     const y=j*(w-.029)*.5
     if(h<0&&j===0)continue
     rod(at(h*l,y,0),at(h*l,y,1),.0058,c,.0058,9)
   }
   for(let j=-2;j<=2;j++){
     const x=j*(l-.029)*.5
     rod(at(x,h*w,0),at(x,h*w,1),.0056,c,.0056,9)
   }
   tube([at(-l+.023,h*(w-.004),0),[-.093,h*.073,base-.017],[-.118,h*.041,.783]],.008,ink)
 }
 box([cx,0,base],[l*1.74,w*1.78,.018],ink,.008)
 for(let j=-4;j<=4;j++)for(const h of sides){
   const y=j*.068
   const a=Math.max(-l*.79,(-w*.79-y)*.72),b=Math.min(l*.79,(w*.79-y)*.72)
   if(a<b)rod([cx+a,h*(y+a/.72),base+.01],[cx+b,h*(y+b/.72),base+.01],.0033,0x4f4f4c,.0033,6)
 }
 box([cx-l+.002,0,base+depth*.56],[.052,.151,depth*.84],c,.024)
 for(const h of sides){
   for(const t of [.31,.67])rod([cx-l+.027,h*.053,base+depth*t],[cx-l+.031,h*.053,base+depth*t],.007,steel,.007,6)
   if(h>0)box([cx+l,0,base+depth*.838],[.006,.131,.031],c,.003)
   box([cx+l+.004,h*.031,base+depth*.838],[.003,.041,.006],ink)
 }
 box([cx+l*.89+.009,0,base+.009],[.023,.076,.054],steel,.01)
 for(let j=-6;j<=6;j++)rod([cx+l*.89+.022,.005*j,base-.01],[cx+l*.89+.022,.005*j,base+.027],.002,0xe2decf,.002,6)
}
function cradle(k,shape,stem,hb){
 // Inclined support with raised curved cheek pieces and a drainage slot.
 const tray=(x,y,d)=>[stem+x*.85,y,hb+.021+x*.53+d]
 for(const h of sides){
   shape.sweep([[...tray(-.111,.039*h,.004),.003,.004],[...tray(-.097,.046*h,.005),.013,.013],
     [...tray(-.073,.047*h,.016),.012,.021],[...tray(.002,.045*h,.012),.01,.022],
     [...tray(.039,.044*h,.008),.009,.014],[...tray(.051,.034*h,.002),.006,.006]],silver)
   shape.sweep([[...tray(-.114,.036*h,-.01),.002,.003],[...tray(-.094,.042*h,-.011),.012,.01],
     [...tray(.044,.041*h,-.012),.011,.011],[...tray(.054,.036*h,-.01),.005,.004]],yellow)
 }
 for(let j=-7;j<=7;j++)k.rod(tray(-.104,j*.005,-.002),tray(.048,j*.005,-.002),.0037,ink,.0037,5)
 k.rod(tray(-.104,-.045,.006),tray(-.104,.045,.006),.009,silver)
 k.rod(tray(-.114,-.044,-.005),tray(-.114,.044,-.005),.007,yellow)
 k.rod(tray(.046,-.043,.004),tray(.046,.043,.004),.008,silver)
}
export function steering(k,shape,id,L,R,hb,depth,fine){
 const {tube,rod,box,oval}=k,latest=id===7,c=id===4?ink:yellow
 const reach=.278-L,stem=-.17
 if(latest)suspension(k,shape,R,fine)
 else shape.fork(R,.746,id===4?white:yellow)
 const bars=latest?silver:ink
 rod([-.138,0,.736],[stem,0,hb-.112],.024,bars,.021)
 rod([-.134,0,.815],[-.149,0,.871],.031,latest?steel:ink,.029)
 for(const h of sides){
   tube([[stem,0,hb-.108],[stem-.008,h*.087,hb-.108],
     [reach+.055,h*.142,hb-.049],[reach+.039,h*.182,hb],[reach,h*.318,hb]],.0145,bars,24)
   if(latest)handle(k,shape,reach,hb,h,fine)
   else{
   // A widened palm rest, not a cylinder with a larger end cap.
   shape.grid(fine?24:14,fine?26:16,(t,u)=>{
     const a=tau*u,wing=cubic(.16,.8,t),cap=cubic(.86,1,t)
     const r=.017+.004*cap+.002*sin(t*PI)
     return [reach+.032*(1-t)+r*cos(a)-wing*.033*Math.pow(Math.max(0,-cos(a)),1.4),
       h*(.199+.125*t),hb+r*sin(a)-.004*wing]
   },latest?silver:ink,h<0)
   rod([reach,.323*h,hb],[reach,.33*h,hb],.022,bars,.018,20)
   oval([reach-.019,.321*h,hb-.003],[.025,.005,.014],bars)
   if(fine)for(let n=0;n<13;n++){
     const f=.25+n*.048
     const x=reach+.032*(1-f),y=h*(.199+.125*f)
     tube([[x+.014,y,hb+.011],[x,y,hb+.019],[x-.012-.023*cubic(.16,.8,f),y,hb+.01]],.00075,latest?0x9f988d:0x343437,5,4)
   }
   const clamp=latest||h>0?yellow:ink
   rod([reach+.04,.159*h,hb-.009],[reach+.032,.204*h,hb],.027,clamp,.023)
   for(let j=0;j<12;j++){
     const a=tau*j/12
     rod([reach+.039+.027*cos(a),.17*h,hb-.005+.027*sin(a)],
       [reach+.033+.022*cos(a),.201*h,hb+.022*sin(a)],.0022,clamp,.0022,5)
   }
   tube([[reach+.05,h*.175,hb],[reach+.095,h*.201,hb-.019],[reach+.081,h*.261,hb-.029],[reach+.065,h*.308,hb-.035]],.007,latest?yellow:ink)
   oval([reach+.068,h*.309,hb-.035],[.009,.011,.009],latest?yellow:ink)
   }
   tube([[reach+.054,h*.177,hb],[-.112,h*.15,.936],[-.127,h*.111,.764],[-.056,h*.073,.528],[0,h*.062,R]],.0037,ink,26,6)
   tube([[0,h*.06,R],[.109,h*.04,R+.134],[(R+.03)*.50,h*.036,R+(R+.03)*.856]],.004,steel)
 }
 if(latest)cradle(k,shape,stem,hb-.079)
 else{
   box([stem,0,hb-.099],[.081,.088,.054],yellow,.018)
   box([stem,0,hb-.07],[.049,.055,.007],ink,.003)
   box([stem,0,hb-.066],[.037,.043,.003],white)
 }
 basket(k,shape,id,2*R+.075,depth)
}
function comfortSeat(k,shape,width,latest,fine){
 const tone=latest?0xaba49a:ink
 // Distinct left and right support pads flow into one narrow forward nose.
 function surface(t,f){
   const a=f*tau,lateral=pow(cos(a),.78),vertical=pow(sin(a),.61)
   const w=.031+(width*.5-.031)*(1-cubic(.265,.735,t))
   const end=Math.min(1,sqrt(t*10),sqrt((1-t)*7))
   const dip=.011*(1-cubic(.36,.84,t))*Math.exp(-18*lateral*lateral)*Math.max(0,vertical)
   const thick=(.041-.019*cubic(.23,.8,t))*end
   return [-.339+.271*t,end*w*lateral,.839+vertical*thick-dip+.007*(1-t)**3]
 }
 shape.grid(fine?56:28,fine?64:28,surface,tone)
 for(const h of sides){
   const f=h>0?.984:.516
   k.tube(Array.from({length:32},(_,i)=>surface(i/31,f)),.0027,latest?yellow:0x393838,44,6)
   k.tube([[-.288,h*.054,.818],[-.218,h*.037,.79],[-.122,h*.021,.811]],.005,ink)
   if(latest){
     for(let i=0;i<(fine?26:11);i++){
       const t=.108+.44*i/(fine?26:11)
       const points=Array.from({length:7},(_,j)=>{
         const p=surface(t,.25+h*(.032+j*.024));p[2]+=.0006;return p
       })
       k.tube(points,.00074,0x938f89,7,4)
     }
   }
 }
 k.box([-.338,0,.845],[.012,.095,.027],yellow,.006)
 k.box([-.34,0,.844],[.012,.068,.009],0x695240,.004)
}
// Stroke paths for the small side transfer. Follow the centreline of
// the straight segment and the curvature of the tube at both edges.
function transfer(k,a,b){
 const glyphs=[
   [[[2,0],[3,1]],[[7,0],[6,1]],[[0,1.6],[9,1.6]],[[1,3.5],[8,3.5]],[[0,5],[9,5]],[[4.5,2],[4.5,6],[3,8],[0,9]],[[0,6.5],[9,6.5]],[[5,6.5],[6.5,8],[9,9]]],
   [[[0,0],[0,9],[9,9],[9,0],[0,0]],[[1.3,3.5],[7.9,3.5]],[[5.9,1],[5.9,7.8],[4.2,7.8]],[[5.5,3.5],[1.5,7]]],
   [[[0,9],[3,0],[6,9]],[[1,6],[5,6]]],
   [[[0,4],[0,11]],[[0,5],[2,4],[4,5],[4,8],[2,9],[0,8]]],
   [[[0,4],[0,11]],[[0,5],[2,4],[4,5],[4,8],[2,9],[0,8]]],
   [[[2,0],[2,9],[.3,9]],[[0,3],[4,3]],[[0,7],[4,5]],[[4.7,.6],[9,.6],[9,9],[4.7,9]],[[4.7,4.7],[9,4.7]]],
   [[[0,1],[4,1]],[[2,1],[0,6]],[[1.2,4.5],[4,4.5],[4,8],[1.2,8],[1.2,4.5]],[[4.8,1],[8,1],[7.7,5]],[[5.4,2],[5,5],[9,5],[8.5,9],[7,9]],[[4.5,7],[7.3,7]]]
 ]
 const axis=new T.Vector3(...b).sub(new T.Vector3(...a)).normalize()
 for(const h of sides){
   const start=new T.Vector3(...(h>0?b:a)).lerp(new T.Vector3(...(h>0?a:b)),.082)
   const point=(j,[x,y])=>{
     const q=start.clone().addScaledVector(axis,-h*(j*.028+x*.00217))
     const offset=(y-4.5)*.0021
     return [q.x+axis.z*offset,h*(.033-.0005*(q.z-.4)-offset**2/.085),q.z-axis.x*offset]
   }
   for(const [j,g]of glyphs.entries())for(const line of g)for(let i=1;i<line.length;i++)
     k.rod(point(j,line[i-1]),point(j,line[i]),.00117,ink,.00117,5)
 }
}

export function cityFrame(k,shape,id,L,R,width,fine){
 const {rod,tube,box}=k
 const cast=id===4,latest=id===7,head=L-.139
 const bb=[-.046,0,.288],stem=[-.173,0,.648]
 // Single low step-through swage with a long flat portion above the crank.
 const path=[[...bb,.033,.04],[.045,0,.289,.032,.039],[.089,0,.307,.032,.039],
   [.129,0,.356,.032,.039],[.221,0,.486,.032,.039],[.313,0,.616,.032,.039],[head-.022,0,.731,.036,.043]]
 const beam=shape.sweep(path,yellow)
 if(!cast){
   const {position,color}=beam.attributes,light=new T.Color(white)
   for(let i=0;i<position.count;i++)if(position.getZ(i)>.595)color.setXYZ(i,light.r,light.g,light.b)
 }
 if(fine)transfer(k,[.134,0,.363],[.295,0,.591])
 const seatPaint=cast?white:yellow
 shape.sweep([[...bb,.046,.04],[-.079,0,.371,.039,.041],
   [-.162,0,.61,.034,.036],[...stem,.036,.035]],seatPaint)
 rod([head+.019,0,.665],[head-.017,0,.829],.036,cast?yellow:white,.034,22)
 rod([-.17,0,.633],[-.207,0,.804],.02,ink,.018,22)
 rod([-.169,0,.618],[-.176,0,.665],.033,ink,.032,20)
 rod([-.201,0,.773],[-.21,0,.802],.027,ink)
 tube([[-.177,.026,.641],[-.18,.054,.65],[-.129,.063,.635]],.009,steel)
 rod([-.17,-.044,.639],[-.17,.045,.639],.012,steel,.012,6)
 if(latest)for(let i=0;i<13;i++){
   const t=i*.0076,x=-.178-t*.222,z=.672+t
   rod([x+.019,-.004,z],[x+.019,i%4?.002:.008,z],.00072,white,.00072,5)
 }
 const c=cast?ink:yellow
 shape.shell(-L,R,false,c)
 for(const h of sides){
   const y=.068*h
   // Rear triangles converge at the axle. The upper brace forms an arch
   // over the lock instead of passing through the tyre.
   shape.sweep([[-L,y,R,.012,.027],[-L+.041,y,R+.069,.012,.016],
      [-L+.134,.068*h,R+.244,.014,.018],[-.282,.053*h,.644,.019,.022],
      [-.223,.035*h,.65,.019,.022],[...stem,.017,.019]],yellow)
   shape.sweep([[-L,y,R,.018,.032],[-L+.082,y,R-.006,.02,.026],
     [-.207,y,.292,.022,.026],[-.046,.035*h,.288,.029,.032]],yellow)
   rod([-L,y,R],[-L-(R+.032)*.815,.039*h,R+(R+.032)*.574],.0042,c)
   rod([-L,y,R],[-L,y*1.27,R],.017,steel,.017,6)
   if(h>0)rod([-.244,-.065,.65],[-.244,.065,.65],.013,steel,.013,8)
 }
 // Enclosed drivetrain with a pressed ridge and an axle recess.
 shape.sweep([[-L-.05,-.076,R,.002,.006],[-L-.032,-.076,R,.016,.039],
   [-L,-.076,R,.017,.046],[-.277,-.076,.31,.018,.063],[-.075,-.076,.292,.023,.095],
   [.004,-.076,.289,.018,.087],[.046,-.076,.289,.008,.016]],cast?yellow:0xe8d19b)
 for(let j=0;j<12;j++){
   const x=-L+.028+j*.027
   rod([x,-.097,.303],[x+.011,-.097,.331],.0029,white,.0029,5)
 }
 rod([-L,-.098,R],[-L,-.114,R],.023,ink,.022,6)
 tube([[-.046,0,.32],[.01,.031,.352],[.106,.032,.352],[.151,0,.332]],.009,yellow)
 // Lock saddle straddles the rear mudguard. The plate is deliberately blank.
 const x=-L+.156,z=R+.279
 for(const h of sides){
   shape.sweep([[x+.048,.06*h,z-.056,.012,.024],[x,.061*h,z-.002,.019,.048],
      [x-.022,.046*h,z+.036,.017,.057],[x-.027,.021*h,z+.043,.019,.054],[x-.027,0,z+.043,.02,.05]],cast?0x343638:yellow)
 }
 box([x-.023,0,z+.063],[.086,.096,.015],cast?ink:yellow,.007)
 box([x-.018,0,z+.074],[.039,.039,.004],0xe3e4d8)
 const t=2.74
 const tail=[-L+(R+.037)*cos(t),0,R+(R+.037)*sin(t)]
 box(tail,[.036,.063,.064],c,.016)
 box([tail[0]-.014,0,tail[2]],[.026,.049,.048],0xb22420,.012)
 for(let i=0;i<8;i++)rod([tail[0]-.028,.005*i-.0175,tail[2]-.017],[tail[0]-.028,.005*i-.0175,tail[2]+.017],.0016,0xef472c)
 // Curved reflective transfer on the fender.
 shape.grid(12,9,(v,u)=>{
   const a=1.84+.53*v,r=R+.037-.003*(u*2-1)**2
   return [-L+r*cos(a),.025*(u-.5),R+r*sin(a)]
 },white,false,false)
 if(latest)saddle(k,shape,width,fine)
 else comfortSeat(k,shape,width,false,fine)
}
