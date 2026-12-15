// Exposed supports on the laboratory wings. All pivots and pitches come
// from the same academic building footprints as the original shell.
import {element,spin,sin,cos,PI,tau,pt,slot,between,rng,sweep,mesh,tint} from './profiles.mjs'

const sill=0xb4b1a7,zinc=0x98a19b,edge=0x555a58,buff=0xbcb39d
function pier(k){
 // Splayed concrete foot interrupted by a stainless guard band.
 spin(k,0,0,[[.457,-.113],[.668,-.113],[.682,.081],[.682,.133],[.673,.152],
    [.638,.177],[.626,.208],[.621,.257],[.597,.273],[.584,.29],
    [.58,.481],[.572,.52],[.532,.526]],0xb4a999,36,.73,.034)
 for(const z of [.21,.477])
    spin(k,0,0,[[.564,z],[.615,z],[.619,z+.021],[.589,z+.028],[.55,z+.028]],0x797771,32,.38,.57)
 for(let j=0;j<10;j++){
    const a=tau*j/10
    k.rod(pt(.675,a,.094),pt(.688,a,.094),.017,edge,.017,6)
 }
}
function knuckle(k){
 spin(k,0,0,[[.528,-.689],[.578,-.679],[.586,-.633],[.592,-.54],[.621,-.516],
   [.63,-.419],[.628,-.353],[.592,-.312],[.577,-.301],[.53,-.301]],sill,34)
 for(const h of [-.632,-.473]){
    spin(k,0,0,[[.541,h],[.625,h],[.627,h+.021],[.5,h+.023]],edge,25,.46,.49)
 }
 // The cast return ends beneath the balcony. The air space between
 // the isolated outer piers and the gallery stays open.
 for(const side of [-1,1]){
   const primitive=[[-.35,-.731],[-.57,-.788],[-.682,-.773],[-1.479,-.49],
     [-1.714,-.46],[-1.792,-.412],[-1.79,-.247],[-.354,-.248]]
   sweep(k,primitive,1,(t,x,z)=>[x,.199*side+.105*t,z],0xc4c1b6)
   k.rod([-.668,.177*side,-.686],[-.668,.391*side,-.686],.032,zinc,.031,8)
 }
}
function reveals(k){
 // Keep the original terracotta or blue inner plane visible between
 // the projecting rails. Use skin returns instead of a painted outline.
 const base=0xbeb6a3,w=2.754
 for(const y of [-w,w]){
   element(k,[0,y,1.48],[.419,.054,2.976],base,0,.009)
   for(let j=0;j<3;j++)element(k,[.192,y+(j-1)*.026,1.48],[.129,.011,2.996],edge)
 }
 for(const z of [.018,2.915]){
   sweep(k,[[.126,z],[.252,z],[.31,z-.032],[.322,z+.005],[.287,z+.043],[.091,z+.042]],
     1,(t,x,h)=>[x,t*5.52-2.76,h],base)
 }
 for(let i=1;i<5;i++){
   const z=.586*i
   element(k,[.184,0,z],[.017,5.461,.018],0x857965)
   element(k,[.192,0,z+.017],[.018,5.465,.021],0xc3b59a)
 }
 for(let j=0;j<9;j++){
   const y=-2.465+j*.617
   const section=[[.17,y-.024],[.26,y-.043],[.316,y+.008],[.313,y+.027],[.302,y+.031],[.248,y-.014],[.17,y+.012]]
   sweep(k,section,1,(t,a,b)=>[a,b,t*2.836+.058],0xa38f73,.54,.27)
   for(const z of [.231,2.73])k.rod([.181,y+.092,z],[.212,y+.092,z],.022,zinc,.021,6)
 }
}
function blade(k){
 for(let j=0;j<6;j++){
   const y=-.76+.302*j
   const section=[[.23,y-.031],[.329,y-.041],[.363,y-.033],[.426,y+.048],
    [.419,y+.071],[.346,y+.004],[.249,y+.011],[.222,y+.047]]
   sweep(k,section,1,(t,x,q)=>[x,q,t*3.934+.078],j%2?0xb19b7e:0xbca787,.613,.176)
 }
 for(const h of [.086,3.89])element(k,[.248,0,h],[.203,1.723,.066],edge,0,.014)
}
function outlet(k){
 for(const s of [-1,1]){
   for(const y of [.856,-.867])element(k,[s*.745,y,.079],[.142,.148,.151],edge)
   for(let i=0;i<14;i++){
    element(k,[s*.862,0,.306+i*.091],[.046,1.734,.033],0x797d73)
    element(k,[0,s*1.022,.328+i*.091],[1.364,.047,.033],0x676d67)
   }
 }
 slot(k,0,0,1.796,1.768,2.123,.076,.086,0xd3d3c9)
 spin(k,0,0,[[.008,1.861],[.715,1.864],[.734,1.984],[.713,1.997],[.674,1.993],
  [.655,1.899],[.003,1.915]],0x636963,36,.48,.42)
 for(let j=0;j<11;j++){
   const r=.099+.05*j
   spin(k,0,0,[[r,1.961],[r+.008,1.961],[r+.008,1.976],[r,1.976]],zinc,32)
 }
 for(let j=0;j<8;j++){
   const a=tau*j/8
   k.rod(pt(.08,a,1.978),pt(.708,a,1.978),.01,zinc,.01,7)
 }
 for(const y of [1.43,3.16,4.893,6.822,8.276]){
   k.rod([0,y,1.45],[0,y+.067,1.45],.334,0x7f827c,.335,20)
   element(k,[0,y,1.039],[.781,.143,.143],0xb4a895)
   for(const x of [-.298,.298])element(k,[x,y,.566],[.081,.121,1.048],0x93968b)
 }
}
function house(k){
 for(const s of [-1,1]){
   for(let i=-1;i<=1;i++){
     const x=i*2.68
     element(k,[x,s*3.02,1.307],[2.346,.076,1.879],edge)
     for(let j=0;j<13;j++){
       const z=.456+.138*j
       const p=[[3.038,z],[3.143,z-.041],[3.182,z-.041],[3.188,z+.001],[3.067,z+.067],[3.043,z+.056]]
       sweep(k,p,1,(t,y,h)=>[x-1.105+t*2.21,y*s,h],zinc)
     }
   }
   element(k,[s*4.483,0,2.607],[.092,6.513,.089],edge)
   element(k,[0,s*3.253,2.608],[9.792,.076,.095],sill)
 }
}
function speedTable(k){
 // The main strip sits 40 mm above the cambered carriageway. Anchor both
 // ends with shaped rubber ramps; join every unit and model recessed plugs.
 for(let j=-5;j<=5;j++){
   const x=j*.81,c=j%2?0xe1a22d:0x373737
   const path=[[-1.322,-.018],[-1.33,.005],[-1.27,.041],[-1.151,.069],
       [-.654,.092],[-.17,.103],[.174,.103],[.653,.093],[1.148,.067],[1.273,.039],
       [1.33,.009],[1.321,-.018]]
   sweep(k,path.slice().reverse(),1,(t,y,z)=>[x+(t-.5)*.801,y,z],c,.81,.025)
   for(const s of [-1,1]){
    for(const t of [-1,1]){
     const [a,b]=[x+s*.247,t*.792]
     k.rod([a,b,.081],[a,b,.097],.038,0x282923,.039,12)
     k.rod([a,b,.097],[a,b,.103],.021,0x686763,.02,6)
    }
    for(let i=0;i<3;i++){
      const y=(.308+.126*i)*s
      element(k,[x,y,.102-.0035*i],[.44,.028,.013],j%2?0xce8e24:0x2a2b2b)
    }
   }
 }
}
export function research(add,p){
 add('LabFoot',p.LabFoot,'Mineral',pier,{range:102})
 add('LabKnuckle',p.LabKnuckle,'Plain',knuckle,{range:98})
 add('CeramicReveal',p.CeramicReveal,'Plain',reveals,{range:149})
 add('SunTrace',p.SunTrace,'Plain',blade,{range:134})
 add('FanOutlet',p.FanOutlet,'Plain',outlet,{range:168})
 add('PlantHouse',p.PlantHouse,'Plain',house,{range:173})
 add('SpeedTable',p.SpeedTable,'Plain',speedTable,{range:96})
}
