"""Offline flow through the actual entry point, with UI, camera and touch tests."""
from browser import root,entry,checks,session,snap,wait
import json
def click(p,selector):
    p.locator('['+selector+']').click()
def waitid(p,key):
    p.wait_for_selector(f'canvas[data-id="{key}"]')
    p.wait_for_function("document.querySelector('#stage canvas').dataset.motion==='still'")
    wait(p)
def desktop():
    with session((1536,960),reduced=False) as (p,errors):
        p.set_default_timeout(7000)
        ev=p.evaluate
        assert not ev("navigator.onLine")
        assert not p.locator('canvas').count()
        assert ev("performance.getEntriesByType('resource').filter(x=>x.name.includes('/payload/')).length===0")
        data=ev("galleryIndex.catalog")
        def ids():return p.locator('[data-product]').evaluate_all('els=>els.map(e=>e.dataset.product)')
        def select(kind,value):
            p.select_option('#f-'+kind,value)
        def count():return p.locator('.object').count()
        assert count()==len(data)
        for cat in ['mice','keyboards','consoles','controllers','headphones','']:
            click(p,'data-filter="'+cat+'"')
            assert ids()==[x['id'] for x in data if not cat or x['category']==cat]
        select('brand','Razer 雷蛇')
        assert count()==5
        select('work','新世纪福音战士')
        assert count()==2
        select('series','EVA-01')
        assert ids()==['deathadder4-eva01']
        p.locator('.filter-set [data-do=clear]').click()
        p.keyboard.press('/')
        assert p.locator('#search').evaluate("x=>x===document.activeElement")
        for text,want in [('小绿',['lite-turquoise']),('净彩蓝',['dualsense-indigo']),('黑猴',['apex4-wukong']),('G7 Pro 8K',['g7pro-xiaohai']),('gpw 白色',['gpw2-white']),('FAKER',['viper4-faker']),('EVA-01',['made68-eva01','deathadder4-eva01']),('XV5I0-不存在',[])]:
            p.fill('#search',text)
            assert ids()==want,(text,ids())
        assert p.locator('.empty').is_visible()
        p.locator('.empty button').click()
        for n in (1,2,3,4):
            select('sort',str(n))
            assert ids()!=[i['id'] for i in data]
        assert ids()==ev("galleryIndex.catalog.slice().sort((a,b)=>a.info.model.localeCompare(b.info.model,'zh-CN',{numeric:true})).map(i=>i.id)")
        select('sort','0')
        click(p,'data-do=theme');assert ev("document.documentElement.classList.contains('light')")
        assets=[]
        p.on('request',lambda r:assets.append(r.url.split('/')[-1].split('?')[0]) if '/payload/' in r.url else None)
        p.reload(wait_until='networkidle')
        assert not assets,assets
        assert ev("document.documentElement.classList.contains('light')")
        click(p,'data-do=theme')
        click(p,'data-product=made68-eva01')
        waitid(p,'made68-eva01')
        assert sorted(assets)==['made68-eva01.js','studio_small_08.js'],assets
        ev('window.v=workbench.inspector.viewer;void 0')
        click(p,'data-do=info')
        assert p.locator('.panel dt').all_text_contents()==['产品名称','品牌','型号','具体版本','配色','联名作品','限定系列']
        click(p,'data-do=dismiss')
        for a in ['iso','front','back','left','right','bottom','top']:
            click(p,'data-do=view');click(p,'data-angle='+a)
            p.wait_for_function("!v.view.tween")
        wait(p)
        p.mouse.move(83,300)
        p.mouse.down();p.mouse.move(245,655,steps=16);p.mouse.up()
        q=ev("v.view.pose.q.toArray()")
        p.mouse.move(751,485);p.mouse.wheel(0,-250)
        p.wait_for_function('v.view.pose.zoom>1.3')
        p.mouse.down(button='right');p.mouse.move(619,406,steps=5);p.mouse.up(button='right')
        assert ev("v.view.pose.pan.length()>.07")
        p.keyboard.press('r')
        p.wait_for_function('!v.view.tween')
        assert ev('v.view.pose.q.toArray()')!=q
        assert ev("Math.abs(v.view.pose.zoom-1)<1e-6&&v.view.pose.pan.length()<1e-6"),ev("v.view.pose")
        p.mouse.dblclick(703,502,delay=13)
        p.wait_for_function('!v.view.tween&&v.view.pose.zoom>=2.79')
        assert ev("v.view.pose.focus.distanceTo(v.view.original.getCenter(v.view.pivot.position.clone()))>.001")
        snap(p,'focus')
        click(p,'data-do=reset')
        p.wait_for_function('!v.view.tween')
        click(p,'data-do=spin')
        p.locator('[data-range=speed]').press('End')
        click(p,'data-op=rotate')
        assert ev('v.view.speed===60')
        before=ev("v.view.pose.q.toArray()")
        p.wait_for_timeout(230)
        assert ev("v.view.pose.q.toArray()")!=before
        click(p,'data-op=rotate');wait(p)
        assert ev("!v.view.speed")
        click(p,'data-do=lights')
        for i in [3,2,1,0]:
            click(p,'data-preset="'+str(i)+'"')
            assert ev('v.env.index')==i
        for cat in ['reflections','temp','direction','brightness']:
            el=p.locator('[data-range='+cat+']')
            el.press('Home')
            assert ev('v.env.settings.'+cat)==int(el.get_attribute('min'))
        p.locator('[data-range=base]').evaluate("(el)=>{el.value='#946735';el.dispatchEvent(new Event('input',{bubbles:true}))}")
        assert ev('v.env.settings.base')=='#946735'
        click(p,'data-op=lightReset');click(p,'data-do=dismiss')
        click(p,'data-do=fullscreen')
        p.wait_for_function("!!document.fullscreenElement")
        click(p,'data-do=fullscreen')
        p.wait_for_function("!document.fullscreenElement")
        click(p,'data-do=hide')
        assert not p.locator('.viewer-hud').is_visible()
        p.mouse.click(30,241)
        assert p.locator('.viewer-hud').is_visible()
        p.keyboard.press('h');assert not p.locator('.viewer-hud').is_visible()
        p.keyboard.press('Escape');assert p.locator('.viewer-hud').is_visible()
        with p.expect_download() as down:
            click(p,'data-do=save')
        d=down.value
        shot=checks/'export.png';d.save_as(shot)
        header=shot.read_bytes()[:24]
        assert header[:8]==b'\x89PNG\r\n\x1a\n' and int.from_bytes(header[16:20])==4096
        assert int.from_bytes(header[20:24])==2560
        assert ev('v.view.width===1536 && v.canvas.clientWidth===1536')
        click(p,'data-do=next');waitid(p,'switch-oled-totk')
        p.keyboard.press('ArrowLeft');waitid(p,'made68-eva01')
        click(p,'data-do=back')
        click(p,'data-product=lite-turquoise')
        waitid(p,'lite-turquoise')
        click(p,'data-do=info')
        assert len(p.locator('.panel dt').all_text_contents())==5
        click(p,'data-do=back')
        assert ev('v.rig===undefined')
        print('PASS filters, sort, theme, offline, 7+5 fields, presets, free orbit/zoom/pan/focus, spin, light, fullscreen, hide, export, navigation, release')
        p.goto(entry.as_uri(),wait_until='networkidle')
        assert ev("typeof window.workbench==='undefined'")
        click(p,'data-product=deathadder4-eva01')
        waitid(p,'deathadder4-eva01')
        click(p,'data-do=back')
        print('PASS offline base URL without test hook')
def mobile():
    with session((390,844),is_mobile=True,has_touch=True) as (p,errors):
        for width,height in [(320,700),(360,800),(390,844),(768,1024),(1024,768),(1280,720),(1920,1080),(3840,2160),(390,844)]:
            p.set_viewport_size({'width':width,'height':height})
            wait(p)
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"),width
        p.locator('[data-product=switch-oled-totk]').tap()
        waitid(p,'switch-oled-totk')
        p.evaluate('window.v=workbench.inspector.viewer;void 0')
        before=p.evaluate("v.view.pose.q.toArray()")
        touch=p.context.new_cdp_session(p)
        def send(kind,points):
            touch.send("Input.dispatchTouchEvent",dict(type='touch'+kind,touchPoints=[dict(x=x,y=y,id=i) for i,(x,y) in enumerate(points)]))
        send('Start',[(38,210)]);send('Move',[(239,339)]);send('End',[])
        assert p.evaluate('v.view.pose.q.toArray()')!=before
        send('Start',[(105,320),(261,321)])
        send('Move',[(65,302),(300,322)])
        send('End',[])
        assert p.evaluate('v.view.pose.zoom')>1.2
        p.locator('[data-do=reset]').tap()
        p.locator('[data-do=hide]').tap()
        p.touchscreen.tap(15,224)
        assert p.locator('.viewer-hud').is_visible()
        p.locator('[data-do=parts]').tap()
        p.locator('[data-op=both]').tap()
        wait(p)
        assert p.evaluate("v.rig.parts.get('left').state.value===1")
        snap(p,'mobile-apart')
        p.set_viewport_size({'width':844,'height':390})
        snap(p,'landscape')
        p.locator('[data-op=assemble]').tap()
        assert p.evaluate("v.rig.parts.get('left').state.value===0")
        print('PASS small, tablet, desktop, 4K layout, touch drag, pinch, hide, disassemble, landscape, restore')
if __name__=='__main__':
    desktop()
    mobile()
