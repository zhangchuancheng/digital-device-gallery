import './style.css'
import {Library} from './components/library'
import {Inspector} from './components/inspector'
import {byId} from './data/catalog'

const library=new Library(id=>{
  library.leave(id)
  void inspector.visit(id,library.results,library.isDark)
})
const inspector=new Inspector(()=>library.resume())
document.addEventListener('keydown',e=>{
  if(e.metaKey||e.ctrlKey||e.altKey||e.defaultPrevented)return
  if(inspector.visible){inspector.key(e);return}
  if(e.key==='/'&&!(e.target instanceof HTMLInputElement)){e.preventDefault();library.search()}
  if(e.key==='Escape')library.clear()
})
if(new URLSearchParams(location.search).has('capture')){
  Object.assign(window,{workbench:{inspector,library,open:async(id:string)=>{
    if(!byId.get(id)?.hash)throw Error('Missing model '+id)
    if(!inspector.visible)library.leave(id)
    await inspector.visit(id,library.results,true)
    if(inspector.viewer?.canvas.dataset.id!==id)throw Error('Failed to load '+id)
  }}})
}
document.body.dataset.ready='true'
