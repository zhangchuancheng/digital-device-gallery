const {sat,smooth,mix,rgb,plane,save,source,shape,quad,sheet,ink,rough,root,axis,lum,dist,text,stroke,oval,fld,relief,dial,legends,badge,finish,lines,clear}=require('./texture.cjs')
module.exports=async id=>{
 const red=id.endsWith('asuka'),base=red?'#ae3027':'#222127'
 const p=fld(base),a=legends({top:red?'#ebaf56':'#454346',ink:red?'#90552f':'#232225',side:red?'#ebaf56':'#49484c',sidefg:red?'#9a5537':'#18191f',face:red?'#611b1e':'#831418',left:' ',right:' ',long:red?'#d54b37':'#c04036',triggerfg:'#60231d'})
 const inkfg=red?'#a95a35':'#15161c'
 stroke(a.details,[[191,117],[191,76],[250,76],[250,94]],inkfg,9)
 stroke(a.details,[[216,103],[216,145],[282,145],[282,103],[216,103]],inkfg,9)
 for(let j=0;j<3;j++)stroke(a.details,[[712,87+j*28],[824,87+j*28]],inkfg,9)
 if(red){
  const src=await source(id,'3-0.jpg')
  const map=axis([
   [-42,30,310,390],[42,30,687,390],[-21,55,402,502],[21,55,592,504],
   [0,42,500,431],[0,6,500,273],[-21,18,407,314],[21,18,594,314],
   [66,34,804,407],[71,44,824,454],[75,59,840,517],[77.2,77,848,588],[74,93,839,668],
   [63,104,811,730],[54,101,784,714],[38,84,675,635],[31,80,648,604],[41,59,684,511],
   [57,50,748,464],[47,73,712,583],[69,74,810,568],
   [-66,34,196,407],[-71,44,176,454],[-75,57,159,521],[-77.3,78,149,610],[-74,96,161,690],
   [-63,104,185,725],[-54,101,217,710],[-38,84,322,636],[-31,80,354,604],[-41,59,312,511],
   [-57,50,251,464],[-47,73,294,583],[-69,74,191,568]
  ])
  ink(p,[-80,10,160,97],src,map,null,(r,g,b,u,v,x,y)=>{
    if(dist(x,y,-42,30)<15.3||dist(x,y,21,55)<15.3||Math.abs(x)<34&&y<42||dist(x,y,-21,55)<15.8)return 0
    if(Math.abs(y-30)+Math.abs(x-42)<17||y<40&&x<-36||x<-23&&dist(x,y,-42,30)<18.8||dist(x,y,21,55)<17.8||y>66&&Math.abs(x)<25||y<45&&x<48||x<-57&&y<46)return 0
    if(u<164||u>835||v>733||Math.min(r,g,b)>210&&(x<44||y>69))return 0
    if(x>44&&y>36&&u>706&&v>410){
      if(g>167&&b>151&&r>202&&Math.abs(r-g)<6)return 0
      if(g>r+35&&y>75)return 0
      let s=smooth(44,52,x)*smooth(37,44,y)*smooth(835,824,u)
      if(r>98&&Math.abs(g-b)<27&&g/r>.36&&g/r<.62&&r-g>42&&y<44)return 0
      if(g<62&&r>116&&r-g>65&&b>g*.67&&x<52)return 0
      return [s,[r*1.12,g*.98,b*.99]]
    }
    if(x<-35&&v>433&&v<721&&u<346){
      if(r>180&&g>116&&b<148)return [1,[255,193,75]]
      if(g>r+25||r>222||u<180&&v<603||x>-56&&y>78)return 0
      return [smooth(155,51,r),[r*.8,g*.7,b*.76]]
    }
    if(r<122&&x<5&&x>-5&&y>69&&y<73)return [smooth(122,61,r),[70,16,12]]
    return 0
  })
  badge(a.details,src,[463,276,538,343],[0,464,482,447],null,(r,g,b)=>[g>110?1:smooth(80,28,r),g>100?[234,231,229]:[12,11,17]])
  a.screen=plane(768,336,'#72141a')
  badge(a.screen,await source(id,'0-0.jpg'),[1111,325,1191,351],[48,56,672,224],'#fff1cc',(r,g,b)=>smooth(66,177,g))
 }else{
  const src=await source(id,'review0-0.webp'),close=await source(id,'review4-6.jpg'),glass=await source(id,'review0-4.webp')
  const map=axis([
   [-42,30,330,202],[42,30,625,205],[-21,55,373,287],[21,55,514,296],[-21,18,416,139],[21,18,553,135],[0,37,472,214],[0,5,491,107],
   [40,57,593,306],[52,67,647,350],[63,47,710,274],[68,39,718,229],[75,58,750,346],[77,76,772,440],[72,94,774,521],[60,104,724,563],[53,99,687,527],[34,81,571,411],[26,77,529,396],
   [-62,39,270,241],[-75,60,228,344],[-77,77,218,401],[-68,94,227,474],[-59,104,255,492],[-37,85,301,406],[-29,77,328,380],[0,76,429,385]
  ])
  ink(p,[-80,12,160,96],src,map,null,(r,g,b,u,v,x,y)=>{
    if(y<38&&x<-8||dist(x,y,-21,55)<17.5||y<19&&x<-29||x<-54&&y<49||Math.abs(x)<24&&y<36||Math.abs(x-42)+Math.abs(y-30)<17.6||dist(x,y,-42,30)<14.5||dist(x,y,21,55)<13.6||dist(x,y,-21,55)<15.8)return 0
    if(x>36&&x<69&&y>36&&u>583&&u<730&&v>236&&v<482&&u+(.12*v)<771&&u+.69*v>802){
      if(g>118&&u+v*.11<750)return [smooth(114,166,g),[222,219,218]]
    }
    if(dist(x,y,-42,30)<16.6||dist(x,y,21,55)<17||y>72||x<-53&&y>49||x<-62||x>66||v<134||y>75||r-b>42||g>154||u>700&&v<256)return 0
    if(g>57)return [smooth(58,112,g),[87,82,79]]
    return 0
  })
  const left=quad([545,354],[696,296],[787,476],[614,544])
  ink(p,[-72,49,21,30],close,left,null,(r,g,b,u,v,x,y)=>r-b>46&&y>60?0:r-b>46?[smooth(114,220,r)*smooth(42,145,g),[254,87,36]]:[smooth(91,188,g),[218,217,209]])
  a.screen=plane(768,336,'#821317')
  badge(a.screen,glass,[398,244,603,345],[0,0,768,336],'#ff562b',(r,g,b)=>smooth(120,206,r)*smooth(75,156,r-g))
  badge(a.details,glass,[424,114,573,229],[0,464,482,447],null,(r,g,b)=>[g>102?1:smooth(93,45,r),g>100?[216,212,213]:[22,20,21]])
 }
 a.data=plane(1272,572,red?'#351e22':'#1a1b21')
 text(a.data,'FLYDIGI',636,157,76,'#adaba8',1140,700)
 text(a.data,'APEX 5  Elite Gaming Controller',636,300,48,'#868584',1090,600)
 stroke(a.data,[[92,382],[1180,382]],'#5b5656',4)
 text(a.data,'SHANGHAI FLYDIGI ELECTRONICS TECHNOLOGY CO., LTD.',636,450,32,'#828183',1110,500)
 relief(id,'front',p,(r,g,b)=>[red?.448:.463,r-b>103?.188:.081])
 finish(id,a)
}
