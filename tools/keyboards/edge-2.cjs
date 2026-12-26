// CENTAURI 60 • Unit 02. Dimensions for the etched insert follow orthographic.jpg.
// Source photos are retained separately. No red substrate or reflections in ink.
const {board,plate,relief,brand,setting,partner,word,bars,mark}=require('./engraved.cjs')
const {Path2D}=require('@napi-rs/canvas')
const {profile,signature}=require('./asuka-ink.cjs')
const {kanji}=require('./centauri-type.cjs')
const {input,write}=board('centauri60-asuka')
const red='#bc1d31',ink='#2a171f',raised='#6b1420',satin='#dccdc0',carbon='#1e1b1c',dark='#36262b'
function secret(c,x,y,w,h){
 // 機密. Component outlines follow the close-up of the left plaque on portrait.png.
 c.save();c.translate(x,y);c.scale(w/495,h/234);c.translate(-76,-18)
 const fill=d=>c.fill(new Path2D(d),'evenodd')
 fill('M76 76H97V20L132 23L124 33V76H128L139 54L149 84H124V97Q148 102 153 131Q146 154 138 137L124 106V247H98V165L76 188Q96 115 96 84H76Z')
 fill('M161 22L194 30L169 57L176 70L187 53L201 62L165 116L193 116L188 100L200 110L207 133L194 143L186 124L158 140L147 114L158 116L170 84L153 82L151 54L159 56ZM255 22L288 31L262 53L272 70L284 52L306 61L257 113L285 111L280 96Q310 101 299 129H289L285 118L258 132L252 112L269 84L246 78L244 51L255 51Z')
 fill('M202 20L242 23L231 34Q231 112 242 151H277L289 137L309 158H242Q247 180 255 187L267 160L297 174L270 204L286 214L302 185L302 211Q315 248 300 248Q265 242 247 221L184 242L187 235L236 211L218 158H139V151H217ZM255 133Q267 123 277 137L266 149Z')
 fill('M160 158H199L190 165V180Q229 187 217 214Q197 226 198 204L189 184Q179 224 142 244Q161 223 160 158Z')
 fill('M369 32L376 46H430V19L476 22L469 32V46H520L533 32L572 65H532L511 85L518 54H378Q377 99 348 88Q327 77 351 58L369 51ZM384 85Q395 145 361 144Q341 138 351 116L376 101ZM416 59Q464 62 464 82Q461 104 438 87L430 68ZM521 87Q582 116 551 145Q530 148 527 119Z')
 fill('M400 80L441 82L430 96V126Q466 102 486 62L526 73Q486 117 446 139H498L509 108L512 134Q534 152 501 164Q460 169 406 160L337 170L399 150ZM363 181L412 186L399 195V227H434V176L483 179L472 188V227H507V180L554 185L544 194V246H508V235H398V246H366Z')
 c.restore()
}
function title(c){
 // Double-line I CAN / SAVE cut into the metal. Open outline, no white fill.
 const curves=[
 'M348 292H356V333H348Z',
 'M423 292H392Q382 292 382 302V323Q382 333 392 333H423V325H393Q391 325 391 323V302Q391 300 393 300H423Z',
 'M428 333V302Q428 292 438 292H457Q467 292 467 302V333H458V316H437V333ZM437 308V302Q437 300 439 300H456Q458 300 458 302V308Z',
 'M475 333V292H483L507 316V292H516V333H508L483 308V333Z',
 'M686 304H677Q677 300 674 300H657Q654 300 654 303V306Q654 309 657 309H676Q686 309 686 319V324Q686 333 676 333H655Q645 333 645 322H654Q654 325 657 325H674Q677 325 677 322V320Q677 317 674 317H655Q645 317 645 307V302Q645 292 655 292H676Q686 292 686 304Z',
 'M690 333V302Q690 292 700 292H720Q730 292 730 302V333H721V316H699V333ZM699 308V302Q699 300 701 300H719Q721 300 721 302V308Z',
 'M735 292H745L757 322L771 292H781L761 333H754Z',
 'M787 292H827V300H796V309H820V317H796V325H827V333H787Z'
 ]
 c.save();c.lineJoin='round';c.lineWidth=.428
 for(const d of curves)c.stroke(new Path2D(d))
 c.restore()
 bars(c,347.8,340,168.18,6.73,39,.43)
 word(c,'THE HUMAN RACE ALL BY MYSELF!',644.78,341.18,182.11,6.138,14.78,13.8)
}
// The red channel separates ink from the metallic flake even on very
// narrow photographed lines. Do not manufacture glyphs in the small print.
function plateInk(c,src,x,y,w,h,dx,dy,dw,dh,range){
 const pic=src.src.getImageData(x,y,w,h),v=pic.data
 for(let j=0;j<h;j++){
    const ref=Array.from({length:w},(_,i)=>v[(i+j*w)*4]).sort((a,b)=>a-b)[Math.floor(w*.634)]
    for(let i=0;i<w;i++){
       const k=(i+j*w)*4,mask=Math.max(0,Math.min(1,(ref-v[k]-10)/range))
       v[k]=50;v[k+1]=16;v[k+2]=22;v[k+3]=Math.round(mask*255)
    }
 }
 const m=plate(w,h,null,ink);m.putImageData(pic,0,0)
 c.imageSmoothingQuality='high'
 c.drawImage(m.canvas,dx,dy,dw,dh)
}
async function back(){
 const photo=await input('underside.png'),detail=await input('portrait.png')
 const c=plate(7680,1032,red,ink,920,123.625)
 c.save();c.translate(-127,-256)
 profile(c,523.67,260.4,130.5,121.36)
 title(c)
 for(const x of [154,875.6])bars(c,x,270,144.3,6.567,32,.363)
 word(c,'EVA-02',153.19,293.38,55.868,8.495,18.97)
 word(c,'CENTAURI-60',925.05,292.58,96.45,8.57,17.3,15.87)
 secret(c,154.7,307.99,42.02,15.11)
 for(const [i,t] of ['警','報'].entries())for(const [j,d] of kanji[t].entries())
    mark(c,d,989.82+i*16.53,307.97,15.01,14.925,5.346+j*1.97,'square')
 word(c,'TOP SECRET',155.29,326.96,35.92,3.587,13.8)
 word(c,'CONFIDENTIAL',155.03,336.05,70.12,5.827,15.21)
 word(c,'EVANGELION',983.49,326.98,38.08,3.661,13.03)
 word(c,'CAUTION',976.32,335.12,45.41,5.728,14.53)
 // Keep the photographed certification and right-hand footer. Do not infer a
 // missing digit from an unrelated board or copy an owner's serial number.
 c.fillStyle=c.strokeStyle='#421520'
 word(c,'>DEVICE MODEL: CENTAURI60-EVA',155.31,351.09,79.83,2.968,13.291,15.8)
 plateInk(c,detail,166,543,336,16,155.31,355.33,68.45,3.64,57)
 word(c,'>PRODUCT SIZE: 351(L)X126(W)X43(H)MM',155.31,360.31,94,2.951,13.3,16.4)
 word(c,'>PRODUCT WEIGHT: 1320G',155.31,364.77,63.04,2.947,13.16,15.67)
 plateInk(c,photo,250,481,93,6,154.78,368.9,55.03,4.164,54)
 plateInk(c,photo,1510,457,134,30,941.95,349.93,81.22,22.43,67)
 c.fillStyle=c.strokeStyle=ink
 const arrow='M5 94V6H94M7 8L96 94'
 mark(c,arrow,287.19,360.76,11.648,12.989,8.8)
 mark(c,arrow,886.95,360.12,-11.64,12.988,8.8)
 c.restore()
 write(c,'Panel');write(relief(c,.828),'PanelEtch')
 const script=plate(3424,486,satin,'#4b3937',904,128.31)
 script.translate(-30,-38)
 signature(script)
 write(script,'Signature');write(relief(script,.916),'SignEtch')
}

async function badges(){
 const emblem=plate(918,890,red,ink,430,420)
 emblem.fill(new Path2D('M78 84L86 74Q162 184 163 74Q190 34 262 33L258 76L240 127L271 97L296 81L338 92L392 139L384 165L349 182L296 204L301 217L324 218L342 239L357 285L345 301L364 330L352 369L360 386ZM36 178H61L111 232V185H105V178H120V184H116V266L49 201V259H57V265H37V259H43V187ZM131 178H160V185H156V257H162V263H131V257H137V184H131ZM158 219L184 210V231ZM185 264H205L215 242ZM133 274H179Q227 287 190 316L221 354H193L161 318H157V350H165V356H133V350H139V281H133ZM158 280V313Q191 314 185 292Q182 279 158 280ZM208 275H242L286 341V358Z'),'evenodd')
 write(emblem,'Insignia')
 const maker=plate(1656,478,red,raised,800,231)
 brand(maker,48,16,727,132)
 maker.fillStyle=maker.strokeStyle=ink
 word(maker,'MAGNETIC SWITCH KEYBOARD',48,181,719,29.8,12.2,18.72)
 write(maker,'Maker');write(relief(maker,2.8,true),'MakerEtch')
 const copy=plate(1092,313,red,ink,309,86)
 copy.translate(-43,-119)
 copy.lineWidth=5;copy.lineCap='round';copy.lineJoin='round'
 copy.beginPath();copy.arc(84,161,30.7,0,2*Math.PI);copy.stroke()
 copy.stroke(new Path2D('M97 151C69 123 60 196 97 173M132 134V192M160 149L132 172M143 164L161 191M177 133V192M177 164C181 147 211 140 211 167V192M262 193V163Q261 142 229 154M262 169Q225 163 229 183Q234 197 262 188M278 192V150M278 169Q281 150 297 150M340 193V163Q339 142 307 154M340 169Q303 163 307 183Q312 197 340 188'))
 write(copy,'Khara')
 const cast=plate(2350,86,red,'#f65750',1175,43)
 word(cast,'DESIGNED BY MELGEEK POWERED BY MELGEEK',8,6,1159,31,14.8,15.16)
 write(cast,'Cast');write(relief(cast,1.97,true),'CastEtch')

 const tag=plate(1984,117,'#1c1a1c','#b7adab',992,58.5)
 word(tag,'ASUKA SHIKINAMI LANGLEY',10,8,972,42.5,12.97,16.79)
 write(tag,'Tag')
 const side=plate(3352,273,red,'#fff2e5',1676,136.5)
 word(side,'EVA-02',8,4,858,126,18.61,16.33)
 word(side,'CENTAURI',898,8,241,25.12,15.18,14.8)
 word(side,'EVANGELION PRODUCTION MODEL-02',898,46,763,24.462,15.43,16.246)
 side.fillStyle='#ed9d63';bars(side,899,86,762,34.12,55,.467)
 write(side,'Sidewall');write(relief(side,.83),'SideEtch')
 const front=plate(2048,205,red,'#fff6ef',1000,100)
 partner(front);write(front,'Partner')
 const latch=plate(1138,162,satin,carbon,569,81)
 word(latch,'WARNING',13,17.91,417,47.98,16.53)
 mark(latch,'M2 98L50 0L98 98Z',466,8,76,65,0)
 write(latch,'Latch')
 const dial=plate(1024,1024,satin,dark)
 setting(dial,'SETTING',512,512,449,65,Math.PI/2,.913)
 write(dial,'Dial')
 const strip=plate(1560,130,'#e88a39','#9b4413',780,65)
 word(strip,'PLAY FOR FUN NOT TO WIN',16,13.38,747,40.38,12.8,13.61)
 write(strip,'Footprint')
}
back().then(badges).catch(e=>{console.error(e);process.exitCode=1})

// Three independent scale bands on the red anodised CNC surface. The same
// source tile is shared by all cut faces; the mesh UV size is in millimetres.
function blasting(){
 const size=768,out=plate(size,size,null,ink)
 const pixels=out.getImageData(0,0,size,size),a=pixels.data
 let state=9045991
 function grain(){
   state=(Math.imul(1664525,state)+1013904223)>>>0
   return state/4294967296-.5
 }
 const heights=Float32Array.from({length:size*size},()=>grain()+.33*grain())
 const at=(x,y)=>heights[(x+size)%size+((y+size)%size)*size]
 for(let y=0;y<size;y++)for(let x=0;x<size;x++){
    const idx=4*(y*size+x)
    const up=(i,j)=>.67*at(i,j)+.24*at(i>>1,j>>1)+.09*at(i>>2,j>>2)
    const nx=up(x-1,y)-up(x+1,y),ny=up(x,y+1)-up(x,y-1)
    const q=127.5/Math.hypot(nx,ny,1)
    a[idx]=127.5+nx*q;a[idx+1]=127.5+ny*q;a[idx+2]=127.5+q;a[idx+3]=255
 }
 out.putImageData(pixels,0,0)
 write(out,'Anodised')
}
blasting()
