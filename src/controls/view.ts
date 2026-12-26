import {Box3,Vector3,Vector2,Quaternion,Euler,PerspectiveCamera,Group,MathUtils} from 'three'
import type {Closeup} from '../data/catalog'
export const views={default:'默认',front:'正面',back:'背面',top:'顶部',bottom:'底部',left:'左侧',right:'右侧',iso:'等轴测'}
export type Direction=keyof typeof views
const X=new Vector3(1,0,0),Y=new Vector3(0,1,0)
const half=Math.PI/2
const radians=MathUtils.degToRad
const qu=(a:number,b:number,r=0)=>new Quaternion().setFromEuler(new Euler(a,b,r,'ZXY'))
type Pose={q:Quaternion,focus:Vector3,pan:Vector2,zoom:number}
const copy=(p:Pose):Pose=>({q:p.q.clone(),focus:p.focus.clone(),pan:p.pan.clone(),zoom:p.zoom})
export const smooth=(v:number)=>v*v*(3-2*v)

export class ProductCamera{
  camera=new PerspectiveCamera()
  pivot=new Group()
  readonly original=new Box3()
  pose:Pose={q:new Quaternion(),focus:new Vector3(),pan:new Vector2(),zoom:1}
  category=''
  height=1
  width=1
  hero=false
  reduced=matchMedia('(prefers-reduced-motion: reduce)').matches
  tween?:{a:Pose,b:Pose,start:number,duration:number}
  private printFrame?:{short:number,width:number}
  private rotation=0
  private glide=new Vector2()
  brake(){this.glide.set(0,0)}
  coast(dx:number,dy:number){
    if(!this.reduced)this.glide.set(dx,dy).clampLength(0,1.5)
  }
  private freeSpan=0
  private marginRight=0
  private marginBelow=0
  get speed(){return this.rotation}
  set speed(n:number){
    this.brake()
    if(!n&&this.rotation)this.freeSpan=this.span
    if(n)this.printFrame=undefined
    this.rotation=n
  }
  private span=1
  private distance=1
  private surface:Float32Array=new Float32Array()
  private offset=new Vector3()

  setFrame(box:Box3,category:string,points:Float32Array,reset=true){
    this.printFrame=undefined
    this.original.copy(box)
    this.surface=points
    this.freeSpan=this.span=0
    this.distance=Math.max(.01,box.getSize(new Vector3()).length()*2.52)
    this.category=category
    // Zoom changes the projection, never the lens distance. Keep depth precision for glass laminates.
    this.camera.near=this.distance*.16
    this.camera.far=this.distance*4
    this.camera.position.set(0,0,this.distance)
    if(reset)this.set('default',true)
  }

  private qFor(dir:Direction){
    switch(dir){
      case 'front':return qu(0,this.category==='mice'?Math.PI:0)
      case 'back':return qu(0,this.category==='mice'?0:Math.PI)
      case 'top':return qu(half,0)
      case 'bottom':return ['mice','keyboards'].includes(this.category)?qu(-half,0,Math.PI):qu(-half,0)
      case 'right':return qu(0,-half)
      case 'left':return qu(0,half)
      case 'iso':return qu(Math.atan(1/Math.SQRT2),-Math.PI/4)
      default:
        if(this.category==='mice')return qu(this.hero?.95:.87,.57,.026)
        if(this.category==='keyboards')return qu(this.hero?1.09:1.03,-.195,.007)
        if(this.category==='controllers')return qu(this.hero?.326:.242,-.274,-.092)
        if(this.category==='headphones')return qu(.118,-.645,-.059)
        return qu(.135,-.271,-.057)
    }
  }
  private fit(q:Quaternion){
    // Project representative surface points, including recesses and exposed rails.
    const center=this.original.getCenter(new Vector3())
    let wx=0,hy=0
    const a=this.surface
    for(let i=0;i<a.length;i+=3){
      const {x,y,z}=this.offset.set(a[i],a[i+1],a[i+2]).sub(center).applyQuaternion(q)
      const k=this.distance/(this.distance-z)
      wx=Math.max(wx,Math.abs(x)*k)
      hy=Math.max(hy,Math.abs(y)*k)
    }
    const w=Math.max(1,this.width-this.marginRight),h=Math.max(1,this.height-this.marginBelow)
    const portrait=w<h*.93
    const usableW=(this.hero?.933:portrait?.916:.818)*w/this.width
    const usableH=(this.hero?.894:portrait?.575:h<540?.59:.676)*h/this.height
    const diagonal=this.original.getSize(this.offset).length()
    return Math.max(.0001,2*wx*this.height/this.width/usableW,2*hy/usableH,diagonal*.255)
  }
  resize(w:number,h:number,right=0,lower=0){
    if(this.width!==w||this.height!==h||this.marginRight!==right||this.marginBelow!==lower)this.freeSpan=this.span=0
    this.width=Math.max(1,w);this.height=Math.max(1,h)
    this.marginRight=right;this.marginBelow=lower
    if(this.printFrame){
      const target=this.tween?.b??this.pose
      target.zoom=this.studyZoom(target.q,this.printFrame.short,this.printFrame.width)
    }
  }
  private moveTo(b:Pose,instant=false,duration=440){
    this.brake()
    this.printFrame=undefined
    if(instant||this.reduced){this.pose=b;this.tween=undefined}
    else this.tween={a:copy(this.pose),b,start:performance.now(),duration}
  }
  set(dir:Direction,instant=false){
    this.freeSpan=this.span=0
    this.moveTo({q:this.qFor(dir),focus:this.original.getCenter(new Vector3()),pan:new Vector2(),zoom:1},instant)
  }
  private studyZoom(q:Quaternion,mm:number,minWidth:number){
    // Leave a long signature or a space-bar legend intact on a narrow screen.
    // Both spans are measured in the plane through the point of interest.
    const aspect=this.width/this.height
    const frame=Math.max(.001,mm*.001,minWidth*.001/Math.max(1,aspect))
    return MathUtils.clamp(this.fit(q)*Math.min(1,aspect)/frame,1.05,24)
  }
  study([,x,y,z,pitch,yaw,roll,mm,,minWidth=0]:Closeup){
    this.freeSpan=this.span=0
    const focus=new Vector3(x,y,z).multiplyScalar(.001)
    const q=qu(radians(pitch),radians(yaw),radians(roll))
    const zoom=this.studyZoom(q,mm,minWidth)
    this.moveTo({q,focus,pan:new Vector2(),zoom},false,590)
    if(minWidth)this.printFrame={short:mm,width:minWidth}
  }
  follow(box:Box3,points:Float32Array){
    const delta=box.getCenter(new Vector3()).sub(this.original.getCenter(this.offset))
    this.original.copy(box);this.surface=points
    this.freeSpan=this.span=0
    this.pose.focus.add(delta)
    if(this.tween){this.tween.a.focus.add(delta);this.tween.b.focus.add(delta)}
  }
  focusAt(world:Vector3){
    const local=this.pivot.worldToLocal(world.clone())
    this.moveTo({...copy(this.pose),focus:local,pan:new Vector2(),zoom:Math.min(24,Math.max(2.8,this.pose.zoom*1.65))})
  }
  orbit(dx:number,dy:number){
    this.tween=undefined
    this.printFrame=undefined
    this.freeSpan=Math.max(this.freeSpan,this.span)
    const k=Math.PI*1.47/Math.max(290,Math.min(this.width,this.height))
    const u=new Quaternion().setFromAxisAngle(Y,dx*k)
    const v=new Quaternion().setFromAxisAngle(X,dy*k)
    this.pose.q.premultiply(u).premultiply(v).normalize()
  }
  pan(dx:number,dy:number){
    this.tween=undefined
    this.printFrame=undefined
    this.pose.pan.x+=dx/this.width;this.pose.pan.y+=dy/this.height
  }
  zoomAt(factor:number,x=this.width*.5,y=this.height*.5){
    this.tween=undefined
    this.printFrame=undefined
    const current=this.pose.zoom
    const target=MathUtils.clamp(current*factor,.42,34)
    const f=target/current
    const pivot=new Vector2((x+this.marginRight*.5)/this.width-.5,(y+this.marginBelow*.5)/this.height-.5)
    this.pose.pan.sub(pivot).multiplyScalar(f).add(pivot)
    this.pose.zoom=target
  }
  update(now:number,dt:number){
    if(this.glide.lengthSq()>.00012&&dt>0){
      const decay=Math.exp(-dt*13.5)
      const amount=1000*(1-decay)/13.5
      this.orbit(this.glide.x*amount,this.glide.y*amount)
      this.glide.multiplyScalar(decay)
    }
    const t=this.tween
    const p=this.pose
    if(t){
      const k=smooth(MathUtils.clamp((now-t.start)/t.duration,0,1))
      p.q.slerpQuaternions(t.a.q,t.b.q,k)
      p.focus.lerpVectors(t.a.focus,t.b.focus,k)
      p.pan.lerpVectors(t.a.pan,t.b.pan,k)
      p.zoom=t.a.zoom*(t.b.zoom/t.a.zoom)**k
      if(k>=1)this.tween=undefined
    }else if(this.speed){
      p.q.multiply(new Quaternion().setFromAxisAngle(Y,radians(this.speed)*dt)).normalize()
    }
    // Do not let continuous spin breathe with each change in projected width.
    const span=this.fit(p.q)
    const hSpan=Math.max(span,this.freeSpan,this.speed?this.span:0)
    this.span=hSpan
    this.pivot.quaternion.copy(p.q)
    this.pivot.position.copy(p.focus).applyQuaternion(p.q).negate()
    this.pivot.updateMatrixWorld(true)
    const c=this.camera
    c.fov=MathUtils.radToDeg(2*Math.atan(hSpan/(2*this.distance)))
    c.zoom=p.zoom
    c.setViewOffset(this.width,this.height,this.marginRight*.5-this.width*p.pan.x,this.marginBelow*.5-this.height*p.pan.y,this.width,this.height)
    c.updateMatrixWorld()
    return !!this.speed||!!this.tween||this.glide.lengthSq()>.00012
  }
}
