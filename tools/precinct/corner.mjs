import {canopy,porcelain,roof} from './trades.mjs'
import {element,between,spin,pt,PI,sin,cos,slot,lettering,arc,rng,mesh} from './profiles.mjs'
import {hardscape,pavements,servicework} from './forecourt.mjs'
import {planting,bedding} from './garden.mjs'
import {restaurant,glassArt} from './restaurant.mjs'

const center=[232.38,-529.92,0]
const nickel=0x8e938e,steel=0x515458,red=0x9f2e1d,cream=0xd0c5ae

function roofPlant(k){
 // Intake transition, weathered folded box sides and a separate roof curb.
 const t=-.176,anchor=pt(15.81,t,0)
 const xyz=(d,w,h)=>[anchor[0]+d*cos(t)-w*sin(t),anchor[1]+d*sin(t)+w*cos(t),h]
 element(k,xyz(-.784,0,11.168),[1.944,1.719,.196],cream,t,.024)
 element(k,xyz(-.803,0,11.764),[1.486,1.435,1.157],nickel,t,.083,.51,.5)
 for(const w of [-.717,.717])for(let i=0;i<8;i++){
   between(k,xyz(-1.453,w,11.563+i*.078),xyz(-.272,w,11.563+i*.078),.075,.031,steel,.006)
 }
 element(k,xyz(-.802,0,12.38),[1.581,1.56,.109],0xa5a9a6,t,.044,.54,.48)
 element(k,xyz(.092,0,11.463),[.597,.708,.688],0x8a9294,t,.097)
 // The curb and coping are divided into full sections, including a small
 // change in radius at the lower edge of the return.
 for(let i=0;i<43;i++){
   const a=-1.548+i*.051,b=a+.05087
   arc(k,[[17.461,11.049],[17.626,11.049],[17.636,11.102],[17.593,11.136],[17.473,11.136]],a,b,0xbeb5a5)
   arc(k,[[18.057,10.567],[18.099,10.586],[18.099,11.065],[18.053,11.082]],a,b,i%5===2?0xd9d5c5:0xe5dec7)
 }
 // Reglazing rails and tie-backs on the panel joints.
 for(let i=0;i<19;i++){
   const a=-1.541+i*.111
   const p=pt(15.573,a,10.486)
   k.rod(p,pt(16.187,a,10.184),.018,nickel,.018,9)
   k.rod(pt(16.187,a,10.184),pt(16.218,a,10.486),.018,nickel,.017,9)
 }
}
function queue(k){
 // Recessed drain mat around the short, glazed return.
 for(let i=0;i<5;i++){
  const x=-5.055+.829*i
  element(k,[x,-15.407,1.549],[.816,1.047,.012],0x595550)
  for(let j=0;j<25;j++){
    element(k,[x,-15.898+j*.04,1.561],[.811,.016,.012],j%5?0x7d7c72:0xb4b8af)
  }
 }
 const x=-5.896,y=-15.354
 spin(k,x,y,[[.029,1.543],[.237,1.543],[.231,1.571],[.181,1.596],[.055,1.622],
  [.046,1.642],[.044,2.572],[.058,2.606],[.051,2.641],[.026,2.657]],nickel,28)
 // Narrow freestanding directional placard, angled towards the approach.
 const t=.227
 element(k,[x,y,2.686],[.652,.066,.901],steel,t,.025)
 const map=(a,h,d)=>[x+a*cos(t)+d*sin(t),y+a*sin(t)-d*cos(t),h]
 element(k,map(0,2.686,.037),[.586,.011,.837],0x9b2424,t,.009)
 lettering(k,'到店取餐',(u,v)=>map((u-.5)*.468,2.812+.118*v,.045),0xffedc8,-.54)
 lettering(k,'02',(u,v)=>map((u-.5)*.365,2.441+.263*v,.048),0xffe0a2,-.49)
 for(let i=0;i<6;i++)element(k,map(-.199+i*.08,2.369,.052),[.045,.004,.016],0xffebbc,t)
}
function rack(k){
 // East of the two terrace flights. Hoops and the leading edge sit behind
 // the pedestrian route and provide contact for the actual parked bicycles.
 const color=0xd5af50
 for(const y of [-19.575,-21.695])
  element(k,[8.228,y,.129],[5.683,.071,.008],color)
 for(const x of [5.42,11.035])element(k,[x,-20.63,.129],[.061,2.139,.008],color)
 for(let i=0;i<8;i++){
   const x=5.667+.726*i
   const y=-20.402
   for(const d of [-.396,.396]){
     spin(k,x,y+d,[[.001,.125],[.07,.126],[.079,.148],[.071,.172],[.029,.178],[.022,.181]],nickel,15)
     for(const a of [-.041,.041])k.rod([x+a,y+d,.17],[x+a,y+d,.19],.009,0x414745,.009,6)
   }
   k.tube([[x,y-.396,.158],[x,y-.396,.629],[x,y-.332,.811],[x,y-.184,.861],
    [x,y+.189,.861],[x,y+.342,.791],[x,y+.396,.603],[x,y+.396,.158]],.023,nickel,23,9)
   k.rod([x,y-.396,.448],[x,y+.396,.448],.018,nickel,.018,9)
 }
}
function serviceBay(k){
 for(let j=0;j<11;j++){
   const x=-51.669+4.287*j
   if(Math.abs(x+23.9)<4.776)continue
   for(const h of [.735,5.615]){
     const base=h>.8?10.475:4.941
     const reach=h>.8?13.12:13.42
     element(k,[x,-reach,base-.102],[2.118,.936,.17],0x5a5e59,0,.029)
     for(let i=0;i<6;i++)
        element(k,[x,-reach-.397+i*.161,base-.195],[2.023,.033,.047],0xbab8aa)
     k.tube([[x-.883,-reach-.408,base-.171],[x-.953,-reach-.422,base-.244],
       [x-.963,-reach-.657,base-.287],[x-.979,-reach-.726,base-.293]],.019,nickel,7,6)
   }
 }
 for(let i=0;i<4;i++){
   const x=-27.818+i*2.611
   element(k,[x,-14.151,4.711],[.07,3.858,.058],0x676c66)
 }
}
export function buildCorner(add){
 add('EastCurb',center,'Mineral',hardscape,{collision:true,range:145})
 add('EastPaving',center,'Mineral',pavements,{range:92})
 add('CopperLeader',center,'Plain',k=>{servicework(k);roofPlant(k);serviceBay(k);roof(k)},{range:153})
 add('Camellia',center,'Plain',planting,{range:110})
 add('Pennisetum',center,'Plain',bedding,{range:50,cast:false})
 add('DiningRoom',center,'Hall',k=>{restaurant(k);queue(k);canopy(k);porcelain(k)},{range:117})
 add('BakeryVinyl',center,'Hall',glassArt,{range:114,cast:false})
 add('LandingRack',center,'Plain',rack,{range:96,collision:true})
 const random=rng(94398)
 const bikes=new Map()
 for(const [i,model] of [6,7,5,4,7,9,4].entries()){
   const tag='StreetCycle'+String(model).padStart(2,'0')
   if(!bikes.has(tag))bikes.set(tag,[])
   const yaw=(i===1?-1:1)*(83.5+random()*9.74)
   bikes.get(tag).push([238.403+.726*i,-509.305+.117*(random()-.51),.129,yaw])
 }
 for(const [name,poses] of bikes)add.reference(name,poses)
}
