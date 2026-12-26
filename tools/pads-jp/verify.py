"""Read-only quality checks for exported DualSense and Nintendo controller assets."""
from pathlib import Path
import sys,bpy,json,struct,math,hashlib
import numpy as np

root=Path(__file__).resolve().parents[2]
out=root/'.checks'/'pads-jp'
out.mkdir(exist_ok=True,parents=True)
selected=[n for n in sys.argv[sys.argv.index('--')+1:] if not n.startswith('--')] if '--' in sys.argv else []
models=sorted((root/'collections'/'controllers').glob('*/source/master.blend'))
rows=[]
for file in models:
    base=file.parents[1]
    name=base.name
    if not name.startswith(('pro-','pro2-','dualsense-','edge-')):continue
    if selected and name not in selected:continue
    sony=name.startswith(('dualsense','edge'))
    second=name.startswith('pro2-')
    edge=name.startswith('edge')
    nominal=np.array((160,106,66) if sony else (148,105,60.2) if second else (152,106,60),dtype='f')
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
    assert all(i.packed_file for i in bpy.data.images if i.source=='FILE' and i.users)
    assert bpy.context.scene.unit_settings.system=='METRIC'
    bounds=[]
    for obj in bpy.context.scene.objects:
        if obj.type!='MESH':continue
        coords=np.empty(len(obj.data.vertices)*3,dtype='f')
        obj.data.vertices.foreach_get('co',coords)
        m=np.array(obj.matrix_world,dtype='f')
        v=(coords.reshape(-1,3)@m[:3,:3].T+m[:3,3])[:,[0,2,1]]*1000
        assert np.isfinite(v).all(),(name,obj.name)
        bounds.append([v.min(axis=0),v.max(axis=0)])
    bounds=np.array(bounds)
    extent=bounds[:,1].max(axis=0)-bounds[:,0].min(axis=0)
    glb=(base/'model'/'display.glb').read_bytes()
    assert glb[:4]==b'glTF' and len(glb)==struct.unpack_from('<I',glb,8)[0]
    doc=json.loads(glb[20:20+struct.unpack_from('<I',glb,12)[0]])
    assert all('bufferView' in im and 'uri' not in im for im in doc['images'])
    actions=[n.get('extras',{}) for n in doc['nodes'] if n.get('extras',{}).get('action')]
    labels=[a['label'] for a in actions if a['action']=='press']
    sticks=[a['label'] for a in actions if a['action']=='stick']
    assert sorted(sticks)==['L','R']
    assert sorted(labels)==sorted(['Left','Up','Down','Right']+(
        ['Square','Triangle','Cross','Circle','Create','Options','PS','Mute','Touchpad','L1','R1','L2','R2']+
        (['Fn L','Fn R','LB','RB','RELEASE','L2 stop','R2 stop'] if edge else []) if sony else
        ['A','B','X','Y','+','−','SYNC','L','R','ZL','ZR','HOME','Capture']+(['C','GL','GR'] if second else [])))
    assert sum(a['action']=='rgb' for a in actions)==2
    for a in actions:
        if a.get('label') in ('L2','R2','ZL','ZR'):assert len(a['turn'].split(','))==4
    issues=[]
    if max(abs(extent-nominal))>.7:issues.append('dimensions')
    code=hashlib.sha256(glb).hexdigest()[:16]
    verified=(out/(name+'-web.json')).exists() and json.loads((out/(name+'-web.json')).read_text())['hash']==code
    if not verified:issues.append('screenshots stale')
    pairs=json.loads((base/'references'/'sources.json').read_text(encoding='utf8'))
    assert all((base/'references'/filename).exists() and url.startswith('https://') for filename,url in pairs.items()),name
    hits_file=out/(name+'-hits.json')
    hits=json.loads(hits_file.read_text()) if hits_file.exists() else {}
    checks=hits.get('controls',{})
    picked=(hits.get('hash')==code and len(checks)==len(labels)+2 and all(checks.values()))
    if '--press' in sys.argv and not picked:issues.append('pointer stale')
    row=dict(id=name,hash=code,references=len(pairs),tested_controls=len(checks) if picked else 0,blend_packed=True,press=len(labels),sticks=len(sticks),lights=2,nominal=[round(float(v),3) for v in nominal],size_mm=[round(float(k),3) for k in extent],issues=issues)
    print('FIT',name,row['size_mm'],issues,flush=True)
    rows.append(row)
assert rows and (not selected or len(rows)==len(selected))
(out/('subset.json' if selected else 'assembly.json')).write_text(json.dumps(rows,indent=2),encoding='utf8')
assert not any(r['issues'] for r in rows)
