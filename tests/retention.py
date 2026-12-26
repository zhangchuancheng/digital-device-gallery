"""Separate out reclaimable JS data and retained buffers in the offline viewer."""
from memory import capture
from browser import session,checks,wait
from interact import open_item
import json

with session(reduced=False) as (p,errors):
    cdp=p.context.new_cdp_session(p)
    def measure(n,key):
        out=capture(p,n,key)
        out['heap']=cdp.send("Runtime.getHeapUsage")
        out['dom']=cdp.send("Memory.getDOMCounters")
        print({k: round(v / 1048576,1) for k,v in out['heap'].items()},out['dom'])
        return out
    ids=p.evaluate('galleryIndex.catalog.filter(x=>x.hash).map(x=>x.id)')
    rows=[measure(0,'library')]
    for n in (1,2,3):
        for key in ids:open_item(p,key)
        p.locator('[data-do=back]').click()
        wait(p)
        rows.append(measure(n,'exit'))
        p.wait_for_timeout(3500)
        rows.append(measure(n,'idle'))
        cdp.send('HeapProfiler.collectGarbage')
        rows.append(measure(n,'afterGc'))
        assert not errors
    (checks/'retention.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
