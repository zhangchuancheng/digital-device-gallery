const {sat,smooth,mix,rgb,plane,save,source,shape,quad,sheet,ink,rough,grain}=require('./print.cjs')
const id=process.argv[2]
const pad=(w,h,c,x,y,W,H)=>{
 const g=plane(w,h,c);g.scale(w/W,h/H);g.translate(-x,-y);return g
}
async function v2(){
 const body=pad(2048,2048,'#e3e4e6',-39,52,78,78)
 const white=await source(id,'m3image5.jpg')
 ink(body,[-11,86.75,22,17.34],white,(u,v,x,y)=>[960+12.12*x,194.4+12.12*y],'#26272b',(r,g,b)=>smooth(232,65,r))
 save(id,'palm-ink',body)
 const sole=pad(1536,3072,'#e0e1e4',-34,0,68,136)
 const close=await source(id,'v2photo52.png'),rear=await source(id,'v2a3.jpg')
 const dark=(r,g,b)=>smooth(199,114,r)
 ink(sole,[-20,68.57,10.6,2.18],close,quad([262,323],[330,269],[345,282],[277,340]),'#6f7178',dark)
 ink(sole,[-7.7,68.76,15.4,2.31],close,quad([377,277],[459,206],[477,219],[389,294]),'#6f7178',dark)
 save(id,'underside-ink',sole)
 const plaque=pad(1536,1024,'#e9eaeb',-26,20,52,36)
 ink(plaque,[-13.32,23.68,26.64,5.84],rear,quad([585,425],[699,391],[724,413],[605,449]),'#85868b',(r,g,b,a,h,x,y)=>y>29.2||x>8&&y<26?0:smooth(243,199,r))
 ink(plaque,[-22.21,32.7,44.7,18.16],close,quad([96,144],[346,-43],[472,67],[206,249]),'#777980',(r,g,b,a,h,x,y)=>{
  if(h<2||a<102||y<34.21||x>15&&y<38||y>48.52&&Math.abs(x)<8.8)return 0
  return dark(r,g,b)
 })
 save(id,'compliance-ink',plaque)
}
async function superlight(){
 const pink=id==='gpw2-pink',col=pink?'#ce164f':'#e5e5e6'
 const body=pad(2048,2048,col,-39,52,78,78)
 const lid=await source(id,pink?'ml12.png':'ml0.png')
 ink(body,[-7.3,86.94,14.6,14.8],lid,(u,v)=>[643+111*u,697+112*v],pink?'#b8b9bc':'#939698',pink?(r,g,b)=>smooth(70,16,r-g):(r,g,b,a,h,x,y,u)=>smooth(18,48,mix(lid.sample(636,h)[0],lid.sample(766,h)[0],u)-r))
 save(id,'palm-ink',body)
 rough(body,(r,g,b)=>pink?r-g<73?[.318,.77]:[.505,.08]:r<199?[.336,.68]:[.53,.033])
 save(id,'palm-finish',body)
 const flank=plane(1536,288,col),photo=await source(id,pink?'ml10.png':'ml6.png')
 ink(flank,[0,0,1536,288],photo,quad([782,578],[1042,584],[1042,629],[782,624]),pink?'#e5c6d2':'#fdfdfc',pink?(r,g,b)=>smooth(131,30,r-g):(r,g,b,a,h,x,y,u,v)=>smooth(9,27,r-mix(photo.sample(a,575)[0],photo.sample(a,630)[0],v)))
 save(id,'side-inscription',flank)
 const sole=pad(1536,3072,'#242425',-34,0,68,136)
 const floor=await source('gpw2-pink','ml11.png')
 ink(sole,[-21.54,50.12,8.31,14.45],floor,quad([539,436],[598,436],[598,530],[539,530]),'#69696d',(r,g,b,a,h,x,y)=>Math.hypot(a-565,h-456)<13?0:smooth(44,58,r))
 save(id,'underside-ink',sole)
 const cap=pad(1024,1024,'#29292b',-19,-19,38,38)
 ink(cap,[-8.87,-8.84,17.74,17.68],floor,quad([632,671],[751,671],[751,789],[632,789]),'#0e0e10',(r,g,b)=>Math.max(smooth(34,15,g),smooth(50,66,g)))
 save(id,'cover-ink',cap)
}
grain(id)
;(id==='v2-white'?v2():superlight()).catch(e=>{console.error(e);process.exitCode=1})
