"""Capture matched views from two real file: viewers, inspect presets and record current model revisions."""
from pathlib import Path
from hashlib import sha256
from html import escape
from base64 import b64decode
import json,sys,argparse,math
from browser import root,checks,entry,session,wait
from interact import open_item
from sheets import page

baseline=root/'.checks'/'baseline-56'
studies=root/'tools'/'studies'
output=root/'验收'/'精修对照'
archive=root/'.checks'/'polish'
sha=lambda f:sha256(f.read_bytes()).hexdigest()
read=lambda f:json.loads(f.read_text(encoding='utf-8-sig'))

def launch(p,old):
    path=(baseline if old else root)/entry.name
    p.goto(path.as_uri()+'?capture=1',wait_until='load')
    assert p.evaluate('!navigator.onLine&&!!window.workbench&&galleryIndex.catalog.length===56')
    p.set_default_timeout(9000)

def pose(p,cfg,match=None):
    # Same orientation, object space, lens distance and frame height. Re-estimate
    # neither rotation nor exposure after the replacement model has loaded.
    return p.evaluate("""async({angles,match,part,studio,frameScale})=>{
      const view=v.view
      if(part&&part!=='all')v.select(part)
      document.querySelector('.viewer-hud').hidden=true
      if(v.env.index!==studio)await v.env.choose(studio)
      v.go('front',true)
      const rot=view.pivot.rotation.clone().set(...angles.map(d=>d*Math.PI/180),'ZXY')
      view.pose.q.setFromEuler(rot)
      view.resize(innerWidth,innerHeight)
      if(match){
        view.distance=match.distance
        view.camera.position.z=match.distance
        view.pose.focus.fromArray(match.center)
      }
      view.update(performance.now(),0)
      const span=match?match.span:view.span*frameScale
      view.pose.zoom=view.span/span
      v.draw()
      return {span,distance:view.distance,center:view.pose.focus.toArray(),angles,part,studio}
    }""",dict(angles=cfg['pose'],match=match,part=cfg.get('part','all'),studio=cfg.get('studio',1),frameScale=cfg.get('frameScale',.842)))

def measure(p):
    # Exact vertex extrema in the exported model, excluding hidden subassemblies.
    return p.evaluate("""()=>{
      const rig=v.rig
      v.view.pivot.updateMatrixWorld(true)
      const inv=v.view.pivot.matrixWorld.clone().invert(),mat=inv.clone()
      const box=v.view.original.clone().makeEmpty(),pt=v.view.pose.focus.clone()
      for(const obj of rig.selectables){
        if(!rig.visible(obj))continue
        mat.multiplyMatrices(inv,obj.matrixWorld)
        const pos=obj.geometry.attributes.position
        for(let i=0;i<pos.count;i++)box.expandByPoint(pt.fromBufferAttribute(pos,i).applyMatrix4(mat))
      }
      const mm=v=>v.toArray().map(a=>Math.round(a*100000)/100)
      return {min:mm(box.min),max:mm(box.max),size:mm(box.getSize(pt))}
    }""")

def frame_width(p):
    # Read the real perspective projection at the plane of the selected
    # detail. A physical signature keeps its full width after rotation.
    return p.evaluate("""()=>{
        const c=v.view.camera
        return 2000*c.position.z/c.projectionMatrix.elements[0]
    }""")

def frame(p,out):
    wait(p)
    p.screenshot(path=out)

def original(p,key,cfg):
    folder=archive/key
    folder.mkdir(parents=True,exist_ok=True)
    open_item(p,key)
    old=p.evaluate('v.rig.item.hash')
    p.set_viewport_size(dict(width=1200,height=960))
    view=pose(p,cfg)
    frame(p,folder/'before.png')
    (folder/'before.json').write_text(json.dumps(dict(hash=old,view=view),indent=2),encoding='utf8')

def enlarged(p,file):
    result=p.evaluate("""async()=>{
        const b=await v.photo(3840,2160)
        return new Promise(done=>{const r=new FileReader();r.onload=()=>done(r.result);r.readAsDataURL(b)})
    }""")
    binary=b64decode(result.split(',')[1])
    assert int.from_bytes(binary[16:20],'big')==3840 and int.from_bytes(binary[20:24],'big')==2160
    file.write_bytes(binary)
    return sha(file)

def revised(p,key,cfg):
    folder=archive/key
    old=read(folder/'before.json')
    p.set_viewport_size(dict(width=1200,height=960))
    open_item(p,key)
    product=p.evaluate('v.rig.item')
    assert old['hash']!=product['hash'],key+' GLB unchanged'
    actual=root/'collections'/product['category']/key
    assert sha(actual/'model'/'display.glb')[:16]==product['hash']
    assert (actual/'references'/cfg['reference']).is_file()
    assert p.evaluate('galleryIndex.closeups[v.rig.item.id]')==cfg['shots']
    measurements={'all':measure(p)}
    def restore():
        if p.evaluate("v.rig.section!=='all'"):p.evaluate("v.select('all')")
        p.evaluate("v.go('default',true)")
    if product['category']=='consoles' and not key.startswith('lite-'):
        for part in ('body','left','right','dock'):
            p.evaluate('(part)=>v.select(part)',part)
            measurements[part]=measure(p)
        restore()
    assert pose(p,cfg,old['view'])==old['view']
    frame(p,folder/'after.png')
    restore()
    p.set_viewport_size(dict(width=1320,height=822))
    for name,mode,a,expo in [('soft',2,-32,101),('edge',0,82,104),('backlight',0,157,98)]:
        p.evaluate('async i=>{await v.env.choose(i)}',mode)
        p.evaluate('s=>{v.env.adjust(s);v.draw()}',dict(direction=a,brightness=expo))
        frame(p,folder/(name+'.png'))
    p.evaluate("async()=>{await v.env.choose(0);document.querySelector('.viewer-hud').hidden=false}")
    wait(p)
    shots=[]
    for i,shot in enumerate(cfg['shots']):
        zone=shot[8] if len(shot)>8 else 'all'
        p.locator('[data-do=view]').click()
        choice=p.locator('[data-look="'+str(i)+'"]')
        assert choice.inner_text()==shot[0]
        choice.click()
        wait(p)
        record=p.evaluate("""()=>{
          const view=v.view
          return {focus:view.pose.focus.toArray().map(a=>a*1000),zoom:view.pose.zoom,
              region:v.rig.section,err:v.r.getContext().getError()}
        }""")
        assert record['region']==zone and record['err']==0,record
        assert math.dist(shot[1:4],record['focus'])<.1 and record['zoom']>1,record
        record['name']=shot[0]
        p.evaluate("document.querySelector('.viewer-hud').hidden=true")
        frame(p,folder/('look-'+str(i)+'.png'))
        if not ARGS.quick or i==0:
            record['png']=enlarged(p,folder/('4k-'+str(i)+'.png'))
        if len(shot)>9:
            width=frame_width(p)
            assert width+.05>=shot[9],(key,i,width,shot[9])
            p.set_viewport_size(dict(width=390,height=844))
            wait(p)
            narrow=frame_width(p)
            assert abs(narrow-max(shot[7],shot[9]))<.05,(key,i,narrow,shot[9])
            p.set_viewport_size(dict(width=1320,height=822))
            wait(p)
            assert abs(frame_width(p)-width)<.05,(key,i,'rotated')
            record['frameMm']={'landscape':round(width,3),'portrait':round(narrow,3)}
        p.evaluate("document.querySelector('.viewer-hud').hidden=false")
        if i==0:
            p.evaluate("v.view.orbit(38,-12);v.view.zoomAt(1.15);v.draw()")
            wait(p)
            assert p.evaluate("v.view.pose.zoom")>record['zoom']
        p.locator('[data-do=reset]').click()
        wait(p)
        assert p.evaluate("v.view.pose.zoom===1&&v.rig.section==='all'")
        shots.append(record)
    assert not p.evaluate("v.r.getContext().isContextLost()")
    (folder/'measure.json').write_text(json.dumps(dict(before=old['hash'],glb=product['hash'],blend=sha(actual/'source/master.blend'),
        config=sha(studies/(key+'.json')),name=product['info']['name'],edition=product['info']['edition'],
        category=product['category'],dim=measurements,shots=shots,site=sha(root/'runtime/gallery.js')),indent=2,ensure_ascii=False),encoding='utf8')
    print('Verified',key,product['hash'],len(shots),measurements['all']['size'],flush=True)

def comparison(p,key,cfg):
    folder=archive/key
    measure_file=folder/'measure.json'
    data=read(measure_file)
    ref=root/'collections'/data['category']/key/'references'/cfg['reference']
    src=escape(ref.as_uri())
    crop=cfg['crop']
    main=folder/'proof.html'
    label=escape(data['name']+'　·　'+data['edition'])
    def part(title,photo):
        return '<figure><img src="'+photo+'"><figcaption>'+title+'</figcaption></figure>'
    content=part('实物参考　/　'+escape(ref.name),src)+part('精修前　/　'+data['before'][:8],(folder/'before.png').as_uri())+part('精修后　/　'+data['glb'][:8],(folder/'after.png').as_uri())
    macros=''.join(part(escape(s['name']),(folder/('look-'+str(i)+'.png')).as_uri()) for i,s in enumerate(data['shots'][:3]))
    main.write_text("""<!doctype html><meta charset=utf-8><style>
    *{margin:0;box-sizing:border-box}body{background:#121317;color:#ebedf2;padding:26px 32px 24px;font:16px 'Segoe UI','Microsoft YaHei',sans-serif}
    header,footer{display:flex;justify-content:space-between;align-items:center;gap:36px}
    header{font-size:23px;font-weight:600;padding:0 1px 21px}
    span,footer{font:15px 'Segoe UI','Microsoft YaHei';color:#afb3c0;line-height:1.68}
    section{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:9px}
    figure{position:relative;overflow:hidden;height:417px;background:#f7f7f8;border-radius:7px}
    img{height:100%;width:100%;display:block;object-fit:contain}
    figcaption{position:absolute;bottom:12px;left:12px;background:#17181ae0;color:white;padding:6px 11px;border-radius:6px;font:15px 'Segoe UI','Microsoft YaHei'}
    .macro{margin-top:10px}.macro figure{height:300px;background:#212229}.macro img{object-fit:cover}
    footer{padding:17px 0 0;align-items:baseline}footer div{max-width:74%}
    </style><header>"""+label+"""<span>私人数字收藏馆　 /　 版本对照</span></header><section>"""+content+"""</section><section class="macro">"""+macros+"""</section><footer><div>"""+escape(cfg['view'])+"""</div><span>前后使用同一机位　·　Three.js 离线实拍</span></footer>""",encoding='utf8')
    p.set_viewport_size(dict(width=1630,height=520))
    p.goto(main.as_uri(),wait_until='load')
    p.evaluate("""async ([crop,clip])=>{
      await Promise.all([...document.images].map(i=>i.decode()))
      const img=document.images[0]
      const [x,y,w,h]=crop??[0,0,img.naturalWidth,img.naturalHeight]
      if(x<0||y<0||x+w>img.naturalWidth+1||y+h>img.naturalHeight+1)throw Error('outside '+img.naturalWidth+' x '+img.naturalHeight)
      const f=img.parentElement,k=Math.min(f.clientWidth/w,f.clientHeight/h)
      Object.assign(img.style,{position:'absolute',width:img.naturalWidth*k+'px',height:img.naturalHeight*k+'px',left:((f.clientWidth-w*k)/2-x*k)+'px',top:((f.clientHeight-h*k)/2-y*k)+'px'})
      if(clip){
        const pc=(n,size)=>100*n/size+'%'
        img.style.clipPath='inset('+[pc(y,img.naturalHeight),pc(img.naturalWidth-x-w,img.naturalWidth),pc(img.naturalHeight-y-h,img.naturalHeight),pc(x,img.naturalWidth)].join(' ')+')'
      }
    }""",[crop,cfg.get('clipReference',False)])
    output.mkdir(parents=True,exist_ok=True)
    art=output/(key+'.png')
    p.screenshot(path=art,full_page=True)
    rows=[(t,checks/key/(t+'.png')) for t in ['front','back','top','bottom','left','right','studio0','studio1']]
    rows.extend((t,folder/(t+'.png')) for t in ['soft','edge','backlight'])
    rows.extend((s['name'],folder/('look-'+str(i)+'.png')) for i,s in enumerate(data['shots']))
    page(p,'review-'+key,rows,4,405,254)
    assert p.evaluate('Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0)')
    data['sheet']=sha(art)
    measure_file.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('ids',nargs='*')
    parser.add_argument('--quick',action='store_true')
    parser.add_argument('--compose',action='store_true')
    ARGS=parser.parse_args()
    cases={key:read(studies/(key+'.json')) for key in ARGS.ids or sorted(p.stem for p in studies.glob('*.json'))}
    with session((1200,960),gallery=False) as (p,errors):
        if not ARGS.compose:
            launch(p,True)
            for key,cfg in cases.items():original(p,key,cfg)
            launch(p,False)
            for key,cfg in cases.items():revised(p,key,cfg)
        for key,cfg in cases.items():comparison(p,key,cfg)
        assert not errors,errors
