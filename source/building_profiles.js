// Local X follows the exposed edge, +Y points outwards and Z is up.
// Profiles are swept along faces in the source mesh. Only the native and
// close browser views need the folded returns, fins and expansion joints.
import * as T from 'three'
import {galleryMeshes,galleryKinds} from './gallery_profiles.js'
const steel=0xadb7be,clip=0x6e7977,concrete=0xcac5b6
export const skinKinds=['RoofFold','SlabDrip','PierReturn','CondenserFace',...galleryKinds]

function section(k,profile,span,c){
 const path=new T.Shape()
 for(const [i,p]of profile.entries()){
   if(!i)path.moveTo(...p)
   else if(p.length===4)path.quadraticCurveTo(...p)
   else path.lineTo(...p)
 }
 path.closePath()
 const shape=new T.ExtrudeGeometry(path,{depth:span,bevelEnabled:false,curveSegments:4})
 shape.rotateY(Math.PI/2).rotateX(Math.PI/2)
 k.paint(shape,c,[-span/2,0,0])
}

export function exteriorMeshes(make,native){
 galleryMeshes(make,native)
 make('RoofFold',k=>{
   // A folded cap, undercut at the fascia. Water sheds away from the wall.
   section(k,[[-.126,.002],[-.115,.048],[.156,.032],[.185,.03,.185,.009],
     [.185,-.076],[.173,-.089,.152,-.086],[.146,-.04],[.079,-.041],
     [.053,-.166],[.026,-.182],[-.012,-.182],[-.012,-.015]],3.598,concrete)
   section(k,[[.09,.04],[.175,.038],[.195,.035,.195,.012],[.195,-.061],[.182,-.069],
     [.176,.019],[.086,.025]],3.597,steel)
   if(native){
     section(k,[[.015,-.192],[.045,-.192],[.051,-.182],[.041,-.172],[.013,-.176]],3.594,0x88877b)
     for(const x of [-1.79,1.79])k.box([x,.068,.044],[.018,.209,.013],0x999d96,.003)
   }
 })
 make('SlabDrip',k=>{
   // Sloped balcony sill with a half-round groove behind the leading lip.
   section(k,[[-.067,.011],[.089,.003],[.134,.003,.134,-.035],[.134,-.108],
     [.123,-.132,.107,-.132],[.094,-.132],[.085,-.1,.068,-.132],[.036,-.132],
     [.022,-.189],[-.009,-.192],[-.009,-.027]],3.596,0xd3d0c4)
   if(native){
     section(k,[[.011,-.19],[.05,-.185],[.052,-.203],[.042,-.211],[.006,-.203]],3.594,0x888884)
     for(const x of [-1.172,-.586,0,.586,1.172])
       k.box([x,.135,-.071],[.005,.002,.078],0xafa99b)
   }
 })
 make('PierReturn',k=>{
   // Monolithic bell, necking ring and recessed shadow line. Only fitted
   // to closed sets of coplanar edges with the same measured radius.
   const lathe=(points,c)=>{
     const g=new T.LatheGeometry(points.map(([r,z])=>new T.Vector2(r,z)),native?44:16)
     g.rotateX(Math.PI/2)
     k.paint(g,c)
   }
   lathe([[.346,-.359],[.363,-.35],[.363,-.284],[.371,-.242],[.39,-.2],
     [.427,-.162],[.494,-.134],[.508,-.114],[.508,-.051],[.485,-.047],
     [.485,-.018],[.504,-.015],[.504,-.002],[.346,-.002]],0xd5d0c3)
   if(native)lathe([[.349,-.399],[.359,-.386],[.358,-.36],[.352,-.355]],0x928d7f)
 })
 make('CondenserFace',k=>{
   const cx=-.16,z=.324
   function rim(r,c,t){
     const g=new T.TorusGeometry(r,t,native?6:4,native?36:16).rotateX(Math.PI/2)
     k.paint(g,c,[cx,.043,z])
   }
   rim(.261,0xb8bbb4,.009)
   if(!native)return
   for(const r of [.076,.137,.187,.228])rim(r,0x919792,.0039)
   // Curved airfoils behind the concentric grille. They share a hub.
   k.rod([cx,.003,z],[cx,.054,z],.059,clip,.052,18)
   for(let j=0;j<9;j++){
     const a=j*Math.PI*2/9
     k.rod([cx+.058*Math.cos(a),.046,z+.058*Math.sin(a)],
       [cx+.257*Math.cos(a+.093),.046,z+.257*Math.sin(a+.093)],.0037,steel,.003,5)
     if(j%3)continue
     const blade=new T.Shape()
     blade.moveTo(.03,-.02)
     blade.bezierCurveTo(.136,-.106,.218,-.107,.227,-.058)
     blade.bezierCurveTo(.246,.028,.142,.139,.091,.112)
     blade.quadraticCurveTo(.077,.037,.03,.018)
     blade.closePath()
     const g=new T.ShapeGeometry(blade,10).rotateZ(a).rotateX(Math.PI/2)
     k.paint(g,0x53605f,[cx,.025,z])
   }
   for(let i=0;i<8;i++){
     const g=new T.BoxGeometry(.205,.049,.009).rotateX(-.37)
     k.paint(g,0xbabdb6,[.313,.012,.105+i*.024])
   }
   for(const x of [-.457,.457])for(const h of [.047,.602])
     k.rod([x,.003,h],[x,.019,h],.008,clip,.008,6)
 })
}
