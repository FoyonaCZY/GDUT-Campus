// Close-range fit-out. All dimensions relative to the corresponding main
// structure. No private footage or extracted product textures are required.
import * as T from 'three'
import {finish} from '../source/precision.js'

const {sin,cos,PI}=Math
const steel=0xadb7be,graphite=0x30363a,dark=0x131c20,frost=0xeae6db
const copper=0x98643d,white=0xfff2d6,brass=0xcca976,cherry=0xb82b31

function lathe(k,x,y,z,sections,c,r=.32,m=.44,n=32){
 const g=new T.LatheGeometry(sections.map(p=>new T.Vector2(...p)),n)
 g.rotateX(PI*.5)
 k.paint(g,c,[x,y,z]);finish(g,r,m)
}
function softPanel(k,centre,dims,c,light=1.28){
 const g=new T.BoxGeometry(...dims)
 k.paint(g,c,centre)
 finish(g,-light,.012)
}
function bent(k,pts,r,c){
 k.tube(pts,r,c,17,8)
}

function tea(k){
 const {box,rod}=k
 // Stainless urns, lids, sight glasses, spigots and drip trays at the rear counter.
 const base=1.002
 for(let i=0;i<3;i++){
   const x=-1.806+.374*i,y=-3.142
   box([x,y+.104,base+.016],[.339,.451,.031],graphite,.008)
   lathe(k,x,y,base,[[0,.03],[.137,.03],[.148,.041],[.15,.108],
     [.144,.126],[.144,.428],[.152,.435],[.152,.459],[.128,.467],[.088,.486],[.019,.491],[.012,.527],[0,.527]],steel)
   lathe(k,x,y,base,[[.145,.133],[.148,.136],[.148,.409],[.144,.418]],i===1?0x505653:0x8a4431,.43,.081)
   for(const z of [.052,.412,.457])
     lathe(k,x,y,base,[[.145,z],[.153,z+.006],[.153,z+.012],[.145,z+.016]],graphite,.33,.141,24)
   for(const s of [-1,1]){
     const a=x+s*.148
     bent(k,[[a,y-.048,1.396],[a+.025*s,y-.048,1.395],
        [a+.025*s,y+.033,1.375],[a,y+.044,1.375]],.009,graphite)
   }
   rod([x+.076,y+.135,1.162],[x+.076,y+.135,1.388],.011,frost,.011,9)
   for(let j=0;j<7;j++)box([x+.074,y+.148,1.18+j*.033],[.012,.002,.002],graphite)
   bent(k,[[x,y+.1,1.194],[x,y+.2,1.194],[x,y+.213,1.185],[x,y+.213,1.154]],.017,steel)
   rod([x,y+.192,1.19],[x,y+.213,1.247],.011,dark,.014,12)
   for(let j=0;j<9;j++)rod([x-.087+j*.022,y+.153,1.036],[x-.087+j*.022,y+.319,1.036],.005,steel,.005,6)
 }
 // Ice machine with rounded corners, a bottle bay, louvred vent and
 // stepped bezel. Its feet sit on the worktop clear of the LED menu.
 box([1.828,-3.117,1.34],[.676,.564,.654],0xd7cec0,.032)
 box([1.828,-2.828,1.326],[.552,.035,.519],graphite,.017)
 box([1.828,-2.789,1.261],[.455,.052,.329],dark,.012)
 box([1.828,-2.754,1.13],[.468,.147,.041],steel,.009)
 for(let i=0;i<10;i++)box([1.828,-2.797,1.465+i*.012],[.439,.009,.005],0x7b8582)
 for(let s of [-1,1]){
   const x=1.828+s*.09
   rod([x,-2.749,1.436],[x,-2.749,1.374],.033,steel,.026,16)
   rod([x,-2.736,1.412],[x,-2.699,1.378],.011,cherry,.013,9)
 }
 // Cup sealer and clear roll, ribbon of film passing over the two guides.
 const x=.754,y=-3.147
 box([x,y,1.036],[.386,.475,.069],0xc0bbb1,.016)
 for(const s of [-1,1]){
   box([x+s*.156,y-.071,1.261],[.046,.341,.406],0xc23737,.021)
   rod([x+s*.156,y-.135,1.431],[x+s*.156,y-.109,1.678],.024,steel,.017,10)
 }
 box([x,y-.027,1.463],[.362,.406,.13],0xc73836,.025)
 box([x,y+.173,1.447],[.301,.021,.065],graphite,.008)
 rod([x-.197,y-.108,1.652],[x+.197,y-.108,1.652],.021,steel,.021,18)
 rod([x-.118,y-.108,1.652],[x+.118,y-.108,1.652],.118,0xc2c4b9,.118,36)
 rod([x-.097,y-.108,1.652],[x+.097,y-.108,1.652],.119,0xeae4c5,.119,36)
 for(let j=0;j<6;j++)box([x-.085+j*.032,y+.095,1.065],[.017,.21,.016],steel)
 // Rear metal hook rail, paper tray, dispenser nozzles and cup lids.
 for(const z of [.21,.831])box([0,-2.751,z],[4.449,.044,.033],steel,.004)
 for(let i=0;i<9;i++){
   const u=-2.008+i*.502
   box([u,-2.748,.534],[.481,.019,.535],i%2?0xa93331:0x992824,.012)
   bent(k,[[u-.082,-2.739,.724],[u-.08,-2.715,.735],[u+.08,-2.715,.735],[u+.082,-2.739,.724]],.007,steel)
 }
 for(let j=0;j<4;j++){
   const x=-.634+j*.158
   const top=1.21+.082*(j%2)
   lathe(k,x,-3.146,1.001,[[.022,0],[.051,0],[.057,.013],[.058,.141],[.044,.164],
     [.022,.171],[.018,.193],[0,.193]],[0x793922,0xe2ae57,0xb43e33,0x754627][j],.256,.043,20)
   rod([x,-3.146,1.19],[x,-3.146,top],.012,frost)
   rod([x-.01,-3.146,top],[x+.023,-3.079,top],.008,frost)
   box([x,-3.089,1.101],[.061,.008,.054],0xfce0bb)
 }
 for(let i=0;i<17;i++)lathe(k,1.244,-2.944,1.003+i*.008,
   [[0.,0.],[.056,0.],[.06,.006],[.057,.009],[.039,.012],[0,.012]],frost,.446,.023,22)
}

function counter(k){
 // East door centre in the common plan is 16 cm east of this kit pivot.
 const {box,rod}=k
 for(const side of [-1,1]){
   for(const [y,x]of [[3.797,1.176],[1.708,.708]]){
     softPanel(k,[x,y*side,2.071],[.031,.033,2.859],0xffdb9a,1.51)
   }
   for(const z of [1.121,2.443,3.227])
     for(const y of [1.611,3.791]){
       box([.419,y*side,z],[.031,.087,.116],brass,.012)
       for(const d of [-1,1])rod([.434,y*side,z+d*.031],[.447,y*side,z+d*.031],.008,steel,.008,7)
     }
 }
 softPanel(k,[1.179,0,3.517],[.042,7.619,.041],0xffdfa6,1.5)
 softPanel(k,[.715,0,3.404],[.024,3.452,.033],0xffdea9,1.82)
 // The actual tubes are on the underside of the recess, not a letterbox
 // in front of the glazed entry. Keep the central opening uninterrupted.
 for(const d of [1.01,4.18,7.39,10.6,13.81,17.02]){
   softPanel(k,[.16-d,0,4.457],[.095,2.747,.015],0xfff0d9,2.26)
 }
 for(const side of [-1,1]){
   softPanel(k,[-9.993,side*1.521,4.269],[20.13,.027,.051],0xffdca5,1.73)
   for(const d of [3.25,5.96,8.67,11.38,14.09]){
     for(const u of d>7?[2.62,5.86]:[2.62]){
       const p=new T.CylinderGeometry(.174,.174,.012,24).rotateX(Math.PI*.5)
       k.paint(p,white,[.16-d,side*u,3.121]);finish(p,-2.26,.015)
     }
   }
 }
 let seed=240916
 const random=()=>{seed=48271*seed%2147483647;return seed/2147483647}
 for(let j=0;j<3;j++){
   const y=(j-1)*5.41
   softPanel(k,[-18.059,y,2.728],[.158,5.162,.021],0xffdfab,2.06)
   softPanel(k,[-17.965,y,4.088],[.02,5.216,.036],0xffc79d,1.75)
   // Gastronom trays. Contoured rim, edible clusters and a steel ladle
   // with a shallow pressed bowl rather than flat patches across the bar.
   for(let i=0;i<9;i++){
     const v=y-2.097+i*.514
     const x=-18.57,z=1.686
     for(const s of [-1,1]){
       rod([x-.194,v+.222*s,z],[x+.194,v+.222*s,z],.011,steel,.011,7)
       rod([x+.194*s,v-.222,z],[x+.194*s,v+.222,z],.011,steel,.011,7)
     }
     const palette=[[0xc98e4c,0xd59b57,0x834b23],[0x456725,0x8fbc41,0x6c8129],
       [0xe9dcbe,0xded5c5,0xf7ebde],[0xa34519,0xc44615,0x73291c]][(j+i)%4]
     for(let q=0;q<38;q++){
       const u=random()-.5,w=random()-.5
       const g=new T.IcosahedronGeometry(1,0)
       const r=.032+.027*random()
       g.scale(r,.044,.017+.042*random())
       g.rotateZ(random()*PI)
       g.setAttribute('uv',new T.Float32BufferAttribute(new Float32Array(g.attributes.position.count*2),2))
       k.paint(g,palette[q%3],[x+u*.276,v+w*.353,z+.012+(.051-.147*(u*u+w*w))])
       finish(g,.38,.014)
     }
     rod([x+.016,v-.062,z+.049],[x-.26,v+.124,z+.189],.009,steel,.015,9)
     lathe(k,x+.016,v-.062,z+.029,[[.0,.0],[.045,.016],[.066,.046],[.069,.048],[.065,.05],[.036,.025],[.0,.012]],steel,.24,.831,18)
   }
   for(const h of [-1,1]){
     const v=y+h*1.793
     box([-18.133,v,1.942],[.003,.211,.133],0x37585e)
     for(let q=0;q<3;q++){
       box([-18.129,v-.035+.061*q,1.95],[.005,.012,.032],0xc9d88b)
     }
   }
   for(const y0 of [y-.72,y+.69]){
     // Slanted uprights support the counter glazing.
     rod([-18.427,y0,1.641],[-18.309,y0,2.166],.014,steel,.014,9)
     rod([-18.309,y0,2.166],[-18.309,y0,2.693],.012,steel,.012,9)
     for(const z of [2.21,2.621])rod([-18.339,y0,z],[-18.27,y0,z],.026,brass,.023,10)
   }
 }
}

function market(k){
 const {box,rod}=k
 // Slab-end nosings, post shoes and serrated expansion strips. Do not
 // close the upper arrival or the turn behind either flight.
 const step=4.03/13,rise=(4.50-.159)/26
 for(let j=0;j<2;j++)for(let i=0;i<13;i++){
   const h=.159+rise*(1+j*13+i)
   const x=j?-1.225:1.225,y=(j?2.872:-1.158)+(j?-1:1)*step*i
   for(const s of [.081,.098,.115])box([x,y+s*(j?-1:1),h+.003],[2.263,.007,.004],0x80786a)
   for(const a of [-.562,0,.562])box([x+a,y+step*.5*(j?-1:1),h+.003],[.004,.296,.003],0x9e9b92)
 }
 for(const x of [-4.706,4.706]){
   box([x,-1.989,.247],[.667,.704,.137],0xaa9871,.007)
   for(const h of [1.057,2.037,3.017])box([x,-2.331,h],[.612,.011,.008],0xa87c33)
 }
 for(const s of [-1,1]){
   const x=s*3.75
   box([x,-.036,3.796],[1.699,.182,.059],0x9a9d91)
   for(let j=0;j<15;j++){
     rod([x-.772+j*.11,-.12,3.35],[x-.772+j*.11,-.12,3.792],.006,0x575f60,.006,5)
   }
   for(let i=0;i<5;i++){
     const y=-.24+i*1.154
     box([s*3.809,y,3.934],[2.42,.14,.23],0xd9d6c4)
   }
 }
 for(let j=0;j<9;j++){
   const x=3.15+.102*j
   box([x,.092,.34],[.05,.012,.032],0x464948)
 }
 // Door closer and the steel threshold below the equipment room.
 box([-3.564,.17,2.432],[.917,.12,.083],0x555955,.009)
 rod([-3.915,.07,2.436],[-3.553,.14,2.393],.014,steel)
 box([-3.547,.128,.346],[1.025,.18,.049],steel,.004)
 for(let i=0;i<4;i++)box([-3.547,.137+i*.017,.371],[1.015,.004,.004],0x707572)
}
export function fixtures(name,k){
 if(name==='CoffeeCorner')tea(k)
 else if(name==='EastTwoDoor')counter(k)
 else if(name==='EastMarket')market(k)
}
