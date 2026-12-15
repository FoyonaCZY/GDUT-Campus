// Window vinyl follows the panes. Printed art is drawn from the shape of
// the food and hand lettering, kept separate from the real activity inside.
import {arc,element,between,spin,sin,cos,PI,pt,tau,mesh,slot,lettering,emblem,circle,rng} from './profiles.mjs'

const milk=0xfff2cc,red=0xc8202c,coffee=0x582f22,berry=0xe33143,trim=0x444745
export function glassArt(k){
 const sheet=(a,z,scale=1,lean=0)=>{
   let order=0
   const at=()=>{
     const r=13.874+(order++)*.00068
     return (x,y)=>pt(r,a+(x*cos(lean)-y*sin(lean))*scale/r,z+scale*(y*cos(lean)+x*sin(lean)))
   }
   return {
     drop:(x,y,w,h,c)=>circle(k,x,y,w,h,at(),c,36,-.24),
     poly:(outline,c)=>emblem(k,outline,at(),c,-.245,.025),
     line:(text,x,y,w,h,col)=>{const p=at();lettering(k,text,(u,v)=>p(x+w*u,y+v*h),col,-.585)},
     path:(pts,width,c)=>{
       const p=at(),v=[],f=[]
       for(const [i,[x,y]]of pts.entries()){
         const [l,m]=pts[Math.max(0,i-1)],[r,s]=pts[Math.min(pts.length-1,i+1)]
         const t=Math.atan2(s-m,r-l),a=sin(t)*width*.5,b=cos(t)*width*.5
         v.push(...p(x+a,y-b),...p(x-a,y+b))
         if(i){const n=i*2;f.push(n-2,n-1,n,n,n-1,n+1)}
       }
       mesh(k,v,f,c,-.4,.03)
     }
   }
 }
 const a=sheet(-1.314,3.411,1.06,-.06)
 a.drop(0,0,.955,.901,red)
 a.drop(0,0,.875,.817,0xa61127)
 for(let i=0;i<24;i++)a.drop(.898*cos(tau*i/24),.863*sin(tau*i/24),.014,.014,milk)
 a.line('早安',-.532,.019,1.037,.51,milk);a.line('校园',-.46,-.498,.886,.405,milk)
 a.line('GOOD MORNING',-.381,-.643,.762,.094,0xffb747)
 const b=sheet(-1.085,3.205,1.098,.15)
 b.drop(-.03,-.414,1.094,.391,0xfcddb1)
 b.drop(-.03,-.387,.984,.294,coffee)
 b.drop(-.03,-.327,.902,.299,0xc16b2b)
 b.drop(-.03,-.28,.91,.227,0xfdb94a)
 for(let i=0;i<9;i++)b.drop(-.855+i*.207,-.114+.049*sin(i*3.41),.152,.136,i%2?0x97b938:0x619636)
 b.drop(.018,.051,.918,.267,0x7d391e)
 b.drop(0,.143,.922,.219,red)
 b.poly([[-.918,.245],[-.36,.249],[-.12,.083],[.414,.209],[.787,.054],[.986,.286],[.132,.438]],0xffc02d)
 b.drop(.0,.427,.871,.396,0xee8a23)
 b.drop(.0,.534,.792,.319,0xffbb57)
 const rand=rng(10287)
 for(let j=0;j<31;j++){
   const x=-.781+1.564*rand(),y=.424+Math.sqrt(Math.max(0,.814**2-x*x))*.421*rand()
   b.drop(x,y,.038,.014,milk)
 }
 const hot=sheet(-.872,3.433,1.058,.107)
 hot.drop(-.02,-.17,.939,.802,0x07695f)
 hot.drop(-.026,-.162,.862,.724,0x168c84)
 hot.line('现磨咖啡',-.596,-.312,1.212,.296,milk)
 hot.line('COFFEE',-.39,-.571,.779,.151,0xf5ce8b)
 hot.path([[-.291,.147],[-.153,.312],[.132,.236],[.23,.339],[.409,.25]],.027,0xffda8a)
 const cup=sheet(-.678,3.338,1.111,-.146)
 cup.poly([[-.502,.526],[.513,.526],[.321,-.742],[-.338,-.742]],milk)
 cup.drop(0,-.736,.33,.068,milk)
 cup.poly([[-.482,.318],[.478,.318],[.386,-.513],[-.404,-.513]],red)
 cup.drop(0,-.083,.235,.21,0xfffcf4)
 cup.line('01',-.146,-.177,.293,.213,red)
 cup.drop(.014,.526,.571,.134,0x402a1c)
 cup.poly([[-.541,.522],[-.48,.687],[.48,.687],[.571,.522]],0x352523)
 cup.drop(-.012,.666,.477,.078,0x67432c)
 for(let j=-1;j<=1;j++)cup.path(Array.from({length:12},(_,i)=>[j*.18+sin(i*.64+j)*.041,.792+i*.033]),.032,0xffeccd)
 const star=sheet(-.461,3.395,.861,-.084)
 star.poly(Array.from({length:40},(_,i)=>[(i%2?.807:1.03)*cos(i*PI/20),(i%2?.719:.899)*sin(i*PI/20)]),0xffbc21)
 star.line('美味时刻',-.735,-.139,1.47,.316,0x762b14)
 for(const theta of [-1.426,-1.25,-1.183,-.962,-.756,-.614,-.551,-.324]){
   const tag=sheet(theta,theta<-.95?4.155:2.519,.82,.15)
   tag.poly([[0,-.192],[.045,-.044],[.186,0],[.043,.044],[0,.201],[-.04,.044],[-.182,0],[-.042,-.048]],0xffcd47)
 }
}

function flatLabel(k,text,x,y,z,w,h,c,r=-.75){
 lettering(k,text,(a,b)=>[x+(a-.5)*w,y,z+(b-.5)*h],c,r)
}
function hanging(k,x,y,base,n=0){
 k.rod([x,y,base+.177],[x,y,base+1.306],.011,0x363637,.009,7)
 spin(k,x,y,[[.02,base+.356],[.054,base+.315],[.059,base+.222],[.151,base+.178],
             [.215,base+.073],[.223,base+.025],[.221,base],[.208,base],[.189,base+.031],
             [.132,base+.111],[.054,base+.189],[.013,base+.198]],n%3===0?red:0xb38252,24,.42,.5)
 spin(k,x,y,[[.197,base+.009],[.203,base-.006],[.189,base-.021],[.055,base-.015],[.002,base+.001]],0xffdda2,22,-2.8,0)
}
// Real window-side furnishings and canteen equipment, pulled back from
// the mullions. Keep the two successive entrance door openings unobstructed.
export function restaurant(k){
 const rand=rng(812981)
 const x0=-3.398
 for(let j=-1;j<=1;j++){
   const x=x0+1.384*j
   element(k,[x,-8.275,3.666],[1.318,.131,.746],trim,0,.052)
   element(k,[x,-8.352,3.668],[1.236,.028,.669],j?0x8a1525:0xfbce62,0,.029,-.56,.05)
   flatLabel(k,['早餐','取餐','咖啡'][j+1],x,-8.373,3.761,.689,.271,j?milk:0x761f1a)
   flatLabel(k,['CLASSIC','02','COFFEE'][j+1],x,-8.373,3.468,.49,.108,j?milk:coffee)
   for(let i=0;i<3;i++){
    const angle=.39+.143*i
    const u=x+.329-.071*i
    k.rod([u,-8.219,3.782],[x+cos(angle)*.3,-8.218,4.191],.011,0x565353,.014,7)
   }
 }
 for(let j=0;j<22;j++){
   const x=-5.039+j*.157
   element(k,[x,-8.872,2.0],[.069,.047,.773],j%3===0?0xc59761:0x9b4e37,0,.011)
 }
 for(let i=0;i<4;i++){
   const x=x0-.694+i*.427
   spin(k,x,-8.672,[[.012,2.571],[.053,2.579],[.08,2.816],[.087,2.827],[.085,2.848],[.049,2.854],[.003,2.856]],i%2?milk:berry,16)
   k.rod([x,-8.672,2.851],[x+.019,-8.667,2.948],.006,0xe5b3a5,.006,6)
 }
 flatLabel(k,'欢迎光临',x0,-14.094,4.731,1.589,.134,0xffefc8,-1.21)
 // Pull-side vinyl bands and a pair of brass pivot shoes.
 for(let j=0;j<4;j++){
   const x=x0+(j-1.5)*.99
   element(k,[x,-14.0,2.689],[.912,.009,.049],red)
   for(const h of [1.671,4.533])element(k,[x+.338,-14.069,h],[.173,.039,.09],0xc0ad86,0,.013)
 }
 for(const x of [-4.855,-1.961]){
   element(k,[x,-14.002,3.031],[.641,.012,.36],red,0,.018,-.23)
   flatLabel(k,'学生食堂',x,-14.019,3.093,.446,.117,milk,-.64)
   flatLabel(k,'早餐  午餐  晚餐',x,-14.019,2.942,.502,.051,milk,-.56)
 }
 for(const x of [x0-1.208,x0,x0+1.208])hanging(k,x,-10.326,3.688,1)
 for(let i=0;i<18;i++){
   const a=-1.481+i*.134
   const px=pt(14.695,a,0)
   if(i%3!==1)hanging(k,px[0],px[1],9.208,i)
   if(i%2===0){
    const p=pt(12.095,a,0)
    hanging(k,p[0],p[1],3.686,i)
   }
   const [x,y]=pt(12.387,a,0)
   // Rounded seat backs following the outward turn of the booth.
   const end=a+.116
   arc(k,[[12.241,5.581],[12.818,5.581],[12.793,5.91],[12.791,5.976],[12.764,5.993],[12.237,5.994]],a,end,0xa13226,.689,.019)
   arc(k,[[12.251,5.948],[12.362,5.948],[12.265,6.681],[12.224,6.733],[12.145,6.706],[12.111,6.651]],a,end,0xa13625,.651,.024)
   for(let j=0;j<5;j++){
    const q=a+.008+j*.023
    k.rod(pt(12.365,q,5.996),pt(12.27,q,6.686),.011,0xd39062,.008,6)
   }
   if(i<9){
    element(k,[x,y,7.96],[.095,1.21,1.262],i%2?0xd9b079:0x944d39,a,.04)
    const z=7.988+.051*(i%2)
    for(let v=0;v<6;v++)element(k,pt(12.459,a-.039+v*.015,z),[.045,.087,.875+rand()*.216],0x997654,a,.009)
   }
 }
 // The main entrance (separate from the curved return) has a ceiling
 // grille and a service sign over the open path, not a dark sealed wall.
 for(let i=0;i<44;i++){
   const x=-27.722+i*.176
   element(k,[x,-9.497,4.326],[.042,8.456,.103],i%6===0?0x955631:0xbca17d)
 }
 for(let j=0;j<6;j++){
   const y=-13.353+j*1.324
   for(const x of [-26.016,-21.826]){
    element(k,[x,y,4.235],[1.148,.078,.052],0xead8bc,0,.012,-2.14,.03)
   }
 }
 element(k,[-23.9,-14.565,3.885],[7.91,.218,.873],0x846d58,0,.035)
 for(let j=0;j<78;j++)element(k,[-27.754+j*.10,-14.694,3.885],[.079,.068,.835],0xc8ad87)
 for(const z of [3.474,4.286])element(k,[-23.9,-14.722,z],[7.908,.042,.05],0x856e51)
 flatLabel(k,'第一饭堂',-23.9,-14.737,3.902,2.381,.419,0xa42621,-.612)
 for(let i=0;i<2;i++){
   const x=-23.9+(i?2.491:-2.491)
   flatLabel(k,i?'二楼餐厅':'自助点餐',x,-14.73,3.914,.952,.173,0x532925,-.36)
 }
 for(let j=0;j<6;j++){
   const x=-31.934+3.201*j
   if(Math.abs(x+23.9)<2.2)continue
   hanging(k,x,-.831,3.264,j)
   slot(k,x,-.618,1.338,1.799,.843,.067,.181,0xb49876)
   for(const d of [-.618,.618]){
     k.rod([x+d,-.618,.613],[x+d,-.618,1.343],.032,trim,.033,10)
     slot(k,x+d,-1.318,1.046,.658,.461,.072,.09,0xb75533)
   }
 }
}
