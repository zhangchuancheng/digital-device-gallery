import * as T from 'three'
import type {Mechanism,Joint} from '../interactions/mechanics'
import type {ProductCamera} from './view'

type Events={
  show:()=>void
  frame:()=>void
  interrupt:()=>void
  refresh:()=>void
  hint:(msg:string,x:number,y:number)=>void
}
const names:Record<string,string>={extend:'伸缩头梁',swivel:'转动耳罩',fold:'折叠耳罩',press:'按下',stick:'拖动摇杆',wheel:'滚动滚轮',dial:'转动旋钮',screen:'开关屏幕',stand:'收放支架',releaseL:'释放左手柄',releaseR:'释放右手柄',rgb:'开关灯光'}
export function bindGestures(canvas:HTMLCanvasElement,camera:ProductCamera,rig:Mechanism,events:Events){
  const cancel=new AbortController(),signal=cancel.signal
  const ray=new T.Raycaster(),ndc=new T.Vector2()
  const pts=new Map<number,T.Vector2>()
  const down=new T.Vector2(),lastTap=new T.Vector2()
  let previousMove=0
  const velocity=new T.Vector2()
  let pendingTap=0
  let prevTime=-1000,drag=false,pan=false,multi=false
  let joint:Joint|undefined,held=false,holdId=0
  function point(e:MouseEvent){
    const box=canvas.getBoundingClientRect()
    return new T.Vector2(e.clientX-box.x,e.clientY-box.y)
  }
  function cast(pt:T.Vector2){
    ndc.set(pt.x/camera.width*2-1,1-pt.y/camera.height*2)
    ray.setFromCamera(ndc,camera.camera)
    const hits=ray.intersectObjects(rig.selectables,false)
    for(const h of hits){
      if(!rig.visible(h.object)||/^(AR glass|OLED • glass)$/.test((h.object as T.Mesh<T.BufferGeometry,T.Material>).material.name))continue
      const j=rig.jointAt(h.object)
      return {hit:h,joint:j&&rig.available(j)?j:undefined}
    }
  }
  function release(){
    clearTimeout(holdId)
    if(joint&&(held||joint.action==='stick'&&drag))rig.release(joint)
    joint=undefined;held=false
  }
  function stop(){
    release()
    pts.clear();multi=false;drag=false
    canvas.style.cursor=''
    events.hint('',0,0)
  }
  const touches=()=>{
    const [a,b]=pts.values()
    return {distance:a.distanceTo(b),mid:a.clone().lerp(b,.5)}
  }
  canvas.addEventListener('pointerdown',e=>{
    e.preventDefault()
    camera.brake()
    velocity.set(0,0)
    previousMove=performance.now()
    events.interrupt()
    const pt=point(e)
    pts.set(e.pointerId,pt)
    canvas.setPointerCapture(e.pointerId)
    events.hint('',0,0)
    if(pts.size>1){multi=true;release();return}
    down.copy(pt);drag=false
    pan=e.button===1||e.button===2||e.shiftKey
    const target=pan?undefined:cast(pt)
    joint=target?.joint
    if(joint&&joint.action==='press'){
      rig.aimRocker(joint,target!.hit.point)
      holdId=window.setTimeout(()=>{
        if(!drag&&joint){rig.press(joint,true);held=true;events.refresh()}
      },115)
    }
    canvas.style.cursor=pan?'move':'grabbing'
  },{signal})
  canvas.addEventListener('pointermove',e=>{
    const pt=point(e),p=pts.get(e.pointerId)
    if(!p){
      if(!pts.size&&e.pointerType==='mouse'){
        const j=cast(pt)?.joint
        canvas.style.cursor=j?'pointer':'grab'
        const label=j?.obj.userData.label
        events.hint(j?[label,names[j.action]].filter(Boolean).join(' · '):'',e.clientX,e.clientY)
      }
      return
    }
    if(pts.size>1){
      const before=touches()
      p.copy(pt)
      const after=touches()
      const delta=after.mid.clone().sub(before.mid)
      camera.pan(delta.x,delta.y)
      if(before.distance>4&&after.distance>4)camera.zoomAt(after.distance/before.distance,after.mid.x,after.mid.y)
      events.frame();return
    }
    if(pt.distanceTo(down)>(e.pointerType==='touch'?7:4))drag=true
    if(!drag)return
    const dx=pt.x-p.x,dy=pt.y-p.y
    p.copy(pt)
    clearTimeout(holdId)
    if(held){release()}
    if(pan)camera.pan(dx,dy)
    else if(joint?.action==='stick'){
      const toLocal=pt.clone().sub(down)
      const q=joint.obj.parent!.getWorldQuaternion(new T.Quaternion()).invert()
      const dir=new T.Vector3(toLocal.x,-toLocal.y,0).applyQuaternion(q)
      rig.stick(joint,dir.x/46,dir.y/46)
    }else if(joint?.action==='wheel'||joint?.action==='dial'){
      const distance=Math.abs(dy)>Math.abs(dx)?-dy:dx
      rig.spin(joint,distance/10)
    }else {
      const now=performance.now(),dt=Math.max(5,now-previousMove)
      velocity.lerp(new T.Vector2(dx/dt,dy/dt),.42)
      previousMove=now
      camera.orbit(dx,dy)
    }
    events.frame()
  },{signal})
  canvas.addEventListener('pointerup',e=>{
    pts.delete(e.pointerId)
    if(pts.size)return
    const pt=point(e),now=performance.now()
    if(drag&&!pan&&!multi&&now-previousMove<65)camera.coast(velocity.x,velocity.y)
    if(!drag&&!pan&&!multi){
      if(now-prevTime<305&&pt.distanceTo(lastTap)<11){
        clearTimeout(pendingTap)
        const h=cast(pt)
        if(h)camera.focusAt(h.hit.point)
        else camera.set('default')
        prevTime=-1000
      }else{
        if(joint&&!held){
          const selected=joint
          if(['screen','stand','rgb','releaseL','releaseR','extend','swivel','fold'].includes(selected.action)){
            // Delay state-changing clicks just long enough to recognise a double tap.
            clearTimeout(pendingTap)
            pendingTap=window.setTimeout(()=>{rig.press(selected);events.refresh()},305)
          }else rig.press(selected)
        }
        if(!joint&&!cast(pt))events.show()
        prevTime=now;lastTap.copy(pt)
      }
      events.refresh()
    }
    stop();events.frame()
  },{signal})
  canvas.addEventListener('pointercancel',stop,{signal})
  canvas.addEventListener('pointerleave',()=>events.hint('',0,0),{signal})
  canvas.addEventListener('contextmenu',e=>e.preventDefault(),{signal})
  window.addEventListener('blur',stop,{signal})
  canvas.addEventListener('wheel',e=>{
    e.preventDefault();camera.brake();events.interrupt();events.hint('',0,0)
    const p=point(e)
    const j=cast(p)?.joint
    const change=T.MathUtils.clamp(e.deltaY*(e.deltaMode===1?17:1),-270,270)
    if((j?.action==='wheel'||j?.action==='dial')&&!e.shiftKey&&!e.ctrlKey)rig.spin(j,-change/82)
    else camera.zoomAt(Math.exp(-change*(e.ctrlKey?.009:.00162)),p.x,p.y)
    events.frame()
  },{passive:false,signal})
  return ()=>{clearTimeout(pendingTap);stop();cancel.abort()}
}
