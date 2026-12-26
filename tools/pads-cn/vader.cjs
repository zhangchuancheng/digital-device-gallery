const {sat,smooth,mix,rgb,plane,save,source,shape,quad,sheet,ink,rough,root,axis,lum,dist,text,stroke,oval,fld,relief,dial,legends,badge,finish,lines,clear}=require('./texture.cjs')
module.exports=async id=>{
 const p=fld('#ded1ba'),a=legends({top:'#b53823',ink:'#761d16',side:'#1a191f',sidefg:'#39353a',face:'#ded1ba',sub:'#1a191f',subfg:'#38383a',long:'#19181e',triggerfg:'#3a393e'})
 const src=await source(id,'ref9253.webp'),rear=await source(id,'ref9263.webp')
 const warp=axis([
 [-43,31,208,205],[43,31,575,196],[-21,57,299,313],[21,57,482,312],[0,5,393,75],[0,32,393,195],[0,74,393,389],
 [-21,20,310,151],[21,20,478,150],[43,20,574,150],[54,31,622,197],[32,31,526,197],[43,42,575,245],[59,50,650,281],[49,59,606,322],
 [-60,15,148,132],[-68,35,114,216],[-75,55,83,303],[-77,78,64,390],[-74,95,70,479],[-60,104,143,527],[-44,91,203,466],[-34,81,253,426],[-55,77,139,389],[-60,91,124,462],
 [58,14,642,125],[68,37,684,222],[74,57,718,308],[77,79,733,409],[75,95,729,484],[61,104,662,520],[44,91,596,466],[32,80,538,419],[58,75,665,390],[62,92,677,466]
 ],820/1200)
 ink(p,[-80,7,160,100],src,warp,null,(r,g,b,u,v,x,y)=>{
    if(dist(x,y,-43,31)<15.8||dist(x,y,21,57)<16.2||dist(x,y,-21,57)<15.21||dist(x,y,59,50)<5.6||dist(x,y,49,59)<5.7)return 0
    if(Math.abs(x)<29&&y<26 || Math.abs(x)<32&&y<20)return 0
    const l=lum(r,g,b)
    if(x<-41&&y>64&&y<97&&u<275&&u>111&&v<708&&v>517)return [smooth(109,59,l),[33,33,42]]
    if(x<-25&&y>14&&y<66&&v<516&&u>117&&r-g<27)return [smooth(166,84,l),[46,67,57]]
    if(x>20&&y<54&&u<986&&u>691&&v>138&&v<447){
        if(Math.min(dist(x,y,43,20),dist(x,y,43,42),dist(x,y,54,31),dist(x,y,32,31))<5.91||r-g>51)return 0
        return [smooth(152,65,l),[42,63,60]]
    }
    if(x>35&&y>62&&u>812&&u<1071&&v>498&&v<754){
        if(u>895&&u<1050&&v<582)return [smooth(167,91,l),r-g>47?[130,30,24]:[20,19,23]]
        return [smooth(142,67,l),[50,67,57]]
    }
    return 0
 })
 badge(a.details,src,[525,146,625,237],[0,464,482,447],null,(r,g,b)=>[smooth(199,237,g)+smooth(191,133,g),g>219?[252,253,239]:[116,108,91]])
 a.data=plane(1480,610,'#1e1d20')
 badge(a.data,rear,[504,299,704,409],[10,0,1240,610],'#dad9d1',(r,g,b,x,y)=>smooth(69,160,g)*smooth(0,14,Math.min(x-504,y-299)))
 clear(a.data,1250,0,230,610,'#d7d4c9')
 relief(id,'front',p,(r,g,b)=>[.495,.035])
 finish(id,a)
}
