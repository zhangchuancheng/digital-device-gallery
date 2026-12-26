"""Additional rendering stress test. Synchronize the GPU by reading an onscreen strip every frame."""
from browser import checks,session,wait
from interact import open_item
from statistics import mean
import json,sys

with session((2560,1600),reduced=False) as (p,errors):
    cases=sys.argv[1:] or [s['id'] for s in json.loads((checks/'highres.json').read_text(encoding='utf8'))['items']]
    frames=90
    records=[]
    for k in cases:
        open_item(p,k)
        sample=p.evaluate("""frames=>new Promise((done,fail)=>{
          const gl=v.r.getContext(),pixels=new Uint8Array(gl.drawingBufferWidth*4)
          const start=v.view.pose.q.clone(),totals=[],times=[]
          let previous=v.r.info.render.frame
          const update=()=>{
            if(v.r.info.render.frame===previous){fail('missed draw');return}
            previous=v.r.info.render.frame
            gl.readPixels(0,gl.drawingBufferHeight*.35|0,gl.drawingBufferWidth,1,gl.RGBA,gl.UNSIGNED_BYTE,pixels)
            times.push(performance.now())
            totals.push(pixels.reduce((n,v)=>n+v,0))
            if(times.length<frames+11){requestAnimationFrame(update);return}
            v.view.speed=0;v.draw()
            done({ms:times.slice(10),hash:v.rig.item.hash,unique:new Set(totals).size,angle:start.angleTo(v.view.pose.q),
               size:[gl.drawingBufferWidth,gl.drawingBufferHeight],error:gl.getError()})
          }
          v.view.speed=30;v.draw();requestAnimationFrame(update)
        })""",frames)
        ms=sample.pop('ms')
        d=sorted(b-a for a,b in zip(ms,ms[1:]))
        sample.update(id=k,frames=frames,fps=round(1000/mean(d),1),p95_ms=round(d[int(.95*frames)],2),max_ms=round(d[-1],2))
        print(k,sample,flush=True)
        assert sample['angle']>.025 and sample['unique']>8 and not sample['error'] and sample['size']==[2560,1600]
        records.append(sample)
    (checks/'readback.json').write_text(json.dumps(records,indent=2),encoding='utf8')
