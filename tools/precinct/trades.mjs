// Small fabricated components at the street and roof. The restaurant
// blade is a local vector study of the sign in the supplied photograph.
import {PI,sin,cos,pt,slot,element,between,spin,sweep,emblem,circle,mesh,tint,rng,lettering} from './profiles.mjs'
import {printMark} from '../../source/precision.js'
const edge=0x535551,white=0xf7f4eb,alloy=0xabaeaa,red=0xbc1822,black=0x292125

export function porcelain(k){
 const t=-1.216,u=[cos(t),sin(t)],v=[-sin(t),cos(t)]
 const at=(a,h,r=18.57)=>[u[0]*r+v[0]*a,u[1]*r+v[1]*a,h+5.305]
 // Folded stainless return, inset gasket and ceramic enamel face.
 element(k,at(0,0,18.466),[.043,1.47,1.755],0xaaa497,t,.018,.39,.42)
 element(k,at(0,0,18.494),[.023,1.458,1.744],black,t,.011)
 element(k,at(0,0,18.523),[.058,1.449,1.733],white,t,.025,-.31)
 for(const s of [-1,1]){
   element(k,at(s*.591,.236,18.561),[.011,.153,1.073],red,t,.004,-.39)
   for(const z of [-.763,.769])
    k.rod(at(s*.676,z,18.549),at(s*.676,z,18.566),.012,alloy,.012,8)
 }
 const emblemPath=(loop,c=black,delta=.002)=>emblem(k,loop,(a,b)=>at(a,b,18.57+delta),c,-.244,.02)
 const lines=(points,d=.014,c=black,delta=.011)=>{
    const P=points.map(([x,y])=>at(x,y,18.57+delta))
    if(P.length>2)k.tube(P,d,c,points.length*3,7)
    else k.rod(P[0],P[1],d,c,d,7)
 }
 // Embossed line art, including a raised collar and spectacle frames.
 emblemPath([[-.433,-.333],[-.315,-.101],[-.136,-.042],[-.051,-.128],[.039,-.127],[.135,-.049],
  [.299,-.11],[.433,-.322],[.214,-.299],[.147,-.346],[-.129,-.343],[-.243,-.303]])
 emblemPath([[-.354,-.29],[-.275,-.133],[-.132,-.083],[0,-.174],[.117,-.094],[.254,-.141],
   [.352,-.308],[.18,-.241],[.125,-.322],[-.122,-.319],[-.226,-.233]],white,.006)
 emblemPath([[-.275,.235],[-.333,.424],[-.258,.522],[-.262,.582],[-.154,.632],
  [-.042,.663],[.168,.642],[.261,.592],[.238,.55],[.309,.453],[.286,.235],[.302,.194],
  [.226,.123],[.164,.018],[.113,-.041],[.021,-.075],[-.112,-.051],[-.182,.028],[-.235,.148]])
 emblemPath([[-.221,.218],[-.28,.42],[-.211,.514],[-.19,.588],[.006,.631],[.231,.582],
   [.196,.544],[.265,.437],[.219,.242],[.249,.195],[.203,.156],[.146,.039],[.102,.012],
   [.059,-.065],[-.039,-.11],[-.073,-.034],[-.16,.029],[-.217,.14],[-.256,.191]],white,.005)
 for(const s of [-1,1]){
   lines([[.017*s,.316],[.071*s,.344],[.211*s,.342],[.196*s,.257],[.14*s,.223],[.059*s,.244],[.017*s,.316]],.015)
   lines([[.05*s,.387],[.145*s,.401],[.208*s,.388]],.012)
   lines([[.069*s,.291],[.121*s,.304],[.156*s,.286]],.011)
   lines([[.018*s,.139],[.083*s,.156],[.182*s,.111]],.014)
   lines([[.131*s,.044],[.182*s,.095],[.207*s,.195]],.009)
 }
 lines([[-.225,.32],[-.25,.453],[-.177,.488],[-.017,.554],[.177,.5],[.249,.43],[.21,.324]],.018)
 lines([[-.027,.318],[.021,.321]],.015)
 lines([[.005,.259],[-.037,.186],[.013,.185]],.012)
 lines([[-.083,.103],[-.007,.061],[.093,.104]],.012)
 lines([[-.093,.038],[.004,.014],[.076,.046]],.009)
 emblemPath([[-.172,-.101],[-.008,-.154],[.146,-.112],[.123,-.226],[.019,-.191],
   [.043,-.339],[-.008,-.317],[-.043,-.208],[-.143,-.233]],black,.017)
 printMark(k,'KFC',(x,y)=>at(-.466+x*.872+.074*y,-.747+.322*y,18.569),0x211c1a)
 for(const s of [-1,1])for(const z of [-.343,.399]){
   const pad=at(s*.527,z,18.09)
   element(k,pad,[.462,.085,.068],0x64605c,t,.011)
 }
}
export function canopy(k){
 // Narrow soffit blades sit below the real offset and tuck behind the
 // curved return. Linear devices align to actual rows of suspended slats.
 for(let j=0;j<39;j++){
   const x=-5.997+j*.146
   const active=j%7===5
   element(k,[x,-15.919,4.89],[active?.081:.054,3.82,.156],active?0x77786f:(j%3===0?0x9f8560:0xb09d7b))
   if(active)element(k,[x,-16.143,4.798],[.057,1.444,.023],0xf0dbc0,0,.008,-1.58)
 }
 for(const y of [-17.841,-15.551,-13.992])element(k,[-3.224,y,4.962],[5.749,.075,.066],edge)
 // Individually eased landing stones, lined up to the lower and upper runs.
 const rnd=rng(5521)
 for(const [y,rows]of [[-18.347,4],[-14.192,3]]){
   for(let j=0;j<rows;j++)for(let i=0;i<8;i++){
     const z=rows===4?.614:1.544
     element(k,[-5.31+.546*i,y-j*.594,z-.001],[.54,.588,.007],tint(0xc2beaf,.91+rnd()*.097))
   }
 }
 // Thin treads fold around vertical risers instead of clipped faces.
 for(const [n,w,y,z,pitch]of [[3,5.796,-21.69,.148,.393],[6,4.544,-18.035,.613,.359]]){
  for(let j=0;j<n;j++){
   const x=-3.392,y1=y+j*pitch,h=z+.155*(j+1)
   for(let i=0;i<8;i++){
     const step=w/8
     element(k,[x-w*.5+step*(i+.5),y1+.138,h-.075],[step-.005,.281,.146],tint(0xb5b3a7,.96+rnd()*.05),0,.004)
     for(let m=0;m<2;m++){
       element(k,[x-w*.5+step*(i+.5),y1+.063+.015*m,h+.005],[step-.014,.007,.005],edge)
     }
   }
  }
 }
}
export function roof(k){
 // The plant occupies only the roof, set back behind the parapet.
 for(const [x,y]of [[-19.7,3.419],[-41.132,2.998]]){
   element(k,[x,y,11.119],[7.741,4.604,.144],0xa7a69d,0,.05)
   for(let j=0;j<4;j++){
     const u=x-2.66+j*1.736
     for(const h of [-1,1]){
      const z=11.211,r=y+h*.996
      slot(k,u,r,z,1.402,1.687,1.069,.093,0xbebdb4)
      slot(k,u,r,z+1.064,1.46,1.734,.071,.106,0xdad8ce)
      spin(k,u,r,[[.017,z+1.119],[.624,z+1.12],[.628,z+1.164],[.569,z+1.163],
        [.563,z+1.142],[.01,z+1.14]],edge,32,.42,.35)
      for(let i=0;i<8;i++)spin(k,u,r,[[.101+i*.061,z+1.15],[.111+i*.061,z+1.15],[.111+i*.061,z+1.17],[.101+i*.061,z+1.17]],alloy,30)
      for(let i=0;i<5;i++){
        const a=i*PI/5
        k.rod([u-.582*cos(a),r-.582*sin(a),z+1.175],[u+.582*cos(a),r+.582*sin(a),z+1.175],.012,alloy,.012,6)
      }
      for(let i=0;i<11;i++)element(k,[u,r+h*.853,z+.102+i*.077],[1.208,.037,.043],0x817d73)
      k.tube([[u,r+h*.85,z+.122],[u,r+h*1.035,z+.138],[u+.039,r+h*1.24,z+.175],
       [u+.474,r+h*1.312,z+.207]],.039,alloy,11,7)
     }
   }
   for(const h of [-1,1]){
     k.rod([x-3.571,y+h*2.304,11.422],[x+3.732,y+h*2.304,11.422],.112,0x9a9994,.108,18)
     for(let j=0;j<6;j++){
       const u=x-3.225+j*1.311
       element(k,[u,y+h*2.304,11.206],[.105,.357,.307],edge)
     }
   }
 }
 for(let i=0;i<20;i++){
   const x=-52.4+2.839*i
   const dist=i>=19?8.2:10.673
   element(k,[x,0,11.06],[.035,2*dist,.024],0xb4afa0)
 }
 for(const s of [-1,1]){
  for(let i=0;i<4;i++)element(k,[-24.796,s*(.25+2.997*i),11.06],[55.829,.033,.024],0xbab7a9)
 }
}
