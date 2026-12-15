// Transform in place. Arithmetic wraps at the field width so signs and
// extrema round-trip byte for byte, including the -180 / +180 seam.
// The one-byte prototype selector stays absolute for a cheap first lookup.
function differences(data,restore){
 if(data.byteLength%17)throw RangeError('Truncated facade attachment')
 const v=new DataView(data.buffer,data.byteOffset,data.byteLength)
 let x=0,y=0,z=0,yaw=0,width=0,height=0
 for(let i=0;i<v.byteLength;i+=17){
   const a=v.getInt32(i+1,true),b=v.getInt32(i+5,true),c=v.getUint16(i+9,true)
   const d=v.getInt16(i+11,true),e=v.getUint16(i+13,true),f=v.getUint16(i+15,true)
   v.setInt32(i+1,restore?x+=a:a-x,true)
   v.setInt32(i+5,restore?y+=b:b-y,true)
   v.setUint16(i+9,restore?z+=c:c-z,true)
   v.setInt16(i+11,restore?yaw+=d:d-yaw,true)
   v.setUint16(i+13,restore?width+=e:e-width,true)
   v.setUint16(i+15,restore?height+=f:f-height,true)
   if(!restore){x=a;y=b;z=c;yaw=d;width=e;height=f}
 }
 return v
}
module.exports={differences}
