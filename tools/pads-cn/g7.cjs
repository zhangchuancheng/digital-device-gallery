const {sat,smooth,mix,rgb,plane,save,source,shape,quad,sheet,ink,rough,root,axis,lum,dist,text,stroke,oval,fld,relief,dial,legends,badge,finish,lines,clear}=require('./texture.cjs')
module.exports=async id=>{
 const gold=id.endsWith('xiaohai')
 const base=gold?'#d6b05c':'#287481',button=gold?'#d9b469':'#292b35',dark=gold?'#1c1c25':'#d7d9df'
 const a=legends({labels:{10:'L5',11:'R5'},top:'#1a1d26',ink:'#c8af67',side:button,sidefg:dark,face:base,left:' ',right:' ',long:button,triggerfg:dark})
 const p=fld(base)
 const src=await source(id,gold?'4-4.jpg':'review5-1.jpg')
 const rear=await source(id,gold?'4-10.jpg':'0-6.jpg')
 const caps=gold?[[853,351],[903,302],[798,298],[848,249]]:[[662,436],[706,402],[622,401],[664,365]]
 for(const [j,[x,y]] of caps.entries()){
    clear(a.keys,j*256,0,256,256,'#181d27')
    badge(a.keys,src,[x-20,y-20,x+20,y+20],[256*j+4,4,248,248],'#e6c36c',(r,g,b,u,v)=>smooth(83,169,g)*smooth(18,38,r-b)*smooth(19.5,14,dist(u,v,x,y)))
 }
 clear(a.details,0,0,1024,1024,button)
 clear(a.details,0,256,395,395,"#181d27")
 clear(a.details,0,635,395,389,"#d4b059")
 stroke(a.details,[[83,125],[83,79],[146,79],[146,91]],dark,9)
 stroke(a.details,[[109,105],[109,153],[171,153],[171,105],[109,105]],dark,9)
 for(let j=0;j<3;j++)stroke(a.details,[[334,94+j*22],[434,94+j*22]],dark,8)
 text(a.details,'M',645,119,111,dark,187,700)
 badge(a.details,src,gold?[618,302,674,334]:[481,399,523,427],[768,43,256,155],dark,(r,g,b,x,y)=>gold?smooth(106,56,g)*smooth(25,17,Math.abs(x-646)):smooth(84,151,g))
 a.data=plane(1152,720,gold?'#20222b':'#112831')
 if(gold){
  for(let y=38.7;y<77;y+=3.14){
   for(let x=-53+(Math.round(y/3.14)%2)*1.82;x<55;x+=3.64){
     p.globalAlpha=.81*smooth(39,64,y)
     const hex=Array.from({length:7},(_,j)=>[x+2.09*Math.sin(j*Math.PI/3),y+2.09*Math.cos(j*Math.PI/3)])
     stroke(p,hex,'#684221',.118)
     for(let j of [1,3,5])stroke(p,[[x,y],hex[j]],'#6a4322',.1)
   }
  }
  p.globalAlpha=1
  badge(p,src,[589,503,708,526],[-11.9,66.72,23.8,4.36],'#101420',(r,g,b)=>smooth(96,44,g))
  badge(a.details,src,[616,225,681,280],[0,260,384,372],'#fee080',(r,g,b,u,v)=>smooth(104,162,g)*smooth(24,18,dist(u,v,647,253)))
  badge(a.details,src,[492,368,590,458],[0,633,389,389],'#11121a',(r,g,b)=>smooth(112,47,g))
  clear(p,-82,-3,164,4,'#d6b05c')
  for(let s of [-1,1]){
    const pts=[[59,16],[63,28],[53,46],[44,61],[33.3,75.7],[29,78],[26,81],[11,109],[84,109],[84,7],[58,7]]
    shape(p,pts.map(([x,y])=>[s*x,y]),'#181e27')
  }
  const left=quad([339,362],[433,516],[416,526],[320,372])
  ink(p,[-71,29,32,48],src,(u,v,x,y)=>{
   let X=x+55.84,Y=y-53.46
   return left(.5+(.548*X+ .836*Y)/39,.5+(-.836*X+.548*Y)/5.4)
  },'#e6c780',(r,g,b,u,v,x,y)=>Math.abs(-.836*(x+55.84)+.548*(y-53.46))<2.68&&Math.abs(.548*(x+55.84)+.836*(y-53.46))<19.42&&u<328+.654*(v-350)?smooth(66,133,g):0)
  badge(p,src,[868,413,972,586],[44.8,45.66,21.9,36.82],'#e7cc91',(r,g,b,x,y)=>smooth(79,155,g)*smooth(0,7,x-868)*smooth(971,961,x)*(x+(y-401)*.56<907?0:1))
  badge(a.data,rear,[521,258,720,358],[32,28,1088,559],'#d4d5d5',(r,g,b)=>smooth(68,165,g))
  clear(a.data,0,609,1152,111,'#e2e2de')
 }else{
  const map=axis([
    [0,4,344,47],[0,76,344,296],[0,15,344,100],[0,27,344,144],[0,62,344,257],[0,69.7,344,283],
    [-41,26.8,180,128],[41,26.8,504,131],[-21,51,256,215],[21,51,425,212],[-21,63.45,257,269],[-30.85,59.2,220,251],[-11.15,59.2,295,251],[21,63.8,425,260],[10.98,59.6,391,253],[30.72,59.7,466,249],[0,65,344,270],[0,30.22,344,155],
    [-19,11.96,266,84],[19,11.96,418,84],[41,16.2,505,92],[41,37.4,504,169],[51.6,26.8,548,131],[30.4,26.8,462,130],
    [33,5,472,54],[50,9,540,63],[56,12,554,69],[61,19,578,103],[65,33,600,149],[71,50,624,228],[75,69,641,320],[75,85,646,390],[69,97,640,454],[58,103,608,474],[46,94,545,416],[36,80,486,315],[33,76,472,295],
    [-33,5,214,54],[-50,9,146,63],[-56,12,134,69],[-61,19,108,103],[-65,33,83,149],[-71,50,61,228],[-75,69,41,320],[-75,85,37,390],[-69,97,46,454],[-58,103,82,474],[-46,94,143,416],[-36,80,202,315],[-33,76,211,295]
  ].map(([x,y,u,v])=>[x,y,u+159,v+270]))
  ink(p,[-80,1,160,106],src,map,null,(r,g,b,u,v,x,y)=>{
    const poleL=dist(x,y,-41,26.8),poleR=dist(x,y,21,51)
    if(dist(x,y,-19,11.96)<3.79||dist(x,y,19,11.96)<3.79||dist(x,y,0,15)<6.16||(Math.abs(x)<4.79&&Math.abs(y-27)<2.91)||(Math.abs(x)<4.4&&Math.abs(y-62)<2.49))return [1,[43,115,132]]
    if(poleL<13.1||poleR<13.1||dist(x,y,-21,51)<12.74)return [1,[32,92,111]]
    if(x<-5&&u<469&&v<540&&Math.hypot((u-415)/49.5,(v-491)/49.5)<1.02)return [1,[41,78,99]]
    if(x>7&&x<36&&y>60&&y<69&&g<75)return [1,[32+g*.15,65+g*.26,94+g*.39]]
    if(Math.min(...[[41,16.2],[41,37.4],[30.4,26.8],[51.6,26.8]].map(([X,Y])=>dist(x,y,X,Y)))<5.38)return 0
    let q=Math.abs(x),split=64.21-.495*(y-20)+2.55
    if(y>73&&q<31&&g<67)return [1,[39,74,100]]
    if(y>76&&q<32.6+.48*(y-76)||v>742||y<5&&q<47)return [1,[31,56,61]]
    if(q>split-5&&y>15){
     if(y>76&&q<38+.44*(y-76)&&b>g)return [1,[44,54,56]]
     if(r<19&&g<41&&b<49)return [1,[46,54,58]]
     if(g>r+40&&g>81)return [1,[r*1.06,g*.96,b*.9]]
     return [1,[r*1.12,g*1.08,b*1.14]]
    }
    if(r-b>7&&r>125)return [1,[r*.994+6,g*.976,b*.906]]
    if(g<47)return [1,[38,82,107]]
    return [1,[r*.8+4,g*.81,b*.89]]
  })
  clear(a.details,0,256,396,379,'#e7e6e2')
  badge(a.details,src,[478,350,525,386],[0,272,389,331],'#1a1b20',(r,g,b,u,v)=>smooth(133,48,g)*smooth(20,16,dist(u,v,501,369)))
  badge(a.data,rear,[304,699,485,778],[41,57,1072,572],'#aab8c0',(r,g,b)=>smooth(62,120,g))
 }
 // Isolate the coating distribution as a separate material channel.
 relief(id,'front',p,(r,g,b)=>gold?(g>112?[.37,.66]:[.54,.029]):(r>b&&r>135?[.331,.544]:[.49,.149]))
 finish(id,a)
}
