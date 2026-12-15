import {element,between,spin,slot,mesh,pt,rng,sin,cos,tau,PI,lettering,emblem,circle,sweep,tint} from './profiles.mjs'

const dark=0x252d32,copper=0xb98c58,milk=0xf0e6cc,steel=0x89918f,ink=0x174e52
const entry=[253.503,142.395,5.55]
function plaque(k,text,x,y,z,w,h,c,r=-.6){
 lettering(k,text,(u,v)=>[x,y+w*(u-.5),z+h*(v-.5)],c,r)
}
function bay(k,v){
 // The uprights and shelves are part of the wall. Only the exposed 24 mm
 // of the spines and their rounded shoulders are needed here.
 const random=rng(v*61943+913)
 const palette=[0x9e4c31,0x47727b,0xc49a67,0x384e5e,0x82352b,0xaa9b81,0xa3aa8a,0x8b6334,0x685348,0xdddac2,0x597361,0xba5441,0x627b9a,0x776159]
 for(let row=0;row<4;row++){
   const z=[.071,.429,.766,1.142][row],max=[.285,.271,.313,.283][row]
   let x=-.664,col=Math.floor(random()*palette.length)
   while(x<.598){
     if(random()<.18)col=(col+2+Math.floor(10*random()))%palette.length
     const w=.026+.044*random(),H=max*(.716+random()*.264),y=-.024-random()*.024
     // Fold the cover around a round spine, with separate paper block.
     const r=w*.3
     sweep(k,[[x,.02],[x,y+r],[x+r*.45,y+.21*r],[x+r,y],[x+w-r,y],
              [x+w-.38*r,y+.26*r],[x+w,y+r],[x+w,.02]],1,(t,a,b)=>[a,b,z+H*t],tint(palette[col],.876+.202*random()),.75)
     element(k,[x+w*.5,y+.018,z+H+.0003],[w-.008,.021,.0012],0xddd4b8)
     if(random()>.23)element(k,[x+w*.5,y-.001,z+.041],[w*.83,.003,.024],0xebe6cb)
     if(w>.047)for(let i=0;i<2;i++)element(k,[x+w*.5,y-.002,z+H-.036-i*.018],[w*.48,.003,.006],milk)
     x+=w+.002+(random()<.074?.066:0)
   }
 }
}
function bookPivots(){
 // Use the same four elevation axes and bay subdivisions as library_entry.py.
 const A=[[],[],[],[]],cx=219.5,cy=142.395
 const sides=[[259.55,cy,0,1,40.295],[cx,182.69,-1,0,40.05],[179.45,cy,0,-1,40.295],[cx,102.1,1,0,40.05]]
 for(const [z,d] of [[.161,7.2],[5.55,6.45]])for(let i=0;i<4;i++){
   const [x,y,ux,uy,half]=sides[i],limit=half-d-3.02
   for(const [a,b] of z>3&&i===0?[[-limit,-5.921],[5.921,limit]]:[[-limit,limit]]){
     const n=Math.max(1,Math.round((b-a)/3.92))
     for(let j=0;j<=n;j++){
       if(j%5===2)continue
       const s=a+.93+(b-a-1.88)*j/n
       const depth=d+2.215
       A[(i+j+Math.floor(z))%4].push([x+ux*s-uy*depth,y+uy*s+ux*depth,z+.114,i*90-90])
     }
   }
 }
 return A
}

// Folded bronze shell with a dark idle display inset, return slot,
// fascia screws and an opening for the collection cart.
function kiosk(k,x,y,v){
 const cap=v===0?ink:0x79402d
 slot(k,x,y,.007,.869,1.887,.114,.129,0x343337)
 slot(k,x,y,.11,.786,1.822,2.039,.112,0x9e866c)
 slot(k,x,y,2.123,.811,1.841,.071,.121,copper)
 element(k,[x+.406,y,1.418],[.042,1.617,1.347],cap,0,.02)
 element(k,[x+.437,y-.321,1.403],[.072,.727,.51],dark,0,.035)
 element(k,[x+.478,y-.321,1.408],[.012,.64,.426],0x5e8990,0,.006,-.7)
 // A shallow, illuminated user interface with a numerical keypad relief.
 const face=x+.487
 element(k,[face,y-.321,1.566],[.004,.632,.103],0x1a4d56,0,.002,-.37)
 plaque(k,v?'书目检索':'智能还书',face+.005,y-.32,1.563,.291,.061,0xf3ebd4,-1.293)
 plaque(k,v?'请输入书名':'请放入图书',face+.005,y-.316,1.451,.345,.055,0xfdf6de,-1.304)
 for(const s of [-1,1]){
   element(k,[face,y-.321+s*.129,1.303],[.003,.222,.094],s>0?0xbd6335:0x15515a,0,.001,-.77)
   plaque(k,s>0?'确认':'返回',face+.004,y-.321+s*.13,1.301,.12,.043,milk,-.955)
 }
 plaque(k,'操作指引',x+.439,y+.35,1.443,.352,.073,0xd2ba88,-.364)
 plaque(k,v?'按书名查询':'请放置图书',x+.441,y+.349,1.335,.397,.058,0xede1bc,-.417)
 plaque(k,v?'下一步':'请取走凭条',x+.442,y+.349,1.232,.284,.055,0xe7d5a8,-.381)
 element(k,[x+.429,y+.377,1.099],[.038,.337,.068],0x131b1d,0,.012)
 for(let i=0;i<10;i++){
  const b=y-.521+i*.048
  element(k,[x+.528,b,1.004],[.032,.039,.012],i===9?0x599371:0x384449,0,.005)
 }
 plaque(k,v?'馆藏检索':'自助还书',x+.45,y,1.915,.819,.181,milk,-.86)
 plaque(k,v?'INFORMATION':'RETURN',x+.455,y+.344,1.619,.484,.078,milk,-.61)
 slot(k,x+.457,y,.932,.358,1.54,.054,.112,steel)
 element(k,[x+.451,y,.828],[.068,1.403,.137],dark,0,.029)
 for(let j=0;j<5;j++){
   const a=x+.411+j*.041
   k.rod([a,y-.561,.99],[a,y+.561,.99],.019,0x676c6c,.019,11)
 }
 for(let i=0;i<32;i++){
   const z=.161+.016*i
   element(k,[x+.4,y,z],[.021,1.424,.007],i%4?0x725943:0x584939)
 }
 for(const a of [-.741,.741])for(const z of [.805,1.994])
   k.rod([x+.424,y+a,z],[x+.443,y+a,z],.014,steel,.013,8)
}

function doorway(k){
 for(const side of [-1,1]){
   const y=5.041*side
   kiosk(k,.475,y,side===1?0:1)
   // Curved glazing pull returns and the shoulder of each moving panel.
   for(const [x,stop]of [[0,2.905],[-2.441,2.726]]){
     const a=(stop+.172)*side
     const rail=[[x+.047,a,.437],[x+.144,a,.46],[x+.17,a,.54],[x+.17,a,2.33],
      [x+.139,a,2.418],[x+.045,a,2.431]]
     k.tube(rail,.018,steel,24,10)
     for(let i=0;i<3;i++){
       const U=x+.072+.032*i
       element(k,[U,side*2.43,.011],[.017,3.492,.016],i===1?dark:steel)
     }
     for(const h of [1.26,1.302])element(k,[x+.062,side*(stop+.705),h],[.004,1.221,.016],0xb35339)
     plaque(k,'请勿倚靠',x+.073,side*(stop+.734),1.376,.389,.09,0xf3e6c5,-.34)
   }
 }
}
function forecourt(k){
 // A cellular metal entrance mat with a real edge ramp. Never place the
 // book return or the information plinth in front of the door leaves.
 for(let i=0;i<7;i++){
   const y=(i-3)*.782
   element(k,[1.341,y,.009],[2.02,.769,.018],0x323a3b)
   for(let j=0;j<47;j++){
     const x=.365+.0422*j
     element(k,[x,y,.022],[.015,.768,.012],j%6===0?0xa8a297:0x777b76)
   }
 }
 for(const x of [.295,2.379])element(k,[x,0,.014],[.061,5.514,.024],0x989889,0,.009)
 // Slab expansion joints align with the outer pier grid.
 for(let i=0;i<15;i++){
   const y=-31.785+4.54*i
   for(let j=0;j<3;j++)
     element(k,[3.593,y-.024+.024*j,.007],[6.886,.012,.009],j===1?0x514b3f:0x979489)
 }
 for(const s of [-1,1]){
   // Shallow brass tactile studs stop before the last riser.
   for(const [a,b] of [[.194,5.83],[15.87,23.083]]){
     for(let i=0;i<4;i++)for(let j=a;j<b;j+=.104){
       const x=6.16+i*.101
       k.rod([x,s*j,.004],[x,s*j,.013],.024,0xc3a45e,.018,10)
     }
   }
 }
}
function soffit(k){
 for(const s of [-1,1]){
   for(const j of [1,2,3]){
      const y=s*(1.297+j*.877)
      element(k,[-1.138,y,4.294],[2.161,.073,.067],0x8c8b84)
      element(k,[-1.138,y,4.252],[2.058,.049,.023],0xdff3ef,0,.009,-1.514)
   }
 }
 // The overhead information sign is suspended from the existing ceiling.
 for(const y of [-1.482,1.482]){
   k.rod([-3.941,y,3.236],[-3.941,y,5.108],.014,steel,.014,9)
   spin(k,-3.941,y,[[.034,3.383],[.039,3.433],[.024,3.469],[.019,3.547]],steel,12)
 }
 element(k,[-3.946,0,3.149],[.131,3.851,.498],0x184644,0,.057)
 plaque(k,'服务台',-3.866,-1.138,3.225,.622,.166,milk,-1.339)
 plaque(k,'自习区',-3.866,1.085,3.218,.614,.167,milk,-1.339)
 plaque(k,'INFORMATION',-3.866,-1.112,3.032,.706,.077,0xbecac2,-.81)
 plaque(k,'阅览室',-3.866,1.091,3.035,.332,.082,0xbecac2,-.81)
 for(const s of [-1,1]){
   emblem(k,[[-.103,.037],[.037,.037],[.037,.103],[.171,0],[.037,-.103],[.037,-.035],[-.103,-.035]],
      (a,b)=>[-3.868,s*(1.593+a),3.174+b],0xffdf82,-1.51)
 }
 // Projecting staggered aluminium fins over the main doors. Turn them
 // around the jambs and leave a true shadow joint behind each fin.
 for(const s of [-1,1]){
   for(let j=0;j<13;j++){
     const y=(4.486+.094*j)*s
     element(k,[.013,y,3.782],[.162,.027,.858],j%4?0xb6a687:0x897b61)
   }
 }
 plaque(k,'广东工业大学',.25,0,3.222,1.665,.179,milk,-.907)
}


function folio(k,x,y,z,w,d,h,angle,c){
 const m=(p,q,H)=>[x+p*cos(angle)-q*sin(angle),y+p*sin(angle)+q*cos(angle),z+H]
 for(const a of [.002,h-.002])element(k,m(0,0,a),[w,d,.004],c,angle,.002)
 element(k,m(0,0,h/2),[w-.006,d-.012,h-.007],0xe4ddc8,angle,.003)
 between(k,m(-w/2,-d/2+.007,h/2),m(w/2,-d/2+.007,h/2),.018,h,c,.009)
 for(const u of [-.406*w,-.34*w,.314*w])element(k,m(u,-d/2-.002,h/2),[.006,.002,h*.69],0xdab472,angle)
 element(k,m(.126*w,.117*d,h+.001),[w*.42,d*.091,.002],0xc4b27f,angle)
}
function service(k){
 // Counter worktops are based on the shared desk in library_hall.py.
 // Local origin is the top of the parquet by the service counter.
 const red=0x814728,slate=0x3f5156,cable=0x37383c
 const random=rng(6441)
 slot(k,0,0,1.009,8.831,1.043,.051,.143,0xd6bb97)
 slot(k,0,0,.992,8.804,1.017,.029,.121,0x6d5039)
 // Folded blade panelling, a brushed toe kick, and full end returns.
 for(let j=0;j<133;j++){
  const x=-4.22+.064*j,h=.581+.018*sin(x*1.4)
  const a=.403+.026*sin(x*1.862)
  sweep(k,[[x-.021,.324],[x+.021,.324],[x+.021,a-.006],[x+.015,a],
           [x-.018,a],[x-.022,a-.007]],1,(t,u,v)=>[u,v,.144+h*t],
           tint(j%6===1?0x97603d:0xc09c70,.896+random()*.12),.67,.08)
 }
 slot(k,0,0,.001,8.598,.817,.138,.119,0x4c4240)
 for(const s of [-1,1]){
   const x=s*4.248
   slot(k,x,0,.114,.254,.863,.862,.114,0x997652)
   for(let i=0;i<12;i++){
     const a=i*(PI/11)-PI/2
     const u=x+s*.124*cos(a)
     k.rod([u,.327*sin(a),.203],[u,.327*sin(a),.893],.013,copper,.014,8)
   }
 }
 // Give the existing terminals ventilated monitor backs, a base plate,
 // control keys, an articulating reader and a routed cable loop.
 for(const x of [-2.95,0,2.67]){
   element(k,[x,0,1.236],[.654,.089,.402],0x242a30,0,.024)
   element(k,[x,.053,1.252],[.594,.017,.329],0x47626a,0,.007,-.38)
   element(k,[x,.064,1.367],[.595,.011,.096],0x225161,0,.005,-.43)
   lettering(k,'高校图书馆',(u,v)=>[x+.16-u*.32,.072,1.338+.056*v],milk,-.841)
   lettering(k,'借还书',(u,v)=>[x+.101-u*.2,.073,1.211+.052*v],milk,-.601)
   for(let j=0;j<18;j++){
     element(k,[x-.2+j*.024,-.046,1.341],[.011,.007,.078],0x16171a)
   }
   slot(k,x,.177,1.061,.469,.181,.027,.023,0x293131)
   for(let i=0;i<16;i++)for(let j=0;j<5;j++){
     if(j===0&&i>=4&&i<10)continue
     element(k,[x-.202+i*.0269,.11+j*.031,1.094],[.023,.026,.012],0x505155,0,.003)
   }
   element(k,[x-.028,.109,1.094],[.16,.026,.012],0x52565c,0,.003)
   k.oval([x+.314,.186,1.089],[.042,.061,.031],0x242c2e)
   k.tube([[x+.307,.136,1.085],[x+.304,.083,1.074],[x+.233,-.037,1.074],[x+.201,-.239,1.063]],.0038,cable,14,5)
   slot(k,x-.533,.256,1.064,.423,.293,.024,.029,0x48494a)
   slot(k,x-.533,.256,1.082,.389,.244,.009,.025,0xc9c4b6)
   // Table reader.
   k.rod([x-.522,.051,1.064],[x-.514,.081,1.282],.021,cable,.032,12)
   slot(k,x-.514,.102,1.27,.146,.224,.072,.052,dark)
   element(k,[x-.514,.215,1.299],[.083,.006,.017],0xef5c3e,0,.002,-.816)
   k.tube([[x-.531,.051,1.073],[x-.508,.003,1.066],[x-.416,-.144,1.068],[x-.1,-.154,1.062]],.004,cable,15,6)
   for(let i=0;i<4;i++){
     const tone=[0x5a8279,0x795c4e,0x8b3932,0x486985][i]
     folio(k,x+.797+random()*.031,-.044+random()*.024,1.059+i*.053,.336,.257,.053,random()*.272-.12,tone)
   }
   // Turned desk lamp and shade with visible stem hinges.
   const l=x+.49
   spin(k,l,-.278,[[.009,1.062],[.134,1.065],[.13,1.086],[.032,1.115],[.014,1.116]],0x474540,20)
   for(const n of [-1,1]){
     k.rod([l+.02*n,-.28,1.099],[l-.074+.02*n,-.253,1.411],.008,steel,.008,7)
     k.rod([l-.074+.02*n,-.253,1.411],[l-.267+.02*n,-.184,1.59],.008,steel,.008,7)
   }
   for(const [a,b,h] of [[0,-.28,1.119],[-.074,-.253,1.411],[-.267,-.184,1.59]]){
    k.rod([l+a-.038,b,h],[l+a+.038,b,h],.019,dark,.019,9)
   }
   spin(k,l-.266,-.184,[[.011,1.594],[.036,1.579],[.061,1.511],[.142,1.435],
        [.135,1.424],[.067,1.445],[.016,1.476]],0x4a625d,17,.52,.36)
   spin(k,l-.266,-.184,[[.013,1.442],[.125,1.429],[.112,1.414],[.012,1.41]],0xffecbf,16,-1.76)
 }
 // A rolling cart with a bent rail and two trays of books.
 const cx=-3.973,cy=1.221
 for(let i=0;i<2;i++){
   const a=cx+(i-.5)*.994
   k.tube([[a,cy-.286,.128],[a,cy-.286,.896],[a,cy-.223,1.051],
     [a,cy+.201,1.051],[a,cy+.286,.897],[a,cy+.286,.104]],.021,steel,19,10)
   for(const sy of [-.229,.229]){
     k.rod([a-.027,cy+sy,.078],[a+.027,cy+sy,.078],.075,0x303335,.075,15)
     k.rod([a-.036,cy+sy,.078],[a+.036,cy+sy,.078],.043,steel,.043,14)
   }
 }
 for(const h of [.223,.617]){
   slot(k,cx,cy,h,1.046,.575,.049,.063,slate)
   element(k,[cx,cy,h+.103],[.971,.035,.184],slate,0,.01)
   for(let j=0;j<18;j++){
     const y=cy+(j%2?-.166:.166)
     const x=cx-.419+.048*j
     let ht=.213+.101*random()
     element(k,[x,y,h+.051+ht*.5],[.041,.22,ht],[0x6d714e,0x34555d,0x864431,0xae825e][Math.floor(random()*4)],0,.005)
     element(k,[x,y+(j%2?-.109:.109),h+.084],[.035,.006,.023],0xe6dfa7)
   }
 }
}

export function buildLibrary(add){
 add('ReaderService',[245.03,146.28,5.579],'Hall',service,{range:58,collision:true})
 add('BookReturn',entry,'Hall',doorway,{collision:true,range:86})
 add('ReadingFloor',entry,'Plain',forecourt,{range:59})
 add('ReadingSoffit',entry,'Hall',soffit,{range:82})
 bookPivots().forEach((poses,i)=>add('LibraryVolumes'+i,poses,'Plain',k=>bay(k,i),{range:50,cast:false}))
}
