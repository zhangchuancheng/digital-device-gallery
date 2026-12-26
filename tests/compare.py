"""Local visual review aid. Reference material stays outside the public UI."""
import sys
from sheets import page
from browser import session,checks,root

def compare(p,key):
    path=next((root/'collections').glob('*/'+key))
    ims=[f for f in (path/'references').iterdir() if f.suffix.lower() in ('.png','.webp','.jpg','.jpeg','.avif')]
    if not ims:return
    names=['top','bottom','default','iso','left','right','back','front','detail']
    if path.parent.name=='consoles':names=['front','back','default','top','bottom','left','right','iso','part-dock']
    models=[(s,checks/key/(s+'.png')) for s in names if (checks/key/(s+'.png')).exists()]
    rows=models+[('ref '+f.stem,f) for f in sorted(ims)]
    page(p,'check-'+key,rows,4,265,157)
if __name__=='__main__':
    with session(gallery=False) as (p,errors):
        for key in sys.argv[1:] or [d.name for d in checks.iterdir() if d.is_dir() and (d/'default.png').exists()]:
            compare(p,key)
