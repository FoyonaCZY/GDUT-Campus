import * as T from "three"
import {HDRLoader} from 'three/addons/loaders/HDRLoader.js'
export function daylight(scene,dome,ambient,light,sunDir,refresh){
 const skies=[]
 const darkSky=new T.Color(0xd89572),coldSky=new T.Color(0xc9dde4)
 const mat=dome.material
 mat.uniforms={env:{value:null},offset:{value:0},evening:{value:0}}
 mat.fragmentShader=`
 uniform sampler2D env;
 uniform float offset;
 uniform float evening;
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
   gl_FragColor=vec4(c,1.);
   #include <colorspace_fragment>
 }`
 mat.needsUpdate=true
 const button=document.getElementById('light')
 let after=false
 function setTime(evening){
    after=evening
    const i=evening?1:0
    if(!skies[i]){
        const elem=document.getElementById(i?'evening':'day')
        const bytes=elem.bytes?elem.bytes:Uint8Array.fromBase64?Uint8Array.fromBase64(elem.textContent):Uint8Array.from(atob(elem.textContent),c=>c.charCodeAt(0))
        const t=new HDRLoader().parse(bytes.buffer)
        const tex=new T.DataTexture(t.data,t.width,t.height,T.RGBAFormat,t.type)
        tex.flipY=true;tex.colorSpace=T.LinearSRGBColorSpace
        tex.mapping=T.EquirectangularReflectionMapping
        tex.minFilter=tex.magFilter=T.LinearFilter;tex.needsUpdate=true
        skies[i]=tex;elem.remove()
    }
    scene.environment=skies[i]
    scene.environmentIntensity=evening?.18:.21
    mat.uniforms.env.value=skies[i]
    mat.uniforms.evening.value=i
    const az=(i?-119:133)*Math.PI/180,el=(i?8:47.8)*Math.PI/180
    mat.uniforms.offset.value=(i?.59961:.59473)-az/(Math.PI*2)
    sunDir.set(Math.sin(az)*Math.cos(el),Math.sin(el),-Math.cos(az)*Math.cos(el))
    light.color.set(i?0xffb573:0xfff2d6)
    light.intensity=i?2.87:2.89
    ambient.color.set(i?0xbcc5ea:0xe1efff)
    ambient.groundColor.set(i?0xc6a68e:0xdcd6cc)
    ambient.intensity=i?1.06:1.2
    scene.fog.color.copy(i?darkSky:coldSky)
    scene.traverse(o=>{
      if(o.isMesh&&['玻璃幕墙','图书馆穿孔遮阳屏','教室窗','宿舍窗及空调机'].includes(o.material.name)){
        o.material.emissive.set(i?0xffbf6a:0x000000)
        o.material.emissiveIntensity=i?.21:0
        o.material.emissiveMap=o.material.map
        o.material.needsUpdate=true
      }
    })
    document.getElementById('time').textContent=i?'傍晚':'晴天'
    if(refresh)refresh()
 }
 button.onclick=()=>setTime(!after)
 setTime(location.hash.includes('sunset'))
}
