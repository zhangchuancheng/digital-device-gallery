const {sat,smooth,mix,rgb,plane,save,source,shape,quad,sheet,ink,rough}=require('./print.cjs')
const id='deathadder4-eva01'
const panel='#242528',titanium='#535964',grape='#73519c',violet='#49277d',lime='#afd655',white='#f6f4f3'
const scaled=(w,h,col,rect)=>{const g=plane(w,h,col);g.scale(w/rect[2],h/rect[3]);g.translate(-rect[0],-rect[1]);return g}
function hex(ctx,x,y,rx,ry,shear,tilt,color,outline){
  const pts=s=>Array.from({length:6},(_,j)=>{
    const a=(j*60+tilt)*Math.PI/180,p=s*Math.cos(a)*rx,q=s*Math.sin(a)*ry
    return [x+p+q*shear,y+q]
  })
  shape(ctx,pts(.891),color)
  // Each fine rule has a gap on both sides of the corner, as in jp28.jpeg.
  // Scale each stroke independently instead of wrapping a single dash phase.
  const ring=pts(.991)
  ctx.lineWidth=.795;ctx.strokeStyle=outline
  ctx.beginPath()
  for(let i=0;i<6;i++){
    const [x0,y0]=ring[i],[x1,y1]=ring[(i+1)%6]
    for(const [a,b] of [[0,.062],[.128,.872],[.938,1]]){
      ctx.moveTo(mix(x0,x1,a),mix(y0,y1,a));ctx.lineTo(mix(x0,x1,b),mix(y0,y1,b))
    }
  }
  ctx.stroke()
}
async function clicks(){
  // Coordinates of the orthographic product photograph, offset (525, 140).
  const p=scaled(2560,2560,panel,[45,12,358,358])
  for(let [x,y,w,h,d] of [[113,48,29,25,-.1],[153,74,29,28,-.04],[152,24,29,25,-.01],[195,49,29,27,0],[196,101,29,27,.02],[197,200,30,27,0],[275,36,28,26,.1],[313,60,29,28,.04],[271,84,29,29,.06],[355,81,29,31,.03],[315,113,29,30,.06],[359,139,29,30,.1],[312,165,27,29,.09],[353,192,29,29,.09]]){
    p.save()
    p.beginPath();p.rect(0,0,440,x===353?170:380);p.clip()
    hex(p,x,y,w,h,d,0,titanium,'#78818f')
    p.restore()
  }
  const jp=await source(id,'jp28.jpeg')
  const reproj=sheet([
   [225,259,575,600],[245,253,684,646],[264,152,1017,423],[290,184,1046,571],
   [267,101,1133,309],[305,165,1142,569],[297,170,1077,562],[313,167,1194,602],
   [291,203,1005,625],[304,208,1062,686],[325,214,1116,682],[342,203,1210,735],
   [317,226,1076,766],[299,233,965,740],[366,197,1333,812],
   [286,276,790,832],[295,272,830,823],[304,288,865,891],[289,282,736,859],
   [266,334,574,1018],[304,316,869,982],[322,278,1013,961],[325,237,1168,820],
   [224,351,278,984],[246,350,420,1046],[288,351,687,1205],
   [325,349,942,1301],[359,344,975,1326],[363,282,1077,1090],[363,227,1240,917],
   [239,285,562,733],[283,293,732,895],[250,215,826,537],
   [375,161,1423,729],[377,84,1617,506],[267,25,1248,152]
  ])
  ink(p,[224,92,152,264],jp,(u,v,x,y)=>reproj(x,y),'#b4d569',(r,g,b,tx,ty,x,y)=>{
    if(x<252&&y<214||x<258&&y<143||x>303&&y<138)return 0
    if(y<239&&(tx<820&&ty<561||tx+ty*.83<1154||tx<1067&&ty<378))return 0
    return smooth(12,47,g-b)*smooth(92,159,g)
  })
  // The narrow RAZER lockup in official-1.jpg and jp29.jpeg. The E is three
  // detached strokes and the A has no crossbar. Match the cable-to-tail axis.
  p.save();p.translate(116.5,84.7);p.rotate(Math.PI/2)
  p.strokeStyle=lime;p.lineWidth=1.82;p.lineCap='butt';p.lineJoin='miter'
  const {Path2D}=require('@napi-rs/canvas')
  for(const d of [
    'M1 16V1H7.7C12.8 1 12.8 8.3 7.7 8.3H1M6.6 8.3L12.1 16',
    'M22 16L27.8 1 33.5 16','M46 1H56L46 15.3H57',
    'M68 1H79M68 8H79M68 15H79',
    'M91 16V1H97.6C102.7 1 102.7 8.3 97.6 8.3H91M96.6 8.3L102.2 16'
  ])p.stroke(new Path2D(d))
  p.restore()
  shape(p,[[105.4,197],[107.6,239],[109.1,247],[111.8,242],[111.1,197],[113.9,244],[112.3,249],[111.3,251],[113.2,325],[111.64,335],[109.89,252],[105.76,248]],'#fe9931')
  shape(p,[[108.23,247.75],[110.24,246.71],[111.74,248.6],[110.2,251]],'#32252d')
  save(id,'click-ink',p)
  rough(p,(r,g,b)=>r>94?[.367,.123]:r>64?[.394,.111]:[.485,.052])
  save(id,'click-finish',p)
}
async function back(){
  const g=scaled(2048,2256,grape,[45,312,358,395])
  for(const v of [[149,432,29,30,.095],[197,407,29,31,.04],[244,381,30,31,.06],[290,409,28.8,31,.085],[332,382,23,30,.11],[287,353,28.6,30,.085],
      [288,465,29,31,-.03],[325,488,25,29,-.05],[322,538,25,28,-.15],[280,568,28,26,-.18],[275,609,28,24,-.23],
      [105,540,23,27,.259],[105,588,24,25,.224],[143,617,26,24,.217],[186,642,27,22,.156]]){
    hex(g,...v,3.2,violet,'#4e2975')
  }
  // Printed mark traced from the JP close-up and the factory overhead.
  shape(g,[[178,471],[218,454],[226.5,461],[226.5,501.3],[197.7,501.3],[197.7,480],[178.4,484]],'#b6e43a')
  shape(g,[[197.7,531],[226.5,531.4],[226.5,560],[243,560.5],[243,571.2],[178.7,569.8],[178.7,558.4],[197.7,559]],'#b6e43a')
  shape(g,[[137.7,501.5],[183.5,505.5],[183.5,506.9],[156.6,505.5],[156.6,512.1],[179.4,513.65],[179.4,515.7],[156.6,514.5],[156.6,522.1],[186.5,523.8],[186.5,525.97],[137.9,522.9]],white)
  shape(g,[[184.5,505.4],[206.5,505.9],[219.5,519.8],[233.9,505.2],[241.8,504.9],[222.8,527.2],[204.2,527.2]],white)
  shape(g,[[226,527.1],[244.8,504.7],[266,503.5],[283,523.2],[263.6,525.6],[248.5,510],[234.5,526.9]],white)
  save(id,'palm-ink',g)
  rough(g,(r,g,b)=>g>130?[.368,.106]:r<92?[.479,.171]:[.41,.275])
  save(id,'palm-finish',g)
  // jp31.jpeg, perspective corrected by [655,574] [1369,699] [1364,922]
  // [645,799]. Trace the visible serifs and clipped ends of the safety rule
  // independently. This keeps the flake highlights out of the ink.
  const {Path2D}=require('@napi-rs/canvas')
  const side=scaled(2048,512,grape,[0,0,1536,384])
  const forms={
    E:'M0 0H56L58 30H54Q49 7 31 7H22V55H26Q38 55 40 37H44V81H40Q38 62 26 62H22V109Q22 115 28 115Q49 115 57 87H61L57 122H0V118Q7 118 7 108V16Q7 4 0 4Z',
    V:'M0 0H36V4Q26 5 29 17L44 86 59 18Q62 4 51 4V0H75V4Q69 4 66 17L42 123H35L9 18Q6 4 0 4Z',
    A:'M0 122V118Q7 116 10 100L35 0H42L69 105Q72 118 78 118V122H41V118Q53 118 49 103L46 88H20L17 104Q14 118 26 118V122ZM22 79H44L33 33Z',
    N:'M0 0H25L59 79V19Q59 5 49 4V0H76V4Q66 4 66 19V123H60L17 27V102Q17 118 28 118V122H0V118Q10 118 10 103V13L6 7 0 4Z',
    G:'M64 0H60L56 5C48 0 45 -2 37 -2C13 -2 0 24 0 62C0 98 13 124 38 124Q56 124 68 113V79Q68 70 75 70V66H42V70Q51 70 51 81V110Q48 117 39 117C20 117 20 81 20 61C20 42 21 5 39 5Q56 5 61 36H65Z',
    L:'M0 0H38V4Q25 4 25 15V109Q25 115 30 115Q52 115 56 82H61L58 122H0V118Q8 118 8 110V14Q8 4 0 4Z',
    I:'M0 0H35V4Q26 4 26 14V108Q26 118 35 118V122H0V118Q9 118 9 108V14Q9 4 0 4Z',
    O:'M37 -2C13 -2 0 25 0 61C0 98 13 124 37 124C61 124 74 98 74 61C74 24 61 -2 37 -2ZM37 5C52 5 54 35 54 61C54 87 52 117 37 117C22 117 20 87 20 61C20 34 22 5 37 5Z',
    T:'M2 0H68L69 35H65Q62 7 47 7H44V108Q44 118 54 118V122H16V118Q26 118 26 108V7H22Q7 7 5 35H1Z',
    S:'M50 0H46L42 6Q34 -2 24 -2C10 -2 1 12 1 30C1 69 43 74 43 99C43 112 37 117 29 117Q10 117 5 83H1V123H5L9 117Q20 124 28 124C48 124 56 108 56 88C56 50 14 42 14 21C14 11 19 5 25 5Q42 5 47 35H51Z',
    Y:'M0 0H36V4Q25 5 30 18L42 54 56 18Q61 4 49 4V0H74V4Q68 4 63 17L47 64V107Q47 118 58 118V122H18V118Q29 118 29 107V66L10 18Q6 4 0 4Z',
    P:'M0 0H32C53 0 62 14 62 36C62 62 49 74 26 74V108Q26 118 36 118V122H0V118Q8 118 8 108V14Q8 4 0 4ZM26 68C39 68 43 61 43 36C43 17 40 6 30 6H26Z',
    '-':'M0 76H35V89H0Z',
    '0':'M27 -2C7 -2 0 26 0 61C0 98 8 124 27 124C46 124 54 98 54 61C54 27 47 -2 27 -2ZM27 5C34 5 36 28 36 61C36 97 34 117 27 117C20 117 18 97 18 61C18 27 20 5 27 5Z',
    '1':'M1 19L26 -2H30V109Q30 118 41 118V122H3V118Q14 118 14 109V28Q14 16 3 23Z'
  }
  side.fillStyle='#543575'
  const chars='EVANGELIONTESTTYPE-01'
  const positions=[46,98,164,236,310,393,457,521,560,641,748,819,888,949,1050,1119,1191,1258,1329,1371,1444]
  for(let i=0;i<chars.length;i++){
    side.save();side.translate(positions[i],54);side.fill(new Path2D(forms[chars[i]]),'evenodd');side.restore()
  }
  side.save();side.beginPath();side.rect(46,205,1440,101);side.clip()
  for(let i=-1;i<12;i++){
    const x=65+124*i
    shape(side,[[x,209],[x+76,209],[x+151,303],[x+75,303]],'#543575')
  }
  side.restore()
  save(id,'side-inscription',side)
}
async function sole(){
  const g=scaled(1536,3072,'#22222a',[-34,0,68,136])
  const base=await source(id,'jp34.jpeg')
  const silver=(r,g,b)=>smooth(8,33,b-r)*smooth(81,150,b)
  ink(g,[-23,37.3,45,7.65],base,quad([442,851],[838,274],[918,310],[563,903]),'#8c95a2',silver)
  ink(g,[-22,69.7,10.4,1.72],base,quad([814,1006],[916,866],[939,873],[838,1017]),'#9aa5b1',silver)
  ink(g,[-20.7,75.5,41.4,6.7],base,quad([890,1078],[1275,521],[1367,560],[984,1125]),'#949ead',silver)
  const fine=await source(id,'official-6.jpg')
  ink(g,[-23,84,46,14],fine,quad([732,659],[907,609],[968,656],[785,711]),'#535461',(r,g,b,x,y,X,Y,u,v)=>{
    if (x<761|| y>706-(x-787)*.248)return 0
    return smooth(52,87,g)
  })
  save(id,'underside-ink',g)
}
async function run(){require('./print.cjs').grain(id);await clicks();await back();await sole()}
run().catch(e=>{console.error(e);process.exitCode=1})
