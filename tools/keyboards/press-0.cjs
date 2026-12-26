// Directly registered to the installed 79 keycaps in keys-5k.jpeg.
// hands-on images show the same symbol and secondary-print orientation.
const {word,series,bars,mark,keys,missiles,diagonal,backslash}=require('./centauri-type.cjs')
module.exports=(c,k)=>{
 const l=k.label,w=k.w*100
 if(keys(c,k))return
 if(l==='Esc'){
   // Broken zero at the two joints and the centre EVA wordmark. escape.jpg.
   mark(c,'M26 38V11L34 1H49V11H45L41 15V38ZM53 1H69L77 11V38H61V15L58 11H53ZM26 62H41V86L45 89H49V99H34L26 89ZM61 62H77V89L69 99H53V89H58L61 86Z',17,22,66,53,0)
   mark(c,'M0 4H35V16H16V39H31V51H16V82H38V96H0ZM36 4H51L61 67L72 4H77L63 96H48ZM63 96L78 4H88L100 96H85L78 37L69 96Z',17,44,66,10.4,0)
 }else if(l==='Backspace')missiles(c,21,31.9,153.8,34.4)
 else if(l==='Backslash')backslash(c,w)
 else if(['Caps','Tab','Shift','Enter'].includes(l)){
   if(l==='Enter'){
     word(c,'THE',10.5,12.3,54,19.8,17.5,15)
     word(c,'FIRST GIRL',10.5,45.2,135,19.8,17.5,14)
   }else{
     const str=l==='Caps'?'CAPS LOCK':l.toUpperCase()
     word(c,str,10,11,({Caps:139,Tab:56,Shift:74})[l],19.45,16.4,15)
   }
   diagonal(c,w)
 }else if(l==='Space'){
   // 9to5Toys space macro, corroborated by the overhead before the LEDs are on.
   series(c,24,30.8,121.4,39.5)
   word(c,'EVANGELION PROTO TYPE-00',156,39.5,192.5,12.9,18,13.4)
   bars(c,156.6,58.7,192,10.1,41,.535)
   word(c,'EVA-00',518,52,81.9,17.5,18,14)
 }else if(k.row===5){
   const s=l==='Win'?'00':l.toUpperCase()
   word(c,s,10,9.7,({CTRL:66,ALT:48,FN:35,'00':32})[s],18.9,15.4,17.2)
 }else throw Error('No reference match: '+l)
}
