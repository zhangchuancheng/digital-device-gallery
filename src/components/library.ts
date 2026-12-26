import {catalog,categories,itemsOf,escapeHTML as clean,normalize,edition,brand,type Item,fields} from '../data/catalog'
import {btn,icon,one,many,pressed} from './icons'

type Filter='brand'|'work'|'series'
const filters:Filter[]=['brand','work','series']
const sortOptions=['收藏顺序','名称排序','品牌排序','类型排序','型号排序']
const searchNames:Record<string,string>={
  'lite-turquoise':'小绿','dualsense-indigo':'净彩蓝色','apex4-wukong':'黑猴',
  'momentum4-80':'大馒头4','momentum4-white':'大馒头4'
}
const fmt=(v:string)=>v.replace('新世纪福音战士','新世纪福音战士 EVA')
function option(key:string,values:string[]){
  const title=key==='sort'?'排序':fields[key as Filter]
  const all=key==='sort'?values:['全部'+title,...values.map(s=>fmt(s))]
  return '<label class="picker" data-kind="'+key+'">'+(key==='sort'?icon('sort'):'')+
    '<span>'+title+'</span>'+icon('down')+'<select aria-label="'+title+'" id="f-'+key+'">'+
    all.map((s,k)=>'<option value="'+(key==='sort'?String(k):clean(values[k-1]||''))+'">'+clean(s)+'</option>').join('')+'</select></label>'
}
function figure(item:Item){
  const {id,info,image,category,hash}=item
  const product=info.name
  const alt=info.brand+' '+info.name+' '+info.edition
  return '<button data-product="'+id+'" class="object '+category+'" aria-label="'+clean(alt)+'" '+(!hash?'disabled':'')+'>'+
    '<span class="visual">'+(image?'<img alt="" loading="lazy" draggable="false" decoding="async" src="'+image+'">':'<small>'+(hash?'预览待渲染':'尚无模型')+'</small>')+'</span>'+
    '<span class="caption"><span class="brand">'+clean(brand(item))+'</span>'+
    '<strong>'+clean(product)+'</strong><span class="edition">'+clean(edition(item))+'</span></span>'+
    '<span class="reveal">'+icon('open')+'</span></button>'
}

export class Library{
  readonly host=one('#library')
  private tabs:string[]
  private filter=''
  private query:HTMLInputElement
  private dark=true
  private scroll=0
  private selected=''
  results:Item[]=[]
  constructor(visit:(id:string)=>void){
    try{this.dark=localStorage.getItem('gallery:theme')!=='light'}catch{}
    this.tabs=['',...Object.keys(categories).filter(c=>itemsOf(c).length)]
    const opts=filters.map(key=>option(key,Array.from(new Set(catalog.map(i=>i.info[key]).filter(Boolean))))).join('')
    this.host.innerHTML='<header class="topline"><div class="identity">'+icon('mark')+'<h1>数码收藏馆</h1></div>'+
      '<nav aria-label="藏品类别">'+this.tabs.map(key=>'<button data-filter="'+key+'">'+(categories[key]||'全部')+' <small>'+itemsOf(key).length+'</small></button>').join('')+
      '</nav><div class="quick">'+btn('theme','sun','浅色模式')+'</div></header>'+
      '<div class="filters"><div class="filter-set">'+opts+'<button data-do="clear" hidden>清除筛选</button></div>'+
      '<div class="choices"><label class="query">'+icon('search')+'<input id="search" type="search" placeholder="搜索藏品或型号" aria-label="搜索藏品或型号" autocomplete="off"></label>'+
      option('sort',sortOptions)+'</div></div>'+
      '<div class="result-note" aria-live="polite" hidden></div><div class="shelves"></div>'+
      '<div class="empty" hidden>'+icon('search')+'<h2>没有匹配的藏品</h2><button data-do="clear">清除筛选</button></div>'
    this.query=one('#search')
    this.applyTheme()
    this.render()
    this.host.addEventListener('input',()=>this.render())
    this.host.addEventListener('click',e=>{
      const b=(e.target as Element).closest('button')
      if(!b)return
      const d=b.dataset
      if(d.filter!==undefined){this.filter=d.filter;this.render()}
      if(d.product)visit(d.product)
      if(d.do==='theme'){this.dark=!this.dark;this.applyTheme()}
      if(d.do==='clear')this.clear()
    })
  }
  get isDark(){return this.dark}
  private applyTheme(){
    const button=one('[data-do="theme"]')
    document.documentElement.classList.toggle('light',!this.dark)
    button.innerHTML=icon(this.dark?'sun':'moon')
    button.setAttribute('aria-label',button.title=this.dark?'浅色模式':'深色模式')
    try{localStorage.setItem('gallery:theme',this.dark?'dark':'light')}catch{}
  }
  search(){this.query.focus();this.query.select()}
  clear(){
    this.query.value=''
    for(const f of filters)one<HTMLSelectElement>('#f-'+f).value=''
    this.render()
  }
  render(){
    const search=this.query.value.split(/\s+/).map(normalize).filter(Boolean)
    let items=itemsOf(this.filter)
    if(search.length)items=items.filter(i=>{
      const text=normalize([i.id,categories[i.category],...Object.values(i.info),searchNames[i.id]||''].join(' '))
      return search.every(q=>text.includes(q))
    })
    let filtered=!!search.length
    for(const f of [...filters,'sort'] as const){
      const sel=one<HTMLSelectElement>('#f-'+f),value=sel.value
      const label=sel.parentElement!
      const active=f==='sort'?Number(value)>0:!!value
      one('span',label).textContent=f==='sort'?sortOptions[Number(value)]:value||fields[f]
      label.classList.toggle('chosen',active)
      if(f==='sort'){
        if(value==='1'||value==='4'){
          const key=value==='1'?'name':'model'
          items.sort((a,b)=>a.info[key].localeCompare(b.info[key],'zh-CN',{numeric:true}))
        }
        if(value==='2')items.sort((a,b)=>a.info.brand.localeCompare(b.info.brand))
        if(value==='3')items.sort((a,b)=>this.tabs.indexOf(a.category)-this.tabs.indexOf(b.category))
      }else if(value){items=items.filter(i=>i.info[f]===value);filtered=true}
    }
    for(const b of many('[data-filter]'))pressed(b,b.dataset.filter===this.filter)
    const note=one('.result-note')
    note.hidden=!filtered||!items.length
    note.textContent='找到 '+items.length+' 件藏品'
    one('.filter-set [data-do=clear]').hidden=!filtered
    one('.empty').hidden=!!items.length
    const shelves=one('.shelves')
    shelves.classList.toggle('mice-only',this.filter==='mice')
    shelves.innerHTML=items.map(figure).join('')
    this.results=items.filter(i=>i.hash)
  }
  leave(id:string){
    this.scroll=window.scrollY
    this.selected=id
    this.host.hidden=true
  }
  resume(){
    this.host.hidden=false
    window.scrollTo(0,this.scroll)
    one('[data-product="'+this.selected+'"]')?.focus({preventScroll:true})
  }
}
