"""Check every card from the double-click entry without a testing query string."""
from browser import session,checks,entry,snap,wait
import json
with session((1560,1000),gallery=False) as (p,errors):
    p.goto(entry.as_uri(),wait_until='networkidle')
    catalog=p.evaluate("window.galleryIndex.catalog")
    result={}
    for key in ['', 'keyboards','mice','consoles','controllers','headphones']:
        p.locator('[data-filter="'+key+'"]').click()
        expected=[i['id'] for i in catalog if not key or i['category']==key]
        actual=p.evaluate("""async()=>{
          const buttons=Array.from(document.querySelectorAll('button[data-product]'))
          return await Promise.all(buttons.map(async b=>{
            const i=b.querySelector('.visual img')
            if(!i||b.disabled)throw Error('unavailable '+b.dataset.product)
            i.loading='eager'
            await i.decode()
            if(!i.naturalWidth||!i.naturalHeight||!i.src.startsWith('file:///'))throw Error(i.src)
            return b.dataset.product
          }))
        }""")
        assert actual==expected
        assert int(p.locator('[data-filter="'+key+'"] small').inner_text())==len(actual)
        result[key or 'all']=actual
        wait(p)
        snap(p,'collection-'+(key or 'all'))
        print(key or 'all',len(actual),flush=True)
    assert not p.locator('canvas').count()
    assert p.evaluate("!navigator.onLine && !window.workbench && !performance.getEntriesByType('resource').some(x=>x.name.includes('/payload/'))")
    for field in ('brand','work','series'):
        expected={i['info'][field] for i in catalog if i['info'][field]}
        values=p.locator('#f-'+field+' option').evaluate_all('opts=>opts.map(o=>o.value).filter(Boolean)')
        assert sorted(values)==sorted(expected)
    p.locator('[data-filter=controllers]').click()
    flydigi=['apex4-dynasty','apex5-wuchang','apex5-asuka','vader4pro-black-flag','apex4-wukong']
    def ids():
        return p.locator('[data-product]').evaluate_all('nodes=>nodes.map(n=>n.dataset.product)')
    p.fill('#search','飞智')
    assert ids()==flydigi
    p.fill('#search','')
    p.select_option('#f-brand','Flydigi 飞智')
    assert ids()==flydigi
    assert p.locator('.result-note').inner_text()=='找到 5 件藏品'
    p.evaluate('Promise.all(Array.from(document.querySelectorAll(".visual img"),img=>img.decode()))')
    snap(p,'collection-flydigi')
    p.locator('[data-product="apex5-asuka"]').click()
    p.wait_for_selector('canvas[data-id="apex5-asuka"]')
    p.locator('[data-do=info]').click()
    snap(p,'flydigi-asuka')
    p.keyboard.press('Escape')
    for action,key in [('next','vader4pro-black-flag'),('prev','apex5-asuka')]:
        p.locator('[data-do='+action+']').click()
        p.wait_for_selector('canvas[data-id="'+key+'"]')
        assert p.locator('.stepper output').inner_text()==f'{flydigi.index(key)+1:02d} / {len(flydigi):02d}'
    p.locator('[data-do=back]').click()
    assert ids()==flydigi
    p.locator('.filter-set [data-do=clear]').click()
    print('PASS filter options, Flydigi search, brand, forward/back navigation and result order')
    p.locator('[data-filter=headphones]').click()
    p.locator('[data-product="momentum4-80"]').click()
    p.wait_for_selector('canvas[data-id="momentum4-80"]')
    p.locator('[data-do=parts]').click()
    snap(p,'m4-80')
    assert not errors
    (checks/'library.json').write_text(json.dumps(result,indent=2),encoding='utf8')
