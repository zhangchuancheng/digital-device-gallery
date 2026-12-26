// Positive print paths on the Centauri editions. Coordinates in hundredths
// of the local crown. Each unit-zero bar is registered to keys-5k and space.
const {mark,row,glyph}=require('./traces.cjs')
const title={
 E:'M3 0H91L94 23H89Q85 4 63 4H37V46H48Q65 46 66 30H71V66H66Q65 50 48 50H37V91Q37 96 48 96H65Q85 96 94 73H99L91 100H3V97Q14 96 14 89V11Q14 4 3 3Z',
 V:'M0 0H46V3Q33 3 37 12L60 76 81 12Q84 3 70 3V0H100V3Q92 3 88 13L57 101H50L12 12Q8 4 0 3Z',
 A:'M0 100V97Q8 96 13 84L46 0H53L89 88Q94 96 100 97V100H55V97Q69 97 65 88L58 68H27L20 88Q16 97 30 97V100ZM29 63H56L42 26Z',
 N:'M2 0H33L81 66V12Q81 3 68 3V0H100V3Q89 3 89 12V101H83L19 16V86Q19 97 32 97V100H1V97Q12 97 12 86V10L2 3Z',
 G:'M88 0H94V32H89C82 -10 25 -6 25 51C25 82 36 99 58 96Q67 96 71 92V61Q71 53 57 53V50H100V53Q92 53 92 62V92C67 111 1 106 1 51C1 9 39 -7 72 2Q85 7 88 0Z',
 L:'M2 0H59V3Q40 3 40 12V88Q40 96 54 96H63Q85 96 96 71H100L91 100H1V97Q15 97 15 88V11Q15 3 2 3Z',
 I:'M0 0H100V3Q72 3 72 12V88Q72 97 100 97V100H0V97Q28 97 28 88V12Q28 3 0 3Z',
 O:'M50 0C-16 0 -16 100 50 100C116 100 116 0 50 0ZM50 4C84 4 84 96 50 96C16 96 16 4 50 4Z'
}
const kanji={
 '警':[
 'M3 9H49M16 2V15M37 2V15M15 15Q12 23 2 29M13 20H44Q44 46 38 45L30 43M12 27H30V38H12Z M63 1Q60 15 50 24M59 13H97M62 16Q71 37 97 43M87 14Q80 36 48 46M42 45L54 51M4 53H96M17 61H83M17 70H83M17 92H82',
 'M19 98V78H81V98'],
 '報':[
 'M3 18H45M1 35H46M10 38L16 51M41 38L33 51M3 54H46M3 71H46M59 9H91Q91 35 84 34L75 32M58 43H93Q84 82 63 96M65 45Q75 78 98 94',
 'M24 3V34M24 54V98M55 99V8'],
 '暴':[
 'M24 7H77V31H24ZM24 19H77M9 41H91M3 54H97M37 55Q25 70 1 76M63 55Q74 68 98 75M28 70L37 79M70 70L62 79M43 81L13 94M56 80L86 94',
 'M23 4V34M77 4V34M32 35V54M68 35V54M50 63V92Q50 101 36 93'],
 '走':[
 'M12 20H88M3 40H97M51 60H85M24 66Q41 96 97 90',
 'M50 2V39M50 42V84M28 51Q24 81 4 96']
}

function word(c,str,x,y,w,h,t=15,track=17){
 const advance=a=>a===' '?45:a==='I'?32:a==='W'?117:a==='1'?62:a==='.'||a===':'?32:a==='-'?68:a==="'"?26:100
 const unit=w/([...str].reduce((v,a)=>v+advance(a),0)+(str.length-1)*track)
 let pen=x
 for(const a of str){
   const adv=advance(a),span="I.1:'".includes(a)?100:adv
   if(a!==' '){
     if(!glyph[a])throw Error('Untraced '+a)
     mark(c,glyph[a],pen+(adv-span)*unit/2,y,span*unit,h,t,'butt','miter')
   }
   pen+=(adv+track)*unit
 }
}
function series(c,x,y,w,h){
 let a=x
 for(const letter of 'EVANGELION'){
   const width=w*({I:.055,V:.114,A:.114,N:.111,E:.092,G:.106,L:.092,O:.113}[letter])
   mark(c,title[letter],a,y,width,h,0)
   a+=width
 }
}
function bars(c,x,y,w,h,count,s=.56){
 const d=w/(count-1+s+h/w*count*.47)
 for(let i=0;i<count;i++){
   const a=x+i*d
   c.beginPath();c.moveTo(a,y);c.lineTo(a+d*s,y);c.lineTo(a+d*s+.47*h,y+h);c.lineTo(a+.47*h,y+h);c.closePath();c.fill()
 }
}
const directions={
 Left:'M85 6L14 41 M14 59L85 94',Right:'M15 6L86 41 M86 59L15 94',Up:'M5 91L42 9M58 9L95 91',Down:'M5 9L42 91M58 91L95 9'
}
const secondary={'~':'`',1:'!',2:'@',3:'#',4:'$',5:'%',6:'^',7:'&',8:'*',9:'(',0:')','-':'_','=':'='}
const pair={'[':'{',']':'}',';':':',"'":'"',',':'<','.':'>','/':'?'}
const accents={
  '!':'M50 6V63M50 80V95',
  '7':'M5 10H76Q90 10 90 25V91',
  '&':'M89 91L16 35V20Q16 9 29 9H67Q80 9 80 24V31M81 48V77Q81 90 69 90H18Q8 90 8 77V63Q8 50 21 50H36',
  '~':'M4 46Q27 26 49 45Q72 61 95 42',
  '@':'M61 32H43Q33 32 33 43V56Q33 67 42 67H72Q91 67 91 50V26Q91 8 73 8H27Q8 8 8 26V74Q8 92 26 92H91M61 32V67',
  '1':'M20 34L45 12H55V92','0':'M20 10H80Q90 10 90 20V80Q90 90 80 90H20Q10 90 10 80V20Q10 10 20 10ZM14 84L85 16',
  '(': 'M67 6H60Q39 6 39 26V74Q39 94 60 94H67',
  ')': 'M33 6H40Q61 6 61 26V74Q61 94 40 94H33'
}
function missiles(c,x,y,w,h){
 // N2 motif, calibrated to the white shapes at x632..1117 y522..621 in n2.png.
 const d='M0 50L5.7 36V64ZM7 33H8.2V67H7ZM9 32H17V42H9ZM9 45H17V55H9ZM9 58H17V68H9ZM18 32H33V68H18ZM34.4 29H35.8V71H34.4ZM37 28H82.5V72H37ZM83.8 28H87.5V72H83.8ZM88.5 28H98L100 47H88.5ZM88.5 53H100L98 72H88.5ZM86 23L92.5 0H98.9L95.1 23ZM86 77L92.5 100H98.9L95.1 77Z'
 mark(c,d,x,y,w,h,0)
}
function keys(c,k){
 const l=k.label,w=k.w*100
 if(l in secondary){
   const main=l==='='?'+':l,sub=secondary[l]
   mark(c,accents[main]||glyph[main],10,main==='-'||main==='~'?-1:8,main==='-'?35:28,main==='~'?30:26,main==='~'?21:main==='+'?13:18)
   if(sub==='`')mark(c,'M16 10L85 90',76,78,11,12,36,'square')
   else mark(c,accents[sub]||glyph[sub],sub==='!'?74:68,sub==='_'?66:72,sub==='!'?15:20.3,sub==='='?16:19,sub==='!'?22:sub==='@'?14.1:12.9,sub==='!'?'butt':'square','round')
 }else if(/^[A-Z]$/.test(l)){
   mark(c,glyph[l],l==='I'?-6:9.1,9,l==='W'?43:l==='M'?39:34.5,30.7,16.3,'butt','miter')
 }else if(l in pair){
   if(l===';'||l==="'"){
     const dot=(x,y,s=2.45)=>{c.beginPath();c.arc(x,y,s,0,Math.PI*2);c.fill()}
     if(l===';'){dot(14,14);dot(14,32);dot(14,70)}
     else{for(const xx of [11,21])mark(c,'M50 4V95',xx-3,10,6,10,61,'round')}
     mark(c,'M58 8V53L34 95',10,78,8,10,44,'round')
   }else{
     mark(c,l==='/'?'M10 21Q10 8 27 8H71Q87 8 87 25V31Q87 40 71 48L44 62V68M44 85V92':glyph[pair[l]],7.5,8.4,23.7,30.6,11,'round')
     if(l===','||l==='.')mark(c,l===','?'M55 12V50L31 95':'M50 30V78',8.2,79.9,8,9.1,43,'round')
     else mark(c,glyph[l],8,56,23.7,32,11.3,'round')
   }
 }else if(l in directions)mark(c,directions[l],27,8,46,30,14.55,'round')
 else if(/^F[0-9]+$/.test(l)||l==='Ins'||l==='Del'){
   word(c,l.toUpperCase(),9.7,10,l.length===3?(l==='F11'?49:59):37,18,15.8,16)
 }else return false
 return true
}
function diagonal(c,w){
 for(const dx of [0,8.5])mark(c,'M4 9L95 91',w-27.8+dx,74,8.3,14,22,'round')
}
function backslash(c,w){
 mark(c,'M31 11L73 0V90L31 100ZM0 60',12,10,10.6,31,0)
 mark(c,'M0 3L100 81V100L0 23Z',10.9,53,19.73,32,0)
 diagonal(c,w)
}
module.exports={word,series,bars,mark,glyph,keys,missiles,diagonal,backslash,kanji}
