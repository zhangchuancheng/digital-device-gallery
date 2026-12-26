"""Check the actual viewer with keyboard LEDs on and off. Printing must survive."""
from browser import session,checks,wait
from interact import open_item,angle
import sys,json
log=checks/'lighting.json'
history=json.loads(log.read_text('utf8')) if log.is_file() else {}
with session((1320,822)) as (p,errors):
    for key in sys.argv[1:] or p.evaluate("galleryIndex.catalog.filter(i=>i.category==='keyboards').map(i=>i.id)"):
        open_item(p,key)
        if not p.evaluate('v.rig.rgb.length'):continue
        folder=checks/key
        angle(p,'top')
        p.locator('[data-do=parts]').click()
        toggle=p.locator('[data-op=rgb]')
        if not p.evaluate('v.rig.rgbOn'):toggle.click()
        for on in (True,False,True):
            if p.evaluate('v.rig.rgbOn')!=on:toggle.click()
            wait(p)
            data=p.evaluate(r"""()=>v.rig.rgb.map(s=>({name:s.mat.name,intensity:s.mat.emissiveIntensity,
                changed:!s.color.equals(s.mat.color),ink:/Crown • UV-printed|NERV \/ emergency|DRG • signed|Edge guide/.test(s.mat.name)}))""")
            assert all(s['intensity']==0 for s in data) if not on else any(s['intensity']>0 for s in data)
            assert all(not s['changed'] for s in data if s['ink']),key
            if not on:
                p.evaluate("document.querySelector('.viewer-hud').hidden=true")
                for pos in ('top','back','default'):
                    angle(p,pos)
                    assert p.evaluate('v.view.span < 1 && v.view.width===innerWidth'),pos
                    p.screenshot(path=folder/('unlit-'+pos+'.png'))
                p.evaluate("document.querySelector('.viewer-hud').hidden=false")
        p.locator('[data-do=dismiss]').click()
        history[key]=dict(hash=p.evaluate('v.rig.item.hash'),emitters=len(data),painted=sum(s['ink'] for s in data))
        print(key,history[key],flush=True)
log.write_text(json.dumps(history,indent=2),'utf8')
