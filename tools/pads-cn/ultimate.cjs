const {sat,smooth,mix,rgb,plane,save,source,shape,quad,sheet,ink,rough,root,axis,lum,dist,text,stroke,oval,fld,relief,dial,legends,badge,finish,lines,clear}=require('./texture.cjs')
module.exports=async id=>{
 const src=await source(id,'review0-1.png'),back=await source(id,'3-5.jpg'),front=await source(id,'3-1.jpg')
 const p=fld('#761620'),a=legends({top:'#221015',ink:'#eeb060',side:'#821820',sidefg:'#411018',face:'#7e1921',long:'#3f2928',triggerfg:'#231414',labels:{10:'L4',11:'R4'}})
 // Optical centre, axes and docking saddle correspondences. Remove the dock and all photographed switches.
 const map=axis([
  [-44.23,25.73,106,94],[20.98,49.57,345,180],[-20.97,50.17,192,183],[43.4,26.18,426,95],
  [0,2.55,268,6],[0,12.97,268,49],[0,36.7,268,135],[0,70,268,251],
  [53.88,26.18,465,95],[32.92,26.18,388,95],[43.4,15.7,427,57],[43.4,36.66,426,134],
  [19.7,13.2,340,48],[-19.7,13.2,196,48],[-10.34,24.38,229,89],[10.34,24.38,306,89],
  [35,3.5,395,11],[57,11,478,40],[65,21,504,79],[69,35,519,129],[72,54,528,197],[73.38,77,534,285],[71,94,527,346],[57,103,476,378],[48,94.5,444,345],[39.4,78.7,410,285],[33,72,386,260],[27,70.3,366,250],
  [-35,3.5,139,11],[-57,11,57,40],[-65,21,31,79],[-69,35,17,129],[-72,54,9,197],[-73.38,77,3,285],[-71,94,10,346],[-57,103,62,378],[-48,94.5,93,343],[-39.4,78.7,125,283],[-33,72,148,260],[-27,70.3,172,250]
 ])
 ink(p,[-76,1.6,152,104],src,map,null,(r,g,b,u,v,x,y)=>{
   if(u<2||u>534||v>379||y<2.66)return 0
   if(Math.min(dist(x,y,43.4,15.7),dist(x,y,43.4,36.66),dist(x,y,32.92,26.18),dist(x,y,53.88,26.18))<5.63||dist(x,y,-44.23,25.73)<11.53||dist(x,y,20.98,49.57)<11.37)return 0
   if(dist(x,y,0,12.97)<6.28||dist(x,y,-19.7,13.2)<4.16||dist(x,y,19.7,13.2)<4.16||dist(x,y,-10.34,24.38)<4.24||dist(x,y,10.34,24.38)<4.12||dist(x,y,0,36.7)<4.87)return 0
   if(Math.abs(x+20.97)<15.76&&Math.abs(y-50.17)<15.01&&dist(x,y,-44.23,25.73)>16.63)return 0
   if(y>68&&Math.abs(x)<31.2+Math.max(0,.649*(y-70)))return 0
   if(y<24&&Math.abs(x)>34&&r<108&&g>r*.39)return 0
   if(x<0&&dist(x,y,-44.23,25.73)<16.62)return [1,[r*.88+12,g*.92+6,b*.87+8]]
   const q=1-smooth(22,89,y)
   if(x>3&&r>127&&(g-b>7||g>166)&&r-g>1)return [Math.max(smooth(124+84*q,203+46*q,r)*smooth(5,20,g-b),smooth(137,214,g)),[237,172,119]]
   if(x<-24&&y>36&&r<112&&g<36)return [smooth(117,49,r)*smooth(36,43,y),[48,6,13]]
   return 0
 })
 const caps=[[562,356],[603,319],[522,319],[562,277]]
 for(const [j,[x,y]]of caps.entries()){
   clear(a.keys,256*j,0,256,256,'#211015')
   badge(a.keys,front,[x-15,y-16,x+15,y+16],[256*j+2,2,252,252],'#ffb862',(r,g,b,u,v)=>smooth(75,161,g)*smooth(55,119,r)*smooth(15.4,13.5,dist(u,v,x,y)))
 }
 clear(a.details,0,0,1024,1024,'#841c25')
 stroke(a.details,[[72,128],[184,128]],'#360911',15)
 stroke(a.details,[[328,128],[440,128]],'#360911',15)
 stroke(a.details,[[384,72],[384,184]],'#360911',15)
 shape(a.details,[[588,76],[691,76],[691,180],[588,180]],'#340a11')
 shape(a.details,Array.from({length:10},(_,i)=>[896+Math.sin(i*Math.PI/5)*(i%2?36:76),128-Math.cos(i*Math.PI/5)*(i%2?36:76)]),'#340a11')
 badge(a.details,front,[389,260,412,281],[4,276,374,374],'#25050b',(r,g,b)=>smooth(112,53,r))
 a.data=plane(1344,536,'#73222a')
 ink(a.data,[0,0,1344,536],back,quad([475,260],[576,211],[599,245],[496,297]),'#e9ccb5',(r,g,b)=>smooth(141,198,g))
 relief(id,'front',p,(r,g,b)=>g>77?[.375,.469]:[.515,.087])
 finish(id,a)
}
