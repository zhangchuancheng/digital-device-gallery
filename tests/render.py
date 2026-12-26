"""Generate the real-time GLB thumbnail and inspection contact sheets offline."""
from browser import root,checks,session,snap,wait
from base64 import b64decode
from pathlib import Path
from hashlib import sha256
import argparse,json

opts=argparse.ArgumentParser()
opts.add_argument('ids',nargs='*')
opts.add_argument('--review',action='store_true')
opts.add_argument('--no-card',action='store_true')
opts.add_argument('--detailed',action='store_true')
opts.add_argument('--angles',default='default top bottom front back left right iso')
opts.add_argument('--width',type=int,default=1320)
opts.add_argument('--height',type=int,default=822)

def draw(p,ident,flags,category):
    p.evaluate('(id)=>workbench.open(id)',ident)
    p.evaluate('window.v=workbench.inspector.viewer;void 0')
    wait(p)
    m=p.evaluate("""()=>({...v.metrics(),joints:v.rig.joints.size,lights:v.rig.rgb.length,screens:v.rig.screens.length,parts:Array.from(v.rig.parts.keys()),dims:v.rig.bounds().getSize(v.view.pivot.position.clone()).toArray().map(x=>(x*1000).toFixed(2))})""")
    m['hash']=p.evaluate("v.rig.item.hash")
    m['category']=category
    print(ident,m,flush=True)
    out=checks/ident;out.mkdir(exist_ok=True)
    (out/'metrics.json').write_text(json.dumps(m,indent=2),encoding='utf8')
    if not flags.no_card:
        folder=root/'collections'/category/ident/'preview';folder.mkdir(exist_ok=True)
        data=p.evaluate("""async()=>{const b=await v.photo(1440,900,true);return new Promise(done=>{const r=new FileReader();r.onload=()=>done(r.result);r.readAsDataURL(b)})}""")
        assert data.startswith('data:image/webp;')
        webp=b64decode(data.split(',')[1])
        (folder/'card.webp').write_bytes(webp)
        (folder/'render.json').write_text(json.dumps({'glb':m['hash'],'image':sha256(webp).hexdigest(),'size':[1440,900]},indent=2),encoding='utf8')
    if flags.review or flags.detailed:
        p.evaluate("document.querySelector('.viewer-hud').hidden=true")
        for angle in flags.angles.split():
            p.evaluate('(a)=>v.go(a,true)',angle)
            snap(p,ident+'/'+angle)
        if flags.detailed:
            p.evaluate("v.go('default',true)")
            for i in [1,2,3,0]:
                p.evaluate('(i)=>v.env.choose(i)',i)
                snap(p,ident+'/studio'+str(i))
            for part in m['parts']:
                p.evaluate('(s)=>v.select(s)',part)
                snap(p,ident+'/part-'+part)
            if p.evaluate('!!v.rig.cover'):
                p.evaluate("v.select('dock');v.go('back',true);v.rig.moveCover(true)")
                snap(p,ident+'/uncovered')
            p.evaluate("v.select('all');v.go('default',true);void 0")
            if m['screens']:
                p.evaluate("v.rig.lightScreen(false)")
                snap(p,ident+'/off')
                p.evaluate("v.rig.lightScreen(true)")
            if p.evaluate("!!v.rig.stand"):
                p.evaluate("v.go(v.rig.item.category==='consoles'?'back':'bottom',true);v.view.orbit(-140,-84);v.rig.openStand(.82)")
                snap(p,ident+'/stand')
                p.evaluate("v.rig.openStand(0)")
                wait(p)
            if category=='headphones':
                for feature in ('extend','swivel','fold'):
                    if p.evaluate("k=>v.rig.has(k)",feature):
                        p.evaluate("k=>v.rig.adjust(k,1)",feature)
                        snap(p,ident+'/'+feature)
                        p.evaluate("v.rig.reset()");wait(p)
            p.evaluate("v.go('default',true);v.view.zoomAt(3.2);v.draw()")
            if category=='headphones':
                p.evaluate("v.view.pan(0,-v.view.height*.53);v.draw()")
            snap(p,ident+'/detail')
            if m['lights']:
                p.evaluate("v.rig.lightKeys(false)")
                snap(p,ident+'/unlit')

if __name__=='__main__':
    flags=opts.parse_args()
    with session((flags.width,flags.height)) as (p,errors):
        types=p.evaluate('Object.fromEntries(galleryIndex.catalog.filter(i=>i.hash).map(i=>[i.id,i.category]))')
        for ident in flags.ids or types:
            draw(p,ident,flags,types[ident])
            assert not errors,errors
