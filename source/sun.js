import * as T from "three"
import street from './west_street.json' with {type:'json'}
import {HDRLoader} from 'three/addons/loaders/HDRLoader.js'
export async function daylight(scene,dome,ambient,light,sunDir,refresh){
 const skies=[]
 const darkSky=new T.Color(0xd89572),coldSky=new T.Color(0xc9dde4)
 const mat=dome.material
 mat.uniforms={env:{value:null},offset:{value:0},evening:{value:0},night:{value:0}}
 mat.fragmentShader=`
 uniform sampler2D env;
 uniform float offset;
 uniform float evening;
 uniform float night;
 varying vec3 v;
 void main(){
   vec3 d=normalize(v);
   float u=fract(atan(d.x,-d.z)*.15915494+offset);
   float y=.5-asin(clamp(d.y,-1.,1.))*.318309886;
   vec3 c=texture2D(env,vec2(u,1.-y)).rgb;
   c*=mix(vec3(1.75,1.8,2.2),vec3(.91,.73,.61),evening);
   c=c/(vec3(.64)+c);
   vec3 below=mix(vec3(.77,.84,.88),vec3(.55,.414,.37),evening);
   vec3 fog=mix(vec3(.91,.92,.93),vec3(.97,.71,.53),evening);
   c=mix(mix(below,fog,smoothstep(-.26,.01,d.y)),c,smoothstep(-.023,.11,d.y));
   c=mix(c,c*vec3(.079,.117,.213),night);
   gl_FragColor=vec4(c,1.);
   #include <colorspace_fragment>
 }`
 mat.needsUpdate=true
 const button=document.getElementById('light')
 const options=new URLSearchParams(location.hash.slice(1))
 const periods=['晴天','傍晚','夜景']
 const glow={
   '橱窗灯箱':[0xfff2d1,.09,.64,1.11],'展示柜玻璃':[0xfff3e2,.056,.36,.698],
   '西区廊灯':[0xc9e9ff,0,.97,1.71],'西区暖光':[0xffb75b,0,.94,1.43],
   '庭院灯罩':[0xffe9ba,0,.96,1.89],
   '西三落地窗':[0xeff6ff,0,.275,.458],
   '图书馆采光顶':[0xdce9ff,1.3,.92,.43],'馆内灯带':[0xe7f3ff,1.12,1.63,1.92],
   '门厅暖光':[0xffdfa0,1.16,1.78,2.2],
   '图书馆穿孔遮阳屏':[0xd9edff,0,.12,1.172],
   '图书馆内窗':[0xfaf4e8,0,.19,1.52],
   '玻璃幕墙':[0xfffaef,0,.231,.654],'教室窗':[0xfff9eb,0,.518,1.063],
   '宿舍窗及空调机':[0xfff2d9,0,.426,.781]
 }
 for(const name of street.whiteSigns)glow[name]=[0xfff1da,0,1.1,1.44]
 for(const name of street.redSigns)glow[name]=[0xff2517,0,1.21,1.64]
 for(const [k,[color,dusk,night]] of Object.entries(street.shades))
   glow[k]=[parseInt(color,16),.044,dusk,night]
 const emit=new Map()
 scene.traverse(o=>{
    if(!o.isMesh||emit.has(o.material))return
    const m=o.material
    const ground=m.emissiveMap?.channel===1
    const spec=ground?[0xfff6ee,0,.064,.184]:glow[m.name]
    if(!spec)return
    m.emissiveMap=m.emissiveMap||m.map
    m.emissive.set(spec[0])
    emit.set(m,spec)
 })
 const pending=[]
 async function sky(i){
   const elem=document.getElementById(i?'evening':'day')
   const bytes=elem.load&&!elem.bytes?await elem.load():elem.bytes?elem.bytes:Uint8Array.fromBase64?Uint8Array.fromBase64(elem.textContent):Uint8Array.from(atob(elem.textContent),c=>c.charCodeAt(0))
   const t=new HDRLoader().parse(bytes.buffer)
   const tex=new T.DataTexture(t.data,t.width,t.height,T.RGBAFormat,t.type)
   tex.flipY=true;tex.colorSpace=T.LinearSRGBColorSpace
   tex.mapping=T.EquirectangularReflectionMapping
   tex.minFilter=tex.magFilter=T.LinearFilter;tex.needsUpdate=true
   elem.bytes=null;elem.textContent='';elem.remove()
   skies[i]=tex
   return tex
 }
 let current=0,wanted=0,epoch=0
 async function setTime(period){
   const token=++epoch
   wanted=period
   const i=period===1?1:0,night=period===2
   if(!skies[i]){
     if(!pending[i])pending[i]=sky(i).finally(()=>{pending[i]=null})
     button.setAttribute('aria-busy','true')
     document.getElementById('walksun').textContent='正在切换'
     try{await pending[i]}
     catch(error){
       if(epoch!==token)return
       if(!skies[0]&&!skies[1])throw error
       wanted=current
       button.removeAttribute('aria-busy')
       document.getElementById('walksun').textContent='重试光照'
       button.title='光照加载失败，点击重试'
       console.warn('天空暂不可用',error.message)
       return
     }
   }
   if(token!==epoch)return
   current=period
   scene.environment=skies[i]
   scene.environmentIntensity=[.21,.18,.036][period]
   mat.uniforms.env.value=skies[i]
   mat.uniforms.evening.value=i
   mat.uniforms.night.value=Number(night)
   const az=(i?-119:133)*Math.PI/180,el=(i?8:47.8)*Math.PI/180
   mat.uniforms.offset.value=(i?.59961:.59473)-az/(Math.PI*2)
   sunDir.set(Math.sin(az)*Math.cos(el),Math.sin(el),-Math.cos(az)*Math.cos(el))
   light.color.set([0xfff2d6,0xffb573,0xadcaff][period])
   light.intensity=[2.89,2.87,.193][period]
   ambient.color.set([0xe1efff,0xbcc5ea,0xc3d7ff][period])
   ambient.groundColor.set([0xdcd6cc,0xc6a68e,0xb0aace][period])
   ambient.intensity=[1.2,1.06,.235][period]
   scene.fog.color.copy(night?new T.Color(0x364765):i?darkSky:coldSky)
   for(const [m,spec] of emit)m.emissiveIntensity=spec[period+1]
   document.getElementById('time').textContent=periods[period]
   document.getElementById('walksun').textContent='切换光照'
   button.title='切换至'+periods[(period+1)%3]
   button.removeAttribute('aria-busy')
   document.body.dataset.period=String(period)
   document.dispatchEvent(new Event('daylightchange'))
   if(refresh)refresh()
 }
 button.onclick=()=>setTime((wanted+1)%3)
 await setTime(options.has('sunset')?1:options.has('night')?2:0)
}
