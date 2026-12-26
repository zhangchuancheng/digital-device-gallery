"""Observe true motion in the browser, with additional end-state checks."""
from interact import angle,open_item,coord
from browser import checks,session,snap,wait
from sheets import page
import json
def record(p,key):
    out=checks/(key+'-motion')
    out.mkdir(exist_ok=True)
    def capture(name):snap(p,out.name+'/'+name)
    def click(key):p.locator('[data-'+key+']').click()
    def settled(ms=4000):
        p.wait_for_function('!v.rig.busy&&v.canvas.dataset.motion==="still"',timeout=ms)
        wait(p)
    def setstand(a):
        p.locator('[data-range=stand]').evaluate("""(el,a)=>{el.value=a;el.dispatchEvent(new Event('input',{bubbles:true}))}""",str(a))
        p.wait_for_timeout(360)
    open_item(p,key)
    v=p.evaluate
    is2=key.startswith('switch2')
    angle(p,'back')
    capture('01-back')
    x,y,_=coord(p,'releaseL')
    p.mouse.click(x,y);p.wait_for_timeout(330);settled()
    assert v("v.rig.parts.get('left').state.value===1"),'release'
    click('do=parts');click('op=assemble');settled()
    v("""()=>{window.observe=[];window.sampling=true;function sample(){
        if(!sampling)return;
        const rig=v.rig,group=k=>rig.parts.get(k),d=group('left'),r=group('right')
        const offset=k=>group(k).node.position.clone().sub(group(k).pos).toArray().map(x=>+(x*1000).toFixed(2))
        const ext=[0,0],co=v.view.pivot.position.clone()
        const pts=v.view.surface;for(let i=0;i<pts.length;i+=51){
          co.fromArray(pts,i).applyMatrix4(v.view.pivot.matrixWorld).project(v.view.camera)
          ext[0]=Math.max(ext[0],Math.abs(co.x));ext[1]=Math.max(ext[1],Math.abs(co.y))
        }
        observe.push({t:performance.now(),left:offset('left'),right:offset('right'),dock:offset('dock'),body:offset('body'),ext})
        requestAnimationFrame(sample)
    }sample()}""")
    click('op=both')
    p.wait_for_timeout(142 if is2 else 300);capture('02-release')
    settled()
    assert v("v.rig.parts.get('right').state.value===1")
    capture('03-apart')
    click('op=kit');wait(p)
    capture('04-kit')
    click('op=kit')
    click('piece=body');angle(p,'back')
    setstand(85)
    assert v("v.rig.stand.state.value>.4")
    v('v.view.orbit(-106,-28);v.draw()')
    capture('05-stand')
    click('piece=all')
    click('op=dock')
    p.wait_for_timeout(740)
    capture('06-inserting')
    settled()
    assert v("v.rig.dock.value===1&&!v.rig.screenOn&&v.rig.stand.state.value===0")
    capture('07-docked')
    click('op=dock');settled()
    assert v('v.rig.dock.value===0&&v.rig.screenOn')
    click('op=assemble');settled()
    assert v("v.rig.parts.get('left').state.value===0&&!v.rig.parts.get('dock').node.visible")
    capture('08-default')
    click('op=dock');settled()
    angle(p,'front');capture('09-attached-in-dock')
    click('op=assemble');settled()
    assert v('!v.rig.docked&&!v.rig.dock.value&&!v.rig.withDock&&v.rig.screenOn')
    click('piece=dock')
    click('op=cover');p.wait_for_timeout(800);settled()
    assert v('v.rig.cover.state.value===1')
    capture('10-rear-cover')
    click('op=cover');p.wait_for_timeout(820);settled()
    assert v('v.rig.cover.state.value===0')
    click('do=dismiss')
    data=v("window.sampling=false;window.observe")
    assert len(data)>10
    height=max(a['left'][1]-a['body'][1] for a in data if not any(a['body']))
    assert height>=110 if not is2 else height<.1,(height,key)
    assert max(a['body'][1]-a['dock'][1] for a in data)>105
    bounds=[max(a['ext'][i] for a in data) for i in (0,1)]
    (out/'motion.json').write_text(json.dumps(data),encoding='utf8')
    print(key,'samples',len(data),'rail lift mm',height,'projected bounds',bounds,flush=True)
    assert max(bounds)<1.02
    return out
if __name__=='__main__':
    with session((1380,864),reduced=False) as (p,errors):
        folders=[record(p,key) for key in ['switch-oled-totk','switch2-zelda40']]
        for out in folders:
            page(p,'views-'+out.name,[(f.stem,f) for f in sorted(out.glob('*.png'))],3,394,247)
