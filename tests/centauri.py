"""Offline pointer tests and same-scale evidence for a single CENTAURI release."""
import sys,json,math,argparse
from pathlib import Path
from browser import session,entry,root,wait
from interact import open_item,angle,screen,spin
from study import launch,enlarged,output,sha,archive

sample='made68-eva01'
cases={
    'centauri60-asuka':('奇点 60  /  明日香',66,[
        (-70,20,-35.2),(-55,8,41.8),(111.92,13,4.2)]),
    'centauri80-mari':('奇点 80  /  真希波·真理',79,[
        (-70,17,-24.6),(-56,5,51.5),(102,13,13.5)]),
    'centauri80-rei':('奇点 80  /  绫波丽',79,[
        (-70,17,-24.6),(-56,5,51.5),(102,13,13.5)]),
}
standard=[(-70,18,-32.2),(-50,10.6,43),(108,14,5.3)]

def pointer(p,key,dest):
    angle(p,'top')
    assert p.evaluate("!navigator.onLine&&location.protocol==='file:'")
    buttons=p.evaluate(r"""()=> {
       const r=v.canvas.getBoundingClientRect()
       window.targets=[...v.rig.joints.values()].filter(j=>j.action==='press')
       return targets.map((j,i)=>{
          const p=j.obj.getWorldPosition(v.view.pivot.position.clone()).project(v.view.camera)
          const x=Math.round(r.left+r.width*(1+p.x)/2),y=Math.round(r.top+r.height*(1-p.y)/2)
          return {id:j.obj.name,label:j.obj.userData.label,index:i,x,y,onCanvas:document.elementFromPoint(x,y)===v.canvas}
       })
    }""")
    assert len(buttons)==cases[key][1]+1,(key,len(buttons))
    for a in buttons:
        assert a['onCanvas'],a
        p.mouse.move(a['x'],a['y'])
        a['tip']=p.evaluate("""()=>{const t=document.querySelector('.tip');return t.hidden?'':t.textContent.split(' · ')[0]}""")
        assert a['tip']==a['label'],a
        p.evaluate('i=>{window.j=targets[i]}',a['index'])
        p.mouse.down()
        try:
            p.wait_for_function('j.state.value===1',timeout=2200)
            move=p.evaluate("""()=>({
                mm:j.obj.position.distanceTo(j.pos)*1000,
                other:targets.filter(v=>v!==j&&v.obj.position.distanceTo(v.pos)>.000001).map(v=>v.obj.name)
            })""")
            assert not move['other'],(a,move)
            a['mm']=round(move['mm'],4)
            assert abs(a['mm']-(1.24 if a['label']=='功能键' else 3.47))<.005,a
        finally:p.mouse.up()
        p.wait_for_function('j.state.value===0',timeout=2200)
        a['return']=p.evaluate('j.obj.position.distanceTo(j.pos)<.000001')
        assert a['return'],a
        if a['index']%20==19:print('Pointer',a['index']+1,'/',len(buttons),flush=True)
    log={'hash':p.evaluate('v.rig.item.hash'),'site':sha(root/'runtime'/'gallery.js'),'buttons':buttons,'dial':spin(p,'dial')}
    if p.evaluate("v.rig.screens.length"):
        log['oled']=screen(p)
    p.mouse.move(2,2)
    p.locator('[data-do=parts]').click()
    for power in (False,True):
        p.locator('[data-op=rgb]').click()
        wait(p)
        assert p.evaluate('on=>v.rig.rgbOn===on && v.rig.rgb.every(m=>on?m.mat.emissiveIntensity>0:m.mat.emissiveIntensity===0)',power)
    p.locator('[data-do=dismiss]').click()
    assert p.evaluate('v.r.getContext().getError()===0')
    (dest/'pointer.json').write_text(json.dumps(log,indent=1,ensure_ascii=False),'utf8')
    print('Verified',key,len(buttons),'presses, dial, LEDs, screen',bool(log.get('oled')),flush=True)

def camera(p,point,mm,angle=79):
    p.evaluate("""({point,mm,a})=>{
        document.querySelector('.viewer-hud').hidden=true
        const view=v.view
        v.go('front',true)
        const r=view.pivot.rotation.clone().set(a*Math.PI/180,0,0,'ZXY')
        view.pose.q.setFromEuler(r)
        view.pose.focus.fromArray(point.map(n=>n/1000))
        view.distance=1;view.camera.position.z=1
        view.resize(innerWidth,innerHeight)
        view.update(performance.now(),0)
        view.pose.zoom=1000*view.span/mm
        v.draw()
    }""",{'point':point,'mm':mm,'a':angle})
    wait(p)
    assert p.evaluate('value=>Math.abs(1000*v.view.span/v.view.pose.zoom-value)<.001',mm)

def photos(p,key,dest):
    results={'key':key,'site':sha(root/'runtime'/'gallery.js')}
    for kind in ('old','new','control'):
        target=sample if kind=='control' else key
        p.set_viewport_size(dict(width=936,height=544))
        launch(p,kind=='old')
        open_item(p,target)
        results[kind]=p.evaluate('v.rig.item.hash')
        assert p.evaluate("v.rig.rgbOn")
        for on in ((True,False) if kind=='new' else (True,)):
            name=kind if on else 'dark'
            p.evaluate("on=>{v.rig.lightKeys(on);v.draw()}",on)
            points=standard if kind=='control' else cases[key][-1]
            for i,point in enumerate(points):
                camera(p,point,[37,43,42][i])
                p.screenshot(path=dest/(name+'-'+str(i)+'.png'))
            if kind=='new':
                p.set_viewport_size(dict(width=1280,height=720))
                angle(p,'top')
                enlarged(p,dest/('on.png' if on else 'off.png'))
                if not on and p.evaluate('v.rig.screens.length'):
                    p.evaluate('v.rig.lightScreen(false)')
                    camera(p,(145,8,-7),64,75)
                    enlarged(p,dest/'standby.png')
                    p.evaluate('v.rig.lightScreen(true)')
                p.set_viewport_size(dict(width=936,height=544))
        assert p.evaluate('!v.r.getContext().isContextLost()')
    assert results['old']!=results['new']
    # Corresponding rows have the same vertical span at 1 m and the same tilt.
    names=['old','dark','new','control']
    headers=['精修前 · 亮灯','精修后 · 关灯','精修后 · 亮灯','初号机样板 · 亮灯']
    html='<section>'+''.join('<h2>'+s+'</h2>' for s in headers)
    for i in range(3):
        for tag in names:
            html+='<img src="'+(dest/(tag+'-'+str(i)+'.png')).as_uri()+'">'
    html+='</section>'
    chart=dest/'inspection.html'
    chart.write_text("""<!doctype html><meta charset="utf-8"><style>
        *{margin:0;box-sizing:border-box}body{background:#14171b;color:#f1f3fa;padding:22px 26px 25px;
        font:17px 'Segoe UI','Microsoft YaHei',sans-serif}
        h1{font-size:24px;font-weight:600;letter-spacing:.035em}h2{font-size:16px;color:#bac5cc;margin:14px 0 2px;font-weight:500}
        section{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:9px}
        img{width:100%;display:block;border-radius:5px}
        p{margin-top:15px;color:#aebac8;font-size:14px;letter-spacing:.02em}
        </style><h1>"""+cases[key][0]+"""　·　同倍率细节</h1>"""+html+"""
        <p>数字行　/　联名空格　/　回车附近　　每行使用相同的视场与倾角，取自离线 Three.js 画面。</p>""",encoding='utf8')
    p.set_viewport_size(dict(width=1780,height=500))
    p.goto(chart.as_uri())
    assert p.evaluate('document.images.length===12&&Array.from(document.images).every(i=>i.naturalWidth===936)')
    file=output/(key+'-局部.png')
    p.screenshot(path=file,full_page=True)
    results['sheet']=sha(file)
    for stem in ('on','off','standby'):
        f=dest/(stem+'.png')
        if f.exists():results[stem]=sha(f)
    assert results['on']!=results['off']
    (dest/'photos.json').write_text(json.dumps(results,indent=1),'utf8')
    print('Saved same-scale board',key,results['new'],flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('key',choices=list(cases))
    parser.add_argument('--pictures',action='store_true')
    parser.add_argument('--pointer',action='store_true')
    opt=parser.parse_args()
    dest=archive/opt.key/'caps'
    dest.mkdir(exist_ok=True,parents=True)
    with session((1650,900),gallery=False) as (p,errors):
        if not opt.pictures:
            launch(p,False)
            open_item(p,opt.key)
            pointer(p,opt.key,dest)
        if not opt.pointer:photos(p,opt.key,dest)
