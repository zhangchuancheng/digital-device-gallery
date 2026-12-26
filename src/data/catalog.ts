export const fields={name:'产品名称',brand:'品牌',model:'型号',edition:'具体版本',color:'配色',work:'联名作品',series:'限定系列'}
// Name, focus in local millimetres, pitch / yaw / roll in degrees, short side in mm, optional subassembly and minimum horizontal span in mm.
export type Closeup=[string,number,number,number,number,number,number,number,('all'|'body'|'left'|'right'|'dock')?,number?]
export type Info=Record<keyof typeof fields,string>
export type Item={id:string,category:string,order:number,info:Info,hash:string|null,image:string|null}
export const categories:Record<string,string>={keyboards:'键盘',mice:'鼠标',consoles:'游戏机',controllers:'手柄',headphones:'耳机',handhelds:'掌机',others:'其他'}
declare global{
  interface Window{
    galleryIndex:{catalog:Item[],hdr:Record<string,string>,closeups:Record<string,Closeup[]>}
    galleryDeliver:(name:string,encoded:string)=>void
  }
}
export const catalog=window.galleryIndex.catalog
export const byId=new Map(catalog.map(x=>[x.id,x]))
export const normalize=(s:string)=>s.toLowerCase().normalize('NFKC').replace(/[\s·（）()：:\-_/]+/g,'')
export const escapeHTML=(s:string)=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'","&#39;")
export const brand=(i:Item)=>i.info.brand.split(' ')[0]
export function edition(i:Item){
  const {edition,color,work}=i.info
  if(i.id==='v2-white')return '白色 · 系列待确认'
  if(i.id==='dualsense-indigo')return '净彩靛青 · 配色待确认'
  if(i.id.startsWith('dualsense-')||i.id.startsWith('xbox-')||i.id==='edge-midnight'||i.id==='qc-ultra-plum')return edition
  if(!work)return edition.includes(color)?edition:edition+' · '+color
  if(i.id==='ev63-shell-core')return work+' · '+edition
  return (work==='新世纪福音战士'?'EVA · ':'')+edition
}
export const itemsOf=(type:string)=>catalog.filter(x=>!type||x.category===type)
export const fmt=(n:number)=>String(n).padStart(2,'0')
