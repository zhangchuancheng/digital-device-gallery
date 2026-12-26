import fs from 'node:fs'
import path from 'node:path'
import {fileURLToPath} from 'node:url'
import {createHash} from 'node:crypto'
import {gunzipSync} from 'node:zlib'
import assert from 'node:assert/strict'

const root=fileURLToPath(new URL('..',import.meta.url))
const read=file=>fs.readFileSync(path.join(root,file))
const sha=b=>createHash('sha256').update(b).digest('hex')
export function loadCatalog(){
  const source=read('runtime/catalog.js').toString()
  return JSON.parse(source.slice(source.indexOf('=')+1,source.lastIndexOf(';')))
}
export function checkInfo({id,info,category}){
  assert.match(id,/^[a-z0-9-]+$/)
  assert.match(category,/^[a-z]+$/)
  assert.deepEqual(Object.keys(info).sort(),['brand','color','edition','model','name','series','work'])
  for(const [key,val] of Object.entries(info)){
    assert.equal(typeof val,'string',key)
    if(!['series','work'].includes(key))assert.ok(val.trim(),id+' 缺少 '+key)
  }
}
function checkEnvelope(id,hash,bytes){
  const data=read('runtime/payload/'+id+'.js').toString()
  const start='// '+hash+'\nwindow.galleryDeliver("'+id+'","'
  assert.ok(data.startsWith(start)&&data.endsWith('");\n'),'运行资源版本过旧，请重建 '+id)
  assert.equal(sha(bytes).slice(0,16),hash,id)
  const uncompressed=gunzipSync(Buffer.from(data.slice(start.length,-4),'base64'))
  assert.ok(uncompressed.equals(bytes),'离线副本与源文件不同 '+id)
}
export function glb(bytes){
  assert.equal(bytes.toString('ascii',0,4),'glTF')
  assert.equal(bytes.readUInt32LE(4),2)
  assert.equal(bytes.readUInt32LE(8),bytes.length)
  const size=bytes.readUInt32LE(12)
  assert.equal(bytes.toString('ascii',16,20),'JSON')
  const obj=JSON.parse(bytes.subarray(20,20+size))
  assert.equal(obj.asset.version,'2.0')
  assert.equal(obj.buffers.length,1)
  assert.ok(!obj.buffers[0].uri&&obj.buffers[0].byteLength<=bytes.length-size-28)
  assert.ok(obj.nodes.length&&obj.scenes.length&&obj.meshes.length&&obj.materials.length)
  const actions={},parts=[]
  for(const {extras:e} of obj.nodes){
    if(!e)continue
    if(e.action)actions[e.action]=(actions[e.action]||0)+1
    if(e.part)parts.push(e.part)
    for(const key of ['move','turn','docked']){
      if(e[key]===undefined)continue
      const n=e[key].split(',').map(Number)
      assert.ok(n.length===(key==='turn'?4:3)&&n.every(Number.isFinite),key)
    }
  }
  for(const img of obj.images||[]){
    assert.ok(img.uri===undefined&&obj.bufferViews[img.bufferView]?.byteLength>0,'贴图未内嵌')
  }
  for(const v of obj.bufferViews){
    assert.ok((v.byteOffset||0)+v.byteLength<=obj.buffers[0].byteLength)
  }
  let tris=0
  for(const mesh of obj.meshes)for(const p of mesh.primitives){
    const pos=obj.accessors[p.attributes.POSITION]
    assert.ok(pos?.count&&pos.min.every(Number.isFinite)&&pos.max.every(Number.isFinite))
    if(p.mode===undefined||p.mode===4)tris+=obj.accessors[p.indices??p.attributes.POSITION].count/3
  }
  return {nodes:obj.nodes.length,meshes:obj.meshes.length,triangles:tris,materials:obj.materials.length,images:obj.images?.length||0,actions,parts:parts.sort(),cover:obj.nodes.some(n=>n.extras?.cover)}
}
export function audit(item, sourcesOnly=false){
  checkInfo(item)
  const {id,hash,image,category}=item,dir='collections/'+category+'/'+id+'/'
  const blend=read(dir+'source/master.blend')
  assert.ok(blend.toString('ascii',0,7)==='BLENDER'||blend.readUInt32LE(0)===0xfd2fb528,'Blender 文件头错误')
  const bytes=read(dir+'model/display.glb')
  checkEnvelope(id,hash,bytes)
  assert.ok(image?.startsWith('./'+dir+'preview/card.webp'))
  const thumb=read(dir+'preview/card.webp')
  assert.equal(thumb.toString('ascii',8,12),'WEBP')
  const proof=JSON.parse(read(dir+'preview/render.json'))
  assert.ok(proof.glb===hash&&proof.image===sha(thumb),'缩略图需要重新渲染 '+id)
  const source=JSON.parse(read(dir+'product.json').toString().replace(/^\uFEFF/,''))
  const {hash:_a,image:_b,...actual}=item
  assert.deepEqual(source,actual)
  const refs=fs.readdirSync(path.join(root,dir,'references'))
  assert.ok(refs.includes('README.md')&&refs.some(f=>f.endsWith('.json')),'缺来源说明 '+id)
  assert.match(read(dir+'references/README.md').toString(),/https?:\/\/|\.json/)
  const imgs=refs.filter(f=>/\.(png|avif|webp|jpe?g)$/i.test(f))
  const textureFiles=fs.readdirSync(path.join(root,dir,'textures')).length
  assert.ok(textureFiles,'纹理为空 '+id)
  if(sourcesOnly){
    const file=refs.find(f=>f.endsWith('.json'))
    const sources=JSON.parse(read(dir+'references/'+file).toString().replace(/^\uFEFF/,''))
    assert.ok(Object.values(sources).some(url=>/^https?:\/\//.test(url)),'缺原图链接 '+id)
  }else assert.ok(imgs.length,'参考图为空 '+id)
  return {id,category,hash,glbBytes:bytes.length,blendBytes:blend.length,thumbBytes:thumb.length,references:imgs.length,textureFiles,...glb(bytes)}
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
  const sourcesOnly=process.argv.includes('--sources-only')
  if(sourcesOnly)console.log('公开版检查图源索引，不校验原始参考照片')
  const {catalog,hdr}=loadCatalog()
  const ids=new Set()
  const rows=[]
  for(const [id,hash] of Object.entries(hdr))checkEnvelope(id,hash,read('environments/'+id+'.hdr'))
  for(const item of catalog){
    try{
      assert.ok(!ids.has(item.id))
      ids.add(item.id)
      const m=audit(item,sourcesOnly)
      rows.push(m)
      console.log(item.id,m.triangles,'tri',m.images,'images',JSON.stringify(m.actions))
    }catch(e){console.error(item.id,e.message);process.exitCode=1}
  }
  assert.equal(new Set(rows.map(r=>r.hash)).size,rows.length,'存在完全相同的 GLB')
  console.log(rows.length+'/'+catalog.length+' 件通过资源检查')
  fs.mkdirSync(path.join(root,'.checks/gallery'),{recursive:true})
  fs.writeFileSync(path.join(root,'.checks/gallery',sourcesOnly?'assets-public.json':'assets.json'),JSON.stringify(rows,null,2))
}
