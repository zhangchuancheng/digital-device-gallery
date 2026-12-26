from browser import session,checks,root
from pathlib import Path
import sys

def page(p,path,rows,cols,w,h):
    out=checks/(path+'.html')
    fig=''.join('<figure><img src="'+im.as_uri()+'"><figcaption>'+title+'</figcaption></figure>' for title,im in rows)
    out.write_text(f"""<!doctype html><meta charset="utf-8"><style>*{{margin:0;box-sizing:border-box}}body{{background:#111216;display:grid;gap:3px;grid-template-columns:repeat({cols},{w}px)}}figure{{background:#25262a;position:relative}}img{{width:{w}px;height:{h}px;object-fit:contain;display:block}}figcaption{{font:12px Segoe UI;color:#e9e9ee;background:#111316b0;padding:3px 7px;position:absolute;bottom:0;left:0}}</style>{fig}""",encoding='utf8')
    p.set_viewport_size({'width':(w+3)*cols-3,'height':(h+3)*((len(rows)+cols-1)//cols)-3})
    p.goto(out.as_uri(),wait_until='load')
    p.screenshot(path=checks/(path+'.png'),full_page=True)

if __name__=='__main__':
    with session(gallery=False) as (p,errors):
        for key in sys.argv[1:]:
            dirs=(checks/key).glob('*.png')
            rows=[(f.stem,f) for f in sorted(dirs)]
            if not rows:continue
            page(p,'views-'+key,rows,4,355,215)
