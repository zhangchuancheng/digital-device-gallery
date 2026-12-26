"""Build printable contact sheets from captures of the actual offline viewer."""
from browser import session,checks,root
from sheets import page
from html import escape
from hashlib import sha256
import json, sys, argparse

dest=root/'验收'/'多视角'
names={'default':'初始视角','front':'正面','back':'背面','iso':'等轴测方向','left':'左侧','right':'右侧','top':'顶部','bottom':'底部','detail':'局部放大','studio1':'浅色摄影棚','studio2':'柔和自然光','studio3':'暗光 RGB','stand':'支脚展开','off':'熄屏','unlit':'关闭灯效 · 近看','part-body':'主机','part-left':'左手柄','part-right':'右手柄','part-dock':'底座','uncovered':'接口盖拆下','extend':'伸长头梁','swivel':'耳罩旋转','fold':'耳罩折叠','macro':'零件聚焦'}

def refs(item):
    path=root/item['base']/'references'
    images=[f for f in sorted(path.glob('*')) if f.suffix.lower() in ('.png','.webp','.jpg','.jpeg','.avif')]
    return [('参考 · '+i.stem,i) for i in images]

def title(item):
    info=json.loads((root/item['base']/'product.json').read_text(encoding='utf-8-sig'))['info']
    return '   /   '.join(dict.fromkeys([info['name'],info['edition'],info['color']]))

def draw(p,item):
    key=item['id']
    images=checks/key
    assert item['review'],key+' needs a full render'
    glb=root/item['base']/'model/display.glb'
    md=json.loads((images/'metrics.json').read_text(encoding='utf8'))
    assert md['hash']==item['hash']==sha256(glb.read_bytes()).hexdigest()[:16]
    tags=[]
    for name,label in names.items():
        path=images/(name+'.png')
        if not path.exists():continue
        if name=='macro':
            orbit_file=checks/'orbit.json'
            if not orbit_file.exists() or json.loads(orbit_file.read_text(encoding='utf8')).get(key,{}).get('glb')!=item['hash']:continue
        if name=='stand' and item['category']=='consoles':label='支架展开'
        tags.append('<figure><img src="'+path.as_uri()+'"><figcaption>'+label+'</figcaption></figure>')
    html=checks/'contact.html'
    html.write_text("""<!doctype html><meta charset=utf-8><style>
    *{margin:0;box-sizing:border-box}
    body{padding:30px 38px 26px;background:#141519;color:#f6f6f7;font-family:'Segoe UI','Microsoft YaHei',sans-serif}
    header,footer{display:flex;align-items:center;justify-content:space-between}
    header{margin-bottom:24px;font-size:24px;font-weight:600;white-space:pre-wrap}
    header span,footer{font:16px 'Segoe UI','Microsoft YaHei';letter-spacing:1.2px;color:#a4a6ae}
    main{display:grid;grid-template-columns:repeat(4,1fr);gap:7px}
    figure{position:relative}
    img{width:100%;display:block;aspect-ratio:1320/822}
    figcaption{position:absolute;bottom:8px;left:10px;border-radius:7px;background:#17181bc9;padding:4px 10px;color:#eee;font-size:16px}
    footer{margin-top:22px}
    </style><header>"""+escape(title(item))+'<span>私人数字收藏馆　/　实时模型</span></header><main>'+''.join(tags)+'</main><footer><span>Three.js　·　离线网页截图　·　各视角独立取景，比例随构图变化</span><span>'+item['hash']+'</span></footer>',encoding='utf8')
    p.set_viewport_size({'width':2160,'height':600})
    p.goto(html.as_uri(),wait_until='load')
    assert p.evaluate('Array.from(document.images).every(i=>i.complete && i.naturalWidth>0)')
    out=dest/(key+'.png')
    p.screenshot(path=out,full_page=True)
    print(key,len(tags),out.stat().st_size,flush=True)
    return {'glb':md['hash'],'sheet':sha256(out.read_bytes()).hexdigest(),'views':len(tags)}

if __name__=='__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('ids',nargs='*')
    arg.add_argument('--contact')
    arg.add_argument('--force',action='store_true')
    opts=arg.parse_args()
    items=json.loads((checks/'status.json').read_text(encoding='utf8'))
    rows=[i for i in items if not opts.ids or i['id'] in opts.ids]
    with session(gallery=False) as (p,errors):
        if opts.contact:
            photos=[]
            for i in rows:
                photos.extend([(i['id']+' '+n,checks/i['id']/(n+'.png')) for n in ('front','back','iso','detail')])
                pictures=refs(i)
                photos.extend((pictures+[(' ',checks/i['id']/'top.png')]*2)[:2])
            page(p,opts.contact,photos,6,219,144)
        else:
            dest.mkdir(parents=True,exist_ok=True)
            index=dest/'manifest.json'
            manifest=json.loads(index.read_text(encoding='utf8')) if index.exists() else {}
            for item in rows:
                if not item['review']:continue
                key=item['id']
                prev=manifest.get(key,{})
                out=dest/(key+'.png')
                if not opts.force and out.exists() and prev.get('glb')==item['hash'] and prev.get('sheet')==sha256(out.read_bytes()).hexdigest():continue
                manifest[key]=draw(p,item)
                index.write_text(json.dumps(manifest,indent=2,sort_keys=True),encoding='utf8')
