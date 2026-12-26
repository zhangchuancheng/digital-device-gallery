"""CENTAURI only. Exercise the offline release page without the capture harness."""
import json
from hashlib import sha256
from browser import session, checks, entry, wait, root

models=['centauri80-rei','centauri80-mari','centauri60-asuka']
sizes=[(1536,960),(390,844)]
out=checks/'centauri'
out.mkdir(exist_ok=True)

def verify(size):
    touch=size[0]<700
    def act(selector):
        control=p.locator(selector)
        if touch:control.tap()
        else:control.click()
    def shot(name):
        wait(p)
        f=out/(name+'-'+str(size[0])+'.png')
        p.screenshot(path=f)
        return sha256(f.read_bytes()).hexdigest()
    with session(size,gallery=False,reduced=touch,has_touch=touch,device_scale_factor=1) as (p,errors):
        p.set_default_timeout(12000)
        p.goto(entry.as_uri(),wait_until='networkidle')
        assert p.evaluate("!location.search&&!location.hash&&location.protocol==='file:'&&!navigator.onLine&&!window.workbench")
        cats=p.evaluate("galleryIndex.catalog")
        actual={i['id']:i for i in cats}
        assert len(cats)==len(actual)==56
        summary={key:sum(i['category']==key for i in cats) for key in ('keyboards','mice','consoles','controllers','headphones')}
        assert list(summary.values())==[9,9,4,30,4]
        result={'size':size,'touch':touch,'catalog':summary,'items':[]}
        act('[data-filter=keyboards]')
        assert p.locator('[data-product]').count()==9
        p.fill('#search','奇点')
        show=lambda:p.locator('[data-product]').evaluate_all('e=>e.map(b=>b.dataset.product)')
        assert show()==models,show()
        assert p.evaluate("""async()=>{
            const images=Array.from(document.querySelectorAll('[data-product] img'))
            await Promise.all(images.map(i=>{i.loading='eager';return i.decode()}))
            return images.length===3&&images.every(i=>i.naturalWidth>0&&i.src.startsWith('file:///'))
          }""")
        assert not p.locator('canvas').count()
        result['cards']=shot('cards')
        for i,key in enumerate(models):
            item=actual[key]
            cfg=json.loads((root/'tools'/'studies'/(key+'.json')).read_text('utf8'))
            act('[data-product="'+key+'"]' if not i else '[data-do=next]')
            p.wait_for_selector('canvas[data-id="'+key+'"]')
            p.locator('.waiting').wait_for(state='hidden')
            assert p.locator('.stepper output').inner_text()==f'{i+1:02d} / 03'
            act('[data-do=info]')
            values=p.locator('.panel dd').all_inner_texts()
            assert sorted(values)==sorted(s for s in item['info'].values() if s),values
            act('[data-do=dismiss]')
            act('[data-do=view]')
            labels=p.locator('[data-look]').all_inner_texts()
            assert labels==[row[0] for row in cfg['shots']]
            # Traverse the whole popover with touch input. Keep a live
            # page screenshot for each item, including the lower rows.
            if touch:(out/'framed').mkdir(exist_ok=True)
            visited=[]
            for j in (range(len(labels)) if touch else [len(labels)-1]):
                if visited:act('[data-do=view]')
                act('[data-look="'+str(j)+'"]')
                p.locator('.panel').wait_for(state='hidden')
                if touch:
                    wait(p)
                    img=out/'framed'/(key+'-'+str(j)+'.png')
                    p.screenshot(path=img)
                    visited.append(sha256(img.read_bytes()).hexdigest())
            if touch:assert len(set(visited))==len(labels)
            if not touch:p.wait_for_timeout(810)
            detail=shot(key+'-detail')
            act('[data-do=reset]')
            if not touch:p.wait_for_timeout(810)
            whole=shot(key+'-default')
            assert detail!=whole
            act('[data-do=parts]')
            assert p.locator('[data-op=rgb]').count()==1
            assert p.locator('[data-op=display]').count()==int(i<2)
            for _ in range(2):act('[data-op=rgb]')
            act('[data-do=dismiss]')
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
            result['items'].append(dict(id=key,glb=item['hash'],looks=len(labels),last=labels[-1],fields=len(values),detail=detail,whole=whole,portrait=visited))
            print(size,key,item['hash'],len(labels),'views',len(values),'fields',flush=True)
        act('[data-do=back]')
        assert show()==models and p.input_value('#search')=='奇点'
        assert not errors
        return result

if __name__=='__main__':
    results=[verify(size) for size in sizes]
    (out/'entry.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),'utf8')
