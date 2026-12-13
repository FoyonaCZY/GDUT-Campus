import {test} from 'node:test'
import assert from 'node:assert/strict'
import {openSync,readSync,closeSync} from 'node:fs'
import {reducedIndices} from '../source/foliage.js'

test('distant foliage uses the original UV corners and winding',()=>{
 const nine=[]
 for(let i=0;i<9;i++)nine.push(...[4,1,0,4,2,1,4,3,2,4,0,3].map(k=>5*i+k))
 const index=reducedIndices(Uint16Array.from(nine))
 assert.equal(index.length,5*6)
 assert.deepEqual(index.slice(0,6),[2,1,0,3,2,0])
 assert.ok(index.every(i=>i>=0&&i<45&&i%5!==4))
 assert.equal(reducedIndices(new Uint16Array([7,1,2])),null)
 const damaged=Uint16Array.from(nine)
 damaged[0]=14
 assert.equal(reducedIndices(damaged),null)
})

test('all generated broadleaf prototypes have a reduced mesh',()=>{
 const fd=openSync('model/GDUT.glb','r')
 function bytes(n,at){
   const b=Buffer.alloc(n)
   assert.equal(readSync(fd,b,0,n,at),n)
   return b
 }
 try{
   const size=bytes(4,12).readUInt32LE()
   const gl=JSON.parse(bytes(size,20).toString('utf8'))
   let found=0
   for(const mesh of gl.meshes){
     for(const p of mesh.primitives){
       if(gl.materials[p.material].name!=='小叶榕枝叶')continue
       const a=gl.accessors[p.indices]
       if(a.count<900)continue
       const v=gl.bufferViews[a.bufferView]
       const raw=bytes(v.byteLength,28+size+v.byteOffset)
       const indices=a.componentType===5123?new Uint16Array(raw.buffer):new Uint32Array(raw.buffer)
       const small=reducedIndices(indices)
       assert.ok(small && small.length>0 && small.length<indices.length*.4)
       assert.ok(small.every(k=>k<gl.accessors[p.attributes.POSITION].count))
       found++
     }
   }
   assert.ok(found>=12)
 }finally{closeSync(fd)}
})
