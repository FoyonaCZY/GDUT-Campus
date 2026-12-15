// The static GLB owns the walkable shell, doors and both sets of stairs.
// Each close-up site costs one draw and is first built within sight of it.
import {kit} from './cycles.js'
import {addFacades,sites} from '../tools/dining_forms.mjs'

export function diningLayer(scene,eco){
 if(eco)return ()=>false
 const near=[]
 addFacades((name,build)=>{
   const [x,z,y,yaw]=sites[name]
   near.push({name,x,y,z,yaw,build,mesh:null})
 },false)
 let x0=Infinity,z0=Infinity,y0=Infinity
 return eye=>{
   if((eye.x-x0)**2+(eye.y-y0)**2+(eye.z-z0)**2<4)return false
   x0=eye.x;y0=eye.y;z0=eye.z
   let dirty=false
   for(const site of near){
     const {x,y,z,name,build,yaw}=site
     // Hysteresis prevents repeated insertion while standing at a boundary.
     const close=(x-x0)**2+(y-y0)**2+(z-z0)**2<(site.mesh?.visible?148:127)**2
     if(close&&!site.mesh){
       const k=kit(false)
       build(k)
       k.finish(name)
       const mesh=k.parts.children[0]
       mesh.geometry.rotateX(-Math.PI/2)
       mesh.position.set(x,y,z)
       mesh.rotation.y=-yaw*Math.PI/180
       mesh.updateMatrix()
       mesh.matrixAutoUpdate=false
       scene.add(mesh)
       site.mesh=mesh
       dirty=true
     }
     if(site.mesh&&close!==site.mesh.visible){
       site.mesh.visible=close
       dirty=true
     }
   }
   return dirty
 }
}
