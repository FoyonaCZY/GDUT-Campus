// Spatial policy has no dependency on WebGL. The endpoints and CPU tests
// use precisely the same selection and residency bounds.
const MiB=1024**2
export const distance=(p,r)=>Math.hypot(
  Math.max(0,r.x-p.x,p.x-r.x-r.span),Math.max(0,r.z-p.z,p.z-r.z-r.span))
export function desiredLayers(assets,limits,eye,target,range,walking,allowHD=true,live=new Set()){
 const wanted=new Set()
 if(!walking&&range>limits.far)return wanted
 const anchor=walking?eye:target
 const ranks=[]
 for(const [key,r] of Object.entries(assets)){
   if(r.kind!=='detail')continue
   const d=Math.min(distance(anchor,r),walking||eye.y>86?Infinity:distance(eye,r)+12)
   if(d<=limits.near+(live.has(key)?18:0)){
     // The cells containing the camera and aim point win. Hysteresis only
     // affects peripheral cells and avoids excessive border churn.
     const middle=Math.hypot(anchor.x-r.x-r.span*.5,anchor.z-r.z-r.span*.5)
     ranks.push([key,d+middle*.045-(d>15&&live.has(key)?8:0)])
   }
 }
 ranks.sort((a,b)=>a[1]-b[1])
 let bytes=0,triangles=0
 for(const [key] of ranks){
   const r=assets[key]
   if(bytes+r.size>limits.detailMiB*MiB||triangles+r.triangles>limits.detailTriangles)continue
   bytes+=r.size;triangles+=r.triangles;wanted.add(key)
 }
 if(!allowHD||!limits.surfaceMiB||(!walking&&range>96))return wanted
 const {x,z}=anchor
 // Select the dominant nearby surface types. The base maps remain resident
 // and the matching authored maps are restored when the camera leaves.
 const list=x>270&&x<500&&z>430?['plaza','rock','stucco']
   :z< -245||x< -430?['road','walk','stem']
   :z>199&&x<360&&x> -60?['lawn','stem','walk']
   :x>160&&x<355&&z>90&&z<199?['plaza','walk','rock']
   :x>110&&z<72?['walk','stucco','wall']
   :x<0&&z<220?['lawn','road']
   :['walk','road','plaza']
 let gpu=0
 for(const label of list){
   const key='hd_'+label,r=assets[key]
   if(!r||r.kind!=='surface'||gpu+r.gpu>limits.surfaceMiB*MiB)continue
   wanted.add(key);gpu+=r.gpu
 }
 return wanted
}
