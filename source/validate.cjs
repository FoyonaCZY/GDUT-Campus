const fs=require("fs"),validator=require("gltf-validator")
;(async()=>{
for(const file of ['model/GDUT.glb','model/Planning.glb']){
 const result=await validator.validateBytes(new Uint8Array(fs.readFileSync(file)),{uri:file,maxIssues:300})
 const i=result.issues
 console.log(file, i.numErrors,i.numWarnings,i.numInfos,i.numHints, result.info.totalTriangleCount)
 console.log(i.messages.slice(0,3))
 fs.writeFileSync('.work/'+file.split('/').pop()+'.json',JSON.stringify(result,null,1))
 if(i.numErrors)process.exitCode=1
}
})()
