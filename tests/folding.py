"""Verify real headphone adjustment and storage motion with normal UI animation."""
from browser import checks,session,snap,wait
from interact import open_item
from sheets import page
import json,sys

def record(p,key):
    open_item(p,key)
    row={'id':key,'glb':p.evaluate("v.rig.item.hash")}
    path=checks/(key+'-motion')
    path.mkdir(exist_ok=True)
    def slider(k):return p.locator('[data-range='+k+']')
    def capture(name):
        snap(p,path.name+'/'+name)
    def settled():
        p.wait_for_function("v.canvas.dataset.motion==='still' && [...v.rig.joints.values()].every(j=>j.state.value===j.state.to)",timeout=4500)
        wait(p)
    p.locator('[data-do=parts]').click()
    folding=p.evaluate("v.rig.has('fold')")
    assert folding==key.startswith(('wh1000','qc-'))
    assert slider('fold').count()==int(folding)
    p.evaluate("""()=>{window.poses=[];window.running=true;function observe(){
      if(!window.running)return
      const r=v.rig,read=k=>[...r.joints.values()].filter(j=>j.action===k).map(j=>j.state.value)
      poses.push([read('extend'),read('swivel'),read('fold')]);requestAnimationFrame(observe)
    }observe()}""")
    capture('01-wear')
    slider('extend').press('End');settled()
    capture('02-out')
    if folding:
        slider('fold').press('End');settled()
        assert slider('extend').input_value()=='0' and slider('swivel').input_value()=='100'
        capture('03-folded')
        p.evaluate("v.go('front',true)")
        capture('04-front')
        p.evaluate("v.go('right',true)")
        capture('05-side')
        p.evaluate("v.go('default',true)")
        slider('extend').press('End');settled()
        assert slider('fold').input_value()=='0'
        slider('fold').press('End');settled()
        slider('swivel').press('Home');settled()
        assert slider('fold').input_value()=='0'
        slider('fold').press('End');p.wait_for_timeout(120)
        slider('swivel').press('Home');settled()
        assert slider('fold').input_value()=='0'
    slider('swivel').press('End');settled()
    capture('06-flat')
    if folding:slider('fold').press('End');settled()
    p.locator('[data-op=wearReset]').click();settled()
    assert all(slider(k).input_value()=='0' for k in (['extend','swivel','fold'] if folding else ['extend','swivel']))
    a=p.evaluate('window.running=false;window.poses')
    assert len(a)>10
    assert max(max(s[0]) for s in a)==max(max(s[1]) for s in a)==1
    if folding:
        assert max(max(s[2]) for s in a)==1
        bad=[s for s in a if max(s[2])>.001 and (min(s[1])<.999 or max(s[0])>.001)]
        assert not bad,(key,bad[:3])
    row['samples']=len(a)
    row['fold']=folding
    row['maxima']=p.evaluate("[...v.rig.joints.values()].filter(j=>['fold','swivel','extend'].includes(j.action)).map(j=>[j.action,j.obj.name,+((j.angle||0)*180/Math.PI).toFixed(1),+(j.move.length()*1000).toFixed(1)])")
    p.locator('[data-do=dismiss]').click()
    capture('07-restored')
    print(row,flush=True)
    return row,path

if __name__=='__main__':
    with session((1430,884),reduced=False) as (p,errors):
        keys=sys.argv[1:] or p.evaluate("galleryIndex.catalog.filter(i=>i.category==='headphones'&&i.hash).map(i=>i.id)")
        rows=[record(p,k) for k in keys]
        (checks/'folding.json').write_text(json.dumps([s[0] for s in rows],ensure_ascii=False,indent=2),encoding='utf8')
        for r,path in rows:
            page(p,'views-'+path.name,[(f.stem,f) for f in sorted(path.glob('*.png'))],3,366,226)
        assert not errors,errors
