import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import type {Item} from '../data/catalog'

const pending=new Map<string,(value:string)=>void>()
const loading=new Map<string,Promise<ArrayBuffer>>()
const cache=new Map<string,ArrayBuffer>()
let used=0
const maxBytes=76*1024*1024

window.galleryDeliver=(name,data)=>pending.get(name)?.(data)
function unpack(name:string,version:string){
  return new Promise<string>((resolve,reject)=>{
    const el=document.createElement('script')
    const clean=()=>{pending.delete(name);el.remove()}
    pending.set(name,value=>{resolve(value);clean()})
    el.src='./runtime/payload/'+name+'.js?v='+version
    el.onerror=()=>{clean();reject(Error('找不到本地资源 '+name))}
    el.onload=()=>{if(pending.has(name)){clean();reject(Error('文件未完整加载 '+name))}}
    document.head.append(el)
  }).then(async encoded=>{
    const str=atob(encoded),data=new Uint8Array(str.length)
    for(let i=0;i<str.length;i++)data[i]=str.charCodeAt(i)
    const stream=new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip'))
    return await new Response(stream).arrayBuffer()
  })
}
export function readBytes(name:string,version:string):Promise<ArrayBuffer>{
  const old=cache.get(name)
  if(old){
    cache.delete(name);cache.set(name,old)
    return Promise.resolve(old)
  }
  const p=loading.get(name)
  if(p)return p
  const result=unpack(name,version).then(bytes=>{
    cache.set(name,bytes);used+=bytes.byteLength
    while(used>maxBytes&&cache.size){
      const first=cache.keys().next().value!
      used-=cache.get(first)!.byteLength;cache.delete(first)
    }
    return bytes
  }).finally(()=>loading.delete(name))
  loading.set(name,result)
  return result
}
export const cacheBytes=()=>used
const loader=new GLTFLoader()
export async function loadProduct(item:Item){
  if(!item.hash)throw Error('这件藏品还没有可用的三维模型')
  const data=await readBytes(item.id,item.hash)
  const asset=await loader.parseAsync(data,'')
  return asset.scene
}
export function disposeModel(root:T.Object3D){
  const geometries=new Set<T.BufferGeometry>(),materials=new Set<T.Material>(),textures=new Set<T.Texture>()
  root.traverse(o=>{
    if(!(o instanceof T.Mesh))return
    geometries.add(o.geometry)
    for(const m of Array.isArray(o.material)?o.material:[o.material])materials.add(m)
  })
  for(const m of materials){
    for(const t of Object.values(m))if(t instanceof T.Texture)textures.add(t)
    m.dispose()
  }
  for(const t of textures){
    const img=t.source.data
    t.dispose()
    if(typeof ImageBitmap!=='undefined'&&img instanceof ImageBitmap)img.close()
  }
  for(const g of geometries)g.dispose()
  root.removeFromParent()
}
