// Small-scale geometry for the hot counter. Use smooth, coloured vertex
// patches rather than hundreds of separate mesh components or image cards.
import * as T from 'three'
const {PI,sin,cos,pow}=Math,TAU=2*PI
const positive=x=>Math.max(0,x)
const signed=(x,e)=>Math.sign(x)*pow(Math.abs(x),e)
const clamp=x=>Math.min(1,positive(x))

export function servingTrays(k){
 const xyz=[],faces=[],colour=[],uv=[],palette=new Map()
 let seed=713935
 function rand(){seed=seed*48271%2147483647;return seed/2147483647}
 function ink(c){
   if(!palette.has(c))palette.set(c,new T.Color(c).toArray())
   return palette.get(c)
 }
 function surface(n,m,sample){
   for(let j=0;j<=m;j++)for(let i=0;i<=n;i++){
     const [x,y,z,c,gain=1,rough=.412]=sample(i/n,j/m)
     const l=xyz.length/3
     xyz.push(x,y,z)
     const rgb=ink(c)
     for(let ch=0;ch<3;ch++)colour.push(clamp(rgb[ch]*gain))
     uv.push(rough,.013)
     if(i&&j)faces.push(l-n-2,l-n-1,l,l,l-1,l-n-2)
   }
 }
 // Smooth, slightly irregular cross-sections. Joined meridians catch a
 // different highlight on the lean centre and the caramelized edge.
 function morsel(x,y,z,a,b,h,turn,c,rind=null,n=8,m=4){
   const s=sin(turn),t=cos(turn)
   surface(n,m,(u,v)=>{
     const q=u*TAU,p=(v-.5)*PI*.998
     const radial=cos(p)*(1+.067*cos(3*q+turn))
     const dx=a*radial*cos(q),dy=b*radial*sin(q)
     return [x+t*dx-s*dy,y+s*dx+t*dy,z+h*sin(p)+dx*.124,
             rind&&v<.61?rind:c,.6+.49*v+.055*sin(q*3+turn),.36]
   })
 }
 function slice(x,y,z,a,b,turn,c,lean){
   const t=cos(turn),s=sin(turn)
   surface(18,6,(u,v)=>{
     const q=TAU*u,p=PI*(v-.5)
     const r=pow(positive(cos(p)),.33)*(1+.064*sin(3*q+.4)+.033*cos(q*4))
     const dx=a*r*signed(cos(q),.774),dy=b*r*signed(sin(q),.75)
     const rise=.011*signed(sin(p),.53)+.006*sin(q*2+.27)*r+dy*.27
     const tone=v<.55?0x69221b:v<.8?0xbc501b:sin(q*2+.32)<-.77?lean:c
     return [x+dx*t-dy*s,y+dy*t+dx*s,z+rise,tone,.626+.462*v+.058*cos(q*5),.287]
   })
 }
 function leaf(x,y,z,angle,w,len,col){
   const t=cos(angle),s=sin(angle)
   surface(6,8,(u,v)=>{
     const axis=(2*u-1),k=sin(PI*v)
     const dx=(v-.5)*len,dy=w*axis*(.106+.9*pow(k,.64))*(1+.16*cos(v*24+angle))
     const lift=k*(.016+.017*axis*axis)+v*.014+.006*sin(5*PI*v+u*3)*axis
     return [x+dx*t-dy*s,y+dy*t+dx*s,z+lift,v<.25?0xa0b850:
       (Math.abs(axis)<.06?0x88a640:col),.62+.46*k+.078*sin(v*28),.374]
   })
 }
 function garnish(x,y,z,r,count,grain){
   for(let i=0;i<count;i++){
     const angle=rand()*TAU,f=rand()
     morsel(x+cos(angle)*r*f,y+sin(angle)*r*f,z-.024*f*f,grain?.006:.0047,
       grain?.00285:.0031,.0027,rand()*PI,grain?0xe6cb93:0x6c9a3b,null,5,3)
   }
 }
 function bowl(x,y,z,r,c){
   surface(9,32,(u,v)=>{
     const a=TAU*v,f=(.002+.998*u)*r
     return [x+f*cos(a),y+f*sin(a),z+.027*(1-u*u)+.0012*cos(5*a)*u,
             c,.69+.33*(1-u*u),.46]
   })
 }
 // Warm water pans are shallow and rectangular with a rolled top edge.
 // Keep every ingredient within the lip, including the garnish.
 function tray(x,y,z,dish){
   const sauce=[0x7b311e,0x495825,0xe2cfaa,0x933620,0xb18146][dish]
   surface(9,40,(u,v)=>{
     const a=TAU*v
     const r=.001+.999*u,dx=.174*signed(cos(a),.31)*r,dy=.209*signed(sin(a),.31)*r
     return [x+dx,y+dy,z+.009+.025*(1-u*u)+.003*sin(11*a)*r,sauce,.713+.32*(1-r),.283]
   })
   if(dish===0){
     for(let j=0;j<3;j++)for(let i=0;i<8;i++){
       const dy=(i-3.5)*.048,dx=(j-1)*.108
       slice(x+dx+.007*sin(i),y+dy,z+.041+.005*cos(i)+.012*(1-j%2),
         .051+.005*rand(),.032,.19*(j-1),i%2?0xc66136:0xb04828,0xe8ac75)
       if(i%3===0)garnish(x+dx,y+dy,z+.061,.019,4,true)
     }
   }else if(dish===1){
     for(let j=0;j<6;j++)for(let i=0;i<6;i++){
       const dx=(i-2.5)*.047,dy=(j-2.5)*.061
       leaf(x+dx,y+dy,z+.018+.012*rand(),.63*rand()+.38*i,.033+.008*rand(),.101,
        [0x508221,0x346523,0x629635,0x2f6c2b][(i+j)%4])
     }
   }else if(dish===2){
     for(let i=0;i<7;i++)for(let j=0;j<8;j++){
       const dx=(i-3)*.049,dy=(j-3.5)*.05,d=dx*dx+dy*dy
       const h=z+.052-.56*d
       morsel(x+dx,y+dy,h-.008,.032,.034,.018,rand()*PI,
        i%2?0xefe4cc:0xe4d7b9,null,7,4)
       for(let n=0;n<4;n++){
         morsel(x+dx+.036*(rand()-.5),y+dy+.036*(rand()-.5),h+.008,.008,.0042,.004,TAU*rand(),n%2?0xf7edcc:0xe7d8b2,null,5,3)
       }
     }
   }else if(dish===3){
     for(let i=0;i<7;i++)for(let j=0;j<7;j++){
       const a=rand()*TAU
       const dx=(i-3)*.045,dy=(j-3)*.052
       const h=z+.048-.44*(dx*dx+dy*dy)
       morsel(x+dx,y+dy,h,.033,.029,.02,a,0xefa71d,0xbd5a0f)
       if((i+2*j)%3===0){
         morsel(x+dx+.007,y+dy,h+.022,.037,.023,.018,a+.45,0xf05727,0xa5190c)
       }else{
         for(let q=0;q<3;q++)
           morsel(x+dx+.013*cos(q*2.1),y+dy+.011*sin(q*2.1),h+.016,.021,.016,.014,a+q,q?0xffc039:0xe8981b,null,6,3)
       }
     }
     garnish(x,y,z+.094,.126,19,false)
   }else{
     // Folded, overlapping ribbons, with the ends pushed into the stock.
     for(let q=0;q<32;q++){
       const a=rand()*PI*2,k=(q%8-3.5)*.039
       surface(28,4,(u,v)=>{
         const f=v*TAU,t=6.11*u+a
         const h=.041+.018*sin(t*3+.612)+.009*sin(t*5+a)
         return [x+k+.016*sin(t*4)+.007*cos(f),y+(u-.5)*.372,
                 z+.008+sin(PI*u)*h+.006*sin(f),q%4?0xe3b35b:0xd08a37,.821+.25*sin(f),.326]
       })
     }
     for(let j=0;j<7;j++)leaf(x+(rand()-.5)*.178,y+(rand()-.5)*.31,z+.067,rand()*TAU,.017,.049,0x448933)
   }
 }
 for(let j=0;j<3;j++)for(let i=0;i<9;i++){
   tray(-18.57,(j-1)*5.41-2.097+i*.514,1.686,(i+j)%5)
 }
 // The four sample meals use the same table coordinates as dining_room.py.
 for(const [u,d,side] of [[2.62,3.25,1],[2.62,14.09,1],[-2.62,8.67,-1],[-5.86,11.38,-1]]){
   const a=.061*side
   const place=(x,y)=>[.319-d+sin(a)*x+cos(a)*y,u-.302+cos(a)*x-sin(a)*y]
   const [x,y]=place(-.064,0),z=1.444
   bowl(x,y,z,.091,0xeee2ca)
   for(let i=0;i<5;i++)slice(x+.002,y-.041+.021*i,z+.031,.043,.015,.163,0xc35b31,0xecab75)
   for(let i=0;i<5;i++)leaf(x-.036+i*.018,y+.035,z+.015,PI*.449,.015,.064,0x41731f)
   const [b,c]=place(.1,.033)
   bowl(b,c,z,.051,0xe0b36b)
   garnish(b,c,z+.028,.037,7,false)
   const [e,f]=place(.087,-.071)
   for(let i=0;i<9;i++)leaf(e,f,z,TAU*i/9,.012,.062,0x6e9830)
 }
 const g=new T.BufferGeometry()
 g.setAttribute('position',new T.Float32BufferAttribute(xyz,3))
 g.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
 g.setIndex(faces);g.computeVertexNormals()
 k.paint(g,0xffffff)
 g.setAttribute('color',new T.Float32BufferAttribute(colour,3))
 g.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
}
