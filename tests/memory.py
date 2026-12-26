"""Record RAM and Windows GPU counters independently from the FPS measurement."""
from browser import session,checks,root,wait
from interact import open_item
import os,sys,subprocess,json

def capture(p,n,key):
    p.wait_for_timeout(540)
    process=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-ExecutionPolicy','Bypass','-File',str(root/'tests'/'process-memory.ps1'),'-Runner',str(os.getpid())],stdout=subprocess.PIPE,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
    values=json.loads(process.stdout)
    row={'cycle':n,'id':key,**values,'webgl':p.evaluate('()=>window.v?v.metrics():null')}
    print(key,n,'RAM',round(values['private']/2**20,1),'GPU',round((values['dedicated'] or 0)/2**20,1),values['gpuCounters'],flush=True)
    return row

if __name__=='__main__':
    with session(reduced=False) as (p,errors):
        ids=sys.argv[1:] or p.evaluate('galleryIndex.catalog.filter(x=>x.hash).map(x=>x.id)')
        out=[capture(p,0,'library')]
        for n in range(1,3):
            for i,key in enumerate(ids):
                open_item(p,key)
                if i%10==0 or i==len(ids)-1:out.append(capture(p,n,key))
            p.locator('[data-do=back]').click();wait(p)
            out.append(capture(p,n,'exit'))
            assert not errors
        (checks/('memory-subset.json' if sys.argv[1:] else 'memory.json')).write_text(json.dumps(out,indent=2),encoding='utf8')
        assert any(s['gpuCounters'] for s in out)
        exit_rows=[s['webgl'] for s in out if s['id']=='exit']
        for key in ('textures','geometries'):
            assert exit_rows[0][key]==exit_rows[1][key],exit_rows
