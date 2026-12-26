import fs from 'node:fs'
import path from 'node:path'
import {fileURLToPath} from 'node:url'
import {createHash} from 'node:crypto'
import {loadCatalog} from './check.mjs'
const root=fileURLToPath(new URL('../',import.meta.url))
process.chdir(root)
const checks='.checks/gallery/'
const read=(file,def={})=>fs.existsSync(file)?JSON.parse(fs.readFileSync(file,'utf8').replace(/^\uFEFF/,'')):def
const sha=f=>fs.existsSync(f)?createHash('sha256').update(fs.readFileSync(f)).digest('hex'):null
const {catalog}=loadCatalog()
const category={keyboards:'键盘',mice:'鼠标',consoles:'游戏机',controllers:'手柄',headphones:'耳机'}
const labels={blend:'源工程',glb:'实时模型',ready:'离线版本',preview:'模型缩略图',review:'九视图与灯光',pointer:'网页零件操作',sources:'资料记录'}
const pointer=read(checks+'pointer.json')
const sheets=read('验收/多视角/manifest.json')
const result=catalog.map(({id,category,info,hash,image})=>{
  const base='collections/'+category+'/'+id+'/'
  const actual=sha(base+'model/display.glb')?.slice(0,16)
  const done=actual&&actual===hash
  const card=read(base+'preview/render.json')
  const metrics=read(checks+id+'/metrics.json')
  const dirs=['front','back','top','bottom','left','right','iso','default','detail','studio0','studio1','studio2','studio3']
  const review=metrics.hash===hash&&dirs.every(f=>fs.existsSync(checks+id+'/'+f+'.png'))
  return {id,base,category,name:[info.name,info.edition,...(info.edition.includes(info.color)?[]:[info.color])].join(' · '),hash,
    blend:fs.existsSync(base+'source/master.blend'),glb:!!actual,ready:!!done,
    preview:!!(done&&image&&card.glb===actual&&card.image===sha(base+'preview/card.webp')),
    review:!!(done&&review),pointer:!!(done&&pointer[id]?.glb===actual),
    sources:fs.existsSync(base+'references/README.md')}
})
const count=(list,k)=>list.filter(v=>v[k]).length
const args=process.argv.slice(2)
if(args.length){
  const needed=args[0]
  console.log(result.filter(o=>o.ready&&(needed==='render'?(!o.review||!o.preview):!o[needed])&&(!args[1]||o.category===args[1])).map(o=>o.id).join(' '))
}else{
  const lines=['# 制作进度与核验索引','','[启动与维护](README.md)　·　[精修复核与最新实测](验收/精修复核.md)　·　[原版验收](验收/验收报告.md)　·　[原版数据](验收/逐件实测.md)　·　[实物补拍清单](验收/补拍清单.md)\n\n数据来自本机工程、当前离线索引和同一版模型的浏览器实测记录。以文件指纹匹配模型、缩略图和交互测试。此表仅用于制作维护，个人档案内不显示进度。','',
    '| 分类 | 已登记 | '+Object.values(labels).join(' | ')+' |','|---|---:|'+'---:|'.repeat(Object.keys(labels).length)]
  for(const [k,title] of [...Object.entries(category),['','合计']]){
    const list=result.filter(o=>!k||o.category===k)
    lines.push('| '+title+' | '+list.length+' | '+Object.keys(labels).map(key=>count(list,key)).join(' | ')+' |')
  }
  lines.push('','九视图包含六个正交方向、默认斜视、等轴测方向和局部放大。图册另含零件聚焦与灯光对照，初始视角使用深色摄影棚。视角使用长焦透视相机。网页操作按代表性活动件检验，测试通过不能代替实物量测和逐面目检。','',
   '白色雷蛇 V2 Pro 暂按毒蝰几何，净彩蓝暂按 Chroma Indigo。两者须以实物为准。八爪鱼 4《黑神话：悟空》联名款未区分套装或编号。','')
  for(const [k,title] of Object.entries(category)){
    lines.push('## '+title,'','| 产品 | 工程 | 实时模型 | 缩略图 | 视角 | 操作 | 依据、估计及补拍项 |','|---|---|---|---|---|---|---|')
    for(const o of result.filter(x=>x.category===k)){
      const link=(key,t,p)=>o[key]?'['+t+']('+o.base+p+')':'待补'
      const sheet='验收/多视角/'+o.id+'.png'
      const view=o.review?(sheets[o.id]?.glb===o.hash&&fs.existsSync(sheet)?'[查看]('+sheet+')':'已渲染'):'待复测'
      lines.push('| ['+o.name+']('+o.base+'product.json) | '+link('blend','Blender','source/master.blend')+' | '+link('glb','GLB','model/display.glb')+' | '+link('preview','预览','preview/card.webp')+' | '+view+' | '+(o.pointer?'已测':'待复测')+' | '+link('sources','参考与缺口','references/README.md')+' |')
    }
    lines.push('')
  }
  fs.writeFileSync('制作进度.md',lines.join('\n'))
  fs.mkdirSync(checks,{recursive:true})
  fs.writeFileSync(checks+'status.json',JSON.stringify(result,null,2))
  console.log(lines.slice(6,12).join('\n'))
}
