// Metres, +X forward, +Y left, +Z up. Each part has its own pivot.
// The same tessellator feeds the live web scene and the native mesh bake.
import * as T from 'three'
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js'
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js'

const pi=Math.PI,tau=pi*2,{sin,cos}=Math
const v=(...args)=>new T.Vector3(...args)
const black=0x242930,rubber=0x202326,steel=0xadb7be,white=0xf4f5ef,amber=0xff9512
const blue=0x168ce4,yellow=0xffb900,jade=0x09baa7
// Design studies, not factory part numbers. Reach, wheel, basket, spoke
// count, frame profile, optional hardware, seat width and fork travel.
export const bikes=[
 ['哈罗 · 经典双梁',white,blue,.524,.311,.155,32,0,'',.162,0],
 ['哈啰 · 蓝圈低跨',white,blue,.54,.317,.185,36,1,'guard',.177,0],
 ['哈啰 · 城市通勤',blue,white,.55,.323,.205,28,2,'guard phone',.18,0],
 ['哈啰 · 变速运动',blue,0x193350,.564,.342,.146,32,3,'gears',.147,0],
 ['美团 · 黄轮经典',yellow,black,.522,.311,.164,32,0,'guard',.168,0],
 ['美团 · 弯梁通勤',yellow,yellow,.544,.318,.192,36,1,'guard',.176,0],
 ['美团 · 白黄运动',yellow,white,.561,.334,.183,28,3,'phone',.155,0],
 ['美团 · 减震宽座',yellow,white,.552,.329,.211,36,2,'guard phone',.203,.075],
 ['青桔 · 初代直梁',jade,white,.52,.312,.159,32,0,'',.165,0],
 ['青桔 · 小轮轻骑',white,jade,.475,.27,.18,24,1,'guard',.16,0],
 ['青桔 · 加宽车筐',jade,0x125f60,.546,.324,.191,36,2,'guard phone',.18,0],
 ['青桔 · 深筐稳骑',jade,white,.557,.332,.231,32,2,'guard phone cup',.19,0]
]
const axis=v(0,0,1),sides=[-1,1]
function kit(fine){
 const parts=new T.Group(),chunks=[]
 const seg=fine?16:8
 function paint(g,c,pos,quat){
   if(!g.index){ // Box bevels and flat faces use triangle soup.
    g.setIndex(Array.from({length:g.attributes.position.count},(_,i)=>i))
   }
   if(quat)g.applyQuaternion(quat)
   if(pos)g.translate(...pos)
   const col=new T.Color(c),values=new Float32Array(g.attributes.position.count*3)
   for(let i=0;i<values.length;i+=3)col.toArray(values,i)
   g.setAttribute('color',new T.BufferAttribute(values,3))
   // Roughness is also encoded into vertex alpha by the native exporter.
   const uv=g.attributes.uv
   const rough=c===steel?.24:c===rubber?.86:c===black?.61:.46
   for(let i=0;i<uv.count;i++)uv.setXY(i,rough,0)
   chunks.push(g)
 }
 function finish(name){
   const geo=mergeGeometries(chunks)
   chunks.forEach(g=>g.dispose());chunks.length=0
   const mat=new T.MeshStandardMaterial({vertexColors:true,roughness:.59,metalness:.09})
   const mesh=new T.Mesh(geo,mat)
   mesh.name=name;mesh.castShadow=true;mesh.receiveShadow=true
   parts.add(mesh)
 }
 function rod(a,b,r,c=black,t=r,n=seg){
   const d=v(...b).sub(v(...a))
   const q=new T.Quaternion().setFromUnitVectors(v(0,1,0),d.clone().normalize())
   paint(new T.CylinderGeometry(t,r,d.length(),n),c,v(...a).addScaledVector(d,.5).toArray(),q)
 }
 function tube(pts,r,c,n=16,k=seg){
   const path=new T.CatmullRomCurve3(pts.map(p=>v(...p)))
   paint(new T.TubeGeometry(path,fine?n:Math.max(5,n>>1),r,k,false),c)
 }
 function box(p,size,c,r=0){
   paint(r?new RoundedBoxGeometry(...size,fine?2:1,r):new T.BoxGeometry(...size),c,p)
 }
 function oval(p,size,c){
   paint(new T.SphereGeometry(1,seg*2,seg).scale(...size),c,p)
 }
 function arc(x,y,z,r,w,c,from=0,to=tau){
   const g=new T.TorusGeometry(r,w,seg,Math.ceil((to-from)*(fine?17:7)),to-from)
   g.rotateZ(from).rotateX(pi/2)
   paint(g,c,[x,y,z])
 }
 // Tailored cross sections [height, centre X, X radius, Y radius].
 function loft(rings,c){
   const verts=[],ids=[]
   for(const [z,x,a,b] of rings){
     for(let i=0;i<seg;i++){
       const t=i*tau/seg,k=verts.length/3,j=k-i+(i+1)%seg
       verts.push(x+a*cos(t),b*sin(t),z)
       if(k>=seg)ids.push(k-seg,j-seg,k,j-seg,j,k)
     }
   }
   const g=new T.BufferGeometry()
   g.setAttribute('position',new T.Float32BufferAttribute(verts,3))
   g.setAttribute('uv',new T.Float32BufferAttribute(new Float32Array(verts.length/3*2),2))
   g.setIndex(ids);g.computeVertexNormals();paint(g,c)
 }
 return {parts,finish,rod,tube,box,oval,arc,loft}
}

export function cycle(index,fine=false){
 const [,body,accent,L,R,depth,spokes,style,opt,width,travel]=bikes[index]
 const {parts,finish,rod,tube,box,oval,arc,loft}=kit(fine)
 const rim=index<2?blue:body,head=style===3?.79:.746
 for(const s of sides){
   const rear=s<0
   const tyre=style===3?.019:.023
   arc(0,0,0,R-tyre,tyre,rubber)
   arc(0,0,0,R-2*tyre-.005,.012,rim)
   for(const h of sides){
     arc(0,h*.015,0,R-.037,.0025,steel)
     rod([0,0,0],[0,h*.061,0],rear?.047:.034,steel)
     rod([0,h*.057,0],[0,h*.082,0],.014,black,.014,6)
     if(fine)arc(0,h*.019,0,R-.027,.0019,0x505354)
   }
   for(let j=0;j<spokes;j++){
     const t=tau*j/spokes,u=t+(j%4<2?.24:-.24)
     rod([.032*cos(u),j%2?.033:-.033,.032*sin(u)],[(R-.047)*cos(t),0,(R-.047)*sin(t)],.0016,steel,.0016,5)
   }
   box([R-.109,0,0],[.037,.011,.021],amber,.004)
   rod([0,0,-R+.052],[0,0,-R+.079],.004,black)
   finish(rear?'rear':'front')
 }
 // Bicycle coordinates relative to crank centre or steering axis.
 rod([0,-.102,0],[0,.102,0],.023,steel)
 rod([0,-.083,0],[0,-.095,0],.101,black,.101,40)
 arc(0,-.097,0,.081,.006,rim)
 for(const h of sides){
   rod([0,h*.104,0],[.162*h,h*.104,0],.018,steel,.013)
   rod([.162*h,h*.104,0],[.162*h,h*.215,0],.009,steel)
 }
 finish('crank')
 for(const h of sides){
   box([0,0,0],[.094,.11,.023],black,.008)
   for(const d of sides)box([.047*d,0,0],[.004,.078,.011],amber)
   for(let i=-2;i<=2;i++)box([i*.017,0,.012],[.005,.1,.005],rubber)
   finish(h>0?'pedalL':'pedalR')
 }
 // Steering assembly in coordinates relative to front contact X.
 const reach=.278-L
 const hb=style===3?1.003:1.06
 for(const h of sides){
   const a=[0,h*.062,R],b=[-.084,.055*h,.57],c=[-.118,0,head]
   tube([a,b,c],.018,accent)
   if(travel){
     rod(a,b,.028,body,.031)
     rod(b,[-.105,h*.026,.57+travel],.022,steel)
   }
   tube([[0,h*.061,R],[.237,h*.043,R+.253],[.117,h*.042,R+.347]],.004,steel)
   tube([[-.176,0,hb-.044],[-.16,h*.135,hb-.041],[reach+.042,h*.197,hb],[reach,h*.317,hb]],.014,steel)
   rod([reach+.028,.204*h,hb],[reach,.321*h,hb],.022,rubber)
   rod([reach,.322*h,hb],[reach,.329*h,hb],.023,accent)
   tube([[reach+.04,.187*h,hb],[reach+.077,.217*h,hb-.023],[reach+.05,.304*h,hb-.025]],.006,black)
   tube([[reach+.047,.185*h,hb],[.007,.127*h,.88],[-.089,.078*h,.68],[0,h*.061,R]],.0034,rubber,24,6)
 }
 rod([-.116,0,head],[-.176,0,hb-.044],.021,steel)
 rod([-.147,0,.88],[-.176,0,hb-.044],.031,body)
 oval([reach+.035,.176,hb+.018],[.029,.029,.023],black)
 box([-.18,0,hb-.01],[.069,.091,.039],black,.012)
 box([-.18,0,hb+.011],[.044,.044,.003],white)
 if(fine)for(let k=0;k<49;k++)if((k*371%13)<6)box([-.198+(k%7)*.006,-.018+Math.floor(k/7)*.006,hb+.013],[.005,.005,.001],black)
 if(opt.includes('phone')){
   box([-.217,-.087,hb+.028],[.134,.08,.015],black,.007)
   for(const s of sides)box([-.217,-.087+.041*s,hb+.04],[.051,.011,.032],rubber,.003)
 }
 const w=index===10?.217:.179,base=2*R+.07
 rod([-.119,0,.778],[.052,0,base],.017,black)
 box([.075,0,base],[.236,w*1.74,.014],black,.006)
 for(const h of sides){
   for(let i=0;i<=12;i++) {
     const f=i/6-1
     rod([.075+f*.115,h*w*.85,base],[.075+f*.145,h*w,base+depth],.0038,body)
     rod([.075+.115*h,f*w*.85,base],[.075+.145*h,f*w,base+depth],.0038,body)
   }
   for(const a of [.52,1]){
     const z=base+depth*a,l=.115+.03*a,d=w*(.85+a*.15)
     rod([.075-l,d*h,z],[.075+l,d*h,z],.008,body)
     rod([.075+l*h,-d,z],[.075+l*h,d,z],.008,body)
   }
 }
 box([.219,0,base+depth-.036],[.018,.114,.053],black,.007)
 box([.23,0,base+depth-.036],[.009,.085,.032],white,.004)
 for(const h of sides)arc(0,h*.015,R,R+.016,.019,accent,.51,2.98)
 finish('fork')
 const bb=[-.046,0,.288],neck=[L-.115,0,head]
 rod(bb,[-.183,0,.692],.035,body)
 rod([-.18,0,.69],[-.208,0,.827],.019,steel)
 rod([-.18,0,.677],[-.185,0,.703],.039,black)
 rod([L-.096,0,head-.09],[L-.137,0,head+.092],.039,accent)
 if(style===1||style===2)
   tube([bb,[.124,0,.304],[.237,0,.403],neck],style===1?.036:.044,body,24)
 else rod(bb,neck,.036,body,.027)
 if(style!==1)rod([-.17,0,[.53,0,.413,.674][style]],neck,.019,accent,.025)
 for(const h of sides){
   const a=[-L,h*.059,R]
   rod(a,[-.174,h*.024,.663],.013,body)
   rod(a,[-.046,h*.046,.288],.017,body)
   rod(a,[-L-.29,h*.034,R+.211],.004,steel)
   arc(-L,h*.014,R,R+.017,.019,body,.21,3.57)
   if(opt.includes('guard')){
     for(let j=0;j<23;j++){
       const t=.41+j*.107
       rod([-L+.094*cos(t),h*.052,R+.094*sin(t)],[-L+(R-.036)*cos(t),h*.052,R+(R-.036)*sin(t)],.015,body,.019,6)
     }
     box([-L,.072*h,R+.173],[.273,.005,.068],white,.002)
     for(let k=0;k<7;k++)box([-L-.098+k*.032,.076*h,R+.172],[.012,.004,.029-.003*(k%3)],rim)
   }
   tube([[-.282,h*.055,.838],[-.225,h*.048,.796],[-.114,h*.023,.84]],.006,steel)
 }
 // Saddle, lock, rear light, cable, chain case and optional derailleur.
 oval([-.235,0,.844],[.102,width*.5,.036],rubber)
 oval([-.143,0,.842],[.107,.045,.029],rubber)
 box([-.357,0,.594],[.115,.157,.137],black,.025)
 box([-.357,0,.655],[.12,.154,.048],body,.02)
 box([-L-.273,0,R+.233],[.039,.075,.043],0xd33c2d,.01)
 tube([[-.04,-.086,.39],[-.34,-.086,.39],[-L,-.086,R+.053]],.023,body)
 rod([-L,-.086,R-.048],[-.046,-.086,.19],.007,black)
 tube([[-.18,0,.635],[-.236,0,.644],[-.36,0,.599]],.007,black)
 if(opt.includes('gears')){
   for(let k=0;k<6;k++)arc(-L,-.053-.005*k,R,.083-.009*k,.004,steel)
   rod([-L,-.09,R],[-L+.056,-.09,R-.134],.019,black)
   arc(-L+.056,-.09,R-.134,.031,.009,steel)
 }
 if(opt.includes('cup')){
   for(const z of [.509,.584])paintRing(z)
   function paintRing(z){
    rod([.171,.09,.456],[.171,.09,z],.005,black)
    tube(Array.from({length:17},(_,i)=>[.21+.046*cos(i*pi/8),.09+.046*sin(i*pi/8),z]),.005,black)
   }
 }
 finish('frame')
 parts.userData={L,R,hb}
 return parts
}

export function rider(fine=false){
 const {parts,finish,rod,tube,box,oval,loft}=kit(fine)
 const skin=0xc48966,hair=0x261f21,shirt=0xf1efe9,jeans=0x34435b,pack=0x264841
 loft([[-.069,0,.02,.067],[-.02,0,.122,.163],[.155,0,.107,.155],[.342,.014,.12,.184],[.43,.013,.092,.198],[.492,.014,.071,.087],[.5,0,.02,.02]],shirt)
 oval([0,0,.002],[.107,.156,.101],jeans)
 rod([0,0,.465],[.021,0,.576],.061,skin,.052)
 oval([.034,0,.636],[.102,.089,.128],skin)
 oval([.004,0,.712],[.113,.1,.083],hair)
 oval([-.029,0,.636],[.074,.1,.094],hair)
 oval([.133,0,.63],[.016,.015,.021],skin)
 oval([.129,0,.591],[.004,.021,.003],0x7e4037)
 box([-.148,0,.247],[.143,.309,.411],pack,.06)
 box([-.22,0,.181],[.078,.27,.183],0x1e3834,.033)
 box([-.258,0,.227],[.008,.213,.01],0x829895)
 box([-.26,0,.163],[.006,.059,.032],0xd1ad74)
 for(const h of sides){
   const y=.128*h
   tube([[-.148,y,.389],[-.058,y,.47],[.075,y,.449],[.103,y,.368],[.08,y,.188],[-.121,y,.089]],.023,pack)
   oval([.024,h*.086,.628],[.021,.013,.031],skin)
   oval([.131,h*.035,.65],[.006,.007,.005],hair)
   rod([.123,h*.022,.67],[.119,h*.057,.667],.004,hair)
   tube([[-.23,y,.213],[-.238,y,.255],[-.23,y,.296]],.003,steel)
 }
 finish('body')
 for(const h of sides){
   const s=h>0?'L':'R'
   // Local Z runs along the bone. Knee and elbow targets drive both ends.
   loft([[-.062,0,.004,.004],[0,0,.081,.075],[.18,0,.073,.07],[.36,0,.057,.059],[.438,0,.06,.057],[.475,0,.01,.01]],jeans)
   finish('thigh'+s)
   loft([[-.046,0,.005,.005],[0,0,.061,.06],[.13,0,.064,.058],[.34,0,.046,.045],[.405,0,.044,.044],[.414,0,.01,.01]],jeans)
   rod([0,0,.396],[0,0,.44],.035,shirt)
   finish('shin'+s)
   box([.044,0,-.056],[.257,.101,.038],white,.015)
   oval([.047,0,-.023],[.123,.053,.047],0x4b6067)
   for(let k=0;k<4;k++)rod([.031+.016*k,-.036,.017-k*.004],[.031+.016*k,.036,.017-k*.004],.003,shirt)
   finish('shoe'+s)
   rod([0,0,.172],[0,0,.302],.044,skin,.037)
   oval([0,0,0],[.064,.064,.072],shirt)
   rod([0,0,0],[0,0,.204],.065,shirt,.059)
   finish('arm'+s)
   oval([0,0,.004],[.037,.037,.047],skin)
   rod([0,0,0],[0,0,.277],.039,skin,.026)
   oval([0,0,.291],[.041,.036,.05],skin)
   if(h===1)rod([0,0,.216],[0,0,.24],.034,black)
   finish('hand'+s)
 }
 return parts
}

export function pose(person,bike,phase,spin,stride,steer=0){
 const {L,R,hb}=bike?.userData||{}
 const part=(name)=>person.getObjectByName(name)
 const body=part('body')
 const lean=bike?.324:.058+stride*.07
 body.position.set(bike?-.175:0,0,bike?.943:.956+stride*.027*cos(phase*2))
 body.rotation.set(0,lean,bike?0:.09*stride*sin(phase))
 const fork=new T.Quaternion().setFromAxisAngle(axis,steer)
 if(bike){
   const b=name=>bike.getObjectByName(name)
   b('fork').position.set(L,0,0);b('fork').quaternion.copy(fork)
   b('crank').position.set(-.046,0,.288);b('crank').rotation.y=phase
   for(const h of sides){
     const wheel=b(h>0?'front':'rear')
     wheel.position.set(L*h,0,R);wheel.rotation.set(0,spin,h>0?steer:0,'ZYX')
   }
 }
 function bone(name,p,q,len){
   const o=part(name),d=q.clone().sub(p)
   o.position.copy(p);o.scale.z=d.length()/len
   o.quaternion.setFromUnitVectors(axis,d.normalize())
 }
 function bend(a,c,l1,l2,sign){
   const d=c.clone().sub(a),len=d.length()
   d.normalize()
   const x=(len*len+l1*l1-l2*l2)/(2*len)
   const normal=v(sign,0,0).addScaledVector(d,-sign*d.x).normalize()
   return a.clone().addScaledVector(d,x).addScaledVector(normal,Math.sqrt(Math.max(.0001,l1*l1-x*x)))
 }
 for(const h of sides){
   const s=h>0?'L':'R'
   const hip=body.position.clone().add(v(0,h*.103,0))
   const shoulder=v(0,h*.184,.409).applyQuaternion(body.quaternion).add(body.position)
   let ankle,grip
   if(bike){
     const pedal=bike.getObjectByName('pedal'+s)
     pedal.position.set(-.046+h*.162*cos(phase),h*.157,.288-h*.162*sin(phase))
     ankle=pedal.position.clone().add(v(-.071,0,.09))
     grip=v(.287-L,h*.257,hb+.014).applyQuaternion(fork).add(v(L,0,0))
   }else{
     ankle=v(stride*h*.325*cos(phase),h*.102,.076+stride*.157*Math.max(0,-h*sin(phase)))
     grip=v(.071-stride*h*.244*cos(phase),h*.216,.813+.104*stride)
   }
   const knee=bend(hip,ankle,.446,.445,1),elbow=bend(shoulder,grip,.303,.294,-1)
   bone('thigh'+s,hip,knee,.446);bone('shin'+s,knee,ankle,.445)
   part('shoe'+s).position.copy(ankle)
   bone('arm'+s,shoulder,elbow,.303);bone('hand'+s,elbow,grip,.294)
 }
}
export function disposeRig(group){
 if(group)for(const mesh of group.children){mesh.geometry.dispose();mesh.material.dispose()}
}
