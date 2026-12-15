// Attach the same bay geometry in metres to both exports. The visible
// openings, their atlas origin and the as-built storey height are the
// source of truth. Never infer a gallery from a rectangular footprint.
const names=['EnamelRail','AlloyRail','DormRecess','DormLouvre','WashBasin','ClothesLine',
             'HangingLinen','LabRecess','PleatedDrape','StudyCurtain','GalleryTray']
function bays(rec,mat,p,read,point,add){
 if(!['教室窗','宿舍窗及空调机','金属横栏'].includes(mat)||p.attributes.TEXCOORD_0===undefined)return
 const strip=mat==='金属横栏',dorm=mat==='宿舍窗及空调机'
 const student=/^[东西]区\d+栋$/.test(rec.name)
 const east=rec.name.startsWith('东区')
 const academic=/^(教学|工学|理学|实验)/.test(rec.name)
 if(dorm&&!student)return
 const pos=read(p.attributes.POSITION),uv=read(p.attributes.TEXCOORD_0),ix=read(p.indices)
 for(let t=0;t+5<ix.length;t+=6){
   const ids=[...new Set(ix.subarray(t,t+6))]
   if(ids.length!==4)continue
   let lo=Infinity,hi=-Infinity
   for(const id of ids){
     const z=pos[3*id+1]
     lo=Math.min(z,lo);hi=Math.max(z,hi)
   }
   const low=ids.filter(i=>Math.abs(pos[3*i+1]-lo)<.002).sort((a,b)=>uv[a*2]-uv[b*2])
   if(low.length!==2)continue
   const [a,b]=low,[x,y,z]=point(pos,a),[X,Y]=point(pos,b)
   const dx=X-x,dy=Y-y,w=Math.hypot(dx,dy),h=hi-lo,v=uv[b*2]-uv[a*2],angle=Math.atan2(dy,dx)
   if(z<0||v<=0||w<1.24)continue
   if(strip){
     // Five horizontal tubes and four post stations per UV repeat.
     // Short, irregular sections and hand-built stair rails retain their own mesh.
     const count=Math.round(v)
     if(h<.64||h>1.39||Math.abs(v-count)>.005||!count||w/count<1.24||w/count>8.36)continue
     const paint=(student&&east&&z<22)||rec.name.startsWith('教学')
     for(let i=0;i<count;i++){
       const f=(i+.5)/count
       add(paint?'EnamelRail':'AlloyRail',x+dx*f,y+dy*f,z,angle,w/count/5.5,h)
     }
     continue
   }
   if(Math.abs(4*uv[2*a]-Math.round(4*uv[2*a]))>.003)continue
   if(dorm?(h<3.1||h>3.5||z<2.99):(h<3.63||h>4.67))continue
   const n=Math.floor(4*v+.0005),pitch=w/(4*v)
   if(n<1||n>68||pitch<2.85||pitch>4.47)continue
   // The leading edge never overshoots clipped openings at the exposed ends.
   for(let i=0;i<n;i++){
     const f=(i+.5)/(4*v)
     if(f*w+pitch*.491>w+.001)continue
     const cx=x+dx*f,cy=y+dy*f
     const seed=Math.abs(Math.round(cx*41+cy*29+z*43))
     const at=tag=>add(tag,cx,cy,z,angle,pitch/(dorm?3.85:3.55),h/(dorm?3.32:4.15))
     if(dorm){
       at('DormRecess')
       if(n<4||Math.abs(dx)<.93*w||rec.name==='西区3栋')continue
       const row=Math.round(z/h)-1
       const service=(i+row)%9===1
       // Screens repeat in vertical stacks. Leave the corridor and door leaf
       // free. Never put a wash trough through an outdoor condenser unit.
       if(service&&z>5.5)at('WashBasin')
       else if(east&&i%3===1)at('DormLouvre')
       else if(row>=2&&seed%7<2)at(seed%2?'ClothesLine':'HangingLinen')
     }else{
       at('LabRecess')
       if(seed%11<3)at('PleatedDrape')
       else if(seed%11<7)at('StudyCurtain')
       if(academic&&n>=3&&Math.abs(dx)>.86*w)at('GalleryTray')
     }
   }
 }
}
module.exports={bays,names}
