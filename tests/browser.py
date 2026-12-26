from pathlib import Path
from playwright.sync_api import sync_playwright
from contextlib import contextmanager
import os, time

root=Path(__file__).resolve().parents[1]
checks=root/'.checks'/'gallery'
checks.mkdir(parents=True,exist_ok=True)
entry=root/'打开收藏馆.html'
@contextmanager
def session(size=(1440,900),reduced=True,gallery=True,**options):
    with sync_playwright() as pw:
        edge=Path(os.environ.get('ProgramFiles(x86)',''))/'Microsoft/Edge/Application/msedge.exe'
        args=['--enable-webgl','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-first-run']
        if os.getenv('SOFTWARE'):args.append('--use-angle=swiftshader')
        br=pw.chromium.launch(executable_path=str(edge) if edge.exists() else None,headless=True,args=args)
        ctx=br.new_context(offline=True,viewport={'width':size[0],'height':size[1]},reduced_motion='reduce' if reduced else 'no-preference',**options)
        p=ctx.new_page()
        errors=[]
        def err(s):
            print('ERROR',s[:620],flush=True)
            errors.append(s)
        p.on('pageerror',lambda e:err(str(e)+' '+str(e.stack)))
        p.on('console',lambda m:err(m.text) if m.type=='error' else print(m.text[:228],flush=True))
        p.on('request',lambda r:err('External URL '+r.url[:100]) if r.url.startswith(('http:','https:')) else None)
        p.on('requestfailed',lambda r:err('Failed '+str(r.failure)+' '+r.url[-128:]))
        try:
            if gallery:
                p.goto(entry.as_uri()+'?capture=1',wait_until='networkidle')
                assert p.evaluate('!!window.workbench'),errors
            yield p,errors
            assert not errors,errors
        finally:
            ctx.close();br.close()

def wait(p):
    p.evaluate('()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done())))')

def snap(p,name):
    wait(p)
    p.screenshot(path=checks/(name+'.png'))
