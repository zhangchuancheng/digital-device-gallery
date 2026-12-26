"""Contact sheet of matching internal calibration references."""
from sheets import page
from browser import session,root,checks
import sys
if __name__=='__main__':
    rows=[]
    for key in sys.argv[2:]:
        p=next((root/'collections').glob('*/'+key))/'references'
        imgs=[f for f in sorted(p.glob('*')) if f.suffix.lower() in ('.png','.jpg','.webp','.avif','.jpeg')]
        if imgs:rows.extend([(key+' '+x.stem,x) for x in imgs[:2]])
    if rows:
        with session(gallery=False) as (p,errors):
            page(p,'ref-'+sys.argv[1],rows,5,209,141)
