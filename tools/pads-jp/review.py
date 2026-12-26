"""Offline review of a fresh GLB before regenerating the catalog.
Uses the built gallery and intercepts only this controller's local payload.
Run from project root with the test interpreter. No catalog or cards are written."""
from pathlib import Path
import gzip,sys,hashlib,json,base64
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'tests'))
from browser import session,wait
out=root/'.checks'/'pads-jp'
out.mkdir(parents=True,exist_ok=True)

def review(ident):
    model=(root/'collections'/'controllers'/ident/'model'/'display.glb').read_bytes()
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
        p.evaluate('([id,hash])=>{let c=galleryIndex.catalog;if(!c.find(i=>i.id===id))c.push({...c[0],id,category:"controllers",hash});c.find(i=>i.id===id).hash=hash}',[ident,code])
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
        if '--press' in sys.argv:
            from interact import press,angle,stick
            known=p.evaluate("[...m.joints.values()].filter(v=>v.action==='press').map(v=>v.obj.userData.label)")
            dirs={k:'top' if k in ('L','R','ZL','ZR','L1','L2','R1','R2','SYNC') else 'back' if k in ('LB','RB','L2 stop','R2 stop','RELEASE','GL','GR') else 'front' for k in known}
            checks={}
            for direction in ['front','top','back']:
                angle(p,direction)
                if direction=='front':
                    for side in ['L','R']:checks['stick '+side]=stick(p,side)
                for label in known:
                    if dirs[label]!=direction:continue
                    try:checks[label]=press(p,label)
                    except AssertionError:
                        checks[label]=False
                        print('MISS',ident,direction,label,flush=True)
                        p.mouse.up()
            data={'hash':code,'controls':checks}
            (out/(ident+'-hits.json')).write_text(json.dumps(data,indent=2))
            print('PICK',ident,len(checks),[k for k,v in checks.items() if not v],flush=True)
            assert all(checks.values()),checks
            if '--only' in sys.argv:return
        shot('default',"v.go('default',true)")
        for dir in ['front','back','top','bottom','left','right','iso']:
            shot(dir,"v.go('"+dir+"',true)")
        p.evaluate('''window.stick=[...m.joints.values()].find(j=>j.action==='stick'); window.btn=[...m.joints.values()].find(j=>j.action==='press'); m.stick(stick,.98,0); m.press(btn,true);m.tick(performance.now()+600)''')
        assert p.evaluate('btn.state.value===1 && Math.abs(stick.obj.quaternion.y)>.1')
        p.evaluate('m.release(stick);m.release(btn);m.tick(performance.now()+650);m.tick(performance.now()+2000)')
        shot('macro',"v.go('default',true);v.view.pose.zoom=7.0;v.view.pose.focus.copy(v.view.pivot.worldToLocal(stick.obj.getWorldPosition(v.view.pivot.position.clone())));v.draw()")
        shot('edge',"v.go('default',true);v.view.orbit(-68,31);v.draw()")
        assert not errors,errors
        (out/(ident+'-web.json')).write_text(json.dumps(meta,indent=2))
        page=p.context.new_page()
        doc=out/(ident+'-web.html')
        doc.write_text('<!doctype html><style>body{display:grid;grid-template-columns:repeat(3,447px);background:#353535;gap:3px;font:13px Consolas;color:white;margin:0}img{display:block;width:447px;height:274px;object-fit:contain;background:#222}</style>'+''.join('<div><img src="'+f.as_uri()+'">'+f.stem[len(ident)+5:]+' </div>' for f in shots))
        page.set_viewport_size({'width':1350,'height':700})
        page.goto(doc.as_uri(),wait_until='load')
        page.screenshot(path=out/(ident+'-web.png'),full_page=True)
        page.close()
for name in [a for a in sys.argv[1:] if not a.startswith('--')]:
    review(name)
