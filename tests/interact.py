"""Exercise interaction through real pointer input, with GLB joint telemetry for verification."""
from browser import session,snap,wait,checks
import json,sys,time
def angle(p,name):
    p.evaluate('(a)=>v.go(a,true)',name)
    wait(p)
def open_item(p,key):
    p.evaluate('id=>workbench.open(id)',key)
    p.evaluate('window.v=workbench.inspector.viewer;void 0')
    wait(p)
def coord(p,action,label=''):
    # Project the largest visible piece(s) of each joint, hit-test via the real
    # canvas handler. A DOM click on a button outside the mesh wouldn't prove picking.
    poses=p.evaluate("""([kind,label])=>{
      const points=[],view=v.view,rig=v.rig;
      for(const j of rig.joints.values()){
        if(j.action!==kind||!rig.available(j)||label&&j.obj.userData.label!==label)continue
        const labelText=j.obj.userData.label||'', r=v.canvas.getBoundingClientRect()
        for(const node of rig.selectables){
          if(rig.jointAt(node)!==j)continue
          const box=node.geometry.boundingBox
          if(!box)continue
          const size=box.getSize(view.pivot.position.clone()).length()
          for(const frac of [[.50,.50,.50],[.36,.50,.44],[.66,.5,.5],[.50,.50,.27]]){
            const c=box.min.clone().lerpVectors(box.min,box.max,.5)
            for(let i=0;i<3;i++)c.setComponent(i,box.min.getComponent(i)+(box.max.getComponent(i)-box.min.getComponent(i))*frac[i])
            const a=c.applyMatrix4(node.matrixWorld).project(view.camera)
            const x=Math.round((1+a.x)*r.width*.5),y=Math.round((1-a.y)*r.height*.5)
            if(x<1||y<1||x>=r.width||y>=r.height)continue
            points.push({x,y,label:labelText,size,dist:(x-r.width/2)**2+(y-r.height/2)**2})
          }
        }
      }
      return points.sort((a,b)=>label?b.size-a.size:a.dist-b.dist).slice(0,200)
    }""",[action,label])
    visited=set()
    for candidate in poses:
        x,y=candidate['x'],candidate['y']
        if (x,y) in visited:continue
        visited.add((x,y))
        p.mouse.move(x,y)
        hint=p.evaluate("()=>{const t=document.querySelector('.tip');return t.hidden?'':t.textContent}")
        if hint and hint.split(' · ')[0]==candidate['label']:
            key=p.evaluate("""([kind,label])=>{
                window.j=[...v.rig.joints.values()].find(j=>j.action===kind&&j.obj.userData.label===label)
                return j.obj.name
            }""",[action,candidate['label']])
            return x,y,key
        if len(visited)>34:break
    raise AssertionError(f"{action} {label} not found through pointer. {len(poses)} tests, tip "+p.locator('.tip').inner_text())
def press(p,label='',action='press'):
    x,y,token=coord(p,action,label)
    p.mouse.down()
    p.wait_for_timeout(231)
    values=p.evaluate('()=>[j.state.value,j.obj.position.distanceTo(j.pos),j.obj.quaternion.angleTo(j.q)]')
    p.mouse.up()
    assert values[0]>.8 and max(values[1:])>1e-6,(label,token,'no motion',values)
    p.wait_for_timeout(170)
    assert p.evaluate('j.state.value')<.04,(token,'return')
    return token
def spin(p,kind):
    x,y,token=coord(p,kind)
    old=p.evaluate('j.state.to')
    p.mouse.down();p.mouse.move(x,y-28,steps=4);p.mouse.up()
    p.wait_for_timeout(128)
    assert p.evaluate('j.state.value')!=old and p.evaluate("j.obj.quaternion.angleTo(j.q)")>.01,token
    old=p.evaluate('j.state.to')
    p.mouse.move(x,y)
    p.mouse.wheel(0,100);p.wait_for_timeout(125)
    assert p.evaluate('j.state.value')!=old and p.evaluate('v.view.pose.zoom')==1,token
    return token
def screen(p):
    x,y,token=coord(p,'screen')
    p.mouse.click(x,y)
    p.wait_for_timeout(362)
    assert p.evaluate("!v.rig.screenOn&&v.rig.screens.every(s=>s.mat.emissiveIntensity===0)"),token
    p.mouse.click(x,y);p.wait_for_timeout(360)
    assert p.evaluate('v.rig.screenOn'),token
    return token
def stick(p,side='L'):
    x,y,token=coord(p,'stick',side)
    p.mouse.down();p.mouse.move(x+77,y-55,steps=5)
    p.wait_for_function('j.x.value===j.x.to && j.y.value===j.y.to',timeout=1000)
    angle=p.evaluate('j.obj.quaternion.angleTo(j.q)')
    assert .28<angle<.29,(token,x,y,'tilt',angle,p.evaluate("[j.x.value,j.y.value,j.action,j.obj.userData.label]"))
    p.mouse.up();p.wait_for_timeout(220)
    angle=p.evaluate('j.obj.quaternion.angleTo(j.q)')
    assert angle<.001,(token,x,y,'spring',angle)
    return token
def check(p,key,category):
    open_item(p,key)
    c={'id':key,'glb':p.evaluate('v.rig.item.hash')}
    angle(p,'top' if category in ('keyboards','mice') else 'front')
    if category=='keyboards':
        c['key']=press(p,'G') if p.evaluate("[...v.rig.joints.values()].some(j=>j.obj.userData.label==='G')") else press(p)
        if p.evaluate("v.rig.has('dial')"):c['dial']=spin(p,'dial')
        if p.evaluate("v.rig.has('wheel')"):c['wheel']=spin(p,'wheel')
        if p.evaluate("v.rig.screens.length"):c['screen']=screen(p)
        p.locator('[data-do=parts]').click()
        if p.evaluate("v.rig.rgb.length"):
            p.locator('[data-op=rgb]').click()
            assert p.evaluate('v.rig.rgb.every(s=>s.mat.emissiveIntensity===0)&&!v.rig.rgbOn')
            p.locator('[data-op=rgb]').click()
            assert p.evaluate('v.rig.rgbOn')
            c['rgb']=p.evaluate('v.rig.rgb.length')
        if p.evaluate('!!v.rig.stand'):
            p.locator('[data-op=feet]').click()
            wait(p)
            assert p.evaluate('v.rig.stand.state.value===1')
            p.locator('[data-op=feet]').click()
            c['feet']=True
        p.locator('[data-do=dismiss]').click()
    elif category=='mice':
        c['buttons']=[press(p,label) for label in ('左键','右键')]
        c['wheel']=spin(p,'wheel')
        angle(p,'left')
        c['sides']=[press(p,label) for label in ('侧键 4','侧键 5')]
    elif category=='controllers':
        labels=p.evaluate("[...v.rig.joints.values()].filter(j=>j.action==='press').map(j=>j.obj.userData.label)")
        def match(names):
            label=next((s for s in names if s in labels),None)
            assert label,(key,names,labels)
            return label
        c['main']=press(p,match(['Cross','A','×','叉','B','X']))
        c['direction']=press(p,match(['Down','↓','下','D-pad Down','D-Pad Down','D-Pad ↓','十字键 下','十字键 Down','D-pad ↓','十字下','方向下','方向键']))
        stick_labels=p.evaluate("[...v.rig.joints.values()].filter(j=>j.action==='stick').map(j=>j.obj.userData.label)")
        c['sticks']=[stick(p,s) for s in (('左摇杆','右摇杆') if '左摇杆' in stick_labels else ('L','R'))]
        assert len(set(c['sticks']))==2
        angle(p,'top')
        c['shoulder']=press(p,match(['L1','LB','L']))
        c['trigger']=press(p,match(['R2','RT','ZR']))
        if p.evaluate("v.rig.rgb.length"):
            p.locator('[data-do=parts]').click();p.locator('[data-op=rgb]').click()
            assert p.evaluate('!v.rig.rgbOn')
            p.locator('[data-op=rgb]').click();p.locator('[data-do=dismiss]').click()
            c['lights']=True
        if p.evaluate("v.rig.screens.length"):
            angle(p,'front')
            p.locator('[data-do=parts]').click();p.locator('[data-op=display]').click()
            assert p.evaluate('!v.rig.screenOn')
            p.locator('[data-op=display]').click();p.locator('[data-do=dismiss]').click()
            c['display']=True
    elif category=='headphones':
        p.locator('[data-do=parts]').click()
        for op in ['extend','swivel','fold']:
            supported=p.evaluate('k=>v.rig.has(k)',op)
            assert bool(p.locator('[data-range='+op+']').count())==supported
            if not supported:continue
            p.locator('[data-range='+op+']').press('End');wait(p)
            assert p.evaluate("""k=>[...v.rig.joints.values()].filter(j=>j.action===k).every(j=>j.obj.position.distanceTo(j.pos)>.00001||j.obj.quaternion.angleTo(j.q)>.02)""",op),op
            c[op]=True
            p.locator('[data-op=wearReset]').click();wait(p)
            assert p.evaluate('k=>v.rig.readAdjustment(k)===0',op)
        p.locator('[data-do=dismiss]').click()
        assert c.get('extend') and c.get('swivel')
        labels=p.evaluate("[...v.rig.joints.values()].filter(j=>j.action==='press').map(j=>j.obj.userData.label)")
        assert 'Power' in labels
        c['buttons']=[]
        for label in labels:
            failure=None
            for view in ('bottom','front','back','right','left'):
                angle(p,view)
                try:
                    token=press(p,label)
                    c['buttons'].append([token,view])
                    break
                except AssertionError as e:
                    if 'not found through pointer' not in str(e):raise
                    failure=e
            else:raise failure
    else:
        c['button']=press(p,'A');c['stick']=stick(p);c['screen']=screen(p)
        angle(p,'top')
        c['shoulder']=press(p,'L')
        p.locator('[data-do=parts]').click()
        if key.startswith('lite'):
            assert not p.locator('[data-op=dock],[data-piece],[data-range=stand]').count()
        else:
            assert p.locator('[data-op=dock]').count()
        p.locator('[data-do=dismiss]').click()
    return c
if __name__=='__main__':
    with session((1360,836)) as (p,errors):
        ids=p.evaluate('Object.fromEntries(galleryIndex.catalog.filter(x=>x.hash).map(x=>[x.id,x.category]))')
        summary={}
        p.set_default_timeout(3500)
        for key in sys.argv[1:] or ids:
            try:
                summary[key]=check(p,key,ids[key])
                print(key,summary[key],flush=True)
            except Exception as exc:
                summary[key]={'error':str(exc)[:300]}
                print('FAIL',key,str(exc)[:300],flush=True);snap(p,'fail-'+key)
        out=checks/'pointer.json'
        previous=json.loads(out.read_text(encoding='utf8')) if out.exists() else {}
        out.write_text(json.dumps({**previous,**summary},ensure_ascii=False,indent=2),encoding='utf8')
        assert not any('error' in val for val in summary.values()),'pointer check'
