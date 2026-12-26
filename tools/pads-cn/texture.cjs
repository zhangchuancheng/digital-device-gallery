// Calibrate ink separately from the polymer, led strips, display glass and mechanical buttons.
const {grain,createCanvas,loadImage,sat,smooth,mix,rgb,plane,save,source,shape,quad,sheet,ink,rough,root}=require('./print.cjs')
const {GlobalFonts}=require('@napi-rs/canvas')
const fs=require('node:fs'),path=require('node:path')
const axis=(src,coeff=1)=>{const q=sheet(src);return (_,__,x,y)=>q(x,y).map(t=>t/coeff)}
const lum=(r,g,b)=>(.3*r+.6*g+.1*b)
const dist=(x,y,x0,y0)=>Math.hypot(x-x0,y-y0)
function text(c,s,x,y,size,fg,max=500,weight=600,font='Arial'){
  c.font=weight+' '+size+'px "'+font+'"'; c.textAlign='center'; c.textBaseline='middle'; c.fillStyle=fg
  c.fillText(s,x,y+size*.027,max)
}
function stroke(c,p,col,l=2){
  c.beginPath();p.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));c.lineWidth=l;c.strokeStyle=col;c.stroke()
}
function oval(c,x,y,w,h,fill,line,r=2){
 c.beginPath();c.ellipse(x,y,w/2,h/2,0,0,Math.PI*2)
 if(fill){c.fillStyle=fill;c.fill()}
 if(line){c.strokeStyle=line;c.lineWidth=r;c.stroke()}
}
function fld(fill){let p=plane(3480,2320,fill);p.setTransform(20,0,0,20,1740,80);return p}
function relief(id,name,p,fn){
 save(id,name,p);rough(p,fn);save(id,name==='front'?'finish':name+'-finish',p)
}
function dial(ctx,num,bg,fg,label,scale=117){
 let i=num%4,j=Math.floor(num/4)
 ctx.fillStyle=bg;ctx.fillRect(i*256,j*256,256,256)
 if(label)text(ctx,label,128+256*i,128+256*j,scale,fg,184,600)
}
function legends(spec){
 const {top,ink:fg,side=top,sidefg=fg,sub='#303039',subfg='#0c0d11',cap='#1c1c20',edge='#08090e',brand='#f1f1f1',face='#17171c',long=side,labels,lb=long,rb=lb,lt=lb,rt=lt,triggerfg=sidefg}=spec
 const p=plane(1024,1024,'#111115')
 ;['A','B','X','Y','C','Z','LB','RB','LT','RT','M1','M2','M3','M4','+','−'].forEach((a,i)=>{
  const field=[lb,rb,lt,rt][i-6] ||(i>9?long:i>3?side:Array.isArray(top)?top[i]:top)
  dial(p,i,field,i>=6&&i<=9?triggerfg:i>=4?sidefg:Array.isArray(fg)?fg[i]:fg,labels?.[i]||a,i>=6?75:119)
 })
 const s=plane(1024,1024,face)
 ;[spec.left||'SELECT',spec.right||'START','○','⌂'].forEach((a,i)=>{
  let x=i%2*512,y=Math.floor(i/2)*224
  s.fillStyle=i>1?sub:side;s.fillRect(x,y,512,224)
  if(i===3)stroke(s,[[x+190,y+126],[x+256,y+62],[x+322,y+126],[x+301,y+126],[x+301,y+163],[x+211,y+163],[x+211,y+126],[x+190,y+126]],subfg,11)
  else if(i===2)oval(s,x+256,y+112,97,97,null,subfg,10)
  else text(s,a,x+256,y+112,95,sidefg,385,600)
 })
 return {keys:p,details:s,brand,face}
}
function badge(dst,src,coord,box,color,fn){
 let [l,t,r,b]=coord
 ink(dst,box,src,(u,v)=>[mix(l,r,u),mix(t,b,v)],color,fn)
}
function finish(id,art) {
 save(id,'keys',art.keys);save(id,'details',art.details)
 if(art.screen)save(id,'screen',art.screen)
 if(art.back)save(id,'back',art.back)
 if(art.data)save(id,'data',art.data)
 if(art.cap)save(id,'thumb',art.cap)
 grain(id)
}
function lines(p,n,rect,col,width=.06){
 let [x,y,w,h]=rect,state=81684
 const rand=()=>((state=Math.imul(state,1664525)+1013904223>>>0)>>>8)/16777216
 for(let i=0;i<n;i++){
  let X=x+w*rand(),Y=y+h*rand(),L=rand()**3*4+.23
  p.globalAlpha=rand()*.6
  stroke(p,[[X,Y],[X,Y+L]],col,width*(rand()+.35))
 }
 p.globalAlpha=1
}
const clear=(p,x,y,w,h,col)=>{p.fillStyle=col;p.fillRect(x,y,w,h)}
module.exports={grain,loadImage,sat,smooth,mix,rgb,plane,save,source,shape,quad,sheet,ink,rough,root,axis,lum,dist,text,stroke,oval,fld,relief,dial,legends,badge,finish,lines,clear}
if(require.main===module){
 const id=process.argv[2],name=({apex4:'iv',apex5:'v',vader4pro:'vader',g7pro:'g7',ultimate2:'ultimate'})[id.split('-')[0]]
 require('./'+name+'.cjs')(id).catch(e=>{console.error(e);process.exitCode=1})
}
