import {test} from 'node:test'
import assert from 'node:assert/strict'
import {Scene,Vector3} from 'three'
import {kit} from '../source/cycles.js'
import {galleryMeshes,galleryKinds} from '../source/gallery_profiles.js'
import {diningLayer} from '../source/dining_layer.js'
import {servingTrays} from '../tools/serving_trays.mjs'
import {sites} from '../tools/dining_forms.mjs'
import gallery from '../tools/gallery.cjs'
import codec from '../source/profile_codec.cjs'

test('Facade coordinates survive delta coding, wraparound and unaligned buffers',()=>{
 const data=new Uint8Array(17*19+11).subarray(3,-8)
 for(let i=0;i<data.length;i++)data[i]=(i*125+11)%256
 const copy=data.slice()
 codec.differences(data,false)
 assert.notDeepEqual(data,copy)
 const index=codec.differences(data,true)
 assert.deepEqual(data,copy)
 assert.equal(index.byteOffset,3)
 assert.throws(()=>codec.differences(data.subarray(1),true),/Truncated/)
})

function anchored({floors=3,level=4,heading=0,bays=7,offset=0,name='东区4栋',mat='宿舍窗及空调机'}={}){
 const height=mat==='金属横栏'?1.05:mat==='教室窗'?4.21:3.26
 const span=bays*(mat==='教室窗'?3.55:3.85)
 const dx=span*Math.cos(heading),dy=span*Math.sin(heading)
 const places=[]
 for(let j=level;j<level+floors;j++){
   const z=j*height
   const data=[
     new Float32Array([0,z,0,dx,z,dy,dx,z+height,dy,0,z+height,0]),
     new Float32Array([offset,1,offset+bays/4,1,offset+bays/4,0,offset,0]),
     new Uint16Array([2,1,0,3,2,0])
   ]
   gallery.bays({name},mat,{attributes:{POSITION:0,TEXCOORD_0:1},indices:2},i=>data[i],
     (p,i)=>[p[i*3]+10,p[i*3+2]-15,p[i*3+1]],(...args)=>places.push(args))
 }
 return places
}

test('Gallery axes follow the real UV span, reject partial bays and respect the stair core',()=>{
 const base=anchored({heading:Math.PI,offset:.25})
 assert.equal(base.filter(row=>row[0]==='DormRecess').length,21)
 assert.equal(anchored({bays:6.85}).filter(a=>a[0]==='DormRecess').length,18)
 assert.equal(anchored({offset:.177}).length,0)
 assert.equal(anchored({level:0,floors:1}).length,0)
 assert.ok(anchored({name:'西区3栋'}).every(a=>a[0]==='DormRecess'))
 assert.ok(anchored({heading:Math.PI/2}).every(a=>a[0]==='DormRecess'))
 assert.equal(anchored({mat:'教室窗',name:'教学六号楼'}).filter(r=>r[0]==='GalleryTray').length,21)
 const [_,x,y,z,yaw,s,h]=base[0]
 assert.ok(Math.abs(x-8.075)<1e-4&&Math.abs(y+15)<.001&&Math.abs(z-13.04)<.001)
 assert.ok(Math.abs(yaw-Math.PI)<.001&&Math.abs(s-1)<.001&&Math.abs(h-3.26/3.32)<.001)
 const at=new Set()
 for(const [tag,x,y,z] of anchored({bays:16,level:1,floors:6})){
   if(tag==='DormRecess')continue
   const key=[x,y,z].join('/')
   assert.ok(!at.has(key),'Overlapping gallery equipment at '+key)
   at.add(key)
   if(tag==='WashBasin')assert.equal((Math.floor((x-10)/3.85)+Math.round(z/3.26)-1)%9,1)
 }
})

test('Both gallery tiers generate finite indexed geometry and use the same type order',()=>{
 assert.deepEqual(gallery.names,galleryKinds)
 for(const fine of [false,true]){
   const names=[]
   let total=0
   galleryMeshes((name,draw)=>{
     names.push(name)
     const k=kit(fine)
     draw(k)
     k.finish(name)
     const mesh=k.parts.children[0]
     const g=mesh.geometry
     g.computeBoundingBox()
     for(const name of ['position','normal','color','uv']){
       assert.ok(g.attributes[name].array.every(Number.isFinite),name)
     }
     assert.ok(g.index.count%3===0 && g.index.count>0)
     assert.ok(g.index.array.every(i=>i<g.attributes.position.count))
     if(name==='GalleryTray')assert.ok(g.boundingBox.min.z>3.35)
     if(name==='DormLouvre')assert.ok(g.boundingBox.min.z>1.03&&g.boundingBox.min.x>-.7)
     total+=g.index.count/3
     g.dispose()
     mesh.material.dispose()
   },fine)
   assert.deepEqual(names,galleryKinds.slice(fine?2:0))
   assert.ok(total<(fine?40000:5000),String(total))
 }
})

test('Dining details are local and cached, with no mobile allocation or global visibility',()=>{
 const scene=new Scene(),mobile=diningLayer(scene,true)
 const eye=new Vector3(-32,2,-345.54)
 mobile(eye)
 assert.equal(scene.children.length,0)
 const update=diningLayer(scene,false)
 for(let k=0;k<2;k++)for(const [name,[x,z,y]]of Object.entries(sites)){
   update(eye.set(x,y+2,z))
   const node=scene.getObjectByName(name)
   assert.ok(node.visible)
   assert.ok(node.geometry.index.count/3<30000)
   assert.ok(node.position.distanceTo(new Vector3(x,y,z))<1e-5)
 }
 assert.equal(scene.children.length,Object.keys(sites).length)
 update(eye.set(-938.862,2,-394.873))
 assert.deepEqual(scene.children.filter(m=>m.visible).map(m=>m.name),['CoffeeCorner'])
 update(eye.set(100,160,200))
 assert.equal(scene.children.filter(m=>m.visible).length,0)
 for(const m of scene.children){m.geometry.dispose();m.material.dispose()}
})

test('Native meals fit all 27 serving pans and the four dining tables in one indexed draw',()=>{
 const k=kit(true)
 servingTrays(k)
 k.finish('trays')
 assert.equal(k.parts.children.length,1)
 const m=k.parts.children[0],geometry=m.geometry
 for(const a of Object.values(geometry.attributes))assert.ok(a.array.every(Number.isFinite))
 const pos=geometry.attributes.position,covered=new Map()
 const tables=[[2.62,3.25],[2.62,14.09],[-2.62,8.67],[-5.86,11.38]]
 const populated=new Set()
 for(let i=0;i<pos.count;i++){
   const x=pos.getX(i),y=pos.getY(i),z=pos.getZ(i)
   if(x< -18){
     const station=Math.round(y/5.41),column=Math.round((y-station*5.41+2.097)/.514)
     assert.ok(Math.abs(x+18.57)<.195&&Math.abs(y-5.41*station+2.097-column*.514)<.221)
     // Rounded ingredients may dip into the pan by the radius of the
     // rolled rim. Reject floating servings or anything below that lip.
     assert.ok(z>1.686-.011&&z<1.828)
     const key=station+'/'+column,[low,high]=covered.get(key)??[Infinity,-Infinity]
     covered.set(key,[Math.min(low,z),Math.max(high,z)])
   }else{
     const t=tables.findIndex(([u,v])=>Math.abs(x-(.319-v))<.155&&Math.abs(y-(u-.302))<.205)
     assert.ok(t>=0&&z>1.438&&z<1.58)
     populated.add(t)
   }
 }
 assert.equal(covered.size,27)
 for(const [low,high] of covered.values())assert.ok(low<=1.697&&high>1.71)
 assert.equal(populated.size,4)
 assert.ok(geometry.index.count/3<250000)
 geometry.dispose()
 m.material.dispose()
})
