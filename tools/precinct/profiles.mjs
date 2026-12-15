// Local X east, Y north, Z up, metres. Every stroke here has a physical
// cross-section. The same exporter is used by the campus street furniture.
import * as T from 'three'
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js'
import {finish} from '../../source/precision.js'
import words from './words.mjs'

export const {cos,sin,PI,hypot}=Math
export const tau=2*PI
export const pt=(r,a,z)=>[r*cos(a),r*sin(a),z]
export const rng=seed=>()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
export function tint(rgb,m){
 return [16,8,0].reduce((c,n)=>c+((Math.max(0,Math.min(255,Math.round((rgb>>n&255)*m))))<<n),0)
}
export function element(k,xyz,size,c,angle=0,radius=0,rough=.5,metal=.08){
 const g=radius?new RoundedBoxGeometry(...size,1,radius):new T.BoxGeometry(...size)
 if(angle)g.rotateZ(angle)
 k.paint(g,c,xyz);finish(g,rough,metal)
}
export function between(k,p,q,w,h,c,r=0,rough=.5,metal=.08){
 const dx=q[0]-p[0],dy=q[1]-p[1],a=Math.atan2(dy,dx)
 element(k,[(p[0]+q[0])*.5,(p[1]+q[1])*.5,(p[2]+q[2])*.5],[hypot(dx,dy),w,h],c,a,r,rough,metal)
}
export function mesh(k,xyz,idx,c,rough=.61,metal=.035,shades=null){
 if(!idx.length)return
 const g=new T.BufferGeometry()
 g.setAttribute('position',new T.Float32BufferAttribute(xyz,3))
 g.setAttribute('uv',new T.Float32BufferAttribute(new Float32Array(xyz.length/3*2),2))
 g.setIndex(idx)
 g.computeVertexNormals()
 k.paint(g,c)
 finish(g,rough,metal)
 if(shades){
  const color=g.attributes.color
  for(let i=0;i<color.count;i++){
   const q=shades[i]
   color.setXYZ(i,color.getX(i)*q,color.getY(i)*q,color.getZ(i)*q)
  }
 }
 return g
}
// Real material returns on every profile. Keep normals split at longitudinal
// creases, interpolate along the curve, and retain solid end caps.
export function sweep(k,outline,n,at,c,rough=.52,metal=.08,ends=true){
 const xyz=[],ix=[]
 for(let i=0;i<outline.length;i++){
   const lo=outline[i],hi=outline[(i+1)%outline.length]
   for(let j=0;j<=n;j++){
     const b=xyz.length/3
     xyz.push(...at(j/n,...lo),...at(j/n,...hi))
     if(j)ix.push(b-2,b,b+1,b-2,b+1,b-1)
   }
 }
 if(ends){
   const triangles=T.ShapeUtils.triangulateShape(outline.map(([x,y])=>new T.Vector2(x,y)),[])
   for(const edge of [0,1]){
     const m=xyz.length/3
     for(const pt of outline)xyz.push(...at(edge,...pt))
     for(const [a,b,d] of triangles)ix.push(m+a,m+(edge?d:b),m+(edge?b:d))
   }
 }
 mesh(k,xyz,ix,c,rough,metal)
}
export const arc=(k,path,a,b,c,rough=.56,metal=.04,step=.014)=>
 sweep(k,path,Math.max(1,Math.ceil(Math.abs(a-b)/step)),(t,r,z)=>pt(r,a+t*(b-a),z),c,rough,metal)
export function stone(k,a,b,lo,hi,z,h,col,r=.009,step=.017){
 arc(k,[[lo,z],[hi,z],[hi,z+h-r],[hi-r,z+h],[lo+r,z+h],[lo,z+h-r]],a,b,col,.79,.015,step)
}
export function spin(k,x,y,p,c,steps=32,rough=.43,metal=.22){
 sweep(k,p,steps,(t,r,z)=>[x+r*cos(t*tau),y+r*sin(t*tau),z],c,rough,metal,false)
}
// Slotted seats, edge drains and grille frames have actual open spaces.
export function slot(k,x,y,z,w,d,h,rad,c,yaw=0,n=7,rough=.48,metal=.12){
 const C=cos(yaw),S=sin(yaw)
 const at=(a,b,u)=>[x+a*C-b*S,y+a*S+b*C,u]
 const pts=[]
 for(let i=0;i<4;i++){
   for(let j=0;j<=n;j++){
     const t=(i+j/n)*PI/2
     pts.push([(i===0||i===3?1:-1)*(w/2-rad)+rad*cos(t),(i<2?1:-1)*(d/2-rad)+rad*sin(t)])
   }
 }
 const xyz=[],ix=[],N=pts.length
 for(let i=0;i<=N;i++){
   const [a,b]=pts[i%N],v=xyz.length/3
   xyz.push(...at(a,b,z),...at(a,b,z+h))
   if(i)ix.push(v-2,v,v+1,v-2,v+1,v-1)
 }
 for(const u of [0,h]){
   const v=xyz.length/3
   for(const [a,b]of pts)xyz.push(...at(a,b,z+u))
   for(let j=1;j<N-1;j++)ix.push(v,v+(u?j:j+1),v+(u?j+1:j))
 }
 mesh(k,xyz,ix,c,rough,metal)
}
export function lettering(k,label,at,c,r=.51,s=.04){
 const [v,f]=words[label]
 mesh(k,v.flatMap(([x,z])=>at(x,z)),f,c,r,s)
}
export function emblem(k,outline,mapper,c,rough=.5,metal=.08){
 const vertices=outline.flatMap(p=>mapper(...p))
 const idx=T.ShapeUtils.triangulateShape(outline.map(([x,y])=>new T.Vector2(x,y)),[]).flat()
 mesh(k,vertices,idx,c,rough,metal)
}
export function circle(k,x,y,rx,ry,map,col,steps=31,rough=.4){
 emblem(k,Array.from({length:steps},(_,j)=>[x+cos(tau*j/steps)*rx,y+sin(tau*j/steps)*ry]),map,col,rough)
}
