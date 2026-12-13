import * as T from 'three'

// One source leaf spray has a bowed centre and four corners. A distant
// canopy keeps five out of nine sprays in each tuft and uses two triangles
// per spray. Keep the artist's UV atlas and smooth lighting normals.
export function reducedIndices(index) {
 const out=[]
 if(!index||index.length%12)return null
 for(let offset=0;offset<index.length;offset+=12){
   const i=(offset/12)%9
   if(i===1||i===4||i===6||i===8)continue
   const [centre,b,a,centre1,c,b1,centre2,d,c1,centre3,a1,d1]=index.subarray(offset,offset+12)
   if(centre!==centre1||centre!==centre2||centre!==centre3||a!==a1||b!==b1||c!==c1||d!==d1)return null
   out.push(c,b,a,d,c,a)
 }
 return out
}

export function foliageDetail(scene,eco){
 const clusters=[]
 const eye=new T.Vector3(0,1e5,0)
 const t=new T.Vector3()
 let wasWalking=false,lastRange=-1
 function add(base,mesh,matrices){
   if(base.material.name!=='小叶榕枝叶'||!base.geometry.index||base.geometry.index.count<900)return false
   const index=reducedIndices(base.geometry.index.array)
   if(!index)return false
   const proxy=base.geometry.clone()
   proxy.setIndex(index)
   const far=new T.InstancedMesh(proxy,base.material,matrices.length)
   far.name='冠层 · 远景'
   far.receiveShadow=true
   far.castShadow=false
   far.count=0
   scene.add(far)
   clusters.push({mesh,far,matrices})
   return true
 }
 function update(position,target,range,walking){
   if(lastRange>=0 && eye.distanceToSquared(position)<3.6 && wasWalking===walking &&
       (!eco||Math.abs(lastRange-range)<4))return
   eye.copy(position)
   lastRange=range
   wasWalking=walking
   const radius=eco?104:169
   const stride=eco&&!walking?(range>700?5:range>390?2:1):1
   const horizon=walking?(eco?128:420):eco?Math.max(138,1.12*range):Infinity
   const anchor=walking?position:target
   for(const {mesh,far,matrices} of clusters){
     let a=0,b=0
     for(let i=0;i<matrices.length;i+=stride){
       const matrix=matrices[i]
       t.setFromMatrixPosition(matrix)
       if(t.distanceToSquared(anchor)>horizon*horizon)continue
       if(t.distanceToSquared(position)<radius*radius)mesh.setMatrixAt(a++,matrix)
       else far.setMatrixAt(b++,matrix)
     }
     for(const [batch,n] of [[mesh,a],[far,b]]){
       batch.count=n
       batch.visible=n>0
       batch.instanceMatrix.needsUpdate=true
       batch.boundingSphere=null
     }
     // Preserve cast shadows from distant foliage on the overview.
     far.castShadow=!walking&&!eco
   }
 }
 return {add,update}
}
