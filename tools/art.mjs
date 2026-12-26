// Edition-aware checks. Asset creation, web interaction and art review are distinct.
import {audit,loadCatalog} from './check.mjs'
import {fileURLToPath} from 'node:url'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import fs from 'node:fs'
process.chdir(fileURLToPath(new URL('../',import.meta.url)))
const {catalog,closeups}=loadCatalog()
const read=(f,alt=null)=>fs.existsSync(f)?JSON.parse(fs.readFileSync(f,'utf8').replace(/^\uFEFF/,'')):alt
const sha=f=>fs.existsSync(f)?createHash('sha256').update(fs.readFileSync(f)).digest('hex'):''
const root='.checks/baseline-56/'
const old=read(root+'.checks/gallery/status.json')
const game=new Map(catalog.map(i=>[i.id,i]))
const gallery='.checks/gallery/'
const base=new Map(old.map(i=>[i.id,i]))
const previous=['xbox-ghost-cipher','made68-eva01','deathadder4-eva01']
const centauri=['centauri80-rei','centauri80-mari','centauri60-asuka']
const focus=[...previous,...centauri]
const list=[...focus,...catalog.map(i=>i.id).filter(id=>!focus.includes(id))]
assert.equal(game.size,56)
assert.deepEqual([...game.keys()],[...base.keys()])
const stages=Object.groupBy(list.slice(focus.length),id=>game.get(id).category)
assert.deepEqual(Object.fromEntries(Object.entries(stages).map(([k,x])=>[k,x.length])),{keyboards:5,mice:8,controllers:29,consoles:4,headphones:4})
const labels={keyboards:'键盘',mice:'鼠标',controllers:'手柄',consoles:'游戏机',headphones:'耳机'}
const pointer=read(gallery+'pointer.json'),orbit=read(gallery+'orbit.json')
const pages=read('验收/多视角/manifest.json')
const signed=read('tools/visual-review.json',{})
const args=process.argv.slice(2)
const complete=args[0]==='--final'
const sign=args[0]==='--reviewed'?args.slice(1):[]
assert(sign.every(id=>game.has(id)))
const now=sha('runtime/gallery.js')
const onlyTrio=args[0]==='--centauri'
const light=read(gallery+'lighting.json',{})
const keychecks=read('.checks/keyboards/audit.json',[])
const entries=read(gallery+'centauri/entry.json',[])
const timing=read(gallery+'centauri-speed.json')
function checkBoard(id,folder,pad,proof){
  const item=game.get(id)
  const fit=read('.checks/keyboards/'+id+'/fit.json')
  const folder0=folder+'caps/'
  const keys=read(folder0+'pointer.json'),photos=read(folder0+'photos.json')
  const n=id.startsWith('centauri80')?79:66, hasOLED=n===79
  const summary=audit(item)
  const inspection=keychecks.find(o=>o.id===id)
  const sources=read(pad+'references/sources.json')
  assert.equal(summary.references,Object.keys(sources).length)
  for(const [name,url] of Object.entries(sources)){
    assert.ok(fs.statSync(pad+'references/'+name).size>0,name)
    assert.match(url,/^https?:\/\//)
  }
  assert.equal(sha(root+pad+'model/display.glb').slice(0,16),proof.before)
  assert.ok(sha(root+pad+'source/master.blend'))
  assert.equal(fit.blend,proof.blend)
  assert.equal(fit.keys,n)
  assert.equal(fit.samples,5)
  assert.deepEqual(fit.controls,{press:5,dial:24})
  assert.equal(fit.textures,summary.images)
  assert.deepEqual(fit.overlap,[])
  assert.equal(inspection.keys,n)
  assert.equal(inspection.bytes,summary.glbBytes)
  assert.deepEqual(inspection.degenerate,[])
  assert.deepEqual(inspection.collisions,[])
  for(const [i,j] of [0,2,1].entries())assert(Math.abs(fit.dims[i]-proof.dim.all.size[j])<=.011,id+' dimension mismatch')
  assert.equal(summary.actions.press,n+1)
  assert.equal(summary.actions.dial,1)
  assert.equal(!!summary.actions.screen,hasOLED)
  assert.ok(keys.dial&&!!keys.oled===hasOLED)
  assert.equal(keys.hash,item.hash)
  assert.equal(keys.site,now)
  assert.equal(keys.buttons.length,n+1)
  assert.equal(new Set(keys.buttons.map(b=>b.id)).size,n+1)
  assert.equal(keys.buttons.filter(b=>b.label==='功能键').length,1)
  for(const b of keys.buttons){
    assert.ok(b.return&&b.onCanvas&&b.label===b.tip,id+' '+b.id)
    assert.ok(Math.abs(b.mm-(b.label==='功能键'?1.24:3.47))<.005)
  }
  assert.equal(light[id].hash,item.hash)
  assert.ok(light[id].painted>=2&&light[id].emitters>0)
  assert.equal(photos.key,id)
  assert.equal(photos.old,proof.before)
  assert.equal(photos.new,item.hash)
  assert.equal(photos.site,now)
  assert.equal(photos.control,game.get('made68-eva01').hash)
  assert.equal(photos.sheet,sha('验收/精修对照/'+id+'-局部.png'))
  assert.equal(pages[id].sheet,sha('验收/多视角/'+id+'.png'))
  assert.notEqual(photos.on,photos.off)
  for(const k of hasOLED?['on','off','standby']:['on','off'])assert.equal(photos[k],sha(folder0+k+'.png'))
  for(const [i,s] of proof.shots.entries()){
    const img=fs.readFileSync(folder+'4k-'+i+'.png')
    assert.equal(img.readUInt32BE(16),3840)
    assert.equal(img.readUInt32BE(20),2160)
    assert.equal(s.png,createHash('sha256').update(img).digest('hex'))
    const w=closeups[id][i][9]
    assert(s.frameMm.portrait>=w-.05&&s.frameMm.landscape>=w-.05&&s.err===0,s.name)
  }
  assert.deepEqual(entries.map(r=>r.size),[[1536,960],[390,844]])
  for(const entry of entries){
    const check=entry.items.find(r=>r.id===id)
    assert.equal(check.glb,item.hash)
    assert.equal(check.looks,proof.shots.length)
    assert.equal(check.fields,Object.values(item.info).filter(Boolean).length)
    const art=gallery+'centauri/'
    for(const [name,k] of [['cards',entry.cards],[id+'-detail',check.detail],[id+'-default',check.whole]]){
      assert.equal(sha(art+name+'-'+entry.size[0]+'.png'),k)
    }
    if(entry.touch){
      assert.equal(check.portrait.length,check.looks)
      check.portrait.forEach((k,i)=>assert.equal(sha(art+'framed/'+id+'-'+i+'.png'),k))
    }
  }
  const runs=timing.items.filter(t=>t.id===id)
  assert.equal(runs.length,timing.passes)
  assert.ok(runs.every(t=>t.glb===item.hash&&t.idle===0))
  assert.ok(runs[0].fps>0&&runs[0].frames===timing.frames)
  return {keys:n,photos:summary.references,glb:summary.glbBytes,images:summary.images,triangles:summary.triangles,runs}
}
const checks=[]
for(const id of list){
  const item=game.get(id),before=base.get(id)
  const src='tools/studies/'+id+'.json',folder='.checks/polish/'+id+'/'
  const record=read(src),proof=read(folder+'measure.json')
  const shot='验收/精修对照/'+id+'.png',pad=before.base
  const preview=read(pad+'preview/render.json')
  const updated=item.hash!==before.hash
  const functional=pointer[id]?.glb===item.hash&&orbit[id]?.glb===item.hash
  const cfg=record&&sha(src)
  const posed=!!(updated&&proof&&proof.glb===item.hash&&proof.before===before.hash&&cfg===proof.config&&
    proof.sheet===sha(shot)&&proof.blend===sha(pad+'source/master.blend')&&
    proof.shots.length>=3&&proof.shots.length===closeups[id]?.length&&
    proof.shots.every((s,i)=>s.png&&s.name===closeups[id][i][0]&&fs.existsSync(folder+'4k-'+i+'.png'))&&
    pages[id]?.glb===item.hash&&preview?.glb===item.hash)
  if(sign.includes(id)){
    assert(updated&&functional&&posed&&proof.site===now,id+' review assets missing')
    signed[id]={glb:item.hash,config:cfg,sheet:proof.sheet}
  }
  const reviewed=posed&&signed[id]?.glb===item.hash&&signed[id].config===cfg&&signed[id].sheet===proof.sheet
  if(complete){
    assert(reviewed&&functional&&proof.site===now,id+' needs current review')
    proof.shots.forEach((s,i)=>assert.equal(s.png,sha(folder+'4k-'+i+'.png')))
    assert.equal(sha(pad+'model/display.glb').slice(0,16),item.hash)
  }
  const row={id,category:item.category,title:before.name,pad,record,proof,updated,functional,posed,reviewed}
  if(centauri.includes(id)){
    if(onlyTrio)assert(reviewed&&functional&&proof.site===now,id+' needs current review')
    if(onlyTrio||complete||sign.includes(id)||(reviewed&&proof.site===now))row.board=checkBoard(id,folder,pad,proof)
  }
  checks.push(row)
}
if(sign.length)fs.writeFileSync('tools/visual-review.json',JSON.stringify(signed,null,2)+'\n')
const count=(rows,key)=>rows.filter(i=>i[key]).length
const lines=['# 逐件精修复核','','[收藏馆](../打开收藏馆.html)　·　[工程与图源](../制作进度.md)　·　[尺寸与口径](尺寸核对.md)　·　[原版验收](验收报告.md)','',
 '每项对照都从本地两版程序载入各自的 GLB，用同一相机方向、焦点、距离和取景范围拍摄。左栏的参考照片保留原始透视，可能有裁切和灯光差异。原始文件在各件 references 目录。4K 是从实时场景导出的 3840 × 2160 帧，清晰度仍然受原图限制。','',
 '建档只统计产品目录。模型改版依据新旧 GLB 文件指纹。操作列只计新模型在浏览器中通过的旋转、聚焦与零件检查。目检列另需模型、源工程、同机位对照、六面、布光及局部图完整并逐件查看，不把原有版本的功能结果计入。','',
 '| 批次 | 建档 | 模型改版 | 新版操作 | 对照与局部 | 已目检 |','|---|---:|---:|---:|---:|---:|']
for(const [label,rows] of [['本次奇点专项',checks.slice(previous.length,focus.length)],['上轮',checks.slice(0,previous.length)],['其余',checks.slice(focus.length)],['合计',checks]]){
  lines.push('| '+[label,rows.length,count(rows,'updated'),rows.filter(i=>i.updated&&i.functional).length,count(rows,'posed'),count(rows,'reviewed')].join(' | ')+' |')
}
const trioRows=checks.filter(o=>centauri.includes(o.id))
if(trioRows.every(o=>o.reviewed&&o.board)){
  const {size,frames,passes,adapter,browser,afterExit}=timing
  const short=adapter.match(/NVIDIA GeForce [^(,]+/)?.[0]?.trim()??adapter
  lines.push('','## 奇点专项实测','',
    '本次范围为绫波丽、真希波·真理与明日香三把键盘。三份模型均保留精修前的源文件、贴图、运行副本和实际画面。其余藏品没有纳入本次精修。','',
    '| 款式 | 普通键 + 功能键 | 旋钮 / 屏幕 | 原图 | 内嵌图 | 4K 局部 | 首次 / 再次进入 ms | 旋转回调 FPS | P95 ms |',
    '|---|---:|---:|---:|---:|---:|---:|---:|---:|')
  for(const a of trioRows){
    const {board:b,id,proof:p}=a
    const [one,two]=b.runs
    lines.push('| '+['['+p.edition+'](精修对照/'+id+'-局部.png)',b.keys+' + 1','1 / '+(id.startsWith('centauri80')?1:0),
      b.photos,b.images,p.shots.length,one.ms+' / '+two.ms,one.fps,one.p95_ms].join(' | ')+' |')
  }
  const total=trioRows.reduce((n,x)=>n+x.board.keys,0)
  const detail=trioRows.reduce((n,x)=>n+x.proof.shots.length,0)
  lines.push('', '在 Steam Blender 中重新打开每份源工程，将打包图像与贴图文件逐字节比对。'+total+' 颗普通键和 3 颗功能键各沿行程取 5 个位置，每个旋钮取 24 个角度。采样位置未检出活动件与邻件相交。网页逐键拾取、按压、回弹，检查其余按键不跟动。对两块角色屏测试亮屏与息屏。旋钮测拖动和滚轮。没有用模型行程推断实体力度或手感。','',
    '[未加测试参数的本地入口](../.checks/gallery/centauri/entry.json)以 1536 × 960 和 390 × 844 打开。搜索奇点、核对七项信息、切换藏品、点击局部、开关灯和复位。'+detail+' 个镜头逐一检查横竖屏与旋转恢复，竖屏另存[触控截图](../.checks/gallery/centauri/framed/)。浏览器在测试时断网，未操作用户桌面，未在实体手机上测试。','',
    '[旋转与切换记录](../.checks/gallery/centauri-speed.json)来自无头 Edge '+browser+'，'+short+'，'+size.join(' × ')+'。连续轮换 '+passes+' 轮，首轮各取 '+frames+' 个预热后的动画帧间隔。FPS 和 P95 记录浏览器回调节奏，未测显示器实际呈现和长时间温升。两次退出后保留的几何对象数分别为 '+afterExit.map(r=>r.geometries).join('、')+'，纹理数为 '+afterExit.map(r=>r.textures).join('、')+'。对象数不能换算为物理显存。','',
    '三把键盘的外形以公开尺寸和可见结构校准。临摹图案、磨砂透光、色彩、微刻、内部尺寸等偏差见各自的资料页。当前工作暂停在明日香。')
}
const sizes=['# 尺寸核对','','[逐件精修](精修复核.md)　·　[工程索引](../制作进度.md)','',
 '测量对象是静止、未操作的 GLB，逐点乘上完整节点变换，取最大最小坐标差，单位为毫米。默认顺序为横向、竖向、前后向。键鼠按宽、长或深、高重排。主机默认含两侧手柄，不含独立底座。含弧面和突起。标称值与实测口径无法对应的轴保留空缺。百分比按每一轴相对标称值取绝对误差。','',
 '| 藏品 | 标称 mm | 模型 mm | 偏差 | 口径及依据 |','|---|---|---|---|---|']
for(const [label,set] of [['三款奇点联名',trioRows],['上轮精修',checks.slice(0,previous.length)],...Object.entries(labels).map(([k,v])=>['其余 · '+v,checks.slice(focus.length).filter(i=>i.category===k)])]){
  lines.push('','## '+label,'')
  for(const a of set){
    const {id,record:r,proof:p,title,pad}=a
    const flag=a.reviewed?'已目检':a.posed?'待目检':a.updated?'待出图':'待精修'
    lines.push('### '+title+'　·　'+flag,'')
    if(!a.posed){lines.push('[现有资料](../'+pad+'references/README.md)','');continue}
    const f='../.checks/polish/'+id+'/'
    const links=p.shots.map((s,i)=>'['+s.name+']('+f+'4k-'+i+'.png)').join(' · ')
    const macro=centauri.includes(id)?' · [同倍率局部](精修对照/'+id+'-局部.png) · [开灯]('+f+'caps/on.png) · [关灯]('+f+'caps/off.png) · [逐键]('+f+'caps/pointer.json) · [几何](../.checks/keyboards/'+id+'/fit.json)':''
    lines.push('[三方对照](精修对照/'+id+'.png)'+macro+' · [六面与布光](../.checks/gallery/review-'+id+'.png) · [原图](../'+pad+'references/'+encodeURIComponent(r.reference)+') · [资料](../'+pad+'references/README.md) · [测量]('+f+'measure.json)','',
      r.work,'',r.limit,'','4K 局部图　'+links,'')
    const mm=p.dim[r.measure||'all'].size
    const axis=r.axes||(['keyboards','mice'].includes(a.category)?[0,2,1]:[0,1,2])
    const actual=axis.map(i=>mm[i])
    const targets=r.nominal||[null,null,null]
    const diff=actual.map((n,i)=>targets[i]?(Math.abs(n-targets[i])/targets[i]*100).toFixed(2)+'%':'—')
    sizes.push('| '+[title,targets.map(n=>n||'—').join(' × '),actual.join(' × '),diff.join(' / '),(r.basis||'未取得可直接核对的实物三轴值。')+'[资料](../'+pad+'references/README.md)'].join(' | ')+' |')
  }
}
fs.writeFileSync('验收/精修复核.md',lines.join('\n')+'\n')
fs.writeFileSync('验收/尺寸核对.md',sizes.join('\n')+'\n')
console.log(lines.slice(10,14).join('\n'))
