import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {inflateSync} from 'node:zlib'
import * as T from 'three'
import {bayLimit,readBayGeometry,wallGrid,windowBays} from '../source/window_bays.js'

const packed=readFileSync('.work/browser/openings.bin')
function wall(n,angle=0){
 const g=new T.BufferGeometry(),w=3.85*n
 const m=new T.MeshBasicMaterial()
 m.name='宿舍窗及空调机'
 const u=w*Math.cos(angle),v=w*Math.sin(angle)
 g.setAttribute('position',new T.Float32BufferAttribute([0,0,0,u,0,v,u,3.26,v,0,3.26,0],3))
 g.setAttribute('uv',new T.Float32BufferAttribute([.5,1,.5+n/4,1,.5+n/4,0,.5,0],2))
 g.setAttribute('color',new T.Uint8BufferAttribute(Array(16).fill(179),4,true))
 g.setIndex([2,1,0,3,2,0])
 const o=new T.Mesh(g,m)
 o.position.set(10,3,-125);o.updateMatrixWorld(true)
 return o
}
function world(){
 const s=new T.Scene(),proc=windowBays(s,false,packed.toString('base64'))
 const mats=['立面与构件','沿街清玻璃'].map(name=>Object.assign(new T.MeshBasicMaterial(),{name}))
 proc.bind(mats)
 return [s,proc]
}

test('Opening data is bounded, indexed and separate from the sheet of glass',()=>{
 const buf=inflateSync(packed),g=readBayGeometry(buf)
 assert.equal(g.length,18)
 for(let i=0;i<g.length;i++){
   const s=g[i]
   s.computeBoundingBox()
   assert.ok(s.attributes.position.array.every(Number.isFinite))
   assert.ok(s.index.array.every(k=>k<s.attributes.position.count))
   if(i%2===0)assert.ok(s.boundingBox.max.z>.45)
   else assert.ok(s.boundingBox.max.z<.23&&s.boundingBox.min.z>-.4)
   s.dispose()
 }
 assert.throws(()=>readBayGeometry(buf.subarray(0,buf.length-4)))
 assert.equal(windowBays(new T.Scene(),true,packed.toString('base64')),null)
})
test('The base wall is physically absent at a near opening and restored on retreat',()=>{
 const [s,proc]=world()
 const o=wall(19),base=o.geometry
 proc.add(o)
 assert.equal(wallGrid(o).parts.length,19)
 const area=10+3.85*9.5,near=new T.Vector3(area,4.62,-128)
 proc.update(near)
 assert.ok(proc.covers(area,3,-125))
 assert.ok(proc.count>1&&proc.count<19)
 const ray=new T.Raycaster(near,new T.Vector3(0,0,1),0,5)
 assert.notEqual(o.geometry,base)
 assert.equal(ray.intersectObject(o,false).length,0)
 assert.equal(o.geometry.drawRange.count,6*(19-proc.count))
 assert.ok(o.geometry.attributes.color.normalized)
 assert.ok(o.geometry.attributes.color.array.every(v=>v===179))
 assert.equal(s.children.reduce((n,o)=>n+o.count,0),2*proc.count)
 proc.update(new T.Vector3(600,12,986))
 assert.equal(o.geometry,base)
 assert.equal(proc.count,0)
 assert.equal(ray.intersectObject(o,false).length,1)
})
test('Dense courtyards respect the instance and triangle budgets at every camera',()=>{
 const [s,proc]=world(),rows=[]
 for(let angle of [0,.052,-.074])for(let j=0;j<9;j++){
   const o=wall(19,angle)
   o.position.y+=j*3.26;o.updateMatrixWorld()
   proc.add(o);rows.push(o)
 }
 for(let x of [16,29,46,54,17,21,33,74,296]){
   proc.update(new T.Vector3(x,12,-132))
   assert.ok(proc.count<=48)
   assert.ok(s.children.reduce((n,o)=>n+o.count*o.geometry.index.count/3,0)<=bayLimit)
   const missing=rows.reduce((n,o)=>n+(o.geometry.drawRange.count===Infinity?0:19-o.geometry.drawRange.count/6),0)
   assert.equal(missing,proc.count)
 }
})
