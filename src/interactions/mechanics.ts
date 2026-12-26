import * as T from 'three'
import {smooth} from '../controls/view'
import type {Item} from '../data/catalog'

export type Section='all'|'body'|'left'|'right'|'dock'
export const pieces:Record<Section,string>={all:'完整展示',body:'主机',left:'左手柄',right:'右手柄',dock:'底座'}
export const adjustmentNames={extend:'伸缩头梁',swivel:'旋转耳罩',fold:'折叠耳罩'}
export type Adjustment=keyof typeof adjustmentNames
const X=new T.Vector3(1,0,0),Y=new T.Vector3(0,1,0)
const tmp=new T.Quaternion()
const values=(v:unknown)=>String(v??'').split(',').filter(Boolean).map(Number)
const travel=(x:unknown,fallback:number[])=>{
  const a=values(x)
  return new T.Vector3().fromArray(a.length===3?a:fallback)
}
type Track={from:number,to:number,value:number,at:number,ms:number}
const track=(value=0)=>({from:value,to:value,value,at:0,ms:0})
function aim(s:Track,end:number,ms:number,delay=0){
  s.at=performance.now()+delay;s.from=s.value;s.to=end;s.ms=ms
  if(ms===0&&!delay)s.value=end
}
function tick(s:Track,t:number){
  if(s.value===s.to)return false
  if(t<s.at)return true
  const k=s.ms?Math.min(1,(t-s.at)/s.ms):1
  s.value=k>=1?s.to:s.from+(s.to-s.from)*smooth(k)
  return k<1
}
type Surface={mat:T.MeshStandardMaterial,base:number,color:T.Color,light:T.Color,map:T.Texture|null,tex:T.Texture|null,part:T.Object3D}
type Piece={node:T.Object3D,pos:T.Vector3,state:Track}
export type Joint={obj:T.Object3D,action:string,pos:T.Vector3,q:T.Quaternion,move:T.Vector3,axis:T.Vector3,angle:number,state:Track,x:Track,y:Track,holdUntil:number}
function jointsFor(root:T.Object3D,kind:string){
  const map=new Map<T.Object3D,Joint>()
  root.traverse(obj=>{
    const {action,move,turn}=obj.userData
    if(!action)return
    const axis=values(turn)
    const def=kind==='keyboards'?[0,-.003,0]:kind==='mice'?[0,-.00055,0]:[0,0,-.00075]
    const spin=action==='wheel'||action==='dial'
    const stand=action==='stand'
    map.set(obj,{
      action,obj,pos:obj.position.clone(),q:obj.quaternion.clone(),
      move:travel(move,axis.length||spin||stand?[0,0,0]:def),
      axis:axis.length===4?new T.Vector3().fromArray(axis).normalize():(action==='dial'?Y:X).clone(),
      angle:axis[3]??(spin?.32:stand?-1.18:0),
      state:track(),x:track(),y:track(),holdUntil:0
    })
  })
  return map
}
const belongs=(o:T.Object3D,s:string)=>{
  for(let p:T.Object3D|null=o;p;p=p.parent)if(p.userData.action===s)return true
  return false
}

export class Mechanism{
  readonly joints:Map<T.Object3D,Joint>
  private rocker:Joint[]=[]
  readonly parts=new Map<Section,Piece>()
  readonly rgb:Surface[]=[]
  readonly screens:Surface[]=[]
  readonly selectables:T.Mesh[]=[]
  section:Section='all'
  rgbOn=true
  rgbPower=100
  withDock=false
  poseDirty=false
  private previousMotion=false
  screenOn=true
  stand?:Joint
  cover?:Piece
  dock=track()
  private transitionUntil=0
  private dockVector=new T.Vector3()
  private sideTravel=0
  private lift=0
  private snap=false
  private generation2=false
  private reduced=matchMedia('(prefers-reduced-motion: reduce)').matches
  private duration=(ms:number)=>this.reduced?0:ms
  get busy(){return performance.now()<this.transitionUntil}
  get docked(){return !!this.dock.to}
  constructor(public root:T.Group,public item:Item,private invalidate:()=>void){
    this.generation2=item.id==='switch2-zelda40'||root.userData.attachment==='magnetic'
    this.joints=jointsFor(root,item.category)
    if(item.info.brand.startsWith('Microsoft')){
      this.rocker=Array.from(this.joints.values()).filter(j=>j.action==='press'&&['↑','↓','←','→'].includes(j.obj.userData.label))
    }
    this.stand=Array.from(this.joints.values()).find(j=>j.action==='stand')
    const seen=new Set<T.Material>()
    root.traverse(o=>{
      if(o.userData.cover)this.cover={node:o,pos:o.position.clone(),state:track()}
      const part=o.userData.part as Section
      if(part&&part!=='all'&&part in pieces)this.parts.set(part,{node:o,pos:o.position.clone(),state:track()})
      if(!(o instanceof T.Mesh))return
      this.selectables.push(o)
      for(const m of Array.isArray(o.material)?o.material:[o.material]){
        if(!(m instanceof T.MeshStandardMaterial)||seen.has(m))continue
        const group=belongs(o,'screen')?this.screens:belongs(o,'rgb')||/RGB/i.test(m.name)?this.rgb:null
        if(!group)continue
        group.push({mat:m,base:m.emissiveIntensity,color:m.color.clone(),light:m.emissive.clone(),map:m.map,tex:m.emissiveMap,part:o})
        seen.add(m)
      }
    })
    const dock=this.parts.get('dock')
    if(dock){
      this.dockVector=travel(dock.node.userData.docked,[0,0,0])
      dock.node.visible=false
    }
    const body=this.parts.get('body')?.node
    const size=body?new T.Box3().setFromObject(body).getSize(new T.Vector3()):new T.Vector3()
    this.sideTravel=this.generation2?Math.max(.026,size.x*.18):Math.max(.036,size.x*.26)
    this.lift=Math.max(.122,size.y*1.34)
  }
  jointAt(o:T.Object3D){
    for(let p:T.Object3D|null=o;p;p=p.parent){
      const action=this.joints.get(p)
      if(action)return action
    }
  }
  partAt(o:T.Object3D):Section|undefined{
    for(let p:T.Object3D|null=o;p;p=p.parent)if(p.userData.part)return p.userData.part
  }
  has(action:string){return Array.from(this.joints.values()).some(j=>j.action===action)}
  visible(o:T.Object3D){
    for(let p:T.Object3D|null=o;p;p=p.parent)if(!p.visible)return false
    return true
  }
  available(j:Joint){
    return this.visible(j.obj)&&!(this.docked&&(j.action==='stand'||j.action==='screen'))&&!this.busy
  }
  bounds(){
    // Product coordinates before the presentation camera transform.
    const box=new T.Box3(),temp=new T.Box3(),mat=new T.Matrix4()
    this.root.updateWorldMatrix(true,true)
    const inv=(this.root.parent?.matrixWorld.clone()||new T.Matrix4()).invert()
    for(const node of this.selectables){
      if(!this.visible(node))continue
      if(!node.geometry.boundingBox)node.geometry.computeBoundingBox()
      mat.multiplyMatrices(inv,node.matrixWorld)
      temp.copy(node.geometry.boundingBox!).applyMatrix4(mat)
      box.union(temp)
    }
    return box
  }
  silhouette(){
    // Sample the visible surfaces once, with density proportional to vertex count.
    // Empty corners of a curved mouse or open stand must not dictate the zoom.
    const inv=(this.root.parent?.matrixWorld.clone()||new T.Matrix4()).invert()
    const mat=new T.Matrix4(),v=new T.Vector3(),pts:number[]=[]
    const meshes=this.selectables.filter(o=>this.visible(o))
    const total=meshes.reduce((n,m)=>n+m.geometry.attributes.position.count,0)
    const step=Math.max(1,Math.floor(total/14500))
    for(const node of meshes){
      const p=node.geometry.attributes.position
      mat.multiplyMatrices(inv,node.matrixWorld)
      const stride=Math.min(step,Math.max(1,Math.floor(p.count/12)))
      for(let i=0;i<p.count;i+=stride){
        v.fromBufferAttribute(p,i).applyMatrix4(mat)
        pts.push(v.x,v.y,v.z)
      }
    }
    return new Float32Array(pts)
  }
  readAdjustment(k:Adjustment){
    return Array.from(this.joints.values()).find(j=>j.action===k)?.state.to||0
  }
  adjust(k:Adjustment,amount:number){
    const to=T.MathUtils.clamp(amount,0,1)
    // Fold only after the cups are flat. Keep the prerequisite running
    // while a range input generates consecutive events or reverses direction.
    const drive=(name:Adjustment,target:number,delay=0)=>{
      let remaining=0
      for(const j of this.joints.values())if(j.action===name){
        const s=j.state
        if(s.to!==target)aim(s,target,this.duration(288),delay)
        if(s.value!==target)remaining=Math.max(remaining,s.at+s.ms-performance.now())
      }
      return remaining
    }
    let delay=0
    if(k==='fold'&&to>0)delay=Math.max(drive('swivel',1),drive('extend',0))
    if((k==='swivel'&&to<1)||(k==='extend'&&to>0))delay=drive('fold',0)
    drive(k,to,delay)
    this.poseDirty=true
    this.invalidate()
  }
  aimRocker(j:Joint,world:T.Vector3){
    // A one-piece directional pad tips about its centre toward the touched edge.
    if(j.obj.userData.label!=='方向键'||!j.move.lengthSq())return
    const inward=j.move.clone().normalize().applyQuaternion(j.q.clone().invert())
    const hit=j.obj.worldToLocal(world.clone())
    j.axis.crossVectors(hit,inward)
    j.angle=Math.min(.062,j.axis.length()*8)
    if(j.axis.lengthSq())j.axis.normalize()
    else j.axis.copy(X)
  }
  press(j:Joint,hold=false){
    if(!this.available(j))return
    if(Object.hasOwn(adjustmentNames,j.action)){this.adjust(j.action as Adjustment,j.state.to?0:1);return}
    if(j.action==='screen'){this.lightScreen(!this.screenOn);return}
    if(j.action==='rgb'){this.lightKeys(!this.rgbOn);return}
    if(j.action==='stand'){this.openStand(this.stand?.state.to?0:this.item.category==='keyboards'?1:.77);return}
    if(j.action==='wheel'||j.action==='dial'){this.spin(j,1);return}
    if(j.action==='stick'){this.stick(j,.56,.63);j.holdUntil=performance.now()+210;return}
    aim(j.state,1,54)
    j.holdUntil=hold?Infinity:performance.now()+95
    if(j.action==='releaseL'||j.action==='releaseR'){
      const side=j.action==='releaseL'?'left':'right'
      if(this.section==='all'&&!this.docked)this.detach([side],!this.parts.get(side)?.state.to)
    }
    this.invalidate()
  }
  release(j:Joint){
    if(j.action==='stick'){this.stick(j,0,0,158);return}
    j.holdUntil=Math.max(performance.now(),j.state.at+75)
    this.invalidate()
  }
  stick(j:Joint,x:number,y:number,ms=38){
    const norm=Math.max(1,Math.hypot(x,y))
    aim(j.x,x/norm,ms);aim(j.y,y/norm,ms)
    j.holdUntil=0
    this.invalidate()
  }
  spin(j:Joint,delta:number){
    aim(j.state,j.state.to+delta,87)
    this.invalidate()
  }
  lightKeys(on:boolean){
    this.rgbOn=on
    for(const {mat,base,color} of this.rgb){
      mat.emissiveIntensity=on?base*this.rgbPower/100:0
      mat.color.copy(color)
      // Cutting power leaves pigment and unlit printed clear faces intact.
      const painted=/Crown • UV-printed|PC •|NERV \/ emergency|DRG • signed|Edge guide/.test(mat.name)
      if(!on&&!painted)mat.color.lerp(new T.Color(.028,.028,.032),.89)
    }
    this.invalidate()
  }
  lightScreen(on:boolean){
    this.screenOn=on
    for(const {mat,base,color,map,tex} of this.screens){
      mat.emissiveIntensity=on?base:0
      mat.color.copy(on?color:new T.Color('#080a0c'))
      mat.map=on?map:null;mat.emissiveMap=on?tex:null
      mat.needsUpdate=true
    }
    this.invalidate()
  }
  openStand(amount:number){
    if(!this.stand||this.docked)return
    aim(this.stand.state,T.MathUtils.clamp(amount,0,1),this.duration(265))
    this.poseDirty=true
    this.invalidate()
  }
  moveCover(out:boolean){
    if(!this.cover||this.section!=='dock')return
    aim(this.cover.state,out?1:0,this.duration(680))
    this.poseDirty=true
    this.invalidate()
  }
  show(section:Section){
    if(this.cover&&section!=='dock')this.cover.state=track()
    this.section=section
    for(const [name,node] of this.parts){
      node.node.visible=section==='all'?(name!=='dock'||this.withDock||this.docked||this.dock.value>0):section===name
    }
    this.applyPose()
    this.invalidate()
  }
  detach(sides:Section[],out:boolean){
    if(this.docked||this.busy)return
    const ms=this.duration(this.generation2?465:790)
    for(const name of sides){
      const node=this.parts.get(name)
      if(node)aim(node.state,out?1:0,ms)
    }
    this.transitionUntil=performance.now()+ms
    this.poseDirty=true
    this.invalidate()
  }
  insert(on:boolean){
    if(this.busy||!this.parts.has('dock')||on===this.docked&&this.dock.to===this.dock.value)return
    this.poseDirty=true
    this.withDock=true
    this.show('all')
    let delay=0
    if(on&&this.stand?.state.to){this.openStand(0);delay=this.duration(295)}
    if(on&&this.screenOn){this.snap=true;this.lightScreen(false)}
    if(!on&&this.snap){this.lightScreen(true);this.snap=false}
    const ms=this.duration(1050)
    aim(this.dock,on?1:0,ms,delay)
    this.transitionUntil=performance.now()+ms+delay
    this.invalidate()
  }
  reset(){
    this.transitionUntil=0
    this.show('all')
    this.insert(false)
    this.withDock=false
    this.poseDirty=true
    const wait=this.dock.value?this.duration(1070):0
    let time=0
    for(const [id,p] of this.parts){
      if(id==='dock'||id==='body'||p.state.to===0&&p.state.value===0)continue
      const ms=this.duration(this.generation2?465:790)
      aim(p.state,0,ms,wait);time=ms
    }
    this.transitionUntil=performance.now()+wait+time
    this.openStand(0)
    for(const k of ['fold','swivel','extend'] as Adjustment[])if(this.has(k))this.adjust(k,0)
    for(const j of this.joints.values()){
      if(j.action==='stick')this.stick(j,0,0,130)
      if(j.action==='wheel'||j.action==='dial')aim(j.state,0,this.duration(216))
    }
    this.invalidate()
  }
  private applyPose(){
    if(this.cover){
      const p=this.cover,t=p.state.value
      p.node.position.copy(p.pos)
      p.node.position.z-=.028*smooth(Math.min(1,t/.32))
      p.node.position.x+=(this.generation2?.235:.205)*smooth(Math.max(0,(t-.32)/.68))
    }
    const t=this.section==='all'?this.dock.value:0
    const toDock=smooth(T.MathUtils.clamp((t-.27)/.43,0,1))
    const height=this.lift*Math.min(smooth(Math.min(1,t/.27)),smooth(Math.min(1,(1-t)/.3)))
    // Raise the unit clear of the lip before moving the stand into alignment.
    // Shares the lateral travel between both groups so nothing jumps at insertion.
    for(const [name,p] of this.parts){
      const pos=p.node.position
      pos.copy(p.pos)
      if(this.section!=='all')continue
      if(name==='dock'){
        p.node.visible=this.withDock||t>0||this.docked
        // Park the loose dock to the right, clear of the stand and detached grips.
        const lateral=(this.generation2?.345:.308)*(1-smooth(Math.min(1,toDock*1.8)))
        pos.addScaledVector(this.dockVector,toDock*.63)
        pos.x+=lateral
        pos.y-=height*.4
        continue
      }
      const slide=p.state.value
      const side=(name==='left'?-1:name==='right'?1:0)
      const mounted=!side||slide===0
      if(mounted){pos.addScaledVector(this.dockVector,-toDock*.37);pos.y+=height*.6}
      if(!side)continue
      if(this.generation2)pos.x+=side*slide*this.sideTravel
      else{
        pos.y+=this.lift*Math.min(smooth(Math.min(1,slide/.42)),smooth(Math.min(1,(1-slide)/.31)))
        pos.x+=side*this.sideTravel*smooth(T.MathUtils.clamp((slide-.42)/.27,0,1))
      }
    }
  }
  tick(now:number){
    let active=tick(this.dock,now)
    if(this.cover)active=tick(this.cover.state,now)||active
    for(const p of this.parts.values())active=tick(p.state,now)||active
    this.applyPose()
    const trackBounds=active||!!(this.stand&&this.stand.state.value!==this.stand.state.to)||this.item.category==='headphones'&&Array.from(this.joints.values()).some(j=>j.state.value!==j.state.to)
    if(trackBounds||this.previousMotion)this.poseDirty=true
    this.previousMotion=trackBounds
    for(const j of this.joints.values()){
      if(j.holdUntil&&j.holdUntil!==Infinity){
        if(j.holdUntil<=now){
          j.holdUntil=0
          if(j.action==='stick')this.stick(j,0,0,140)
          else aim(j.state,0,116)
        }else active=true
      }
      active=tick(j.state,now)||active
      if(j.action==='stick'){
        active=tick(j.x,now)||active;active=tick(j.y,now)||active
        j.obj.quaternion.copy(j.q).multiply(tmp.setFromAxisAngle(Y,j.x.value*.285)).multiply(tmp.setFromAxisAngle(X,-j.y.value*.285))
      }else if(j.action!=='screen'&&j.action!=='rgb'){
        const scale=j.obj.userData.label==='方向键'?1-.7*j.angle/.062:1
        j.obj.position.copy(j.pos).addScaledVector(j.move,j.state.value*scale)
        if(j.angle||j.obj.userData.label==='方向键')j.obj.quaternion.copy(j.q).multiply(tmp.setFromAxisAngle(j.axis,j.state.value*j.angle))
      }
    }
    // Four hit regions share a single pivot; an opposite edge rises when pressed.
    if(this.rocker.length===4){
      let pressed=this.rocker[0]
      for(const j of this.rocker)if(j.state.value>pressed.state.value)pressed=j
      if(pressed.state.value>0){
        tmp.setFromAxisAngle(pressed.axis,pressed.state.value*pressed.angle)
        for(const j of this.rocker)j.obj.quaternion.copy(j.q).multiply(tmp)
      }
    }
    return active||this.busy

  }
  cleanup(){this.lightScreen(true)}
}
