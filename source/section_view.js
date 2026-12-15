import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {unzlibSync} from 'three/addons/libs/fflate.module.js'

const $=id=>document.getElementById(id)
const {views,hash,evidence}=window.sectionData
const modes=[...document.querySelectorAll('[data-mode]')]
const stops=['东一栋外廊','教三走廊','工学三号馆','图书馆侧梯','图书馆','东一弧廊']
$('revision').textContent='UE 5.9  /  '+hash
let renderer,camera,controls,scene,solid,panes,outline,cutPlane,model,box,keyLight
let axis=0,mode=0,index=0,alt=0,glass=true,wire=false,redraw=false,dirty=false

function setup(){
 renderer=new T.WebGLRenderer({canvas:$('model'),antialias:true,powerPreference:'high-performance'})
 renderer.setPixelRatio(Math.min(2,devicePixelRatio))
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap
 renderer.localClippingEnabled=true
 scene=new T.Scene()
 scene.background=new T.Color(0xdbe1e0)
 camera=new T.PerspectiveCamera(37,1,.01,1200)
 controls=new OrbitControls(camera,renderer.domElement)
 controls.addEventListener('change',draw)
 controls.screenSpacePanning=true
 controls.zoomSpeed=.85
 controls.rotateSpeed=.77
 cutPlane=new T.Plane(new T.Vector3(-1,0,0),1)
 solid=new T.MeshStandardMaterial({color:0xe3dfd7,side:T.DoubleSide,roughness:.91,flatShading:true,
                                   clipShadows:true,clippingPlanes:[cutPlane]})
 panes=new T.MeshStandardMaterial({color:0x679299,side:T.DoubleSide,roughness:.22,
    flatShading:true,transparent:true,opacity:.235,depthWrite:false,clippingPlanes:[cutPlane]})
 panes.forceSinglePass=true
 scene.add(new T.HemisphereLight(0xf0f5ff,0xb7aea3,1.29))
 keyLight=new T.DirectionalLight(0xfff6e6,2.67)
 keyLight.castShadow=true
 keyLight.shadow.mapSize.set(2048,2048)
 keyLight.shadow.bias=-.00023
 scene.add(keyLight,keyLight.target)
 const back=new T.DirectionalLight(0xe9f2ff,1.02)
 back.position.set(3,2,-1)
 scene.add(back)
 const line=new T.LineBasicMaterial({color:0xed541c,transparent:true,depthTest:true})
 outline=new T.LineSegments(new T.BufferGeometry(),line)
 outline.frustumCulled=false;outline.visible=false
 scene.add(outline)
 new ResizeObserver(resize).observe($('stage'))
}
function resize(){
 if(!renderer||!model||mode)return
 const w=$('stage').clientWidth,h=$('stage').clientHeight
 renderer.setSize(w,h,false)
 camera.aspect=w/h
 camera.updateProjectionMatrix()
 draw()
}
function geometry(item){
 const bytes=Uint8Array.fromBase64?Uint8Array.fromBase64(item.data):Uint8Array.from(atob(item.data),x=>x.charCodeAt(0))
 const data=unzlibSync(bytes)
 const dv=new DataView(data.buffer,data.byteOffset,data.length)
 let p=0
 const group=new T.Group()
 for(let i=0;i<2;i++){
   const n=dv.getUint32(p,true),count=dv.getUint32(p+4,true)
   p+=8
   if(!count&&!n)continue
   const pos=new Float32Array(data.buffer,data.byteOffset+p,n*3)
   p+=n*12
   const faces=new Uint32Array(data.buffer,data.byteOffset+p,count)
   p+=count*4
   const g=new T.BufferGeometry()
   g.setAttribute('position',new T.BufferAttribute(pos,3))
   g.setIndex(new T.BufferAttribute(faces,1))
   g.computeVertexNormals()
   const m=new T.Mesh(g,i?panes:solid)
   m.castShadow=!i;m.receiveShadow=true
   group.add(m)
 }
 if(p!==data.length)throw Error('Corrupt geometry')
 return group
}
function draw(){
 if(mode||redraw||!renderer)return
 redraw=true
 requestAnimationFrame(()=>{
   redraw=false
   if(mode||!model)return
   if(dirty)drawSection()
   renderer.render(scene,camera)
 })
}
function home(){
 if(!controls||!model)return
 const view=views[index].view
 controls.target.fromArray(view.at)
 const delta=new T.Vector3(...view.eye).sub(controls.target)
 camera.position.copy(controls.target).addScaledVector(delta,Math.max(1,1.37/camera.aspect))
 camera.near=delta.length()*.001;camera.far=delta.length()*14
 controls.minDistance=delta.length()*.066;controls.maxDistance=delta.length()*3
 camera.updateProjectionMatrix();controls.update()
 setCut(0);draw()
}
function drawSection(){
 dirty=false
 if(!Number($('cross').value)){outline.visible=false;return}
 const point=cutPlane.constant
 const line=[]
 // Intersect the plane with the imported triangle edges. Show the actual
 // section boundaries, including gaps and returns, never a filled cap.
 for(const mesh of model.children){
   if(!mesh.visible)continue
   const g=mesh.geometry,p=g.attributes.position.array,t=g.index.array
   const coords=new Float32Array(6)
   for(let i=0;i<t.length;i+=3){
     const a=p[t[i]*3+axis],b=p[t[i+1]*3+axis],c=p[t[i+2]*3+axis]
     if(point<Math.min(a,b,c)||point>=Math.max(a,b,c))continue
     let k=0
     for(let j=0;j<3;j++){
       const low=t[i+j]*3,high=t[i+(j+1)%3]*3
       const x=p[low+axis],y=p[high+axis]
       if((x>point)===(y>point))continue
       const q=(point-x)/(y-x)
       for(let z=0;z<=2;z++)coords[k++]=z===axis?point:p[low+z]+q*(p[high+z]-p[low+z])
     }
     if(k===6)line.push(...coords)
   }
 }
 outline.geometry.dispose()
 outline.geometry=new T.BufferGeometry()
 outline.geometry.setAttribute('position',new T.Float32BufferAttribute(line,3))
 outline.visible=!!line.length
}
function pressed(id,on){
 $(id).setAttribute('aria-pressed',String(on))
}
function setCut(p){
 $('cross').value=p
 $('depth').textContent=p+'%'
 pressed('cut',p>0)
 if(!box)return
 const low=box.min.getComponent(axis),high=box.max.getComponent(axis)
 cutPlane.normal.set(0,0,0).setComponent(axis,-1)
 cutPlane.constant=p?T.MathUtils.lerp(high,low,p*.00983):high+.1
 const extent=(high-low).toFixed(2)
 $('badge').textContent=p?'已切 '+(high-cutPlane.constant).toFixed(2)+' / '+extent+' m':
    ['宽 ','高 ','深 '][axis]+extent+' m'
 dirty=true;draw()
}
function load(){
 if(!renderer||mode)return
 if(model){
   scene.remove(model)
   for(const m of model.children)m.geometry.dispose()
 }
 model=geometry(views[index])
 scene.add(model)
 $('glass').disabled=!model.children.some(m=>m.material===panes)
 box=new T.Box3().setFromObject(model)
 const center=box.getCenter(new T.Vector3()),size=box.getSize(new T.Vector3()),r=size.length()*.55
 keyLight.position.set(-.53,.89,1.75).multiplyScalar(r).add(center)
 keyLight.target.position.copy(center)
 Object.assign(keyLight.shadow.camera,{left:-r,right:r,top:r,bottom:-r,near:r*.1,far:r*4})
 keyLight.shadow.camera.updateProjectionMatrix()
 keyLight.shadow.normalBias=.00055*r
 solid.wireframe=wire
 for(const m of model.children)if(m.material===panes)m.visible=glass
 resize();home()
}
function split(p){
 $('slider').value=p
 $('compare').style.setProperty('--part',p+'%')
 $('line').hidden=p===0||p===100
 $('first').hidden=p<16
 $('second').hidden=p>84
 $('open').href=(p>50?$('before'):$('after')).src
}
// Fixed viewpoints from the two model exports and from the UE viewport.
const more=[['east'],[],[],['landing','foyer'],['library','recess'],['edgeOne','eastRoof','wingEntry']]
const night=[['res_night'],['class_night'],[],['foyer_night'],['corner_night'],['eastone_night','wingEntry_night']]
const labels={
 res:'窗边',sill:'窗扇与窗台',east:'设备与空调支架',class:'教室近景',lab:'窗后实验台',sideStair:'侧梯下方',
 gateL:'主梯下方',landing:'主楼梯',foyer:'门轨与入口',corner:'图书馆转角',cliff:'转角双层挑空',library:'正立面',
 recess:'幕墙拼接',drum:'栏杆与挑梁',eastone:'东一全景',edgeOne:'弧廊侧面',eastRoof:'屋面设备',wingEntry:'正门',
 WestApproach:'停车区望东一',CurbCup:'外窗与花台',CanopyGarden:'弧形铺装',Lobby:'窗后取餐台',Mat:'东一入口小阶',
 RideStand:'车架与停车线',Screen:'二层廊檐',SouthCanopy:'正门檐下',ReadingHall:'门厅全景',Returns:'自助还书',
 Stacks:'图书陈列',BookWalk:'中庭与服务台',Counter:'借阅服务',Reader:'服务台近景',Eave:'格栅与吊顶',Stones:'花池收边',
 ArcFront:'东一南翼',BikeCourt:'自行车停放处',CoffeeLamp:'弧窗吊灯',GroundPier:'柱脚与通道'}
const street=[[],[],[],['ReadingHall','Returns','BookWalk','Counter','Reader','ReadingHall_night','Reader_night'],
 ['Stacks','ReadingHall','Returns','BookWalk','Counter','Reader','ReadingHall_night','Reader_night'],
 ['WestApproach','ArcFront','Mat','Eave','CurbCup','CanopyGarden','RideStand','Screen','SouthCanopy','Stones',
 'BikeCourt','CoffeeLamp','GroundPier','Lobby','ArcFront_night','WestApproach_night','CanopyGarden_night','Lobby_night']]
function title(key){
 const label=labels[key.replace('Craft_','').replace('_night','')]
 return label+(key.endsWith('_night')?' · 夜':'')
}
function select(next,tab,other=0,against=false){
 const row=views[next]
 index=next;mode=tab
 const refs=[row.ref,row.alternate,...more[next],...(tab===2?[...night[next],...street[next].map(v=>'Craft_'+v)]:[])].filter(Boolean)
 alt=other%refs.length
 const current=refs[alt]
 const show=mode===0
 const craft=current.startsWith('Craft_'),pair=mode===2&&!craft
 const proof=mode===2&&against&&pair,compare=mode===1||proof
 $('pair').hidden=!pair
 pressed('pair',proof)
 $('angle').replaceChildren(...refs.map((v,i)=>new Option(title(v),i,false,i===alt)))
 $('angle').hidden=refs.length<2
 const real='views/UE5/Match_'+(craft?'':'Form_')+current+'.png'
 $('title').textContent=row.name
 $('place').textContent=row.description
 $('faces').textContent=row.total.toLocaleString('zh-CN')
 $('walk').href='https://gdut.czy.ee/#view='+encodeURIComponent(stops[next])+'&walk'
 $('model').hidden=!show;$('live').hidden=!show
 $('note').hidden=!show;$('badge').hidden=!show
 $('stage').classList.toggle('flat',!show)
 $('compare').hidden=!compare
 $('shot').hidden=mode!==2||proof
 $('proof').hidden=show
 $('alt').hidden=refs.length<2
 $('alt').textContent='换角度 '+(alt+1)+'/'+refs.length
 for(const id of ['left','right','half'])$(id).hidden=!compare
 $('second').hidden=!compare
 $('first').hidden=false
 $('first').textContent=show?'实体网格':proof?'v0.8.0':compare?'v0.7.4':current.endsWith('_night')?'UE 5.9　夜景':'UE 5.9'
 $('second').textContent=proof?'v0.8.1':'v0.8 基础结构'
 if(compare){
   $('before').src=proof?'views/形体复核/archive-'+current+'.png':'views/形体复核/'+current+'-old.png'
   $('after').src=proof?real:'views/形体复核/'+current+'-new.png'
   split(41)
 }else if(!show){
   $('shot').src=real
   $('open').href=$('shot').src
 }
 for(const [i,b] of modes.entries())b.setAttribute('aria-pressed',String(i===mode))
 for(const [i,b]of [...$('choices').children].entries())b.setAttribute('aria-pressed',String(i===index))
 history.replaceState(null,'','#'+[index,mode,Number(alt)].join('-'))
 if(show)load()
}
for(const [i,row]of views.entries()){
 const btn=document.createElement('button'),num=document.createElement('b')
 num.textContent=String(i+1).padStart(2,'0')
 btn.append(num,document.createTextNode(row.name))
 btn.onclick=()=>select(i,mode)
 $('choices').append(btn)
}
for(const [i,b] of modes.entries()){
 b.hidden=!!i&&!evidence
 b.onclick=()=>select(index,i,alt)
}
$('home').onclick=home
$('cut').onclick=()=>setCut(Number($('cross').value)?0:43)
$('cross').oninput=e=>setCut(Number(e.target.value))
$('axis').onclick=()=>{
 axis=(axis+1)%3
 $('axis').textContent=['左右切','上下切','前后切'][axis]
 setCut(Number($('cross').value)||43)
}
$('glass').onclick=()=>{
 glass=!glass
 for(const m of model.children)if(m.material===panes)m.visible=glass
 pressed('glass',glass);dirty=true;draw()
}
$('wire').onclick=()=>{wire=!wire;solid.wireframe=wire;pressed('wire',wire);draw()}
$('slider').oninput=e=>split(+e.target.value)
$('left').onclick=()=>split(100)
$('right').onclick=()=>split(0)
$('half').onclick=()=>split(50)
$('alt').onclick=()=>select(index,mode,alt+1)
$('angle').onchange=e=>select(index,mode,Number(e.target.value))
$('pair').onclick=()=>select(index,mode,alt,$('pair').getAttribute('aria-pressed')!=='true')
const initial=location.hash.match(/^#([0-5])-([0-2])-([0-9]{1,2})$/)
try{
 setup()
 select(initial?+initial[1]:0,evidence&&initial?+initial[2]:0,Number(initial?.[3]||0))
}catch(e){
 if(evidence){
   select(0,1)
   modes[0].disabled=true
 }else{
   $('warning').textContent='请用支持 WebGL 2 的浏览器打开。'
   $('warning').hidden=false
 }
 console.error(e)
}
