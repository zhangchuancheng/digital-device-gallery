"""Project every independent keycap, exercise actual hit testing, then measure its travel."""
from browser import session,checks,wait
from interact import open_item,angle
import json
with session((1650,900)) as (p,errors):
    rows=[]
    for key in p.evaluate("galleryIndex.catalog.filter(i=>i.category==='keyboards').map(i=>i.id)"):
        open_item(p,key);angle(p,'top')
        result=p.evaluate("""async()=>{
            const {rig,view,canvas}=v,rect=canvas.getBoundingClientRect(),info=[]
            const buttons=[...rig.joints.values()].filter(j=>j.action==='press'&&/^K[0-9]{3}/.test(j.obj.name))
            const start=buttons.map(j=>j.obj.position.clone())
            for(const j of buttons){
              const pos=j.obj.getWorldPosition(view.pivot.position.clone()).project(view.camera)
              const x=Math.round(rect.left+rect.width*(1+pos.x)/2)
              const y=Math.round(rect.top+rect.height*(1-pos.y)/2)
              canvas.dispatchEvent(new PointerEvent('pointermove',{clientX:x,clientY:y,pointerType:'mouse',pointerId:1,bubbles:true}))
              const tip=document.querySelector('.tip')
              info.push({key:j.obj.name,expected:j.obj.userData.label,hit:tip.hidden?'':tip.textContent.split(' · ')[0],visible:document.elementFromPoint(x,y)===canvas})
            }
            for(const j of buttons)rig.press(j,true)
            const until=async test=>{const start=performance.now();while(!test()&&performance.now()-start<1200)await new Promise(r=>requestAnimationFrame(r))}
            await until(()=>buttons.every(j=>j.state.value===1))
            buttons.forEach((j,i)=>{info[i].travel=+(start[i].distanceTo(j.obj.position)*1000).toFixed(2);rig.release(j)})
            await until(()=>buttons.every(j=>j.state.value===0))
            buttons.forEach((j,i)=>info[i].restored=start[i].distanceTo(j.obj.position)<.000001)
            return {id:rig.item.id,hash:rig.item.hash,keys:info}
        }""")
        wrong=[k for k in result['keys'] if not (k['hit']==k['expected'] and k['visible'] and k['restored'] and k['travel']>0)]
        result['bad']=len(wrong)
        rows.append(result)
        print(key,len(result['keys']),'failed',len(wrong),wrong[:2],flush=True)
    (checks/'keys.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf8')
    assert all(len(r['keys'])>60 and not r['bad'] for r in rows)
