// REI Ayanami / Unit-00. The removable ID bridge, OLED bezel type, grip
// badges, chassis engravings and undersurface are different physical parts.
const {board,plate,relief,crop,isolate,brand,setting,partner,word,bars,mark}=require('./engraved.cjs')
const {input,write}=board('centauri80-rei')
const {Path2D}=require('@napi-rs/canvas')
const white='#f7f8f9',ink='#697787',tint='#5e6b7b',steel='#d5dbe2'
async function engrave(){
 const src=await input('back-5k.jpeg')
 const detail=await input('under-lines.png')
 // Normalise depth to the factory oblique plate, 242..1710 / 355..538 in under.png.
 const panel=plate(6144,1024,white,ink,1468,183)
 bars(panel,30,32,221,8.16,32,.345)
 bars(panel,1206,32,202,8.16,30,.345)
 word(panel,'EVA-00',32,59.1,85,10.26,17.8,18.1)
 word(panel,'CENTAURI-80',1260,59.1,148,10.29,16.1,16)
 isolate(panel,detail,[144,293,330,387],[30,75,55,22],[15,62],tint)
 isolate(panel,src,[4773,2209,4939,2294],[1352,74.1,56,21.7],[9,43],tint)
 word(panel,'TOP SECRET',35,98.9,53,4.69,11.2,18)
 word(panel,'EVANGELION',1348,98.9,60,4.69,12.5)
 word(panel,'CONFIDENTIAL',35,109,107.8,7.37,14.7,18)
 word(panel,'CAUTION',1342.7,109,65,7.37,14.7,18)
 // Five regulatory lines on each end. Work from the photographs of this unit.
 // The photographer's serial and regulatory sticker are outside both boxes.
 isolate(panel,src,[879,2437,1271,2544],[34,127,144,26.35],[5,27],'#798693')
 isolate(panel,src,[4587,2403,4970,2514],[1276,126.8,132,26.8],[6,32],'#798693')
 const arrow='M5 94V6H94M7 8L96 94'
 mark(panel,arrow,239,139,18.7,14,7)
 mark(panel,arrow,1219,139,-18.7,14,7)
 // The high-resolution etched face on the official S10 crop. Restrict the
 // sampling to bare metal on both ends so it never includes the photographed words.
 isolate(panel,detail,[1071,145,1879,542],[448,0,478,183],[8,52],'#576577')
 // Eliminate the two fragments of the surrounding quote in the source crop.
 panel.save();panel.fillStyle=white
 panel.fillRect(447.5,80,45,24);panel.fillRect(890,80,39,24);panel.restore()
 word(panel,"YOU WON'T DIE.",309,86,178,10.66,10.93,24.3)
 word(panel,'I WILL PROTECT YOU.',895,86,246,10.66,10.93,23.5)
 write(panel,'Panel');write(relief(panel,.718),'PanelEtch')
 // Hand-registered at the centre of back-5k.jpeg, x2572..3289 y1300..1468.
 // Preserve the small open join in R, the two dots, and the loop under the y.
 const mast=plate(3228,650,steel,'#46515d',785,158)
 mast.lineCap='round';mast.lineJoin='round';mast.translate(0,-5)
 const strokes=[
   [3.3,'M37 56C48 39 94 35 127 37C165 39 181 47 171 57C164 65 144 71 132 73C120 75 139 94 151 104Q181 131 192 133'],
   [4.55,'M121 56C113 73 80 101 75 119'],
   [3.58,'M174 88C181 94 208 80 204 74C201 70 182 79 173 89Q163 102 183 97Q210 90 224 79L228 75C208 96 205 107 230 94L250 84M233 63Q236 59 240 57'],
   [3.47,'M316 121C335 98 377 60 406 41C425 28 439 24 435 37C426 60 393 105 388 133M305 93C333 83 405 73 440 76'],
   [3.49,'M447 70C441 74 429 91 443 86C462 78 494 58 485 75C468 102 435 124 437 153'],
   [3.42,'M521 70C512 67 493 82 490 89Q487 96 506 86C516 81 535 71 525 81C512 93 527 91 550 79Q555 74 557 66C553 76 547 83 541 91C551 83 567 72 566 82Q561 99 601 79'],
   [3.42,'M622 69C617 65 593 81 591 88C591 95 609 83 623 77C640 71 615 89 624 87L650 80L661 64L639 95C651 85 674 63 686 65C676 75 667 86 674 87C680 87 705 65 691 80C683 93 704 84 717 79L728 66C704 89 706 100 748 76M731 55L738 48']]
 for(const [weight,d] of strokes){mast.lineWidth=weight;mast.stroke(new Path2D(d))}
 write(mast,'Signature');write(relief(mast,.61),'SignEtch')
 const crest=plate(550,564,white,'#78838f',275,282)
 isolate(crest,src,[2840,2810,3049,3028],[1,1,273,280],[8,43])
 write(crest,'Insignia')
 const center=plate(1600,461,white,'#bac1c5',800,231)
 brand(center,46,19,710,129)
 center.fillStyle=center.strokeStyle=ink
 word(center,'MAGNETIC SWITCH KEYBOARD',44,175,701,30,11,18.2)
 write(center,'Maker');write(relief(center,1.1,true),'MakerEtch')
 const copy=plate(745,218,'#e6eaed',ink)
 isolate(copy,src,[2859,1848,3030,1905],[4,3,737,212],[8,51])
 write(copy,'Khara')
 const bar=plate(3400,124,'#e9edf1','#a3acb8',1700,62)
 word(bar,'DESIGNED BY MELGEEK POWERED BY MELGEEK',25,8,1651,46,12,18)
 write(bar,'Cast');write(relief(bar,1.25,true),'CastEtch')
 const badge=plate(1856,154,'#4d626b','#e2ecf0',928,77)
 word(badge,'REI AYANAMI',8,10,912,58,17,28)
 write(badge,'Tag')
 const strip=plate(1872,131,'#10bdd6','#057f94',936,65.5)
 word(strip,'PLAY FOR FUN NOT TO WIN',8,10,919,45.5,17.6,16)
 write(strip,'Footprint')
 const edge=plate(3072,218,white,tint,1536,109)
 word(edge,'EVA-00',8,10,826,83,20,19)
 word(edge,'CENTAURI',868,20,224,14.8,16,23)
 word(edge,'EVANGELION PROTO TYPE-00',868,45,650,15,14,19)
 edge.fillStyle='#b74537';bars(edge,867,71,657,18.6,46,.416)
 write(edge,'Sidewall');write(relief(edge,.5),'SideEtch')
 const front=plate(2048,205,white,ink,1000,100)
 partner(front);write(front,'Partner')
 const lock=plate(680,391,'#d5dbe2','#27282d',340,195.5)
 word(lock,'WARNING',21,15,298,41,16.2)
 mark(lock,'M0 0H100L50 100Z',116,88,108,91,0)
 write(lock,'Latch')
 const face=plate(1024,1024,'#e3e8ec','#2a3038')
 setting(face,'SETTING',512,512,444,61,Math.PI/2,1.24)
 write(face,'Dial')
 const oled=await input('screen-full.png')
 write(crop(oled,[435,312,1017,790]),'Screen')
 const label=plate(1360,136,'#07090e','#d5e2e7')
 word(label,'REI AYANAMI',21,17,1318,101,14.4,22)
 write(label,'Bezel')
}
engrave().catch(e=>{console.error(e);process.exitCode=1})
