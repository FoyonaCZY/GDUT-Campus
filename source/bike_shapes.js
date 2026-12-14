// Swept profiles for manufactured parts. Bike coordinates in metres:
// +X points to the front hub, +Y to the rider's left, +Z upward.
import * as T from 'three'
const {sin,cos,PI,sqrt}=Math,tau=PI*2
const V=(...x)=>new T.Vector3(...x)
const Y=V(0,1,0),Z=V(0,0,1),sides=[-1,1]
const tyre=0x202326,steel=0xadb7be,black=0x242930

export function manufactured(k,fine){
 const {paint,rod,tube}=k
 function grid(n,m,fn,c,rev=false,loop=true){
   const points=[],indices=[],cols=loop?n:n+1
   for(let j=0;j<=m;j++)for(let i=0;i<cols;i++){
     points.push(...fn(j/m,i/n))
     if(j){
       if(!loop&&i===n)continue
       const a=(j-1)*cols+i,b=(j-1)*cols+(i+1)%cols
       indices.push(a,b,b+cols,a,b+cols,a+cols)
     }
   }
   const g=new T.BufferGeometry()
   g.setAttribute('position',new T.Float32BufferAttribute(points,3))
   g.setAttribute('uv',new T.Float32BufferAttribute(new Float32Array(points.length/3*2),2))
   g.setIndex(rev?indices.reverse():indices);g.computeVertexNormals()
   paint(g,c)
   return g
 }
 // Vary section dimensions along the fitted tube. Lateral and vertical
 // radii are interpolated independently for the forged junctions.
 function sweep(stations,c,axis=Y,detail=1){
   const path=new T.CatmullRomCurve3(stations.map(p=>V(...p.slice(0,3))))
   const rings=Math.ceil((fine?8:4)*(stations.length-1)*detail)
   let P,A,B
   return grid(fine?18:10,rings,(t,u)=>{
     if(u===0){
       const w=t*(stations.length-1),i=Math.min(stations.length-2,Math.floor(w))
       const size=j=>T.MathUtils.lerp(stations[i][j],stations[i+1][j],T.MathUtils.smoothstep(w-i,0,1))
       const dir=path.getTangent(t)
       B=dir.clone().cross(axis).normalize()
       A=B.clone().cross(dir).normalize().multiplyScalar(size(3))
       B.multiplyScalar(size(4));P=path.getPoint(t)
     }
     return P.clone().addScaledVector(A,cos(tau*u)).addScaledVector(B,sin(tau*u)).toArray()
   },c)
 }
 function shell(x,R,front,c){
   // Pressed sheet with a rounded crown, a rolled edge and flared tail.
   const a=front?.58:.245,b=front?3.02:3.692
   const curve=(t,f)=>{
     const u=a+t*(b-a),tail=t**12,y=f*2-1
     const r=R+.036-.022*y*y+.008*tail
     return [x+r*cos(u),(.036+.008*tail)*y,R+r*sin(u)]
   }
   grid(fine?12:6,fine?66:31,curve,c,false,false)
   for(const h of [0,1])tube(Array.from({length:29},(_,j)=>curve(j/28,h)),.003,c,58,6)
   for(const tl of [0,1])tube(Array.from({length:9},(_,j)=>curve(tl,j/8)),.003,c,12,6)
 }
 function fork(R,head,accent){
   for(const h of sides){
     sweep([[.006,h*.064,R-.016,.009,.012],[0,h*.064,R,.012,.023],[-.028,h*.061,R+.055,.012,.016],
       [-.084,h*.054,.575,.016,.025],[-.106,h*.046,.668,.02,.026],[-.119,h*.017,head-.039,.029,.032],
       [-.117,0,head,.021,.021]],accent)
   }
   shell(0,R,true,accent)
 }
 function basket(w,base,depth,c,index){
   const cx=.075
   // Traverse a rounded rectangular die, with a wider lip at the front.
   function outline(f,t){
     const a=2*PI*f,cs=cos(a),sn=sin(a)
     const x=.112+.033*t,y=w*(.81+.19*t),power=index%4===0?5:4
     const d=(Math.abs(cs)**power+Math.abs(sn)**power)**(-1/power)
     return [cx+cs*d*x,sn*d*y,base+t*depth+.005*t*cs*cs]
   }
   function line(t,r,colour){
     const p=Array.from({length:57},(_,j)=>outline(j/56,t))
     tube(p,r,colour,88,8)
   }
   // Pressed floor with a rolled perimeter and drainage ribs.
   const bottom=(t,u)=>{
     const [x,y]=outline(u,0)
     return [cx+(x-cx)*t,y*t,base+.003*t*t]
   }
   grid(56,5,bottom,black,true)
   line(0,.008,c);line(.05,.004,c)
   for(let j=-5;j<=5;j++)rod([-.013,j*.023,base+.003],[.163,j*.023,base+.003],.003,0x4b4e50,.003,6)
   const n=index<4?60:index<8?48:56
   // Equal arc-length division keeps the wires evenly spaced around bends.
   const perimeter=new T.CatmullRomCurve3(Array.from({length:72},(_,i)=>V(...outline(i/72,1))),true)
   for(let j=0;j<n;j++){
     const f=perimeter.getUtoTmapping(j/n)
     const foot=outline(f,0),top=outline(f,1)
     if(index%4===0){
       rod(foot,top,.0029,c,.003,6)
     }else{
       const offset=(j%2?-1:1)*.31/n
       tube([foot,outline(f+offset,.51),top],.0036,c,6,6)
     }
   }
   for(const t of index<4?[.33,.64]:[.48])line(t,.0046,c)
   line(.94,.005,c);line(1,.009,c)
   // Raised flange wraps around the wall at the mouth.
   grid(72,3,(t,u)=>outline(u,.93+.068*t),c)
   for(const h of sides)tube([[.02,0,base-.025],[.07,.114*h,base-.015],
     [.167,w*.79*h,base+.044],[.198,w*.81*h,base+depth]],.005,c,13,6)
 }
 function frame(L,R,style,width,body,accent,guard){
   const neck=L-.115,z=style===3?.79:.746
   sweep([[-.046,0,.288,.034,.041],[-.071,0,.351,.034,.038],[-.126,0,.529,.026,.026],
     [-.172,0,.665,.03,.03],[-.183,0,.696,.035,.034]],body)
   const paths=[
     [[.031,0,.339,.028,.039],[.244,0,.563,.025,.033]],
     [[.049,0,.294,.031,.035],[.169,0,.344,.027,.037],[.299,0,.533,.028,.038]],
     [[.036,0,.294,.038,.048],[.145,0,.343,.035,.052],[.271,0,.5,.033,.048]],
     [[.04,0,.371,.026,.04],[.274,0,.63,.022,.033]]
   ]
   sweep([[-.048,0,.291,.035,.04],...paths[style],[neck+.004,0,z-.024,.036,.052]],body)
   if(style!==1){
     const a=[.512,.42,.427,.672][style]
     sweep([[-.046-(a-.288)*.34,0,a,.022,.027],[.028,0,a+.013,.019,.022],
       [.167,0,a+(z-a)*.4,.016,.021],[neck,0,z+.026,.029,.035]],accent)
   }
   for(const h of sides){
     sweep([[-L,h*.059,R,.009,.025],[-L+.051,h*.061,R+.061,.012,.017],
       [-.301,h*.069,.59,.015,.019],[-.174,h*.019,.652,.013,.02]],body)
     sweep([[-L,h*.058,R,.009,.023],[-L+.086,h*.063,R-.009,.012,.019],
       [-.286,h*.059,.293,.014,.021],[-.168,h*.071,.29,.014,.022],[-.046,h*.043,.286,.019,.027]],body)
   }
   shell(-L,R,false,body)
   if(guard)for(const h of sides){
     // Convex wheel skirt, arched around the hub with integral edge beads.
     function panel(t,f){
       const a=.37+2.415*f
       const r=.097+t*(R-.129)+.017*cos(2*a)*(1-t)
       return [-L+r*cos(a),h*(.048+.015*sin(PI*t)*sin(PI*f)),R+r*sin(a)]
     }
     grid(46,10,panel,body,h<0,false)
     for(const t of [0,1])tube(Array.from({length:31},(_,i)=>panel(t,i/30)),.0045,body,42,6)
     for(const t of [0,1])tube([panel(0,t),panel(.5,t),panel(1,t)],.0045,body,8,6)
     for(const f of [.11,.89]){
       const a=panel(.65,f)
       rod([a[0],h*.049,a[2]],[a[0],h*.068,a[2]],.006,steel,.006,8)
     }
   }
   // A single contoured seat with a dipped nose and flared, split rear.
   function seat(t,f){
     const u=f*tau,flank=cos(u),top=sin(u)
     const w=(.038+(width*.5-.038)*Math.exp(-(((t-.28)/.255)**2)))*
       Math.min(1,sqrt(t*6),sqrt((1-t)*8))
     const h=.021+.014*(1-t)
     const dz=top*h*Math.min(1,sqrt(t*10),sqrt((1-t)*10))
     return [-.344+.279*t,w*flank,.841+.014*(1-t)**4+dz-.007*Math.max(0,top)**4*(1-t)]
   }
   grid(fine?38:18,fine?48:22,seat,tyre)
   for(const f of [.023,.478])tube(Array.from({length:21},(_,i)=>seat(i/20,f)),.0027,0x56534e,33,6)
 }
 return {fork,basket,frame,grid,sweep,shell}
}
