// Join resource checks to the exact revisions used in the offline browser.
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import {loadCatalog} from './check.mjs'
process.chdir(fileURLToPath(new URL('../',import.meta.url)))
const read=file=>JSON.parse(fs.readFileSync(file,'utf8'))
const data=name=>read('.checks/gallery/'+name+'.json')
const sha=file=>createHash('sha256').update(fs.readFileSync(file)).digest('hex')
const index=rows=>Object.fromEntries(rows.map(row=>[row.id,row]))
const {catalog}=loadCatalog()
// Preserve the frozen measurements alongside the live, per-edition report.
// Do not pair the archived metrics with replacement image sheets.
if(process.argv.includes('--baseline')){
  const base='.checks/baseline-56/'
  const rows=read(base+'.checks/gallery/evidence.json').all
  const manifest=read(base+'验收/多视角/manifest.json')
  const doc='验收/逐件实测.md'
  const archived=fs.readFileSync(base+doc,'utf8')
  const links=archived.replace('# 逐件实测','# 精修前逐件实测\n\n以下数据和多视角图片均为精修前存档。请在[精修复核](精修复核.md)查看三款奇点联名键盘的现行模型、局部图与最新计时。')
    .replaceAll('](多视角/','](../'+base+'验收/多视角/')
  assert.deepEqual(rows.map(r=>r.id).sort(),catalog.map(o=>o.id).sort())
  for(const row of rows){
    assert.equal(manifest[row.id].glb,row.hash)
    assert.equal(sha(base+'验收/多视角/'+row.id+'.png'),manifest[row.id].sheet)
  }
  const current=fs.readFileSync(doc,'utf8')
  assert(current===archived||current===links,'保留已有的更新版逐件报告')
  if(current!==links)fs.writeFileSync(doc,links)
  console.log('已核对精修前数据与原版图册',rows.length)
  process.exit(0)
}
const assets=index(data('assets')),blends=index(data('blender')),status=index(data('status'))
const actions=data('pointer'),orbit=data('orbit'),audio=index(data('folding'))
const shots=read('验收/多视角/manifest.json')
const run=data('benchmark'), ram=data('memory')
const groups=Object.groupBy(run.items,o=>o.id)
const fields=['blend','glb','ready','preview','review','pointer','sources']
const range=(list,fn=x=>x)=>{
  const a=list.map(fn).sort((l,r)=>l-r)
  return [a[0],a[Math.floor(a.length/2)],a[Math.ceil(a.length*.95)-1],a.at(-1)]
}
const totals=(list,fn)=>list.reduce((n,o)=>n+fn(o),0)
const mb=x=>+(x/1048576).toFixed(1)
const all=[]
for(const {id,hash,category} of catalog){
  const s=status[id],m=assets[id],b=blends[id],mtr=data(id+'/metrics')
  for(const field of fields)assert.ok(s[field],id+' '+field)
  const pair=groups[id]
  assert.equal(pair.length,run.passes,id)
  const a=pair[0],o=orbit[id]
  assert.ok(b.meshes>0&&b.actions>0&&!b.error&&!b.missing.length,id)
  assert.ok(a.fps>0&&a.renders>=run.frames*.9&&pair.every(r=>!r.idle&&r.cache<=76*1048576),id)
  assert.ok(o.turns.length===4&&o.xy<=1.01&&o.z<1&&o.zoom>=16,id)
  const versions=[s.hash,m.hash,mtr.hash,actions[id].glb,o.glb,shots[id].glb,...pair.map(r=>r.glb)]
  if(category==='headphones')versions.push(audio[id].glb)
  for(const h of versions)assert.equal(h,hash,id+' stale proof')
  assert.equal(sha('验收/多视角/'+id+'.png'),shots[id].sheet,id)
  assert.ok(shots[id].views>=12,id)
  all.push({id,name:s.name,category,hash,views:shots[id].views,nodes:m.nodes,tri:m.triangles,materials:m.materials,
    images:m.images,refs:m.references,glb:m.glbBytes,blend:m.blendBytes,meshes:b.meshes,packed:b.images,external:b.external.length,
    joints:mtr.joints,angles:o.samples,ms:a.ms,fps:a.fps,p95:a.p95_ms,cache:a.cache})
}
const total=k=>totals(all,r=>r[k])
const sum={n:all.length,glbMiB:mb(total('glb')),blendMiB:mb(total('blend')),tri:total('tri'),images:total('images'),references:total('refs'),
  meshes:total('meshes'),packed:total('packed'),external:total('external'),views:total('views'),joints:total('joints'),angleChecks:total('angles'),
  perf:{browser:run.browser,gpu:run.adapter,resolution:run.size,passes:run.passes,frames:run.frames,
    fps:range(all,r=>r.fps),p95:range(all,r=>r.p95),ms:range(all,r=>r.ms),
    worst:all.toSorted((a,b)=>a.fps-b.fps)[0].id,
    below60:all.filter(a=>a.fps<60).map(a=>a.id),cacheMiB:mb(Math.max(...run.items.map(a=>a.cache))),after:run.afterExit},
  ram:{samples:ram.length,private:range(ram,r=>mb(r.private)),dedicated:range(ram,r=>mb(r.dedicated)),
    exit:ram.filter(r=>r.id==='exit').map(r=>[mb(r.private),mb(r.dedicated)])}}
const lines=['# 逐件实测','','[返回验收报告](验收报告.md)　·　[工程与图源](../制作进度.md)','','点击名称看同一版本的多视角截图。图像数是 GLB 内嵌图像数量，网格数按 Blender 场景中的网格对象计。活动节点包括按键、旋转件、屏幕和灯效等。不同产品的网格拆分不同，数字不代表外观相似度。','',
  '计时来自 '+run.size.join(' × ')+' 的离线浏览器首轮。进入单品至可见后两个动画帧的耗时包含加载和渲染。旋转先预热 10 帧再统计 '+run.frames+' 个帧间隔。P95 表示约 95% 的帧间隔不超过该数值。','',
  '| 藏品 | 源网格 | GLB 三角面 | 内嵌图像 | 活动节点 | GLB MiB | 进入 ms | 旋转 FPS | P95 ms |','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
for(const o of all)lines.push('| ['+o.name+'](多视角/'+o.id+'.png) | '+[o.meshes,o.tri,o.images,o.joints,mb(o.glb),o.ms,o.fps,o.p95].join(' | ')+' |')
fs.writeFileSync('验收/逐件实测.md',lines.join('\n')+'\n')
fs.writeFileSync('.checks/gallery/evidence.json',JSON.stringify({sum,all},null,2))
console.log(JSON.stringify(sum))
