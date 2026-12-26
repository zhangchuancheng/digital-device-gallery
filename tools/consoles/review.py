"""Offline review of a fresh GLB before regenerating the catalog.
Uses the built gallery and intercepts only this console's local payload.
Run from project root with the test interpreter. No catalog or cards are written."""
from pathlib import Path
import gzip,sys,hashlib,json,base64
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'tests'))
from browser import session,wait
out=root/'.checks'/'consoles'
out.mkdir(parents=True,exist_ok=True)

def review(ident):
    model=(root/'collections'/'consoles'/ident/'model'/'display.glb').read_bytes()
    code=hashlib.sha256(model).hexdigest()[:16]
    envelope='window.galleryDeliver("'+ident+'","'+base64.b64encode(gzip.compress(model,compresslevel=3)).decode('ascii')+'");'
    with session((1136,695)) as (p,errors):
        checkfile=out/(ident+'-payload.js')
        checkfile.write_text(envelope,encoding='utf8')
        p.evaluate("""([id,src])=>{
            const append=document.head.append.bind(document.head)
            document.head.append=(...nodes)=>{
                for(const item of nodes)if(item.src&&item.src.split('?')[0].endsWith('/'+id+'.js'))item.src=src
                return append(...nodes)
            }
        }""",[ident,checkfile.as_uri()])
        p.evaluate('([id,hash])=>{galleryIndex.catalog.find(i=>i.id===id).hash=hash}',[ident,code])
        p.evaluate('id=>workbench.open(id)',ident)
        p.evaluate("window.v=workbench.inspector.viewer;window.m=v.rig;document.querySelector('.viewer-hud').hidden=true")
        wait(p)
        meta=p.evaluate("""()=>({...v.metrics(), actions:Array.from(m.joints.values()).map(j=>j.action),
          screen:m.screens.length,parts:[...m.parts.keys()], gl:v.r.getContext().getParameter(v.r.getContext().RENDERER)})""")
        meta['hash']=code
        meta['id']=ident
        print(meta,flush=True)
        shots=[]
        def shot(name,action=''):
            if action:p.evaluate(action)
            wait(p)
            path=out/(ident+'-web-'+name+'.png')
            p.screenshot(path=path)
            shots.append(path)
        shot('default')
        for dir in ['front','back','top','bottom','left','right','iso']:
            shot(dir,"v.go('"+dir+"',true)")
        shot('day',"v.go('default',true);v.env.choose(1)")
        shot('off',"m.lightScreen(false)")
        assert p.evaluate('m.screens.length===1 && m.screens[0].mat.map===null')
        p.evaluate("m.lightScreen(true)")
        for i in [2,3,0]:
            shot('env'+str(i),"v.env.choose("+str(i)+")")
        p.evaluate('''window.stick=[...m.joints.values()].find(j=>j.action==='stick'); window.btn=[...m.joints.values()].find(j=>j.action==='press'&&j.obj.userData.label==='A'); m.stick(stick,.98,0); m.press(btn,true);m.tick(performance.now()+600)''')
        assert p.evaluate('btn.state.value===1 && Math.abs(stick.obj.quaternion.y)>.1')
        p.evaluate('m.release(stick);m.release(btn);m.tick(performance.now()+650);m.tick(performance.now()+2000)')
        shot('macro',"v.go('default',true);v.view.pose.zoom=7.0;v.view.pose.focus.copy(v.view.pivot.worldToLocal(stick.obj.getWorldPosition(v.view.pivot.position.clone())));v.draw()")
        shot('edge',"v.go('default',true);v.view.orbit(-68,31);m.lightScreen(false);v.draw()")
        p.evaluate("m.lightScreen(true);v.go('default',true)")
        if meta['parts']:
            shot('removed',"m.detach(['left','right'],true);v.go('front',true)")
            shot('support',"v.select('body');m.openStand(.55);v.go('iso',true)")
            shot('stand',"v.view.pose.q.setFromAxisAngle(v.view.pivot.position.clone().set(0,1,0),2.52);v.draw()")
            shot('standback',"v.go('back',true)")
            shot('rail',"v.select('left');v.go('right',true)")
            shot('joy',"v.go('default',true)")
            shot('rightjoy',"v.select('right');v.go('default',true)")
            shot('dock',"v.select('dock');v.go('default',true)")
            shot('dockback',"v.go('back',true)")
            p.evaluate("window.cover=m.parts.get('dock').node.children.find(o=>o.userData.cover);cover.visible=false;v.draw()")
            shot('bay')
            shot('bayangle',"v.view.orbit(143,14);v.draw()")
            shot('ports',"v.view.pose.focus.set(m.item.id==='switch2-zelda40'?-.002:-.022,-.032,-.127);v.view.pose.zoom=1.88;v.draw()")
            p.evaluate("cover.visible=true;v.draw()")
            shot('dockfloor',"v.go('bottom',true)")
            shot('docktop',"v.go('top',true)")
            shot('dockside',"v.go('left',true)")
            p.evaluate("m.reset();m.tick(performance.now()+2000);v.select('all');m.insert(true);m.tick(performance.now()+5000);v.select('all')")
            assert p.evaluate('m.docked && !m.screenOn && m.stand.state.value===0')
            shot('inserted',"v.go('front',true)")
            shot('inserted-back',"v.go('back',true)")
            p.evaluate('m.reset();m.tick(performance.now()+3000)')
            assert p.evaluate('!m.docked && m.screenOn')
        assert not errors,errors
        (out/(ident+'-web.json')).write_text(json.dumps(meta,indent=2))
        page=p.context.new_page()
        doc=out/(ident+'-web.html')
        doc.write_text('<!doctype html><style>body{display:grid;grid-template-columns:repeat(3,447px);background:#353535;gap:3px;font:13px Consolas;color:white;margin:0}img{display:block;width:447px;height:274px;object-fit:contain;background:#222}</style>'+''.join('<div><img src="'+f.as_uri()+'">'+f.stem[len(ident)+5:]+' </div>' for f in shots))
        page.set_viewport_size({'width':1350,'height':700})
        page.goto(doc.as_uri(),wait_until='load')
        page.screenshot(path=out/(ident+'-web.png'),full_page=True)
        page.close()
for name in sys.argv[1:] or ['switch-oled-totk','switch2-zelda40','lite-hyrule','lite-turquoise']:
    review(name)
