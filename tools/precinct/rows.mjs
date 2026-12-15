// Fabrication details share the pitch and handedness of the raw openings.
import {sin,cos,PI,tau,spin,tint,sweep,element} from './profiles.mjs'
import fs from 'node:fs'
import * as T from 'three'

const dark=0x454941,pipe=0x9b9f94,alloy=0xb2b7b4,cream=0xd1cebf
function grommet(k,p,r,angle=0,col=pipe){
 const g=new T.TorusGeometry(r,r*.115,6,18).rotateX(PI/2).rotateZ(angle)
 k.paint(g,col,p)
}
function heatPump(k,v){
 // Wrapped line sets and rolled collars running back into the masonry.
 const s=v?1:-1
 const x=.513*s
 const z=v?.227:.186
 for(const i of [0,1]){
   const u=z+.053*i
   k.rod([x*.933,-.145,u],[x+.051*s,-.145,u],.024,0x9e7849,.024,8)
   k.rod([x,-.145,u],[x+.035*s,-.145,u],.035,0xac8b51,.035,6)
   k.tube([[x+.023*s,-.145,u],[x+.091*s,-.145,u],[x+.168*s,-.131,u+.029],
    [x+.229*s,-.107,u+.139],[x+.257*s,-.132,u+.288],[x+.258*s,-.211,u+.329],
    [x+.258*s,-.464,u+.317]],.019+i*.004,0xc1b9a1,14,7)
   for(const y of [-.235,-.314,-.386])grommet(k,[x+.257*s,y,u+.327],.022,0,dark)
 }
 grommet(k,[x+.258*s,-.409,z+.341],.078,0,cream)
 k.rod([x+.258*s,-.436,z+.341],[x+.258*s,-.411,z+.341],.08,dark,.076,16)
 // Return seam, screw heads, wall bracket and anti-vibration foot.
 for(const i of [-1,1]){
   const w=.344*i
   element(k,[w,-.203,-.029],[.134,.515,.041],0x838680)
   element(k,[w,-.423,-.113],[.079,.057,.302],0x818887)
   k.rod([w,-.397,-.216],[w,-.005,-.047],.018,pipe,.019,8)
   k.rod([w,-.096,-.013],[w,-.096,.018],.054,dark,.051,9)
   for(const h of [.048,.591])k.rod([.455*i,.0,h],[.455*i,.011,h],.013,pipe,.011,7)
 }
 const c=v?0x305475:0x834a38
 element(k,[.315,.004,.542],[.212,.014,.072],c,0,.007)
 for(let i=0;i<7;i++)element(k,[.248+i*.019,.013,.539],[.011,.003,.027],cream)
 // Drawn ribs sit on the rolled top lid.
 for(let i=0;i<6;i++)element(k,[0,-.062-i*.052,.652],[.795,.017,.011],0xc1c3b8)
 for(let i=0;i<13;i++){
   const dir=i*PI/6.5
   const r=.244
   const p=dir=>[-.16+r*cos(dir),.049,.324+r*sin(dir)]
   k.rod(p(dir),p(dir+PI),.0024,0xb1b4ab,.0024,5)
 }
}
function basinSupplies(k,v){
 // An open polypropylene pail with a wired bail, stepped rim and rolled lip.
 const color=[0x7d9ea1,0xd2ba9c,0x9caea5][v]
 for(let i=0;i<3;i++){
   const y=.293+i*.126
   const a=v===2?1.121: -.258
   spin(k,a,y,[[.016,.655],[.042,.657],[.053,.678],[.051,.805],
    [.049,.832],[.033,.848],[.022,.862],[.022,.877],[.003,.877]],i===1?color:0xb1bec6,12)
   k.rod([a,y,.876],[a,y,.909],.025,i===1?0x4d847f:0xe2d5b2,.022,10)
   k.rod([a,y,.708],[a,y,.763],.054,i===2?0x376e89:0xe5e4d3,.054,12)
 }
 const q=v===2?.227:.619,w=.532,h=.634
 spin(k,q,w,[[.003,h],[.094,h],[.145,h+.303],[.156,h+.311],[.15,h+.331],[.137,h+.331],
  [.128,h+.309],[.094,h+.02],[.008,h+.015]],color,24,.42,.016)
 k.tube(Array.from({length:19},(_,i)=>[q+.154*cos(PI*i/18),w+.088*sin(PI*i/18),h+.278+.127*sin(PI*i/18)]),.0041,0xa8aaa4,19,6)
 k.rod([q-.049,w+.088,h+.407],[q+.049,w+.088,h+.407],.01,color,.01,9)
}
function serviceColumn(k,v){
 // Several size changes at the base of a real descending standpipe.
 const x=-1.693
 const c=v?0x8e6350:0xadb0a3
 spin(k,x,.143,[[.039,0],[.063,0],[.061,.176],[.073,.187],[.072,.203],[.054,.211],
   [.054,.769],[.062,.783],[.062,.814],[.053,.831],[.053,3.283]],c,12)
 k.tube([[x,.143,3.199],[x,.143,3.307],[x,.204,3.365],[x,.391,3.406],[x,.577,3.481],
    [x,.633,3.507]],.054,c,12,9)
 for(const z of [.662,1.946,3.032]){
   k.rod([x,.143,z],[x,.143,z+.052],.069,0x71736c,.069,11)
   element(k,[x,.041,z+.026],[.129,.156,.049],pipe)
   for(const side of [-1,1])k.rod([x-.064*side,.176,z+.026],[x-.083*side,.176,z+.026],.012,dark,.014,6)
 }
 const Q=0x714d36
 k.rod([x,.14,1.269],[x+.213,.134,1.269],.031,Q,.032,12)
 k.rod([x+.161,.123,1.269],[x+.161,.265,1.269],.015,Q,.015,7)
 grommet(k,[x+.161,.267,1.269],.072,0,0xb33225)
 for(let j=0;j<4;j++){
   const a=j*PI/2
   k.rod([x+.161,.267,1.269],[x+.161+.072*cos(a),.267,1.269+.072*sin(a)],.005,0x854a36,.005,6)
 }
 // Small printed service label bonded to the wall, no room numbers implied.
 element(k,[x,.226,2.125],[.145,.021,.166],0x244d67,0,.004)
 for(let j=0;j<5;j++)
  element(k,[x-.012,.239,2.179-.024*j],[.083+.006*(j%2),.004,.006],cream)
}
function egress(k){
 // Suspended low-profile batten and asymmetric louvre reflector. The
 // emitter uses the same diffuser channel as the existing dining fixtures.
 const h=3.422,y=1.311
 sweep(k,[[y-.11,h],[y-.093,h-.076],[y+.091,h-.076],[y+.112,h],[y+.11,h+.029],[y-.11,h+.029]],1,
   (f,Y,Z)=>[-.636+1.272*f,Y,Z],0x747c7b)
 for(let j=0;j<2;j++){
   const b=y-.038+j*.076
   k.rod([-.569,b,h-.085],[.569,b,h-.085],.024,0xd2d3c1,.024,10)
   element(k,[0,b,h-.109],[1.139,.032,.009],0xe0e3d1,0,.004,-.598,.014)
 }
 for(const x of [-.497,.497]){
   k.rod([x,y,h+.006],[x,y,3.944],.008,pipe,.008,6)
   k.rod([x,y,3.929],[x,y,3.994],.028,pipe,.028,8)
 }
 k.tube([[.63,y,h],[.704,y,h+.035],[.76,y-.18,h+.021],[.744,.947,3.527]],.01,dark,11,6)
}
export function buildRows(add,meta){
 const f=JSON.parse(fs.readFileSync('Unreal/GDUTWalk/SourceArt/street-anchors.json'))
 if(f.sha256!==meta.sha256)throw Error('Rebuild street anchors first.')
 const pipes=[[],[]],tubs=[[],[],[]],fans=[[],[]],tubes=[]
 for(const [key,x,y,h,r,s=1,t=1] of f.placements){
   const pose=[x/100,y/100,h/100,r,s,1,t]
   const j=Math.abs(Math.round(x*.229+y*.177+h*.37))
   if(key==='CondenserFace'&&h>670&&h<2290)fans[j%2].push(pose)
   if(key==='WashBasin')tubs[j%3].push(pose)
   if(key==='GalleryTray'&&j%7===2)pipes[j%2].push(pose)
   if(key==='GalleryTray'&&j%5===1)tubes.push(pose)
 }
 fans.forEach((p,i)=>add('LineSet'+i,p,'Plain',k=>heatPump(k,i),{range:32}))
 tubs.forEach((p,i)=>add('WashSet'+i,p,'Plain',k=>basinSupplies(k,i),{range:26}))
 pipes.forEach((p,i)=>add('Standpipe'+i,p,'Plain',k=>serviceColumn(k,i),{range:52}))
 add('CorridorLight',tubes,'Hall',egress,{range:51,cast:false})
}
