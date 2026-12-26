import fs from 'node:fs'
import path from 'node:path'
import { gzipSync } from 'node:zlib'
import { createHash } from 'node:crypto'
import { fileURLToPath } from 'node:url'
const root=fileURLToPath(new URL('../',import.meta.url))
const out=path.join(root,'runtime')
const folders=d=>fs.readdirSync(d,{withFileTypes:true}).filter(i=>i.isDirectory()&&!i.name.startsWith('.')).map(i=>i.name)
function envelope(key,source) {
  if(!fs.existsSync(source))return null
  const bytes=fs.readFileSync(source)
  const hash=createHash('sha256').update(bytes).digest('hex').slice(0,16)
  const target=path.join(out,'payload',key+'.js')
  const header='// '+hash+'\n'
  if(fs.existsSync(target)){
    const fd=fs.openSync(target,'r'),buf=Buffer.alloc(header.length)
    fs.readSync(fd,buf,0,buf.length,0);fs.closeSync(fd)
    if(buf.toString()===header)return hash
  }
  // Classic scripts also work when opened over file://. Decode only the selected object.
  const content=gzipSync(bytes,{level:6}).toString('base64')
  const txt=header+'window.galleryDeliver("'+key+'","'+content+'");\n'
  fs.writeFileSync(target+'.tmp',txt)
  fs.renameSync(target+'.tmp',target)
  return hash
}
export function prepare(){
  const dir=path.join(root,'collections')
  fs.mkdirSync(path.join(out,'payload'),{recursive:true})
  const catalog=[],ids=new Set(),closeups={}
  for(const category of folders(dir)){
    for(const id of folders(path.join(dir,category))){
      const file=path.join(dir,category,id,'product.json')
      if(!fs.existsSync(file))continue
      const item=JSON.parse(fs.readFileSync(file,'utf8').replace(/^\uFEFF/,''))
      if(!/^[a-z0-9-]+$/.test(id)||item.id!==id||item.category!==category||ids.has(id))
        throw Error('请检查藏品目录和唯一标识 '+file)
      ids.add(id)
      const folder=path.dirname(file)
      const hash=envelope(id,path.join(folder,'model','display.glb'))
      const card=path.join(folder,'preview','card.webp')
      const image=fs.existsSync(card)?'./collections/'+category+'/'+id+'/preview/card.webp?v='+fs.statSync(card).size:null
      const brief=path.join(root,'tools','studies',id+'.json')
      if(fs.existsSync(brief)){
        const {shots,id:target}=JSON.parse(fs.readFileSync(brief,'utf8'))
        if(target!==id||!shots.length||shots.some(s=>!s[0]||s.length<8||s[7]<=0||!s.slice(1,8).every(Number.isFinite)||
            (s[9]!==undefined&&(!Number.isFinite(s[9])||s[9]<=0))))
          throw Error('局部视角配置错误 '+id)
        closeups[id]=shots
      }
      catalog.push({...item,hash,image})
    }
  }
  catalog.sort((a,b)=>(a.order??1e9)-(b.order??1e9)||a.id.localeCompare(b.id))
  const hdr={}
  for(const name of ['studio_small_08','pav_studio_03']){
    hdr[name]=envelope(name,path.join(root,'environments',name+'.hdr'))
    if(!hdr[name])throw Error('缺少环境文件 '+name)
  }
  fs.writeFileSync(path.join(out,'catalog.js'),'window.galleryIndex='+JSON.stringify({catalog,hdr,closeups})+';\n')
  console.log('档案 '+catalog.length+' · 模型 '+catalog.filter(x=>x.hash).length+' · 预览 '+catalog.filter(x=>x.image).length)
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url))prepare()
