// EVA-08. Calibrated against release-top.jpg, screen.jpg, top.jpg and special.jpg.
const {Path2D}=require('@napi-rs/canvas')
const {word,series,bars,mark,glyph,keys,diagonal,backslash}=require('./centauri-type.cjs')
function rifle(c){
 // The muzzle, three circular openings, post, sight and stock are all visible
 // on the 235 px section in the display close-up.
 c.save();c.translate(13.7,17.63);c.scale(175.8/397,47.3/90);c.translate(-78,-49)
 const d='M78 74H91L97 70L109 62L115 68L121 63L130 74L139 77H269L277 69H282V49H291V67H285V69H291V77H365L366 75H388V72H402L399 67H393L381 68L377 56L406 58L409 64H414L416 71L427 67L438 83H474V114L470 116Q444 99 418 111L410 120L402 117H374V113H370L364 120L369 128L359 138L356 134L357 130L349 119L345 116L345 112H336L334 109H326L322 112L317 106L322 101L320 97L327 92H366V90H303V84H138L131 87L122 97L116 93L109 99L95 88H91V86H78Z M394 89L401 89L407 110H394Z M415 95C415 90 427 90 427 95S415 100 415 95Z'
 c.fill(new Path2D(d),'evenodd')
 const stamp=new Path2D()
 for(const x of [98,109,120]){stamp.moveTo(x+2.17,80.6);stamp.arc(x,80.6,2.17,0,Math.PI*2)}
 c.fillStyle='black';c.fill(stamp);c.restore()
}
module.exports=(c,k)=>{
 const l=k.label,w=k.w*100
 // On the Mari product photograph the equals sign is above the plus.
 if(l==='='){
    mark(c,glyph['='],8.6,6.3,34,26,15)
    mark(c,glyph['+'],67.2,68.4,22,23,13.8)
    return
 }
 if(keys(c,k))return
 if(l==='Esc'){
   // Broken double loop of 08 with the white EVA monogram across the waist.
   mark(c,'M23 37V14L33 1H46V16H42L39 19V29L47 41H29ZM51 1H65Q77 3 77 17V36L71 42H54L60 35V19Q60 15 51 15ZM23 63H40V79L44 84H48V99H36L23 87ZM54 63H69L77 66V86L66 99H52V84H59L60 81V66Z',16,21,67.1,56.6,0)
   mark(c,'M0 3H34V19H15V39H31V58H15V83H39V98H0ZM36 3H51L62 69L72 3H78L63 98H48ZM65 98L78 3H89L100 98H84L78 40L70 98Z',16,44.1,67.1,10.6,0)
 }else if(l==='Backspace')rifle(c)
 else if(l==='Backslash')backslash(c,w)
 else if(['Caps','Tab','Shift','Enter'].includes(l)){
   if(l==='Enter'){
     word(c,'HELLO',10.6,14,74,17.72,17.22,16.5)
     word(c,'MARI HERE',10.6,44.9,119,18.33,17.65,13.87)
   }else{
     const str=l==='Caps'?'CAPS LOCK':l.toUpperCase()
     word(c,str,9.62,11.8,({Caps:136,Tab:55.25,Shift:74.28})[l],17.81,16.9,15.6)
   }
   diagonal(c,w)
 }else if(l==='Space'){
   series(c,34.27,26.97,118.32,41.38)
   // Cross-check the narrow title against the side of the matching gift box
   // in release-gift.jpg. The cap and the exposed flank identify unit 08.
   word(c,'EVANGELION PRODUCTION MODEL CUSTOM TYPE-08',163.4,36.84,308.1,12.61,16.21,14.1)
   bars(c,163.6,58.89,308.11,9.66,65,.491)
   word(c,'EVA-08',504,47.71,82.57,19.36,17.3,14.6)
 }else if(k.row===5){
   const s=l==='Win'?'08':l.toUpperCase()
   word(c,s,10,11.08,({CTRL:66.2,ALT:48.6,FN:35.2,'08':32.27})[s],18.29,15.9,17.3)
 }else throw Error('Missing EVA-08 reference: '+l)
}
