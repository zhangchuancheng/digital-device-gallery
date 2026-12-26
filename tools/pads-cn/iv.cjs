const {sat,smooth,mix,rgb,plane,save,source,shape,quad,sheet,ink,rough,root,axis,lum,dist,text,stroke,oval,fld,relief,dial,legends,badge,finish,lines,clear}=require('./texture.cjs')
module.exports=async id=>{
 const wk=id.endsWith('wukong'),face=wk?'#2b292c':'#26262c'
 const p=fld(face),a=legends({top:wk?'#c7ae76':'#626268',ink:wk?'#15120f':'#323238',side:wk?'#c7ae76':'#2c2d32',sidefg:'#101014',face,sub:'#323237',subfg:'#121216'})
 const lcd=plane(896,448,wk?'#121628':'#101115')
 const label=plane(1536,672,'#161619')
 let logo
 if(wk){
  const front=await source(id,'1-12.jpg'),rear=await source(id,'1-9.jpg'),side=await source(id,'1-5.jpg')
  lines(p,12400,[-85,-4,170,114],'#9b908d',.12)
  lines(p,8400,[-85,-4,170,114],'#030308',.108)
  a.cap=plane(1024,512,'#19191c')
  const map=quad([574,235],[752,235],[751,323],[575,325])
  ink(lcd,[0,0,896,448],front,map,null,(r,g,b,x,y)=>[smooth(47,156,g),r-g>30?[248,98,88]:[218,231,245]])
  badge(label,rear,[580,334,755,381],[510,49,516,136],'#eee9cf',(r,g,b)=>smooth(71,211,g))
  stroke(label,[[164,501],[1370,501]],'#ccc7b6',6)
  text(label,'FLYDIGI APEX 4 Elite Gaming Controller',768,569,54,'#eee9dc',1210,600)
  // Blank serial area — a sample number is personal to the unit pictured.
  logo=[front,[605,109,720,217]]
  a.appear='#dfc575'
  ;[[[269,253,368,339],0],[[774,466,908,577],512]].forEach(([bounds,x])=>badge(a.cap,front,bounds,[x+10,10,492,492],'#49484b',(r,g,b)=>smooth(45,104,g)*.72))
 }else{
  const ref=await source(id,'ref7-0.jpg'),real=await source(id,'5-5.jpg')
  const map=axis([
    [-44,32,208,278],[-21,59,254,386],[21,59,421,396],[44,32,548,265],[-21,18,304,205],[21,18,471,194],[0,16,390,195],
    [0,60,340,398],[-6,75,309,473],[6,75,356,475],[-32,80,207,507],[32,80,489,518],
    [44,43.5,534,319],[55.5,32,600,269],[44,20.5,555,217],[32.5,32,494,263],
    [68,34,707,266],[56,11,652,195],[73,50,738,375],[76.9,71,764,502],[75,94,761,642],[60,105,679,711],[50,97,627,665],[38,85,532,565],
    [43,55,540,388],[55,48,605,352],[47,63,564,444],[58,80,661,567],[68,78,709,551],[48,82,611,578],
    [-33,59,200,385],[-52,56,138,425],[-67,44,144,338],[-74,57,109,408],[-77,74,89,498],[-72,86,97,579],[-59,104,153,647],[-47,94,167,558],[-39,87,183,531],
    [-68,79,97,529],[-49,82,126,550],[-43,35,210,294],[-58,46,155,352],[-44,73,161,485],[-38,64,192,445]
  ],.43)
  const right=[207,207,202],gold=[210,179,126]
  ink(p,[-80,13,161,95],ref,map,null,(r,g,b,x,y,X,Y)=>{
    const d=lum(r,g,b)
    if(x<192||x>1803||y>1654||Y<11)return 0
    if(X>19&&x>1100&&y>518){
      if(x*.43>Math.min(769,697+.22*(y*.43-267))||x*.43<478+.86*(y*.43-518))return 0
      if(dist(X,Y,44,43.5)<5.4||dist(X,Y,55.5,32)<5.4||dist(X,Y,44,20.5)<5.5||dist(X,Y,32.5,32)<5.5)return 0
      if(d>102&&y*.43>339&&x*.43>527&&x*.43<734&&x*.43>541+.59*(y*.43-560)&&d<240)return [smooth(96,162,d),right]
      if(b-r>3&&x*.43>476)return [smooth(3,17,b-r),d>88?[106,101,130]:[51,48,65]]
      if(d<46&&x*.43>501)return [smooth(50,17,d),[16,16,22]]
    }
    if(X<-24&&x*.43<245&&y*.43>309&&y*.43<657){
      if(x*.43<Math.max(90,127-(y*.43-351)*.33)||dist(X,Y,-21,59)<14.4||dist(X,Y,-44,32)<14.3)return 0
      if(d>68&&(X>-60||d<104&&x*.43>145)&&x*.43<196&&y*.43<502)return [smooth(64,185,d),d>175?[248,229,177]:[140,132,129]]
      if(b-r>4)return [smooth(3,17,b-r),d>76?[94,91,117]:[48,46,61]]
    }
    if(Math.abs(X)<5.7&&Y>54&&Y<68&&r-b>20)return [smooth(14,48,r-b),gold]
    return 0
  })
  for(let y=42;y<81;y+=.69)for(let x=-46;x<46;x+=.69){
    if(Math.abs(x)<15+.46*(y-42) && !(y<69&&Math.abs(x)<5.6))oval(p,x,y,.37,.37,'#26282d')
  }
  badge(lcd,await source(id,'ref1-14.jpg'),[388,292,612,429],[82,27,730,394],'#ffda96',(r,g,b)=>smooth(95,216,g))
  logo=[real,[400,131,544,262]]
  a.appear='#cac9c5'
  clear(label,0,0,1536,672,'#15151b')
  // The official turntable shows an unprinted service hatch.
 }
 badge(a.details,logo[0],logo[1],[0,464,482,447],a.appear,(r,g,b)=>wk?smooth(100,164,g)*smooth(22,64,r-b):smooth(124,191,g))
 a.screen=lcd;a.data=label
 relief(id,'front',p,(r,g,b)=>wk?[.445-.1*smooth(32,65,g),.27+.15*smooth(35,79,g)]:[.365+.08*smooth(56,141,g),r-b>23?.47:.061])
 finish(id,a)
}
