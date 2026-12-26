// Small foil, paint and laser plates for CENTAURI. Coordinates are measured
// on each edition's original photographs, not rendered substitutes.
const {createCanvas,loadImage}=require('@napi-rs/canvas')
const fs=require('node:fs'),path=require('node:path')
const {quad,smooth,rgb}=require('../mice/print.cjs')
const {word,series,bars,mark}=require('./centauri-type.cjs')
function board(id){
 const dir=path.resolve(__dirname,'../../collections/keyboards',id)
 async function input(file){
   const im=await loadImage(path.join(dir,'references',file))
   const w=im.width,h=im.height,src=createCanvas(w,h).getContext('2d')
   src.drawImage(im,0,0)
   console.log(file,w,h)
   return {w,h,src}
 }
 function write(c,name){
   const out=path.join(dir,'textures',name+'.png')
   const floating=['Signature','Insignia','Khara','Sidewall','Partner','Dial','Bezel','Tag','Footprint','Latch','Cast','Maker','Panel']
   // Remove the paper colour from transfers, retaining the original alpha
   // of the fine strokes. Cut edges no longer show a bounding rectangle.
   if(floating.includes(name)){
     const w=c.canvas.width,h=c.canvas.height
     const next=plate(w,h,null,'#ffffff')
     const frame=c.getImageData(0,0,w,h),a=frame.data
     const bg=Array.from(a.subarray(0,3))
     const peak=['Footprint','Maker','Cast'].includes(name)?58:99
     for(let k=0;k<a.length;k+=4){
       const d=Math.max(Math.abs(bg[0]-a[k]),Math.abs(bg[1]-a[k+1]),Math.abs(bg[2]-a[k+2]))
       const opacity=Math.min(1,d/peak)
       const t=Math.max(opacity,.027)
       for(let j=0;j<3;j++)a[k+j]=bg[j]+(a[k+j]-bg[j])/t
       a[k+3]=Math.round(opacity*255)
     }
     next.putImageData(frame,0,0)
     c=next
   }
   fs.writeFileSync(out,c.canvas.toBuffer('image/png'))
 }
 return {input,write}
}
function plate(w,h,bg,ink,units=w,v=h){
 const c=createCanvas(w,h).getContext('2d')
 if(bg){c.fillStyle=bg;c.fillRect(0,0,w,h)}
 c.scale(w/units,h/v);c.fillStyle=c.strokeStyle=ink
 return c
}
function crop(img,box){
 const [x,y,r,b]=box
 const c=createCanvas(r-x,b-y).getContext('2d')
 c.drawImage(img.src.canvas,x,y,r-x,b-y,0,0,r-x,b-y)
 return c
}
function median(xs){return xs.sort((a,b)=>a-b)[xs.length>>1]}
// Sample only paper surrounding the lettering. Correct a separate illumination
// for each row before converting the picture to a positive ink mask.
function isolate(c,img,box,at,limits=[13,68],paint=null,vertical=false){
 const [x,y,r,b]=box,[dx,dy,dw,dh]=at
 const w=r-x,h=b-y
 const d=img.src.getImageData(x,y,w,h)
 const a=d.data
 const tone=rgb(paint||c.fillStyle),cols=vertical?w:h,rows=vertical?h:w
 const offset=(i,j)=>vertical?4*(j*w+i):4*(i*w+j)
 const luma=(k)=>(a[k]+2*a[k+1]+a[k+2])*.25
 const mono=new Float32Array(w*h)
 for(let i=0;i<cols;i++){
   let samples=[]
   const k=Math.min(Math.floor(rows/9),6)
   for(let t=0;t<k;t++)samples.push(luma(offset(i,t)),luma(offset(i,rows-t-1)))
   const light=median(samples)
   for(let j=0;j<rows;j++){
     const off=offset(i,j),th=light-luma(off)
     mono[off/4]=smooth(limits[0],limits[1],th)*Math.min(1,i/2,(cols-1-i)/2,j/2,(rows-1-j)/2)
   }
 }
 for(let i=0;i<mono.length;i++){
    const k=i*4
    a[k]=tone[0];a[k+1]=tone[1];a[k+2]=tone[2];a[k+3]=Math.round(255*mono[i])
 }
 const tmp=createCanvas(w,h).getContext('2d')
 tmp.putImageData(d,0,0)
 c.imageSmoothingQuality='high'
 c.drawImage(tmp.canvas,dx,dy,dw,dh)
}
// A shallower rough relief for the satin laser mark than for the stamped type.
// Normal maps use green-up in texture coordinates.
function relief(c,level,reverse=false){
 const w=c.canvas.width,h=c.canvas.height
 const original=c.getImageData(0,0,w,h),a=original.data
 const out=plate(w,h,null,'#fff')
 const g=out.getImageData(0,0,w,h),b=g.data
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
   const k=(x+y*w)*4
   const u=x>0&&x<w-1?a[k-4]-a[k+4]:0,v=y>0&&y<h-1?a[k+w*4]-a[k-w*4]:0
   const s=level*(reverse?-1:1)/255,f=127.5/Math.hypot(s*u,s*v,1)
   b[k]=127.5+u*s*f;b[k+1]=127.5+v*s*f;b[k+2]=127.5+f;b[k+3]=255
 }
 out.putImageData(g,0,0)
 return out
}
function brand(c,x,y,w,h){
 const parts=[
 ['M6 98V8H9L49 74L91 8H94V98',1,14],['M91 77Q80 91 55 91H44Q10 91 10 63V51Q10 25 51 25Q89 25 89 51V58H11',.78,20],
 ['M50 4V99',.26,60],['M91 34Q87 9 55 9Q9 9 9 53Q9 91 57 91Q84 91 91 76V56H55M91 74V97',.91,16],
 ['M91 77Q80 91 55 91H44Q10 91 10 63V51Q10 25 51 25Q89 25 89 51V58H11',.78,20],
 ['M91 77Q80 91 55 91H44Q10 91 10 63V51Q10 25 51 25Q89 25 89 51V58H11',.78,20],
 ['M12 0V100M14 74L87 26M53 50L95 96',.73,21]]
 for(const [d,n,t] of parts){mark(c,d,x,y,n*w/5.85,h,t,'butt','round');x+=w/5.85*(n+.086)}
}
function partner(c){
 brand(c,1,15,403,70)
 mark(c,'M1 1L99 99M1 99L99 1',456,11,77,78,3.7,'round')
 series(c,584,7,414,85)
}
function setting(c,str,x,y,r,h,angle,length){
 for(let i=0;i<str.length;i++){
   c.save();c.translate(x,y);c.rotate(angle+length*(i/(str.length-1)-.5))
   word(c,str[i],-h*.47,-r-h/2,h*.94,h,13.8)
   c.restore()
 }
}
module.exports={board,plate,relief,crop,isolate,brand,setting,partner,word,series,bars,mark,quad,createCanvas}
