from browser import session,checks,snap,wait
import sys

def check(width,height,key,ident):
    with session((width,height),is_mobile=width<500,has_touch=width<500) as (p,errors):
        snap(p,key+'home')
        p.locator('[data-do=theme]').click()
        snap(p,key+'light')
        p.locator('[data-do=theme]').click()
        p.locator('[data-product="'+ident+'"]').click()
        p.wait_for_selector('canvas[data-id="'+ident+'"]')
        snap(p,key+'display')
        for sub in ('info','lights','view','parts','spin'):
            p.locator('[data-do='+sub+']').click()
            snap(p,key+sub)
            assert p.locator('.panel').is_visible()
        p.locator('[data-do=dismiss]').click()
        p.locator('[data-do=back]').click()
        assert p.locator('#library').is_visible()
        assert not errors,errors

if __name__=='__main__':
    ident=sys.argv[1] if len(sys.argv)>1 else 'made68-eva01'
    check(1440,900,'desktop-',ident)
    if '--desktop' not in sys.argv:check(390,844,'phone-',ident)
