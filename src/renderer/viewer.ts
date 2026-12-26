import * as T from 'three'
import {ProductCamera,type Direction} from '../controls/view'
import {Environment} from '../materials/environment'
import {loadProduct,disposeModel,cacheBytes} from '../core/assets'
import {Mechanism,type Section} from '../interactions/mechanics'
import {bindGestures} from '../controls/gestures'
import type {Item} from '../data/catalog'
import {StudioShadow} from './shadow'
import {tune} from '../materials/finishes'

type Events={show:()=>void,hint:(s:string,x:number,y:number)=>void,change:()=>void,interrupt:()=>void}
const noop=()=>{}
export class Viewer{
  readonly r=new T.WebGLRenderer({alpha:true,antialias:true,powerPreference:'high-performance',preserveDrawingBuffer:false})
  readonly scene=new T.Scene()
  readonly view=new ProductCamera()
  readonly canvas=this.r.domElement
  readonly env:Environment
  private shadow:StudioShadow
  private frame=0
  private last=0
  private serial=0
  private abort=noop
  private guard=new AbortController()
  private observer:ResizeObserver
  private events:Events
  private ready:Promise<void>
  private dirty=true
  private captureMode=false
  private lightsChanged=false
  rig?:Mechanism
  constructor(private host:HTMLElement,events?:Events){
    this.events=events??{show:noop,hint:noop,change:noop,interrupt:noop}
    host.append(this.canvas)
    this.canvas.ariaLabel='三维产品 · 拖动旋转，右键平移，双击聚焦'
    this.r.setClearColor(0,0)
    this.scene.add(this.view.pivot)
    this.env=new Environment(this.scene,this.r,this.draw)
    this.shadow=new StudioShadow(this.scene,this.r)
    this.ready=this.env.choose(0)
    this.observer=new ResizeObserver(this.resize)
    this.observer.observe(host)
    const panel=host.parentElement?.querySelector('.panel')
    if(panel)this.observer.observe(panel)
    this.resize()
    const signal=this.guard.signal
    document.addEventListener('visibilitychange',()=>{this.last=0;this.draw()},{signal})
    this.canvas.addEventListener('webglcontextrestored',()=>{this.draw()},{signal})
  }
  private insets(){
    const panel=this.host.parentElement?.querySelector<HTMLElement>('.panel:not([hidden])')
    if(this.captureMode||!panel)return [0,0]
    const b=panel.getBoundingClientRect()
    if(!b.width||!b.height)return [0,0] // A hidden HUD reserves no canvas space.
    if(Math.abs(b.x+b.width/2-this.host.clientWidth/2)<3)return [0,Math.max(0,this.host.clientHeight-b.top-91)]
    return [Math.max(0,this.host.clientWidth-b.left-10),0]
  }
  resize=()=>{
    const w=this.host.clientWidth,h=this.host.clientHeight
    if(!(w&&h)||this.captureMode)return
    this.r.setPixelRatio(Math.min(window.devicePixelRatio||1,2.25,Math.sqrt(9250000/(w*h))))
    this.r.setSize(w,h,false)
    const [right,lower]=this.insets()
    this.view.resize(w,h,right,lower)
    this.draw()
  }
  private clearRig(){
    this.abort();this.abort=noop
    if(this.rig){
      this.rig.cleanup()
      disposeModel(this.rig.root)
      this.rig=undefined
    }
    this.r.renderLists.dispose()
    this.view.speed=0;this.view.tween=undefined
    this.view.pivot.clear()
    this.canvas.removeAttribute('data-id')
  }
  close(){
    this.serial++
    this.clearRig()
    cancelAnimationFrame(this.frame);this.frame=0
    this.r.setRenderTarget(null);this.r.clear()
  }
  async display(item:Item){
    const ticket=++this.serial
    this.clearRig()
    this.last=0
    const [root]=await Promise.all([loadProduct(item),this.ready])
    if(ticket!==this.serial){disposeModel(root);return false}
    const maxAnisotropy=Math.min(this.r.capabilities.getMaxAnisotropy(),12)
    tune(root,maxAnisotropy)
    this.view.pivot.add(root)
    this.rig=new Mechanism(root,item,this.draw)
    this.resize()
    const box=this.rig.bounds()
    if(box.isEmpty())throw Error('模型里没有可见零件')
    this.view.setFrame(box,item.category,this.rig.silhouette())
    this.abort=bindGestures(this.canvas,this.view,this.rig,{
      show:this.events.show,frame:this.draw,refresh:this.events.change,
      hint:this.events.hint,interrupt:this.events.interrupt
    })
    this.onFrame(performance.now(),true)
    this.canvas.dataset.id=item.id
    this.draw()
    return true
  }
  go(dir:Direction,instant=false){
    this.view.set(dir,instant);this.draw()
  }
  select(section:Section){
    if(!this.rig)return
    this.rig.show(section)
    this.view.setFrame(this.rig.bounds(),this.rig.item.category,this.rig.silhouette())
    this.rig.poseDirty=false
    this.view.update(performance.now(),0)
    this.draw()
  }
  draw=()=>{
    this.dirty=true
    if(!this.frame&&this.rig&&!document.hidden&&!this.captureMode)this.frame=requestAnimationFrame(this.onFrame)
  }
  private onFrame=(now:number,direct=false)=>{
    if(!direct)this.frame=0
    const rig=this.rig
    if(!rig||this.captureMode)return
    const dt=Math.min(.06,(now-(this.last||now))*.001)
    this.last=now
    const anim=rig.tick(now)
    if(rig.poseDirty){
      rig.poseDirty=false
      this.view.follow(rig.bounds(),rig.silhouette())
      this.dirty=true
    }
    const viewMoving=this.view.update(now,dt)
    if(this.dirty||viewMoving||anim||this.lightsChanged){
      this.drawScene()
      this.dirty=false
    }
    this.lightsChanged=anim||viewMoving
    this.canvas.dataset.motion=(anim||viewMoving)?'active':'still'
    if((anim||viewMoving)&&!document.hidden&&!this.frame)this.frame=requestAnimationFrame(this.onFrame)
  }
  private drawScene(clear=false){
    const {r,scene,env,view,shadow}=this
    const prev=scene.background
    if(clear)scene.background=null
    shadow.make(view.camera,view.pose.zoom,env.settings.direction,env.index===1||env.index===2,clear)
    r.render(scene,view.camera)
    if(clear)scene.background=prev
  }
  async photo(width:number,height:number,card=false){
    if(!this.rig)throw Error('请先选择藏品')
    this.captureMode=true
    const {r,view,canvas}=this
    const saved=view.pose
    let pending:Promise<Blob>
    try{
      r.setPixelRatio(1);r.setSize(width,height,false)
      view.resize(width,height)
      view.hero=card
      if(card)view.set('default',true)
      view.update(performance.now(),0)
      this.drawScene(card)
      pending=new Promise<Blob>((resolve,reject)=>canvas.toBlob(b=>b?resolve(b):reject(Error('图像编码失败')),card?'image/webp':'image/png',.97))
    }finally{
      view.pose=saved
      view.hero=false
      this.captureMode=false
      this.resize()
      this.onFrame(performance.now(),true)
    }
    return await pending
  }
  async save(){
    const item=this.rig?.item
    if(!item)return
    const f=4096/Math.max(this.view.width,this.view.height)
    const b=await this.photo(Math.round(this.view.width*f),Math.round(this.view.height*f))
    const a=document.createElement('a')
    a.href=URL.createObjectURL(b);a.download=item.id+'-'+Date.now()+'.png'
    a.click();setTimeout(()=>URL.revokeObjectURL(a.href),12000)
  }
  metrics(){
    return {...this.r.info.memory,calls:this.r.info.render.calls,triangles:this.r.info.render.triangles,cache:cacheBytes()}
  }
  dispose(){
    this.close()
    this.observer.disconnect();this.guard.abort()
    this.env.dispose();this.shadow.dispose()
    this.r.dispose();this.canvas.remove()
  }
}
