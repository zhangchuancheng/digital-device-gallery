import {byId,fields,edition,escapeHTML as clean,fmt,type Item} from '../data/catalog'
import {Viewer} from '../renderer/viewer'
import {views,type Direction} from '../controls/view'
import {pieces,adjustmentNames,type Adjustment,type Section} from '../interactions/mechanics'
import {presets,type Settings} from '../materials/environment'
import {btn,icon,many,one,pressed} from './icons'

const help=[
 ['旋转','单指或鼠标左键拖动'],['平移','双指或鼠标右键拖动'],['缩放','双指捏合或滚轮'],['局部聚焦','双击细节，双击空白复位'],
 ['操作零件','点按按键，拖动拨杆、旋钮和滚轮'],['切换藏品','方向键 ← 和 →'],['视角复位','R'],['隐藏界面','按 H 隐藏，轻触空白或按 Esc 恢复'],['保存截图','相机按钮，导出长边 4096 像素的 PNG']
]
const range=(id:string,title:string,n:number,min:number,max:number,unit:string,step=1)=>
  '<label class="slider"><span>'+title+'</span><output data-value="'+id+'">'+n+unit+'</output>'+
  '<input aria-label="'+title+'" type="range" min="'+min+'" max="'+max+'" step="'+step+'" value="'+n+'" data-range="'+id+'" data-unit="'+unit+'"></label>'
const toggle=(key:string,text:string,on:boolean)=>'<button class="toggle" data-op="'+key+'" aria-pressed="'+on+'">'+text+'<b></b></button>'
const tag=(kind:string,key:string,s:string,on:boolean)=>'<button data-'+kind+'="'+key+'" aria-pressed="'+on+'">'+s+'</button>'
const setTitle=(el:HTMLElement,value:string)=>el.setAttribute('aria-label',el.title=value)
export class Inspector{
  readonly host=one('#inspector')
  viewer?:Viewer
  private selected?:Item
  private sequence:Item[]=[]
  private available=false
  private panel=''
  private detailOrigin?:Section
  private auto=15
  private generation=0
  private bar:HTMLElement
  private pop:HTMLElement
  private tip:HTMLElement
  private msgId=0
  private mode=0
  private panelLabel:Record<string,string>={view:'视角',lights:'摄影棚',info:'藏品信息',parts:'零件交互',spin:'自动旋转',help:'操作说明'}
  constructor(private leave:()=>void){
    this.host.innerHTML='<div id="stage"></div><div class="viewer-hud">'+
      '<div class="stage-top"><div class="back-group">'+btn('back','back','返回收藏馆')+'<div class="name"><h2></h2><span></span></div></div>'+
      '<div class="tools">'+btn('info','info','藏品信息')+btn('help','help','操作说明')+'<i></i>'+
      btn('save','capture','保存高清截图')+btn('fullscreen','expand','全屏')+btn('hide','hide','隐藏界面，轻触空白或按 Esc 恢复')+'</div></div>'+
      '<div class="stage-foot"><div class="stepper">'+btn('prev','left','上一件')+'<output></output>'+btn('next','right','下一件')+'</div>'+
      '<div class="toolbar">'+btn('view','view','视角',true)+btn('lights','lights','布光',true)+btn('parts','parts','零件',true)+btn('spin','spin','旋转',true)+'<i></i>'+btn('reset','reset','复位',true)+'</div>'+
      '<div class="footer-mark">'+icon('mark')+'<span>数码收藏馆</span></div></div>'+
      '<aside class="panel" hidden></aside><div class="tip" hidden></div><div class="notice" hidden role="status"></div></div>'+
      '<div class="waiting" role="status" hidden><span></span><b>正在载入模型</b></div>'
    this.bar=one('.viewer-hud')
    this.pop=one('.panel',this.host)
    this.tip=one('.tip',this.host)
    this.host.addEventListener('click',e=>this.click(e))
    this.host.addEventListener('input',e=>this.input(e))
    this.host.addEventListener('pointerdown',e=>{
      if(this.panel&&!this.pop.contains(e.target as Node)&&!(e.target as Element).closest('[data-do]')){
        if(this.panel!=='info'&&this.panel!=='lights'&&this.panel!=='parts'||innerWidth<700)this.open('')
      }
    })
    document.addEventListener('fullscreenchange',()=>{
      const b=one('[data-do=fullscreen]')
      b.innerHTML=icon(document.fullscreenElement?'collapse':'expand')
      setTitle(b,document.fullscreenElement?'退出全屏':'全屏')
      this.viewer?.resize()
    })
  }
  private events={
    show:()=>{if(this.bar.hidden)this.hide(false)},
    interrupt:()=>{this.pause()},
    change:()=>{if(this.panel==='parts')this.fill()},
    hint:(s:string,x:number,y:number)=>{
      this.tip.hidden=!s
      if(!s)return
      this.tip.textContent=s
      this.tip.style.left=Math.min(x+15,innerWidth-this.tip.offsetWidth-12)+'px'
      this.tip.style.top=(y>innerHeight-58?y-51:y+17)+'px'
    }
  }
  get visible(){return !this.host.hidden}
  get visibleId(){return this.selected?.id}
  async visit(id:string,sequence:Item[],dark:boolean){
    const item=byId.get(id)
    if(!item?.hash)return
    const entering=!this.visible
    const ticket=++this.generation
    this.host.hidden=false
    this.host.classList.remove('failed')
    one('[data-do=spin]').classList.remove('running')
    this.open('')
    this.detailOrigin=undefined
    this.available=false;this.sequence=sequence;this.selected=item
    this.pause()
    this.tip.hidden=true
    const waiting=one('.waiting')
    waiting.hidden=false
    one('b',waiting).textContent='正在载入模型'
    const i=sequence.indexOf(item)
    one('output',one('.stepper')).textContent=fmt(i+1)+' / '+fmt(sequence.length)
    one('.stepper').hidden=sequence.length<2
    one('.name h2').textContent=item.info.name
    one('.name span').textContent=item.info.brand+'　/　'+edition(item)
    document.title=item.info.name+' · '+item.info.edition+' | 数码收藏馆'
    try{
      if(!this.viewer)this.viewer=new Viewer(one('#stage'),this.events)
      if(entering&&this.viewer.env.index!==(dark?0:1))await this.choose(dark?0:1)
      if(ticket!==this.generation)return
      this.contrast()
      const ok=await this.viewer.display(item)
      if(!ok||ticket!==this.generation)return
      this.available=true
      const rig=this.viewer.rig!
      one('[data-do=parts]').hidden=!(rig.rgb.length||rig.parts.size||rig.screens.length||rig.joints.size)
      waiting.hidden=true
    }catch(err){
      if(ticket!==this.generation)return
      console.error(err)
      this.host.classList.add('failed')
      one('b',waiting).textContent=this.viewer?'模型载入失败，请检查本地资源是否完整。':'此浏览器无法启动 WebGL 2，请开启硬件加速后重试。'
    }
  }
  private async choose(index:number){
    this.mode=index
    const p=this.viewer!.env.choose(index)
    this.contrast()
    if(this.panel==='lights')this.fill()
    await p
  }
  private contrast(){
    const color=this.viewer?.env.settings.base||'#24262c'
    const values=[1,3,5].map(i=>parseInt(color.slice(i,i+2),16))
    this.host.style.backgroundColor=color
    this.host.classList.toggle('bright',values[0]*.299+values[1]*.587+values[2]*.114>147)
  }
  private notify(msg:string){
    const el=one('.notice')
    clearTimeout(this.msgId)
    el.hidden=false;el.textContent=msg
    this.msgId=window.setTimeout(()=>el.hidden=true,2300)
  }
  private pause(){
    if(this.viewer?.view.speed){
      this.viewer.view.speed=0
      this.viewer.draw()
      if(this.panel==='spin')this.fill()
      one('[data-do=spin]').classList.remove('running')
    }
  }
  private spin(){
    const view=this.viewer!.view
    if(view.speed)this.pause()
    else {view.speed=this.auto;one('[data-do=spin]').classList.add('running');this.viewer!.draw()}
    if(this.panel==='spin')this.fill()
  }
  private parts(){
    const rig=this.viewer!.rig!
    const html=[]
    if(rig.parts.size){
      const options=(Object.keys(pieces) as Section[]).filter(s=>s==='all'||rig.parts.has(s))
      html.push('<div class="part-grid">'+options.map(key=>tag('piece',key,pieces[key],key===rig.section)).join('')+'</div>')
      if(rig.section==='dock'&&rig.cover){
        html.push('<button data-op="cover" class="wide">'+(rig.cover.state.to?'装回底座后盖':'拆下底座后盖')+'</button>')
      }
      if(rig.section==='all'){
        const l=!!rig.parts.get('left')?.state.to,r=!!rig.parts.get('right')?.state.to
        if(!rig.docked){
          html.push('<div class="two"><button data-op="left">'+(l?'装回':'拆下')+'左手柄</button><button data-op="right">'+(r?'装回':'拆下')+'右手柄</button></div>')
          html.push('<button class="wide" data-op="both">'+(l&&r?'装回两侧手柄':'分离两侧手柄')+'</button>')
        }
        if(rig.parts.has('dock')&&!rig.docked)html.push(toggle('kit','同时展示底座',rig.withDock))
        if(rig.parts.has('dock'))html.push('<button class="wide" data-op="dock">'+(rig.docked?'主机出坞':'插入底座')+'</button>')
      }
    }
    const adjustments=(Object.keys(adjustmentNames) as Adjustment[]).filter(k=>rig.has(k))
    for(const k of adjustments){
      html.push(range(k,adjustmentNames[k],Math.round(rig.readAdjustment(k)*100),0,100,'%'))
    }
    if(adjustments.length)html.push('<button class="wide" data-op="wearReset">恢复展开状态</button>')
    if(rig.stand&&rig.visible(rig.stand.obj)&&!rig.docked){
      const n=Math.round(rig.stand.state.to*Math.abs(rig.stand.angle)*180/Math.PI)
      if(rig.item.category==='keyboards')html.push(toggle('feet','后脚撑',n>0))
      else html.push(range('stand','背部支架',n,0,Math.round(Math.abs(rig.stand.angle)*180/Math.PI),'°'))
    }
    if(rig.screens.some(s=>rig.visible(s.part))&&!rig.docked)html.push(toggle('display','屏幕',rig.screenOn))
    if(rig.rgb.length){
      const indicator=rig.item.category==='controllers'&&rig.item.info.brand.startsWith('Nintendo')
      html.push(toggle('rgb',indicator?'指示灯':rig.item.category==='keyboards'?'RGB 灯光':'设备灯效',rig.rgbOn))
      if(rig.rgbOn)html.push(range('rgbPower','灯效亮度',rig.rgbPower,10,160,'%'))
    }
    if(rig.parts.size)html.push('<button class="wide emph" data-op="assemble">'+icon('reset')+'恢复装配</button>')
    const list:string[]=[]
    if(rig.has('press'))list.push(rig.item.category==='mice'?'点击左右键和侧键':'点按或长按按键')
    if(rig.has('wheel'))list.push('拖动滚轮，或将指针移到滚轮上滚动')
    if(rig.has('dial'))list.push('拖动旋钮')
    if(rig.has('stick'))list.push('拖动摇杆')
    if(rig.item.category==='controllers')list.push('从顶部或背面按压肩键和扳机')
    if(list.length&&!['body','dock'].includes(rig.section))html.push('<p class="guide">'+list.join('。')+'。</p>')
    return html.join('')
  }
  private fill(){
    if(!this.panel||!this.available)return
    const viewer=this.viewer!,info=this.selected!.info
    let html=''
    switch(this.panel){
      case 'info':
        html='<dl>'+(Object.keys(fields) as (keyof typeof fields)[]).filter(k=>info[k]).map(k=>'<div><dt>'+fields[k]+'</dt><dd>'+clean(info[k])+'</dd></div>').join('')+'</dl>'
        break
      case 'help':
        html='<dl class="guide-table">'+help.map(([key,val])=>'<div><dt>'+key+'</dt><dd>'+val+'</dd></div>').join('')+'</dl>'
        break
      case 'view':{
        const shots=window.galleryIndex.closeups[this.selected!.id]
        html='<div class="view-list">'+(Object.keys(views) as Direction[]).map(d=>'<button data-angle="'+d+'">'+views[d]+'</button>').join('')+'</div>'
        if(shots?.length)html+='<h4 class="look-title">细节鉴赏</h4><div class="detail-list">'+
          shots.map(([label],i)=>'<button data-look="'+i+'">'+clean(label)+'</button>').join('')+'</div>'
        break
      }
      case 'lights':{
        const s=viewer.env.settings
        html='<div class="light-options">'+presets.map((p,i)=>tag('preset',String(i),p.title,this.mode===i)).join('')+'</div>'+
          range('direction','方向',s.direction,-180,180,'°')+range('brightness','亮度',s.brightness,20,170,'%')+
          range('temp','色温',s.temp,2600,9000,' K',100)+range('reflections','环境反射',s.reflections,0,180,'%')+
          '<label class="base-color">背景颜色<input type="color" data-range="base" value="'+s.base+'"></label>'+
          '<button class="wide" data-op="lightReset">还原灯光设置</button>'
        break
      }
      case 'parts':html=this.parts();break
      case 'spin':
        html=range('speed','转速',this.auto,3,60,'°/秒')+'<button class="wide emph" data-op="rotate">'+
          (viewer.view.speed?icon('pause')+'暂停旋转':icon('play')+'开始旋转')+'</button>'
    }
    const before=this.pop.scrollTop
    this.pop.innerHTML='<header><h3>'+this.panelLabel[this.panel]+'</h3>'+btn('dismiss','close','收起')+'</header>'+html
    this.pop.scrollTop=before
  }
  private open(name:string){
    this.panel=name
    this.pop.hidden=!name
    this.pop.dataset.panel=name
    for(const b of many('[data-do]',this.host)){
      if(b.dataset.do! in this.panelLabel)pressed(b,b.dataset.do===name)
    }
    if(name){this.fill();this.pop.scrollTop=0}
  }
  private hide(value:boolean){
    this.open('')
    this.host.classList.toggle('clean',value)
    this.bar.inert=value
    this.bar.hidden=value
  }
  private input(e:Event){
    const input=e.target as HTMLInputElement
    const k=input.dataset.range
    const viewer=this.viewer
    if(!k||!viewer?.rig)return
    if(k!=='base')one('[data-value="'+k+'"]').textContent=input.value+input.dataset.unit
    const n=+input.value
    const rig=viewer.rig
    if(Object.hasOwn(adjustmentNames,k)){
      rig.adjust(k as Adjustment,n/100)
      for(const item of ['fold','swivel','extend'] as Adjustment[]){
        const slider=this.pop.querySelector<HTMLInputElement>('[data-range="'+item+'"]')
        if(item!==k&&slider){
          slider.value=String(Math.round(rig.readAdjustment(item)*100))
          one('[data-value="'+item+'"]').textContent=slider.value+'%'
        }
      }
    }else if(k==='speed'){
      this.auto=n
      if(viewer.view.speed)viewer.view.speed=n
     }else if(k==='rgbPower'){rig.rgbPower=n;rig.lightKeys(true)}
    else if(k==='stand'&&rig.stand)rig.openStand(n*Math.PI/180/Math.abs(rig.stand.angle))
    else{
      viewer.env.adjust({[k]:k==='base'?input.value:n} as Partial<Settings>)
      this.contrast()
    }
  }
  private trigger(op:string){
    const viewer=this.viewer!,rig=viewer.rig!
    if(op==='rotate'){this.spin();return}
    if(op==='lightReset'){void this.choose(this.mode);return}
    if(rig.busy){this.notify('请等待零件移动到位');return}
    if(op==='wearReset')rig.reset()
    if(op==='feet')rig.openStand(rig.stand?.state.to?0:1)
    if(op==='display')rig.lightScreen(!rig.screenOn)
    if(op==='cover'&&rig.cover){
      this.pause()
      viewer.go('back')
      rig.moveCover(!rig.cover.state.to)
    }
    if(op==='kit'){rig.withDock=!rig.withDock;viewer.select('all')}
    if(['dock','left','right','both','assemble'].includes(op)){
      this.pause()
      if(viewer.view.pose.zoom>1.05||viewer.view.pose.pan.length()>.015)viewer.go('default',true)
    }
    if(op==='rgb')rig.lightKeys(!rig.rgbOn)
    if(op==='left'||op==='right')rig.detach([op],!rig.parts.get(op)?.state.to)
    if(op==='both')rig.detach(['left','right'],!(rig.parts.get('left')?.state.to&&rig.parts.get('right')?.state.to))
    if(op==='dock')rig.insert(!rig.docked)
    if(op==='assemble'){viewer.select('all');rig.reset();viewer.go('default')}
    this.fill()
  }
  private resetView(){
    this.pause()
    if(this.detailOrigin!==undefined){
      this.viewer!.select(this.detailOrigin)
      this.detailOrigin=undefined
    }
    this.viewer!.go('default')
    this.open('')
  }
  private click(e:MouseEvent){
    const b=(e.target as Element).closest('button')
    if(!b){if(this.bar.hidden&&e.detail===3)this.hide(false);return}
    const {do:action,op,preset,angle,piece}=b.dataset
    if(action==='back'){this.exit();return}
    if(action==='prev'||action==='next'){this.step(action==='prev'?-1:1);return}
    if(!this.available)return
    const viewer=this.viewer!
    if(action&&Object.hasOwn(this.panelLabel,action)){
      this.open(this.panel===action?'':action);return
    }
    if(op){this.trigger(op);return}
    if(preset){void this.choose(+preset);return}
    if(b.dataset.look!==undefined){
      if(viewer.rig!.busy){this.notify('请等待零件移动到位');return}
      const shot=window.galleryIndex.closeups[this.selected!.id][Number(b.dataset.look)]
      this.pause()
      this.open('')
      const target=shot[8]??'all'
      if(viewer.rig!.section!==target){
        this.detailOrigin??=viewer.rig!.section
        viewer.select(target)
      }
      viewer.resize()
      viewer.view.study(shot)
      viewer.draw()
      return
    }
    if(angle){
      if(angle==='default'){this.resetView();return}
      this.pause();viewer.go(angle as Direction);this.open('');return
    }
    if(piece){
      if(viewer.rig?.busy){this.notify('请等待零件移动到位');return}
      this.pause();this.detailOrigin=undefined;viewer.select(piece as Section);this.fill();return
    }
    switch(action){
      case 'dismiss':this.open('');break
      case 'reset':this.resetView();break
      case 'hide':this.hide(true);break
      case 'save':void viewer.save().then(()=>this.notify('已生成高清 PNG')).catch(()=>this.notify('截图失败，请重试'));break
      case 'fullscreen':void (document.fullscreenElement?document.exitFullscreen():this.host.requestFullscreen()).catch(()=>this.notify('当前窗口不支持全屏'));break
    }
  }
  step(direction:number){
    const list=this.sequence
    if(list.length<2)return
    const target=(list.indexOf(this.selected!)+direction+list.length)%list.length
    void this.visit(list[target].id,list,this.mode===0)
  }
  exit(){
    if(document.fullscreenElement)void document.exitFullscreen()
    ++this.generation
    this.hide(false)
    this.viewer?.close()
    this.selected=undefined
    this.host.hidden=true;this.available=false
    document.title='数码收藏馆'
    this.leave()
  }
  key(e:KeyboardEvent){
    const k=e.key.toLowerCase()
    if(k==='escape'){
      if(this.bar.hidden)this.hide(false)
      else if(this.panel)this.open('')
      else this.exit()
      return
    }
    if((e.target as Element).matches('input,select'))return
    if(k==='arrowleft'||k==='arrowright'){e.preventDefault();this.step(k==='arrowleft'?-1:1);return}
    if(!this.available)return
    if(k==='h')this.hide(!this.bar.hidden)
    if(k==='i'){this.hide(false);this.open('info')}
    if(k==='r')this.resetView()
    if(k===' '&&!(e.target as Element).closest('button')){e.preventDefault();this.spin()}
    if(k==='='||k==='+'||k==='-'){this.viewer!.view.zoomAt(k==='-'?1/1.24:1.24);this.viewer!.draw()}
  }
}
