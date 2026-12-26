import * as T from 'three'
import {HDRLoader} from 'three/addons/loaders/HDRLoader.js'
import {readBytes} from '../core/assets'
export const presets=[
  {title:'深色摄影棚',base:'#24262c',direction:-31,brightness:100,temp:5600,reflections:76},
  {title:'浅色摄影棚',base:'#e9e9eb',direction:23,brightness:108,temp:6000,reflections:74},
  {title:'柔和自然光',base:'#d5d2cc',direction:-60,brightness:105,temp:4900,reflections:78},
  {title:'暗光 RGB',base:'#161622',direction:32,brightness:81,temp:6500,reflections:49}
]
export type Settings=(typeof presets)[number]
const PI=Math.PI
const color=(kelvin:number)=>{
  const t=kelvin/100
  const clamp=(c:number)=>Math.min(255,Math.max(0,c))/255
  return new T.Color().setRGB(clamp(t<=66?255:329.6987*((t-60)**-.1332)),
    clamp(t<=66?99.4708*Math.log(t)-161.119:288.122*((t-60)**-.0755)),
    clamp(t>=66?255:t<=19?0:138.5177*Math.log(t-10)-305.0448),T.SRGBColorSpace)
}
// Large photographic reflectors add stable, mobile highlights to polished
// metal and clear plastic. Keep the HDR's spatial detail between the cards.
function reflectors(data:Uint16Array,w:number,h:number){
  const lin=T.DataUtils.fromHalfFloat,half=T.DataUtils.toHalfFloat
  const soft=(x:number,b:number)=>{const t=T.MathUtils.clamp((1+b-Math.abs(x))/(2*b),0,1);return t*t*(3-2*t)}
  const panels=[
    // Horizontal angles run from -pi at -X to pi at -X, +Z faces the lens.
    [2.17,-.435,.195,.33,1.91,.33],
    [1.04,.61,.59,.256,2.79,-.15],
    [2.91,.12,.095,.82,3.5,.05],
    [-.56,.36,.19,.59,2.82,-.22],
    [-1.65,.79,.98,.125,3.42,0],
    [.23,-.03,.195,.89,1.9,0]
  ]
  for(let j=0;j<h;j++){
    const elevation=(.5-(j+.5)/h)*PI
    for(let i=0;i<w;i++){
      const phi=((i+.5)/w-.5)*2*PI
      let spec=0
      for(const [u,v,a,b,power,slant]of panels){
        const y=elevation-v
        if(Math.abs(y)>b*1.42)continue
        const x=phi-u+slant*y
        spec+=power*soft(Math.min(Math.abs(x),2*PI-Math.abs(x))/a,.22)*soft(y/b,.29)
      }
      const offset=4*(j*w+i)
      for(let c=0;c<3;c++){
        const e=lin(data[offset+c])
        data[offset+c]=half(.72*e+.021+spec)
      }
    }
  }
}
export class Environment{
  private maps=new Map<string,T.WebGLRenderTarget>()
  private key=new T.DirectionalLight(0xffffff,1.32)
  private fill=new T.DirectionalLight(0xffffff,.48)
  private rim=new T.DirectionalLight(0xffffff,.6)
  private spill=new T.HemisphereLight(0xf5f7ff,0xf0e9e6,.41)
  private gradient:T.CanvasTexture
  private generation=0
  private pmrem:T.PMREMGenerator
  private bg=''
  settings={...presets[0]}
  index=0
  constructor(private scene:T.Scene,private renderer:T.WebGLRenderer,private redraw:()=>void){
    scene.add(this.key,this.fill,this.rim,this.spill)
    this.pmrem=new T.PMREMGenerator(renderer)
    const cn=document.createElement('canvas')
    cn.width=1024;cn.height=1024
    this.gradient=new T.CanvasTexture(cn)
    this.gradient.colorSpace=T.SRGBColorSpace
    renderer.outputColorSpace=T.SRGBColorSpace
    renderer.toneMapping=T.NeutralToneMapping
  }
  private paint(){
    const base=this.settings.base
    if(this.bg===base)return
    this.bg=base
    const rgb=new T.Color(base)
    const c=(this.gradient.image as HTMLCanvasElement).getContext('2d')!
    const g=c.createRadialGradient(490,418,30,492,441,752)
    const dark=rgb.getHSL({h:0,s:0,l:0}).l<.23
    g.addColorStop(0,'#'+rgb.clone().lerp(new T.Color('#ffffff'),dark?.014:.61).getHexString())
    g.addColorStop(.68,base)
    g.addColorStop(1,'#'+rgb.clone().multiplyScalar(dark?.5:.91).getHexString())
    c.fillStyle=g;c.fillRect(0,0,1024,1024)
    if(this.index===3){
      for(const [x,s] of [[0,'#7945ce2c'],[1024,'#269bc530']] as const){
        const a=c.createRadialGradient(x,425,0,x,425,657)
        a.addColorStop(0,s);a.addColorStop(1,'rgba(32,32,60,0)')
        c.fillStyle=a;c.fillRect(0,0,1024,1024)
      }
    }
    this.gradient.needsUpdate=true
    this.scene.background=this.gradient
  }
  async choose(index:number){
    const id=++this.generation
    this.index=index
    this.settings={...presets[index]}
    this.bg=''
    this.adjust({})
    const key=index===2?'pav_studio_03':'studio_small_08'
    if(!this.maps.has(key)){
      const bytes=await readBytes(key,window.galleryIndex.hdr[key])
      if(id!==this.generation)return
      const raw=new HDRLoader().parse(bytes)
      if(index!==2&&raw.data instanceof Uint16Array)reflectors(raw.data,raw.width,raw.height)
      const img=new T.DataTexture(raw.data,raw.width,raw.height,T.RGBAFormat,raw.type)
      img.colorSpace=T.LinearSRGBColorSpace
      img.flipY=true
      img.mapping=T.EquirectangularReflectionMapping
      img.minFilter=img.magFilter=T.LinearFilter
      img.needsUpdate=true
      const env=this.pmrem.fromEquirectangular(img)
      this.maps.set(key,env)
      img.dispose()
    }
    if(id===this.generation){
      this.scene.environment=this.maps.get(key)!.texture
      this.redraw()
    }
  }
  adjust(values:Partial<Settings>){
    Object.assign(this.settings,values)
    const {direction,brightness,temp,reflections}=this.settings
    const a=direction*PI/180
    const soft=this.index===2,rgb=this.index===3
    const intensity=brightness/100
    this.renderer.toneMappingExposure=.94*intensity
    this.scene.environmentIntensity=reflections*(soft?.012:.0093)
    this.scene.environmentRotation.set(.05,a+.42,0)
    this.key.position.set(Math.sin(a),.82,Math.cos(a))
    this.key.color.copy(color(temp))
    this.key.intensity=soft?.99:rgb?.88:1.24
    this.fill.position.set(-1,-.15,.32)
    this.fill.color.set(rgb?'#b678ff':'#eef4ff')
    this.fill.intensity=rgb?2.1:.39
    this.rim.position.set(1,.7,-1)
    this.rim.color.set(rgb?'#67caff':'#ecf4ff')
    this.rim.intensity=rgb?3:1.14
    this.spill.intensity=rgb?.16:.28
    this.paint()
    this.redraw()
  }
  dispose(){
    ++this.generation
    this.maps.forEach(t=>t.dispose())
    this.pmrem.dispose();this.gradient.dispose()
  }
}
