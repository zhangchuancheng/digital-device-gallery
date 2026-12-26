const {sat,smooth,mix,rgb,plane,save,source,shape,quad,sheet,ink,rough,grain}=require('./print.cjs')
const id=process.argv[2],rei=id.endsWith('rei')
const paint=rei?'#e0dedc':'#b21018',highlight=rei?'#73aace':'#e39248',branding=rei?'#79acca':'#18161a'
function field(w,h,col,x,y,W,H){
 const p=plane(w,h,col);p.scale(w/W,h/H);p.translate(-x,-y);return p
}
async function run(){
 const g=field(2048,2048,paint,-34,0,68,68),h=field(2048,2048,paint,-39,52,78,78)
 const ref=await source(id,rei?'m67ri7.webp':'horpic1.webp')
 const top=rei?(u,v,x,y)=>[398.1+4.65*x,68.3+4.65*y]:(u,v,x,y)=>[597.6+6.87*x,507.6+6.79*y]
 const sample=(x,y)=>ref.data[4*(Math.round(y)*ref.w+Math.round(x))]
 const line=(r,g,b,a,h,X,Y)=>{
   if(rei&&b-r>15||!rei&&g>103||!rei&&X<5.3&&Y<35.21||rei&&X<4.94&&Y<34.81)return 0
   let hi=0
   for(let [u,v] of [[-3,-1],[1,3],[2,-3],[-2,3],[-4,1],[4,0],[0,4],[0,-4]])hi=Math.max(hi,sample(a+u,h+v))
   return smooth(rei?10:6,rei?46:41,hi-r)
 }
 ink(g,[.51,9.51,27.68,44.57],ref,top,rei?'#6a6261':'#51131a',(r,g,b,a,h,X,Y)=>{
   if(Y>52&&X>25||X>27.15||Y>10&&Y<14&&X>26||Y>53.13||X<1.64&&Y<38)return 0
   return line(r,g,b,a,h,X,Y)
 })
 const emblem=await source('horus-asuka','horpic1.webp')
 ink(g,[-25.9,38.9,13.61,13.98],emblem,quad([414,777],[509,777],[509,876],[414,876]),branding,(r,g,b,a,h,X,Y,u,v)=>v>.8||u<.212?smooth(157,75,r):smooth(133,37,r))
 // The printed number, fine subtype, signature and rights line are different ink passes.
 if(rei){
   ink(h,[-11.54,84.31,22.91,14.54],ref,top,branding,(r,g,b,a,h,X,Y)=>smooth(14,49,b-r))
   ink(h,[-22.7,67.56,43.16,25.51],ref,top,'#b27e59',(r,g,b,a,h,X,Y)=>smooth(7,42,r-b))
   ink(h,[-4.56,120.85,9.12,1.91],emblem,quad([561,1356],[624,1356],[624,1370],[561,1370]),'#aaa6a2',(r,g,b)=>smooth(127,64,r))
 }else{
   ink(h,[-11.88,85.12,23.9,16.79],ref,top,'#171417',(r,g,b,a,h,X,Y)=>Y>98?smooth(88,56,r):smooth(99,40,r))
   ink(h,[-20.11,72.72,40.01,22.95],ref,top,'#f3996a',(r,g,b)=>smooth(13,72,g))
   ink(h,[-4.56,120.85,9.12,1.91],emblem,quad([561,1356],[624,1356],[624,1370],[561,1370]),'#411316',(r,g,b)=>smooth(127,64,r))
 }
 save(id,'palm-ink',h);save(id,'click-ink',g)
 rough(h,(r,g,b)=>rei?r-b>35?[.33,.52]:r<167?[.395,.16]:[.516,.061]:g>100?[.341,.43]:r<104?[.38,.12]:[.471,.168])
 save(id,'palm-finish',h)
 const tyre=plane(384,2048,highlight)
 ink(tyre,[0,702,384,648],ref,rei?quad([390,136],[408,136],[408,217],[390,217]):quad([580,609],[616,609],[616,740],[580,740]),'#211b22',(r,g,b)=>rei?smooth(121,63,r):smooth(209,102,r))
 save(id,'wheel-ink',tyre)
 const side=plane(1024,172,paint)
 const flank=await source('horus-asuka','horpic5.jpg')
 ink(side,[0,0,1024,172],flank,quad([717,1083],[844,1085],[844,1107],[717,1105]),null,(r,g,b)=>g>46?[smooth(56,146,g),rgb(highlight)]:[smooth(118,64,r),rgb(branding)])
 save(id,'side-inscription',side)
 const s2=plane(768,212,paint)
 const s2src=await source('horus-rei','ref9-0.jpg')
 ink(s2,[0,0,768,212],s2src,quad([816,1129],[1003,1089],[1003,1136],[816,1175]),rei?'#9096a0':'#421119',(r,g,b)=>smooth(216,167,r))
 save(id,'side-brand',s2)
 const base=await source(id,'m67ri13.webp')
 const sole=field(1536,3072,'#202025',-34,0,68,136)
 ink(sole,[-22,58,12,6.4],base,quad([163,310],[216,310],[216,338],[163,338]),'#08080a',(r,g,b)=>smooth(31,8,r))
 const label=field(1536,256,'#17171a',-26,19.74,52,8.84)
 ink(label,[-25.71,21.34,27.7,6.96],base,quad([143,144],[272,144],[272,173],[143,173]),'#a6a6aa',(r,g,b)=>smooth(54,147,r))
 ink(label,[3.32,21.7,18.16,1.98],base,quad([281,144],[367,144],[367,153],[281,153]),'#b8b8be',(r,g,b)=>smooth(57,142,r))
 save(id,'compliance-ink',label);save(id,'underside-ink',sole)
 grain(id)
}
run().catch(e=>{console.error(e);process.exitCode=1})
