import {sin,cos,tau,PI,spin,slot,sweep,mesh,element,emblem,lettering,rng,tint,between,pt} from './profiles.mjs'

function gateWell(k){
 // Match the original 1.08 x 1.05 m root bed. Project the base far enough
 // below both the outer lawn and the higher promenade.
 slot(k,0,0,-.016,1.204,1.206,.185,.052,0x796c5c)
 slot(k,0,0,.164,1.16,1.159,.019,.04,0x504637)
 const random=rng(14131)
 for(let j=0;j<4;j++){
   const a=j*PI*.5
   for(let i=0;i<3;i++){
     const start=-.633+i*.423
     sweep(k,[[.501,-.033],[.662,-.033],[.661,.186],[.656,.203],[.636,.216],[.541,.216],[.513,.207],[.501,.201]],1,
        (t,r,h)=>[r*cos(a)-(start+.419*t)*sin(a),r*sin(a)+(start+.419*t)*cos(a),h],tint(0x9b9f92,.851+.176*random()))
   }
   for(let i=0;i<9;i++){
     const x=.443,y=-.402+i*.098
     const at=t=>[t*cos(a)-y*sin(a),t*sin(a)+y*cos(a),.188]
     between(k,at(x-.136),at(x+.073),.027,.02,0x49463c)
   }
 }
 const groups=Array.from({length:6},()=>[[],[],[]])
 for(let j=0;j<127;j++){
   const a=tau*random(),r=.32+random()*.239
   const [x,y]=pt(r,a,0)
   for(let i=0;i<4;i++){
     const [P,F,S]=groups[i+Math.floor(2.8*random())]
     const t=tau*random(),C=cos(t),V=sin(t)
     const L=.061+.153*random(),h=.042+random()*.164
     const b=P.length/3,w=.009+.014*random()
     P.push(x,y,.163,x+C*L*.41-V*w,y+V*L*.41+C*w,.19+h,x+C*L*.45,y+V*L*.45,.19+h*.95,
            x+C*L*.46+V*w,y+V*L*.46-C*w,.19+h*.87,x+C*L,y+V*L,.191+h*.614)
     F.push(b,b+2,b+1,b,b+3,b+2,b+1,b+2,b+4,b+2,b+3,b+4)
     S.push(.24,1.062,.683,1.138,1.217)
   }
 }
 groups.forEach(([p,f,s],i)=>mesh(k,p,f,[0x4a6a31,0x618341,0x49632b,0x647d39,0x839448,0x868b52][i],.726,.021,s))
}

function umbrella(k){
 const green=0x247759,pale=0xe4d9b1
 // The photographed municipal green stall is modelled from the street
 // as a cantilevered folding counter. Its centre pole is shared.
 const p=(q,z,y=.295)=>[y,q,z]
 const fabric=[0x237b54,0x2b9065,0x287c54,0x248462]
 for(let j=0;j<12;j++){
   const a=j*PI/6,b=a+PI/6,v=[],f=[],c=[]
   for(let i=0;i<=9;i++){
     const u=i/9,t=a+(b-a)*u,d=.054*sin(u*PI)
     const r=1.418-.034*sin(u*PI)
     const z=2.267-d
     const k=v.length/3
     v.push(...pt(.019,t,2.936),...pt(.552,t,2.738+.031*sin(PI*u)),...pt(1.018,t,2.526+.049*sin(PI*u)),
          ...pt(r,t,2.317),...pt(r+.009,t,z-.119),...pt(r+.012,t,z-.136))
     c.push(1.1,1.11,1,.956,.88,1.25)
     if(i)for(let m=0;m<5;m++){
       const a=k+m
       f.push(a-6,a-5,a,a-5,a+1,a)
     }
   }
   mesh(k,v,f,fabric[j%4],.739,.026,c)
   k.tube(Array.from({length:10},(_,l)=>{
    const r=1.435-.034*sin(PI*l/9)
    return pt(r,a+l*(b-a)/9,2.135-.054*sin(PI*l/9))
   }),.011,pale,10,7)
   k.rod(pt(.009,a,2.93),pt(1.418,a,2.317),.009,0x375e4c,.008,6)
   k.rod(pt(.025,a,2.157),pt(.721,a,2.478),.015,0xa2a796,.01,8)
 }
 spin(k,0,0,[[.004,2.916],[.114,2.917],[.099,2.958],[.047,2.98],[.023,3.062],[.004,3.071]],0xb4b8a0,22)
 slot(k,-.291,0,1.031,.861,1.822,.061,.043,0xaaa89a)
 for(const s of [-1,1]){
  for(const z of [.383,.927])element(k,[-.284,s*.812,z],[.679,.041,.023],0xc0c6b8)
  for(const z of [.51,.562,.617,.675,.742])element(k,[-.266,s*.808,z],[.384,.011,.013],0x253e33)
  for(const x of [-.574,.012]){
    k.rod([x,s*.779,.239],[x,s*.779,1.119],.021,0x92988e,.021,10)
    k.rod([x-.058,s*.759,.168],[x+.058,s*.759,.168],.102,0x303128,.102,21)
    k.rod([x-.064,s*.759,.168],[x+.064,s*.759,.168],.053,0x999587,.053,16)
  }
 }
 // Fluted food steamer, rolled cap and insulated handle.
 const x=-.428,y=.502
 for(let i=0;i<4;i++){
   const z=1.092+i*.083
   spin(k,x,y,[[.026,z],[.213,z],[.229,z+.009],[.232,z+.064],[.239,z+.071],[.236,z+.085],[.218,z+.085],[.217,z+.026]],i%2?0xb78e57:0xbd9869,32,.62,.09)
   for(let j=0;j<21;j++){
     const t=tau*j/21,r=.235
     k.rod([x+r*cos(t),y+r*sin(t),z+.017],[x+r*cos(t),y+r*sin(t),z+.07],.0038,0x835b32,.004,6)
   }
 }
 spin(k,x,y,[[.031,1.411],[.238,1.41],[.243,1.433],[.136,1.498],[.027,1.51]],0xb8b1a3,40,.34,.69)
 k.tube([[x-.071,y,1.493],[x-.051,y,1.544],[x+.063,y,1.544],[x+.081,y,1.493]],.014,0x323337,10,8)
 for(let i=0;i<4;i++){
   const x=-.489+(i%2)*.176,y=-.506+(i>>1)*.183
   spin(k,x,y,[[.011,1.086],[.074,1.092],[.079,1.308],[.073,1.337],[.024,1.376],[.019,1.416],[.001,1.422]],
      [0x912719,0xc07721,0xbd9f57,0xd2cec0][i],19)
   k.rod([x,y,1.203],[x,y,1.287],.08,0xe6d9b5,.08,18)
 }
 for(const s of [-1,1]){
   const x=s===1?.147:-.739
   element(k,[x,0,.827],[.051,1.211,.284],green,0,.022)
   lettering(k,'早餐供应',(u,v)=>[x+.03*s,s*(u-.5)*.876,.732+.176*v],0xfff0c1,-.767,.028)
 }
 // Hinged awning arms and counter-side narrow rail.
 for(const y of [-.747,.747]){
   k.tube([[-.61,y,.412],[-.861,y,.807],[-.942,y,.868],[-.953,y,1.006]],.018,0x62675a,11,7)
 }
 slot(k,-.856,0,1.002,.294,1.653,.043,.037,0xb9b6a3)
}

function portal(k){
 const frame=0x696964,white=0xd5d2c2
 // Street view of the existing booth. The gate datum is at the inner wall.
 const y=5.07,x=3.535
 for(const z of [.236,.391,2.563,2.823,3.175]){
   element(k,[x+.018,y,z],[.072,4.22,z===.391?.113:.031],z<.6?0x393939:frame)
 }
 for(const v of [y-1.391,y-.475,y+.475,y+1.391]){
   element(k,[x+.059,v,1.795],[.053,.061,1.293],0x737975)
 }
 // Drip edge under the eaves. Skirts return around the uneven tile reveals.
 for(let j=0;j<27;j++){
   const v=y-2.073+j*.161
   element(k,[x+.039,v,.813],[.012,.008,.776],0x797970)
   element(k,[x+.039,v,2.624],[.012,.008,.339],0xbab8aa)
 }
 for(let j=0;j<6;j++)element(k,[x+.039,y,.437+j*.137],[.012,4.231,.009],0x9b9b8e)
 sweep(k,[[3.519,1.072],[3.741,1.062],[3.764,1.081],[3.748,1.124],[3.529,1.145]],1,
  (f,a,b)=>[a,3.624+2.921*f,b],0x7a7e75)
 for(const z of [2.937,3.096])element(k,[3.742,y-.163,z],[.066,5.303,.031],0x574d45)
 for(let j=0;j<8;j++){
   const v=y-1.911+j*.575
   element(k,[3.671,v,2.908],[.159,.046,.063],frame)
 }
 const x1=3.536,y1=y-1.913
 k.rod([x1,y1,.134],[x1,y1,2.838],.046,white,.046,14)
 for(const z of [.189,.279,.831,1.398,2.317,2.786])
  k.rod([x1,y1,z],[x1,y1,z+.061],.059,0x797873,.058,13)
 k.tube([[x1,y1,2.661],[x1-.04,y1,2.72],[x1-.28,y1,2.738],
  [x1-.551,y1,2.741]],.047,frame,13,9)
}
export function entranceWork(add,p){
 add('GateTreeBase',[[-491.26,-412.711,0],[-491.247,-400.344,0],[-484.576,-399.625,0],[-479.582,-413.64,0]],'Mineral',gateWell,{range:73})
 add('KioskCanopy',[-481.323,-401.424,0],'Hall',umbrella,{range:90})
 add('WestEntry',[-487.8,-406.5,0],'Plain',portal,{range:76})
}
