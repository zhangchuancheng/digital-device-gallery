// Photos are calibration inputs only. Albedo is painted on flat fields with isolated ink masks.
const {createCanvas,loadImage}=require('@napi-rs/canvas')
const fs=require('node:fs'),path=require('node:path')
const root=path.resolve(__dirname,'../../collections/controllers')
const sat=x=>Math.max(0,Math.min(1,x))
const mix=(a,b,t)=>a+(b-a)*t
const rgb=hex=>hex.replace('#','').match(/../g).map(t=>parseInt(t,16))
const smooth=(a,b,x)=>{let f=sat((x-a)/(b-a));return f*f*(3-2*f)}
const plane=(w,h,fill)=>{const c=createCanvas(w,h),p=c.getContext('2d');if(fill){p.fillStyle=fill;p.fillRect(0,0,w,h)}return p}
function save(id,name,ctx){
  const folder=path.join(root,id,'textures')
  fs.mkdirSync(folder,{recursive:true})
  fs.writeFileSync(path.join(folder,name+'.png'),ctx.canvas.toBuffer('image/png'))
}
async function source(id,name){
  const file=path.join(root,id,'references',name)
  const im=await loadImage(file),w=im.width,h=im.height
  const c=plane(w,h)
  c.drawImage(im,0,0)
  let data=c.getImageData(0,0,w,h).data
  function sample(x,y){
    x=Math.max(0,Math.min(w-1.0001,x));y=Math.max(0,Math.min(h-1.0001,y))
    let i=Math.floor(x),j=Math.floor(y),dx=x-i,dy=y-j,k=4*(j*w+i)
    const chan=s=>mix(mix(data[k+s],data[k+s+4],dx),mix(data[k+s+w*4],data[k+s+w*4+4],dx),dy)
    return [chan(0),chan(1),chan(2)]
  }
  return {im,sample,w,h,data}
}
function shape(ctx,points,col,stroke,line=1){
  ctx.beginPath()
  for(let [i,[x,y]] of points.entries())i?ctx.lineTo(x,y):ctx.moveTo(x,y)
  ctx.closePath()
  if(col){ctx.fillStyle=col;ctx.fill()}
  if(stroke){ctx.lineWidth=line;ctx.strokeStyle=stroke;ctx.stroke()}
}
function quad(a,b,c,d){
  const ax=b[0]-c[0],bx=d[0]-c[0],ay=b[1]-c[1],by=d[1]-c[1]
  const sx=a[0]-b[0]+c[0]-d[0],sy=a[1]-b[1]+c[1]-d[1],det=ax*by-bx*ay
  const g=(sx*by-sy*bx)/det,h=(sy*ax-sx*ay)/det
  return (u,v)=>[0,1].map(k=>((b[k]*(1+g)-a[k])*u+(d[k]*(1+h)-a[k])*v+a[k])/(1+u*g+v*h))
}
// Minimum-bending calibration across curved panels with measured local correspondences.
function sheet(points){
  const n=points.length
  const kernel=(x,y)=>{const r=x*x+y*y;return r<1e-12?0:r*Math.log(r)}
  const row=(x,y)=>points.map(p=>kernel(p[0]-x,p[1]-y)).concat([1,x,y])
  const a=points.map(([x,y,u,v])=>row(x,y).concat([u,v]))
  for(let j=0;j<3;j++)a.push(points.map(p=>j===0?1:p[j-1]).concat([0,0,0,0,0]))
  for(let j=0;j<n+3;j++){
    let p=j
    for(let i=j+1;i<n+3;i++)if(Math.abs(a[i][j])>Math.abs(a[p][j]))p=i
    ;[a[j],a[p]]=[a[p],a[j]]
    const scale=a[j][j]
    if(Math.abs(scale)<1e-16)throw Error('Duplicate points')
    for(let k=j;k<n+5;k++)a[j][k]/=scale
    for(let i=0;i<n+3;i++)if(i!==j){
      const f=a[i][j]
      for(let k=j;k<n+5;k++)a[i][k]-=a[j][k]*f
    }
  }
  function xy(x,y){
    const s=row(x,y)
    return [n+3,n+4].map(k=>s.reduce((acc,v,i)=>acc+a[i][k]*v,0))
  }
  const cache=new Map()
  function at(i,j){
    const key=i*1e5+j
    if(!cache.has(key))cache.set(key,xy(2*i,2*j))
    return cache.get(key)
  }
  return function(x,y){
    const i=Math.floor(x/2),j=Math.floor(y/2),s=x/2-i,t=y/2-j
    const a=at(i,j),b=at(i+1,j),c=at(i,j+1),d=at(i+1,j+1)
    return [0,1].map(k=>mix(mix(a[k],b[k],s),mix(c[k],d[k],s),t))
  }
}
function ink(ctx,rect,src,map,color,fn){
  const [x,y,w,h]=rect,box=ctx.getTransform(),dx=box.a,dy=box.d
  const left=Math.round(x*dx+box.e),top=Math.round(y*dy+box.f),nw=Math.max(1,Math.round(w*dx)),nh=Math.max(1,Math.round(h*dy))
  const area=ctx.getImageData(left,top,nw,nh),img=area.data
  let rgb0=color&&rgb(color)
  for(let j=0,k=0;j<nh;j++)for(let i=0;i<nw;i++,k+=4){
    const u=(i+.5)/nw,v=(j+.5)/nh,X=x+w*u,Y=y+h*v
    const [tx,ty]=map(u,v,X,Y)
    const [R,G,B]=src.sample(tx,ty)
    const f=fn(R,G,B,tx,ty,X,Y,u,v)
    if(!f)continue
    const a=sat(typeof f==='number'?f:f[0])
    let c=rgb0||f[1]
    for(let l=0;l<3;l++)img[k+l]=mix(img[k+l],c[l],a)
  }
  ctx.save();ctx.resetTransform();ctx.putImageData(area,left,top);ctx.restore()
}
function rough(ctx,fn){
  const w=ctx.canvas.width,h=ctx.canvas.height,d=ctx.getImageData(0,0,w,h)
  let prev=null,val
  for(let i=0;i<d.data.length;i+=4){
    const [r,g,b]=[d.data[i],d.data[i+1],d.data[i+2]]
    const key=r*65536+g*256+b
    if(prev!==key){val=fn(r,g,b);prev=key}
    d.data[i]=255;d.data[i+1]=Math.round(255*val[0]);d.data[i+2]=Math.round(255*val[1]);d.data[i+3]=255
  }
  ctx.save();ctx.resetTransform();ctx.putImageData(d,0,0);ctx.restore()
}
function grain(id,name='grain-normal'){
  const g=plane(512,512),data=g.getImageData(0,0,512,512)
  let state=109748
  const rand=()=>((state=Math.imul(state,1664525)+1013904223>>>0)>>>8)/16777216
  for(let i=0;i<data.data.length;i+=4){
    const r=rand()<.095?.483:.179,u=r*(rand()+rand()-1),v=r*(rand()+rand()-1)
    data.data[i]=Math.round(127.5*(u+1));data.data[i+1]=Math.round(127.5*(v+1))
    data.data[i+2]=Math.round(127.5*(1+Math.sqrt(1-u*u-v*v)));data.data[i+3]=255
  }
  g.putImageData(data,0,0)
  save(id,name,g)
}
module.exports={grain,createCanvas,loadImage,sat,smooth,mix,rgb,plane,save,source,shape,quad,sheet,ink,rough,root}
