// South portico and the school-stone forecourt. The treads themselves
// are part of the walkable map. Here only fit their exposed nosings,
// hardware, articulated stone bed, planted fringes and grid connections.
import {sin,cos,PI,tau,rng,pt,tint,sweep,element,spin,mesh,slot,between} from './profiles.mjs'

const steel=0xacb2b4,dark=0x555957,limestone=0xb7aa94
function course(k,small){
 const rng1=rng(small?79916:9222)
 const cols=small?12:4,rows=small?6:4
 const w=1/cols,d=1/rows
 for(let i=0;i<cols;i++)for(let j=0;j<rows;j++){
   const x=-.5+(i+.5)*w,y=-.5+(j+.5)*d
   const c=small?0x948e84:0xc1baae
   const color=tint(c,.893+.142*rng1())
   const t=small?.0022:.0013
   // A nonzero paving joint between four eased returns.
   const rings=[[w*.5-t,d*.5-t,-.004],[w*.5-t,d*.5-t,.001],
     [w*.5-1.63*t,d*.5-1.63*t,.004+rng1()*.0014]]
   const p=[],ix=[]
   for(const [a,b,z]of rings){
     for(const [u,v]of [[-a,-b],[a,-b],[a,b],[-a,b]])p.push(x+u,y+v,z)
   }
   for(let row=0;row<2;row++)for(let f=0;f<4;f++){
     const a=row*4+f,b=row*4+(f+1)%4
     ix.push(a,b,b+4,a,b+4,a+4)
   }
   ix.push(8,9,10,10,11,8)
   // Split the normals at the top. Smoothing across adjacent bevels
   // makes a large flat paver look inflated at walking distance.
   const size=p.length/3
   for(let g=0;g<4;g++)p.push(...p.slice(24+g*3,27+g*3))
   ix.splice(ix.length-6,6,size,size+1,size+2,size+2,size+3,size)
   mesh(k,p,ix,color,.785,.01)
 }
}
function treads(k){
 // One scale-normalised full run. The untiled nosing is separately folded.
 const front=[[-.026,-.042],[-.023,-.013],[-.017,-.004],[-.005,.002],
 [.038,.003],[.052,.006],[.059,.006],[.063,.003],[.118,.004],[.118,-.018],
 [.017,-.025],[.011,-.041],[.006,-.043]]
 sweep(k,front,1,(t,y,z)=>[t-.5,y,z],0x8d8d89,.753)
 for(const y of [.036,.066,.091]){
   element(k,[0,y,.007],[1,.011,.006],0x5b5a54)
 }
 for(let j=1;j<14;j++){
   const x=-.5+j/14
   element(k,[x,.274,.004],[.00055,.314,.006],0x65645c)
   element(k,[x,-.004,-.086],[.00055,.009,.119],0x79776f)
 }
}
function posts(k){
 // Threaded post covers, through-bolts, shadow collar and lower foot.
 spin(k,0,0,[[.031,-.022],[.086,-.021],[.091,.006],[.081,.016],[.064,.018],
              [.056,.045],[.047,.131],[.039,.148],[.029,.144]],steel,21)
 for(let i=0;i<4;i++){
   const [x,y]=pt(.067,i*tau/4+.136,0)
   k.rod([x,y,.014],[x,y,.027],.008,dark,.008,6)
 }
}
function hedge(k,variant){
 const rand=rng(827+variant),P=[],I=[],S=[]
 const palette=[0x4a6c23,0x652f38,0xa3ac3d]
 for(let i=0;i<224;i++){
   const x=rand()-.5,y=rand()-.5
   const z=.028+.014*sin(y*6+x*5)+.022*rand()
   for(let j=0;j<5;j++){
     const n=P.length/3,t=tau*rand(),u=cos(t),v=sin(t),L=.038+.044*rand(),w=L*.336
     const Z=z+.014*j,shade=.68+rand()*.518
     const blade=(a,b,h)=>{
       const dx=x+L*u*a-w*v*b,dy=y+L*v*a+w*u*b
       P.push(dx,dy,Z+dy*.20337+h)
     }
     blade(0,0,-.031);blade(.49,-1,.017);blade(.423,0,.009);blade(.38,1,.029);blade(1,0,.025+rand()*.015)
     I.push(n,n+1,n+2,n,n+2,n+3,n+2,n+1,n+4,n+3,n+2,n+4)
     S.push(.514,shade,shade*.89,shade*1.08,shade*1.19)
   }
 }
 mesh(k,P,I,palette[variant],.763,.009,S)
}
function stoneField(k,v){
 const rand=rng(719473+v*421)
 const palette=[0x997044,0xb28a5a,0xb9a488,0x725238,0x805334,0xbb8854,0xc9a675]
 element(k,[0,0,-.017],[1.,1.,.041],0x9c764e)
 const mats=palette.map(()=>[[],[],[]])
 for(let j=0;j<334;j++){
   const [verts,indices,q]=mats[Math.floor(rand()*7)]
   const b=verts.length/3,n=7
   const x=rand()-.5,y=rand()-.5,a=rand()*tau,L=.013+.026*rand(),W=L*(.408+.522*rand())
   verts.push(x,y,.004+L*.614)
   q.push(1.02+rand()*.2)
   for(let i=0;i<n;i++){
     const p=tau*i/n,r=.86+.28*rand()
     const u=L*cos(p)*r,o=W*sin(p)*r
     verts.push(x+cos(a)*u-sin(a)*o,y+sin(a)*u+cos(a)*o,.001+.009*rand())
     indices.push(b,b+1+i,b+1+(i+1)%n)
     q.push(.393+.484*rand())
   }
 }
 mats.forEach(([p,i,s],j)=>mesh(k,p,i,palette[j],.705,.064,s))
}
function lightingCase(k){
 // Enamelled lamp body on a pivot yoke. The existing rectangular portion
 // remains the sealed junction box and mounts to the bed.
 for(const side of [-1,1]){
    element(k,[side*.231,0,.371],[.028,.339,.482],0x3c4546,0,.012)
    k.rod([side*.238,0,.525],[side*.259,0,.525],.042,steel,.041,8)
 }
 element(k,[0,0,.415],[.429,.511,.083],0x424c4e,0,.022)
 const yaw=.385
 const m=(a,b,h)=>[a,b*cos(yaw)-h*sin(yaw),.538+b*sin(yaw)+h*cos(yaw)]
 k.rod(m(0,0,-.093),m(0,0,.081),.168,0x404442,.222,30)
 for(let i=0;i<5;i++){
   const z=-.06+i*.027
   k.rod(m(0,0,z),m(0,0,z+.012),.207,0x303636,.208,32)
 }
 k.rod(m(0,0,.076),m(0,0,.117),.223,0x515454,.232,32)
 k.rod(m(0,0,.119),m(0,0,.122),.197,0xc0bfaf,.199,32)
 for(const a of [0,.9,1.8,2.7,3.6,4.5,5.4]){
   const x=.103*cos(a),y=.103*sin(a)
   k.rod(m(x,y,.122),m(x,y,.125),.04,0xf7e2ae,.047,16)
 }
 k.tube([[.201,.11,.334],[.263,.142,.271],[.293,.12,.059],[.21,.103,.017]],.012,0x3a3933,12,7)
}
function pierHead(k){
 spin(k,0,0,[[.792,-.782],[.838,-.767],[.846,-.714],[.833,-.672],
               [.851,-.613],[.862,-.503],[1.008,-.396],[1.024,-.348],[1.019,-.278],
               [.938,-.238],[.933,.136],[.79,.141]],0x9b968d,44,.711)
 for(let i=0;i<28;i++){
   const a=tau*i/28,p=pt(.853,a,-.576)
   k.rod(p,pt(.989,a,-.384),.029,0xb2b1a9,.026,7)
 }
 for(const d of [-1,1]){
   for(const y of [-.323,.323]){
    element(k,[d*.85,y,-.177],[.48,.074,.446],steel)
    for(let j=0;j<4;j++){
      const x=(.864+j%2*.16)*d,z=-.278+(j>>1)*.192
      k.rod([x,y-.054,z],[x,y+.054,z],.036,0x808483,.036,6)
    }
   }
 }
}
function roofEdge(k){
 // Drain return tucked beneath the primary long beam. Paired seam ends
 // and clip brackets leave a narrow slot between successive cover panels.
 const path=[[-.038,-.079],[.061,-.079],[.073,-.048],[.073,.047],[.057,.064],
             [.012,.071],[-.211,.073],[-.217,.054],[-.013,.051],[.029,.024],[.03,-.041],[-.038,-.041]]
 sweep(k,path,1,(t,y,z)=>[t-.5,y,z],0xa3a8a6)
 for(const x of [-.419,.419]){
   element(k,[x,0,-.191],[.027,.208,.421],0xc8cfce)
   for(const z of [-.196,-.316])k.rod([x,-.114,z],[x,-.091,z],.031,0x666968,.031,8)
 }
}
function triangleBracket(k){
 for(const s of [-1,1]){
   const sect=[[s*.167,.091],[s*.448,.093],[s*.452,-.042],[s*.254,-.057],[s*.255,-.136],[s*.166,-.137]]
   sweep(k,sect,1,(t,x,z)=>[x,t*.853-.426,z],0x929a9b)
   for(const y of [-.323,.292])k.rod([s*.357,y,-.096],[s*.357,y,.038],.029,dark,.029,8)
 }
}
export function south(add){
 const plinth=[],treadsOn=[],anchor=[],garden=[[],[],[]],stone=[],setts=[],beds=[[],[]]
 for(const [x,w]of [[376,20],[408,20],[440,20],[464.5,13]]){
   let y=597.7,z=.192
   for(const [i,n] of [5,10,10,9].entries()){
     const rise=(5.55-.192)/34,start=z,end=y-n*.453
     const points=[x-w*.5+.146,x+w*.5-.146]
     if(w>17)points.push(...(i<2?[x]:[x-3.128,x+3.128]))
     else if(i>0)points.push(x)
     for(let j=0;j<n;j++)treadsOn.push([x,y-.453*j,z+(j+1)*rise,0,w-.014,1,1])
     for(const xx of points){
       const spacing=Math.max(1,Math.round(n*.453/1.634))
       for(let j=0;j<=spacing;j++){
         const dy=y+.047+(end+.154-y-.047)*(j/spacing)
         const level=Math.max(0,Math.min(n,Math.floor((y-dy)/.453)+1))
         anchor.push([xx,dy,start+level*rise])
       }
     }
     y=end-(26.7-.453*34)/3
     z+=n*rise
   }
 }
 add('StairLip',treadsOn,'Mineral',treads,{range:98})
 add('StairShoes',anchor,'Plain',posts,{range:42})
 for(const [x,w]of [[392,12],[424,12],[454,8]]){
   const edges=[0,.354,.659,1]
   for(let s=0;s<3;s++){
     const n=Math.round(26.7*(edges[s+1]-edges[s])),d=26.7*(edges[s+1]-edges[s])/n
     const width=(w-.29)/w
     for(let i=0;i<w;i++)for(let j=0;j<n;j++){
       const u=edges[s]+(j+.5)*d/26.7
       garden[s].push([x-w*.5+.145+(i+.5)*width,597.7-u*26.7,.591+u*5.43,0,width,d,d])
     }
   }
   for(let s=0;s<w;s++)plinth.push([x-w*.5+.5+s,597.721,.195])
 }
 for(let i=0;i<3;i++)add('Parterre'+i,garden[i],'Plain',k=>hedge(k,i),{range:127})
 add('LowKerb',plinth,'Mineral',k=>{
  element(k,[0,0,.106],[.994,.081,.221],0xad9678,0,.009)
  element(k,[0,0,.237],[.997,.112,.059],0xc3ae8c,0,.01)
 },{range:84})
 for(let j=0;j<7;j++)for(let i=0;i<11;i++)beds[(i+3*j)%2].push([449+i,598.637+j,.216])
 for(let i=0;i<2;i++)add('Gravel'+i,beds[i],'Plain',k=>stoneField(k,i),{range:47,cast:false})
 add('FacadeWash',[[451.4,603.5,.121,-33],[456.6,603.5,.121,31]],'Plain',lightingCase,{range:57})
 // Front plaza only, within the CAD limits. Smaller dark setts alternate
 // with broad granite strips in the two approach bands in the photograph.
 for(let i=0;i<27;i++)for(let j=0;j<13;j++){
   const x=368.05+4.063*i,y=599.33+j*2.488
   if(x>450&&y>616||x>438&&x<462&&y<606.88)continue
   const dark=(x>=402&&x<=414)||(x>=439&&x<=449)||x>=463
   ;(dark?setts:stone).push([x,y,.195,0,4.063,2.488,1])
 }
 add('PlazaBlocks',stone,'Mineral',k=>course(k,false),{range:98,cast:false})
 add('PlazaSetts',setts,'Mineral',k=>course(k,true),{range:93,cast:false})
 const heads=[],seams=[],connect=[]
 for(const [y,Y,n]of [[408,449.2,5],[488,537.7,6]]){
  for(const x of [348.1,356.5,365,373.4,381.7,432.1,440.5,449.1]){
   for(let i=0;i<=n;i++)heads.push([x,y+1.9+i*(Y-y-3.8)/n,29.849])
  }
  for(const b of [y,(y+Y)*.5-3.1,(y+Y)*.5+3.1,Y]){
   for(let j=0;j<31;j++){
     const t=105/31
     seams.push([346+(j+.5)*t,b+.411,29.535,0,t-.005,1,1])
     connect.push([346+j*t,b,29.411])
   }
  }
 }
 add('PorticoHead',heads,'Mineral',pierHead,{range:124})
 add('PorticoEdge',seams,'Plain',roofEdge,{range:137})
 add('PierBrackets',connect,'Plain',triangleBracket,{range:89})
}
