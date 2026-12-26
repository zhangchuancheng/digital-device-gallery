const {sat,smooth,mix,rgb,plane,save,source,shape,quad,sheet,ink,rough,grain}=require('./print.cjs')
const id=process.argv[2]
const faker=id==='viper4-faker',unit2=id==='viper3-eva02'
const shell=faker?'#e0e0e2':unit2?'#a20e18':'#b5b6b6',panel=faker?'#e4e4e5':unit2?'#bd1b24':'#d7d7d9'
const gold='#c4924c'
const field=(w,h,col,bounds)=>{
  const g=plane(w,h,col),[x,y,a,b]=bounds
  g.scale(w/a,h/b);g.translate(-x,-y)
  return g
}
const click=field(2048,2048,panel,[-34,0,68,68]),palm=field(2048,2048,shell,[-39,52,78,78])
async function champion(){
 const image=await source(id,'v4f0.png'),full=await source(id,'v4f2.jpg')
 // Gold only. Remove both shadows and near-neutral white plastic from the two product projections.
 const mask=(r,g,b)=>smooth(9,60,r-b)*smooth(103,160,r)
 const top=(u,v,x,y)=>[749+8.62*x,-41+8.62*y]
 ink(click,[-24.8,12.7,4.9,23.8],image,top,gold,mask)
 ink(click,[8.36,17.73,16.55,40],image,top,gold,mask)
 ink(palm,[-13.9,61.3,27.8,6.75],image,top,gold,mask)
 // The two eyes have mirrored printing. Use the clean flank of the overhead for both lateral continuations.
 const over=(u,v,x,y)=>[749+8.62*Math.abs(x),-41+8.62*y]
 ink(palm,[-32,69.9,64,50.8],image,over,gold,(r,g,b,a,h)=>a>1022?0:mask(r,g,b)*smooth(999,984,h))
 ink(palm,[-25,118.7,50,6.42],full,(u,v,x,y)=>[750+4.516*x,212.3+y*4.516],gold,(r,g,b,a,h,x,y)=>mask(r,g,b)*smooth(118.8,120.6,y)*smooth(17,14,Math.abs(x)))
 // The factory front three-quarter shows the tips beneath the side keys.
 for(const sign of [-1,1]){
   palm.save();palm.scale(sign,1)
   const tip=(M,curves)=>{
    palm.beginPath();palm.moveTo(...M)
    for(const pt of curves)pt.length===6?palm.bezierCurveTo(...pt):palm.lineTo(...pt)
    palm.closePath();palm.fillStyle=gold;palm.fill()
   }
   tip([29.54,73.23],[[31.09,73.25,32.71,73.56,33.23,74.57],[32.08,74.22],[32.02,75.08,33.14,75.86,34.39,75.91],[35.43,75.95,36.24,75.43,36.95,74.97],[36.39,75.91,35.49,76.27,34.27,76.24],[32.13,76.18,31.48,75.03,31.48,73.89],[30.09,73.63]])
   tip([29.78,76.31],[[31.13,76.11,31.62,76.27,32.32,76.53],[32.88,76.87,33.92,77.16,35.93,76.54],[34.21,77.65,32.88,77.43,32.13,76.97],[31.55,76.61,30.57,76.51,29.78,76.72]])
   tip([30.24,79.08],[[31.32,79.04,31.89,79.55,32.52,80.67],[33.36,82.01,33.51,85.52,34.29,86.29],[35.13,84.79,35.61,82.61,35.96,81.25],[35.37,84.08,34.97,86.13,34.84,87.24],[33.97,86.92],[33.21,84.94,33.17,82.43,32.17,80.92],[31.51,79.96,31.13,79.71,30.24,79.63]])
   tip([31.19,85.97],[[31.79,88.58,32.02,89.5,32.58,90.61],[33.63,92.27,34.02,87.38,34.73,86.26],[35.09,88.03],[35.97,89.03,36.1,92.81,36.32,94.28],[35.68,92.59,35.47,89.81,34.83,89.46],[34.73,91.25,34.38,94.06,35.17,96.31],[35.83,98.08],[34.31,96.73,33.96,93.23,33.36,92.97],[32.69,93.26,31.74,94.72,30.75,96.14],[31.12,93.59,32.54,93.92,32.37,91.69],[31.92,90.55,31.87,89.28,31.16,88.3]])
   tip([37.05,89.02],[[35.58,90.22,35.14,93.66,37.18,94.88],[35.86,92.84,36.42,90.72,37.05,89.02]])
   for(let j=0;j<7;j++)tip([31.35+j*.24,95.56+j*.63],[[31.12+j*.24,96.67+j*.63],[30.2+j*.29,97.72+j*.61]])
   palm.restore()
 }
}
async function pixel(){
 const front=await source(id,'m1ta2.jpg'),stickers=await source(id,'m1w2.jpg')
 const mark=(u,v,x,y)=>[399.4+x*3.66,264.6+y*3.66]
 const metal=(r,g,b)=>smooth(15,80,r-b)*smooth(85,141,r)
 ink(click,[-26,13.5,5.74,19.75],front,mark,gold,metal)
 ink(palm,[-19.84,74.2,39.68,39],front,mark,'#d1a355',(r,g,b)=>smooth(14,46,r-b))
 // Flat field: retain the teal pixels from the 30th anniversary print only.
 click.fillStyle='#65a595';click.fillRect(-31,47.78,62,16)
 ink(click,[-30,47.78,60,13.37],front,mark,null,(r,g,b,a,h,x,y)=>{
   if(g-r<14||Math.abs(b-g)>36||x< -21||x>21||y>58.74)return 0
   if(g>200&&r>120)return [smooth(200,228,g),[163,224,202]]
   if(g>124&&g<146)return [smooth(146,124,g),[48,154,134]]
   return 0
 })
 // The supplied sticker sheet and the product share the same pixel grids.
 // Register each grid individually and sample cell centres to remove JPEG blocks and perspective.
 const charts=[
   [16,18,[[30,14],[155,16],[159,154],[33,154]],[412,424,47,53]],
   [14,16,[[177,26],[288,25],[292,146],[178,147]],[306,431,41,46]],
   [10,15,[[319,23],[396,23],[402,140],[323,140]],[363,429,30,46]],
   [11,15,[[90,203],[176,202],[177,321],[91,322]],[339,407,32,44]],
   [16,16,[[209,197],[335,197],[339,319],[211,320]],[457,433,40,43]],
   [11,21,[[369,149],[452,149],[456,312],[371,313]],[445,360,34,60]],
 ]
 const palette=['#171621','#42353d','#80462c','#c98048','#eee2b8','#fefcf4','#ef4038','#ff9850','#f2cb49','#ffe680','#266452','#32a373','#6fc99b','#079dd9','#0c66ad','#e375aa','#fac2dc','#f8ebf5','#e8a1c7'].map(rgb)
 const swatch=([r,g,b],n,i,j)=>{
   if(n===0&&[5,10].includes(i)&&j===8||n===1&&[4,9].includes(i)&&j===10||n===2&&[2,7].includes(i)&&j===5||n===3&&[2,8].includes(i)&&j===6||n===4&&[6,9].includes(i)&&j===7)return '#fffdfd'
   if(n===0&&[3,4,11,12].includes(i)&&j===9)return '#ee563c'
   if(n===1&&[4,9].includes(i)&&j===11||n===2&&[2,7].includes(i)&&j===6||n===3&&[2,8].includes(i)&&j===7)return '#4f2128'
   if(n===1&&i===13&&j===0||n===1&&i===2&&j===2)return '#65a595'
   if(n===4&&j>9&&j<13&&g>110)return '#f6e1ac'
   if(n===5&&j===10&&[2,8].includes(i))return '#129fa5'
   if(n===5&&j===9&&[2,8].includes(i))return '#fffdfd'
   if(n===5&&r+g+b>260)return r>163?'#ffd6eb':r>130?'#fac5e1':'#be7497'
   if(r+g+b<178)return '#171820'
   if(n==5&&r>b*.92&&b>g+7)return r>160?'#ffd1e7':r>117?'#f8a8ce':r>74?'#bd5883':'#2a192c'
   if(n==1&&g>r*1.25&&g>b*1.16)return r>59?'#63c995':g>78?'#2c9e64':'#176651'
   if(n==2&&r>g*1.3)return r>116?'#fb8741':'#9e4929'
   if(r+g+b<111)return '#171820'
   if(r+g+b>470&&r>g*.98)return '#f6f8ea'
   const target=[Math.min(255,r*1.33),Math.min(255,g*1.30),Math.min(255,b*1.26)]
   const best=palette.map(c=>c.reduce((z,k,j)=>z+(k-target[j])**2,0)).reduce((z,d,i)=>d<z.d?{i,d}:z,{i:0,d:Infinity})
   return 'rgb('+palette[best.i].join(',')+')'
 }
 for(const k of [3,2,1,0,4,5]){
   const [nx,ny,corners,[X,Y,W,H]]=charts[k],map=quad(...corners)
   const samples=Array.from({length:ny},(_,j)=>Array.from({length:nx},(_,i)=>{
     const [a,b]=map((i+.5)/nx,(j+.5)/ny)
     return stickers.sample(a+229,b+117)
   }))
   const seen=new Set()
   function flood(i,j){
     if(i<0||i>=nx||j<0||j>=ny||seen.has(j*nx+i))return
     const [r,g,b]=samples[j][i]
     if(Math.min(r,g,b)<106||Math.max(r,g,b)-Math.min(r,g,b)>59)return
     seen.add(j*nx+i)
     for(const [dx,dy] of [[1,0],[0,1],[-1,0],[0,-1]])flood(i+dx,j+dy)
   }
   for(let j=0;j<ny;j++){flood(0,j);flood(nx-1,j)}
   for(let i=0;i<nx;i++){flood(i,0);flood(i,ny-1)}
   const dw=W/nx/3.66,dh=H/ny/3.66
   for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){
     if(seen.has(j*nx+i))continue
     click.fillStyle=swatch(samples[j][i],k,i,j)
     click.fillRect((X-399.4)/3.66+i*dw,(Y-264.6)/3.66+j*dh,dw+.017,dh+.017)
   }
 }
}
async function genesis(){
 const product=await source(id,'v3jp4.webp'),photo=await source(id,'v3sm9.jpg')
 const top=(u,v,x,y)=>[960+x*3.839,106+y*3.839]
 const outline=(u,v,x,y)=>[542-x*7.18,495-y*5.65]
 ink(click,[2.3,3.1,24.97,57.23],photo,(u,v,x,y)=>[541.2-x*(7.38-.006*y),494.6-y*5.7],'#3b1118',(r,g,b,a,h,x,y)=>{
   if(a<349||h<155||a>498&&h>250||x<5.7&&y<40.1)return 0
   const edge=Math.min(x-5.71 + smooth(34,39,y)*3.42,26.22-x,57.42-y,y-4)
   if(edge<0||h>460&&x>20||a<357&&h<197)return 0
   return smooth(242,151,r)*smooth(.04,.41,edge)
 })
 ink(click,[-25.11,14.65,4.93,20.88],product,top,'#edb24f',(r,g,b)=>smooth(76,130,g))
 ink(click,[-25.1,35.98,4.92,24],product,top,'#ef3c32',(r,g,b)=>smooth(173,223,r))
 ink(click,[-5.27,30.66,4.74,29.86],product,top,'#17161c',(r,g,b)=>smooth(79,37,r))
 ink(click,[.96,35.18,10.9,20.14],product,top,'#f84940',(r,g,b,a,h,x,y)=>x>3.75?0:smooth(90,146,r))
 ink(click,[7.54,48,18.02,12.6],product,top,'#fa5747',(r,g,b)=>smooth(145,200,r))
 ink(palm,[-16.32,75.6,32.42,27.2],product,top,null,(r,g,b)=>b>75?[smooth(71,166,b),[251,245,239]]:[smooth(67,119,g),[242,179,23]])
 for(let x of [-28.4,19.57])ink(palm,[x,86.32,9.13,6.55],product,top,'#ee3e37',(r,g,b)=>smooth(164,204,r))
}
async function underside(){
 const g=field(1536,3072,unit2?'#2a2b30':faker?'#e5e6e8':'#a8afb3',[-34,0,68,136])
 if(unit2){
   const src=await source(id,'v3sm6.jpg'),mask=(r,g,b)=>smooth(110,168,b)
   for(const [rect,srcPts] of [
     [[-22,42.63,44,6.28],[[489,165],[666,291],[646,316],[467,194]]],
     [[-21.62,66.32,10,1.89],[[433,248],[477,280],[469,291],[425,258]]],
     [[-14.34,70.64,28.68,7.17],[[449,292],[549,364],[531,388],[433,321]]]
   ])ink(g,rect,src,quad(...srcPts),'#a6aab3',mask)
 }else{
   const src=await source('viper4-faker','v4f5.jpg'),col=faker?'#a7aaae':'#737a7f'
   const mask=(r,g,b)=>smooth(236,203,r)
   for(const [rect,srcPts] of [
     [[-14,42,28,8],[[651,527],[771,486],[802,510],[678,558]]],
     [[-21.6,66.9,8.48,1.98],[[691,636],[736,621],[742,630],[699,645]]],
     [[-23.87,72.09,47.74,16.12],[[696,669],[901,616],[940,704],[760,761]]]
   ])ink(g,rect,src,quad(...srcPts),col,(r,g,b,a,h,x,y,u,v)=>{
      if(y>72&&u>.485&&v<.46)return 0
      return mask(r,g,b)
   })
 }
 save(id,'underside-ink',g)
}
async function run(){
 if(faker)await champion()
 else if(unit2)await genesis()
 else await pixel()
 for(let [name,ctx] of [['click',click],['palm',palm]]){
  save(id,name+'-ink',ctx)
  rough(ctx,(r,g,b)=>unit2?r>153&&g>107?[.34,.46]:[.462,.205]:r-b>65?[.393,.675]:faker?[.534,.023]:g-r>35||r<155?[.504,.012]:[.498,.252])
  save(id,name+'-finish',ctx)
 }
 grain(id)
 await underside()
}
run().catch(e=>{console.error(e);process.exitCode=1})
