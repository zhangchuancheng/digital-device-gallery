"""Full yaw and pitch in the offline viewer. Check projections, focus and real draws."""
from browser import checks,session,wait,snap
from interact import open_item,angle
import sys,json

def check(p,key):
    open_item(p,key)
    p.evaluate("document.querySelector('.viewer-hud').hidden=true")
    angle(p,'front')
    report=p.evaluate("""async()=>{
      const view=v.view,initial=view.pose.q.clone(),pixel=Math.max(290,Math.min(view.width,view.height))/(1.47*6)
      const next=()=>new Promise(r=>requestAnimationFrame(r)), point=view.pivot.position.clone()
      const out={glb:v.rig.item.hash,xy:0,z:0,samples:0,turns:[],frames:0}
      const measure=(focus=false)=>{
        const pts=view.surface
        for(let i=0;i<pts.length;i+=21){
          point.fromArray(pts,i).applyMatrix4(view.pivot.matrixWorld).project(view.camera)
          if(!Number.isFinite(point.x+point.y+point.z))throw Error('bad projected vertex')
          if(!focus)out.xy=Math.max(out.xy,Math.abs(point.x),Math.abs(point.y))
          out.z=Math.max(out.z,Math.abs(point.z))
          out.samples++
        }
      }
      const start=v.r.info.render.frame
      for(const [dx,dy] of [[pixel,0],[0,pixel]]){
        for(let step=0;step<12;step++){
          view.orbit(dx,dy);v.draw();await next();measure()
          if(step===5||step===11)out.turns.push(initial.angleTo(view.pose.q))
        }
      }
      out.frames=v.r.info.render.frame-start
      v.go('default',true);await next()
      const category=v.rig.item.category
      const feature=({keyboards:'press',mice:'wheel',controllers:'stick',consoles:'stick',headphones:'swivel'})[category]
      const joints=[...v.rig.joints.values()].filter(j=>j.action===feature && v.rig.visible(j.obj))
      const j=category==='keyboards'?joints.find(j=>/^(Space|空格)/i.test(j.obj.userData.label))||joints[Math.floor(joints.length*.5)]:joints.at(-1)
      const location=point.clone()
      if(j){
        j.obj.getWorldPosition(location)
        out.focus=j.obj.name
      }else{
        location.fromArray(view.surface,0).applyMatrix4(view.pivot.matrixWorld);out.focus='surface'
      }
      const target=view.pivot.worldToLocal(location.clone())
      view.focusAt(location);v.draw();await next()
      out.focusError=target.distanceTo(view.pose.focus)
      measure(true)
      view.zoomAt(6);v.draw();await next();measure(true)
      out.zoom=view.pose.zoom
      return out
    }""")
    assert report['frames']>=24,report
    assert report['xy']<=1.01 and report['z']<1 and report['zoom']>=16 and report['focusError']<1e-6,report
    for i,val in enumerate(report['turns']):assert abs(val-(0 if i%2 else 3.14159))<.001,report
    p.evaluate('v.view.zoomAt(1/6);v.draw()')
    snap(p,key+'/macro')
    angle(p,'default')
    assert p.evaluate('v.view.pose.zoom===1')
    return report
if __name__=='__main__':
    path=checks/'orbit.json'
    rows=json.loads(path.read_text(encoding='utf8')) if path.exists() else {}
    with session((1320,822)) as (p,errors):
        keys=p.evaluate('galleryIndex.catalog.filter(o=>o.hash).map(o=>[o.id,o.hash])')
        for key,h in keys:
            if len(sys.argv)>1 and key not in sys.argv[1:]:continue
            if len(sys.argv)==1 and rows.get(key,{}).get('glb')==h:continue
            r=check(p,key)
            rows[key]=r
            path.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
            print(key,r['frames'],r['samples'],round(r['xy'],3),round(r['z'],3),r['focus'],flush=True)
            assert not errors,errors
