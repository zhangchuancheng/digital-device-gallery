// Letter panel for the MADE68 Ultra+ TEST TYPE 01. top.jpg is the fitted
// configuration; caps.jpg, right-keys.webp and side.jpg supply finer contours.
const {row,mark,glyph}=require('./traces.cjs')
const reverse={1:'!',2:'@',3:'#',4:'$',5:'%',6:'^',7:'&',8:'*',9:'(',0:')','-':'_','=':'='}
const twins={'[':'{',']':'}',';':':',"'":'"',',':'<','.':'>','/':'?'}
const directions={
 Left:'M84 6L12 41 M12 59L84 94',Right:'M16 6L88 41 M88 59L16 94',Up:'M5 90L42 10M58 10L95 90',Down:'M5 10L42 90M58 90L95 10'
}
function hatch(c,x,y,w,n,h=14){
 for(let j=0;j<n;j++)mark(c,'M0 0L62 0 160 100 98 100Z',x+j*w/n,y,w/n*.60,h,0)
}
// Distinct strokes as printed, including the inner gaps between the warning radicals.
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
function caution(c,word,x,y,s){
 for(const symbol of word){
   const [thin,heavy]=kanji[symbol]
   mark(c,thin,x,y,s*.94,s,4.9,'square','miter');mark(c,heavy,x,y,s*.94,s,9.3)
   x+=s*1.04
 }
}
// The narrow serif lockup on the long key has different proportions from the
// small square EVA-01 label. Traced against the matching box and long key.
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
const icon={
 Ctrl:'M54 18L34 54H51L45 81 68 42H48Z',
 Win:'M52 16L28 44H74L52 16M30 65H72L51 43 30 65M50 10H56V22H45V10ZM22 39H32V49H22ZM69 39H80V49H69ZM45 60H56V71H45Z',
 Alt:'M0 28C32 27 30 69 50 69S68 28 100 28M0 70Q18 70 32 53Q50 26 68 53Q82 70 100 70',
 Clock:'M48 19V54H78',
 Field:'M50 18L78 34V66L50 82 22 66V34ZM50 38L61 44V56L50 62 39 56V44Z',
 Danger:'M50 18V58M50 64V77'
}
module.exports=(c,k)=>{
 const l=k.label,w=k.w*100
 if(l==='Esc'||l==='Del')return // physical cap variants, retained from top.jpg
 if(l==='PgUp'||l==='PgDn'){
   // Two different angel crests. The upper crest has open wings and the
   // lower one has crossed arms inside the tapered shield (caps.jpg).
   const upper=l==='PgUp'
   const box=upper?[8,30,84,55]:[18,19,64,65]
   const stroke=(d,n)=>mark(c,d,...box,n,'round')
   stroke(upper?'M16 31 C32 23 41 2 50 3 S65 19 84 30 M26 40 Q39 58 50 64 Q62 61 78 38 M42 61 Q46 74 43 79 Q39 90 50 97 Q61 90 57 79 Q54 70 59 61 M40 38 Q45 48 50 43 Q55 48 60 38':
    'M5 39 C-1 17 28 3 50 2 C72 3 101 17 95 39 L87 19 Q80 36 68 35 L57 48 Q51 51 43 48 L32 35 Q20 36 13 19Z M21 52L21 73Q22 94 50 98 Q78 94 79 73V52 M14 37L66 78 M35 77L42 70 M53 63L86 37 M39 31Q50 36 61 31',4)
   for(const side of [-1,1]){
     c.save();if(side===-1){c.translate(100,0);c.scale(-1,1)}
     if(upper){
       stroke('M1 33L13 30Q24 30 30 47L41 96L33 91L24 62L17 90L12 80L22 57L18 48L5 52L3 46L17 44L14 39L4 40Z',0)
       stroke('M44 14Q35 17 35 30C40 45 50 38 44 14Z',0)
     }else stroke('M41 12Q32 14 32 23C34 32 46 33 41 12Z',0)
     c.restore()
   }
   return
 }
 if(l in reverse){
   mark(c,glyph[l==='='?'+':l],9,l==='-'?1:10,l==='-'?35:29,25,17)
   mark(c,glyph[reverse[l]],71,75,18,15,13,'square')
 }else if(/^[A-Z]$/.test(l)){
   mark(c,glyph[l],l==='I'?-4:10,11,l==='W'?43:34,31,17)
   const second={A:'Left',S:'Down',D:'Right',W:'Up'}[l]
   if(second)mark(c,directions[second],69,67,22,21,14,'round')
 }else if(l in twins){
   mark(c,glyph[twins[l]],8,10,27,29,11)
   mark(c,glyph[l],8,60,27,29,11)
 }else if(l in directions)mark(c,directions[l],22,10,56,39,15,'round')
 else if(l==='Backspace')mark(c,'M1 40L25 34 30 24Q34 17 37 27L44 50 37 73Q34 83 30 76L25 66 1 60 26 57 31 65Q34 68 36 60L39 50 36 40Q34 32 31 35L26 43Z M58 46H99V54H58Z',6,19,187,63,0)
 else if(l==='Home')mark(c,'M50 2L97 50 50 97 3 50Z M50 3V97M4 50H96',19,27,63,60,6)
 else if(l==='Tab'||l==='Shift'||l==='Backslash'){
    if(l==='Backslash'){mark(c,glyph['|'],9,11,22,33,16,'round');mark(c,glyph['\\'],10,57,25,28,13,'round')}
    else if(l==='Tab')row(c,'TAB',11,12,53,17,16)
    else if(k.x<3)row(c,'EMERGENCY',12,13,151,17,16)
    else{row(c,'SYNC',11,12,67,17,15);row(c,'400%',12,77,44,11,13)}
    hatch(c,w-35,70,17,2)
 }else if(l==='Caps'||l==='Enter'){
    const enter=l==='Enter'
    caution(c,enter?'暴走':'警報',enter?21:16,16,enter?42:41)
    const offset=enter?118:108
    hatch(c,offset,17,w-offset-22,enter?11:6)
    row(c,enter?'WARNING':'NERV',offset+(enter?14:1),44,w-offset-(enter?28:20),12,16)
    hatch(c,enter?23:16,71,w-(enter?44:34),enter?19:15,15)
 }else if(l==='Space'){
    require('./box-3.cjs')(c)
    let x=22
    for(const a of 'EVANGELION'){const d=a==='I'?7.3:11.5;mark(c,title[a],x,49,d,39,0);x+=d+.035}
    hatch(c,137,76,265,45,11.4)
    row(c,'EVA-01',344,22,56,11,16)
 }else if(k.row===5){
    const feature=k.x<5?l:{Alt:'Clock',Fn:'Field',Ctrl:'Danger'}[l]
    const label={Ctrl:'100%',Win:'EVA-01',Alt:'SYNC413%',Clock:'4:59.99',Field:'A.T.FIELD',Danger:'DANGER'}[feature]
    mark(c,'M50 1L93 24V76L50 99 7 76V24Z',w/2-27,13,54,48,7,'round')
    mark(c,icon[feature],w/2-27,13,54,48,feature==='Ctrl'?0:feature==='Win'?5:7)
    const width=label.length*10.2
    row(c,label,w/2-width/2,73,width,11,16)
 }else throw Error('Unmapped '+l)
 if(l==='Backspace')for(const x of [91,104])mark(c,'M50 4C111 4 111 96 50 96C-11 96 -11 4 50 4Z',x,42,14,15,21)
}
