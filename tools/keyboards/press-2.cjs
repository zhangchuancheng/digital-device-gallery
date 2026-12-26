// Unit 02, CENTAURI 60. Measured in the top plane of each dished crown.
// Unlike the other editions the blade is printed on a smoke black 2u cap.
const {Path2D}=require('@napi-rs/canvas')
const {word,series,bars,mark,keys,diagonal,backslash}=require('./centauri-type.cjs')
function knife(c){
 // knife.png, x621..1128. The three diagonal stripes are separate islands
 // either side of a dark centre slot. A small open hole goes through the tip.
 c.save()
 c.translate(18.17,28.18)
 c.scale(163.62/508,37.21/99)
 c.fill(new Path2D('M0 49Q28 24 55 22H109L91 40L65 48H31C29 42 21 43 21 49Q21 57 31 52H65L91 60L109 78H55Q30 78 0 51Z'))
 for(let i=0;i<3;i++){
    const a=116+13.78*i
    c.fill(new Path2D('M'+a+' 22h8l-18 19h-8ZM'+a+' 78h8l-18 -19h-8Z'))
 }
 const guard='M157 21L251 20Q274 20 295 7Q301 3 303 10L305 18L309 18Q321 0 326 1C332 1 345 19 356 29H464L482 26H504Q508 26 508 32V49H288L284 46L289 43L287 41H139Z'
 c.fill(new Path2D(guard))
 c.translate(0,100);c.scale(1,-1);c.fill(new Path2D(guard))
 c.restore()
}
function unit(c){
 // Green Escape, 2 interrupted by the EVA ligature. Top plate x635..709.
 mark(c,'M24 33V11L33 1H48V12H43L40 16V33ZM52 1H68L76 10V38H60V17L56 12H52ZM53 60H70L53 75ZM48 61V80L41 85V88H47V99H24V76L39 62ZM53 89H76V99H53Z',16.7,23.22,65.4,52.64,0)
 mark(c,'M0 2H33V14H14V43H28V56H14V85H33V98H0ZM35 2H47L56 70L67 2H71L59 98H47ZM62 98L75 2H87L100 98H87L78 27L66 98Z',16.72,44.52,65.28,9.26,0)
}
module.exports=(c,k)=>{
 const l=k.label,w=k.w*100
 if(l==='Left'||l==='Right'){
    c.save()
    c.translate(50,24);c.rotate(l==='Left'?-Math.PI/2:Math.PI/2)
    c.lineCap='round';c.lineWidth=5.61
    c.stroke(new Path2D('M-16 7.41L-3 -7.41M3 -7.41L16 7.41'))
    c.restore()
    return
 }
 if(l==='Up'||l==='Down'){
    c.save();c.translate(50,19.73);c.scale(1,l==='Down'?-1:1)
    c.lineCap='round';c.lineWidth=5.64
    c.stroke(new Path2D('M-16 7.41L-3 -7.41M3 -7.41L16 7.41'))
    c.restore()
    return
 }
 if(keys(c,k))return
 if(l==='Esc')unit(c)
 else if(l==='Backspace')knife(c)
 else if(l==='Home'){
    word(c,'HO',9.71,9.41,46.17,21.13,17,12)
    word(c,'ME',9.71,31.14,46.17,21.13,17,12)
 }else if(l==='Backslash')backslash(c,w)
 else if(['Caps','Tab','Shift','Enter'].includes(l)){
    if(l==='Enter'){
       word(c,'THE',13.98,11.58,48.63,17.19,17.69,13.84)
       word(c,'SECOND GIRL',13.87,42.34,164.03,17.26,17.69,13.84)
    }else{
       const line=l==='Caps'?'CAPS LOCK':l.toUpperCase()
       word(c,line,l==='Shift'?10.68:11.63,11.28,({Caps:141.26,Tab:53.87,Shift:70.32})[l],17.84,17.44,15.21)
    }
    diagonal(c,w)
 }else if(l==='Space'){
    // The 50 slashes below the auxiliary title have individual outlines.
    // Long key lettering spans 87% of the translucent orange top.
    series(c,40.23,28.63,115.3,41.45)
    word(c,'EVANGELION PRODUCTION MODEL-02',167.24,39.18,223.37,11.47,16.1,17.24)
    bars(c,167.36,58.34,226.5,12.06,50,.51)
    word(c,'EVA-02',514.25,51.24,78.86,18.03,17.26,14.61)
 }else if(k.row===5){
    const s=l==='Win'?'02':l.toUpperCase()
    word(c,s,10.68,11.58,({CTRL:66.17,ALT:49.77,FN:34.47,'02':32.53})[s],18.19,16.9,15.74)
 }else throw Error('No Unit 02 mark for '+l)
}
