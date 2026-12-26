"""Measure actual render timing on the selected adapter, including model draws."""
import json,sys,statistics,os
from browser import checks,session,wait
from time import perf_counter
def run(ids,name,frames,passes,size=(1440,900)):
    with session(size,reduced=False) as (p,errors):
        log={'browser':p.context.browser.version,'size':size,'items':[],'frames':frames,'passes':passes}
        ids=ids or p.evaluate('galleryIndex.catalog.filter(x=>x.hash).map(x=>x.id)')
        assert not p.locator("canvas").count()
        for n in range(passes):
            for key in ids:
                start=perf_counter()
                p.evaluate('(id)=>workbench.open(id)',key)
                p.evaluate('window.v=workbench.inspector.viewer;void 0')
                wait(p)
                load=round((perf_counter()-start)*1000)
                if not log['items']:
                    log['adapter']=p.evaluate("""()=>{const gl=v.r.getContext(),ext=gl.getExtension('WEBGL_debug_renderer_info');return ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER)}""")
                    print(log['adapter'],flush=True)
                m=p.evaluate('()=>({...v.metrics(),glb:v.rig.item.hash,frame:v.r.info.render.frame,heap:performance.memory?.usedJSHeapSize})')
                p.wait_for_timeout(170)
                idle=p.evaluate("v.r.info.render.frame")-m.pop("frame")
                assert idle==0,(key,'idle draws',idle)
                result=dict(id=key,cycle=n+1,ms=load,idle=idle,**m)
                if n==0 and frames:
                    r=p.evaluate("""n=>new Promise(done=>{
                       const times=[],count=[]; v.view.speed=18;v.draw()
                       const record=(t)=>{
                         times.push(t);count.push(v.r.info.render.frame)
                         if(times.length<n+11){requestAnimationFrame(record);return}
                         v.view.speed=0;v.draw()
                         done([times.slice(10),count.slice(10)])
                       }
                       requestAnimationFrame(record)
                    })""",frames)
                    deltas=[b-a for a,b in zip(r[0],r[0][1:])]
                    result.update(fps=round(1000/statistics.mean(deltas),1),p95_ms=round(sorted(deltas)[int(.95*len(deltas))],2),frames=frames,renders=r[1][-1]-r[1][0])
                    assert result['renders']>=frames*.9
                log['items'].append(result)
                print(key,n+1,load,m['textures'],m['geometries'],result.get('fps','-'),result.get('p95_ms','-'),flush=True)
                assert not errors,errors
            p.locator('[data-do="back"]').click()
            wait(p)
            log.setdefault('afterExit',[]).append(p.evaluate('v.metrics()'))
            print(log['afterExit'][-1])
        (checks/(name+'.json')).write_text(json.dumps(log,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':
    size=tuple(map(int,os.environ.get('BENCH_SIZE','1440x900').split('x')))
    run(sys.argv[4:],sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),size)
