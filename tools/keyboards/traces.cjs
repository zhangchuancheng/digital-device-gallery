// Centrelines measured on the key faces. Values use a 100-unit capital height.
// No system font substitution. Kerning, weight and cap placement vary by edition.
const {createCanvas,Path2D}=require('@napi-rs/canvas')
const fs=require('node:fs')
const glyph={
 A:'M10 92V23Q10 10 24 10H76Q90 10 90 23V92M10 53H90',
 B:'M10 10H75Q88 10 88 24V35Q88 49 72 49H10M74 49Q90 49 90 65V76Q90 90 76 90H10V10',
 C:'M91 10H24Q10 10 10 24V76Q10 90 24 90H91',
 D:'M10 10H75Q90 10 90 25V75Q90 90 75 90H10Z',
 E:'M91 10H10V90H91M12 49H74',F:'M91 10H10V92M12 49H74',
 G:'M90 10H25Q10 10 10 25V75Q10 90 25 90H77Q90 90 90 77V51H54',
 H:'M10 9V91M90 9V91M12 49H88',I:'M50 9V91',J:'M90 9V76Q90 90 76 90H25Q10 90 10 75V67',
 K:'M10 9V92M89 10L10 66M53 37L91 91',L:'M10 9V90H91',
 M:'M10 92V10H14L50 59 86 10H90V92',N:'M10 92V10H15L85 90H90V9',
 O:'M25 10H75Q90 10 90 25V75Q90 90 75 90H25Q10 90 10 75V25Q10 10 25 10Z',
 P:'M10 92V10H75Q90 10 90 25V39Q90 54 75 54H10',
 Q:'M25 10H70Q85 10 85 25V86H25Q10 86 10 72V25Q10 10 25 10ZM75 78L95 94',
 R:'M10 92V10H75Q90 10 90 25V37Q90 52 75 52H10M56 52L91 91',
 S:'M89 10H24Q10 10 10 24V35Q10 49 24 49H76Q90 49 90 63V76Q90 90 76 90H10',
 T:'M7 10H93M50 10V91',U:'M10 9V76Q10 90 24 90H76Q90 90 90 76V9',V:'M8 9L49 91H51L92 9',
 W:'M7 9L30 91 50 41 70 91 93 9',X:'M9 9L91 91M9 91L91 9',Y:'M8 9L50 54 92 9M50 54V91',Z:'M8 10H90V14L10 86V90H92',
 '0':'M26 10H74Q90 10 90 26V74Q90 90 74 90H26Q10 90 10 74V26Q10 10 26 10ZM18 81L82 19',
 '1':'M24 33L49 10H55V91','2':'M10 22Q10 10 25 10H76Q90 10 90 24V37Q90 50 76 50H24Q10 50 10 64V90H91',
 '3':'M11 10H76Q90 10 90 24V35Q90 49 76 49H28M76 49Q90 49 90 64V76Q90 90 76 90H11',
 '4':'M75 92V10H69L9 62V65H92','5':'M90 10H10V48H76Q90 48 90 62V76Q90 90 76 90H25Q10 90 10 77',
 '6':'M90 10H24Q10 10 10 24V76Q10 90 24 90H76Q90 90 90 76V63Q90 49 76 49H10',
 '7':'M8 10H75Q90 10 90 24V92',
 '8':'M24 10H76Q90 10 90 24V35Q90 49 76 49H24Q10 49 10 35V24Q10 10 24 10ZM24 49Q10 49 10 64V76Q10 90 24 90H76Q90 90 90 76V64Q90 49 76 49',
 '9':'M10 90H76Q90 90 90 76V24Q90 10 76 10H24Q10 10 10 24V36Q10 50 24 50H90',
 '!':'M50 8V62M50 81V93','@':'M59 33H37V67H73Q93 67 93 48V29Q93 8 72 8H28Q7 8 7 29V72Q7 92 28 92H90M59 33V67',
 '#':'M39 5L21 95M78 5L60 95M12 31H96M4 69H88','$':'M90 17H25Q10 17 10 33Q10 49 25 49H75Q90 49 90 66Q90 83 75 83H10M50 2V98',
 '%':'M12 88L88 12M9 9H33V33H9ZM67 67H91V91H67Z','^':'M7 86L50 13 93 86',
 '&':'M90 91L23 34V20Q23 9 37 9H72M88 47V71Q88 90 70 90H26Q10 90 10 74V63L33 47',
 '*':'M50 7V93M10 27L90 73M10 73L90 27','(':'M66 6Q26 50 66 94',')':'M34 6Q74 50 34 94',
 '_':'M8 89H92','-':'M8 50H92','+':'M8 50H92M50 8V92','=':'M7 30H93M7 70H93',
 '{':'M76 6H66Q47 6 47 20V35Q47 49 22 49Q47 49 47 64V80Q47 94 66 94H76',
 '}':'M24 6H34Q53 6 53 20V35Q53 49 78 49Q53 49 53 64V80Q53 94 34 94H24',
 '[':'M70 6H31V94H70',']':'M30 6H69V94H30','|':'M50 5V95','\\':'M12 5L88 95','/':'M88 5L12 95',
 ':':'M50 18V31M50 69V82',';':'M50 18V31M52 69L42 91',"'":'M43 13V38','"':'M21 13V38M72 13V38',
 ',':'M52 62L42 92','.':'M50 76V89','<':'M88 5L12 50 88 95','>':'M12 5L88 50 12 95','?':'M10 20Q10 8 26 8H72Q89 8 89 25V43Q89 59 72 59H40V70M40 84V95',
 '~':'M7 60Q27 21 50 50T93 40'
}
function mark(c,d,x,y,w,h,line=12,cap='butt',join='round'){
 c.save();c.translate(x,y);c.scale(w/100,h/100)
 const path=new Path2D(d)
 c.lineWidth=line;c.lineCap=cap;c.lineJoin=join
 if(line)c.stroke(path);else c.fill(path,'evenodd')
 c.restore()
}
function row(c,str,x,y,w,h,t=14,tracking=16){
 const widths=[...str].map(a=>a==='I'?29:a==='.'||a===':'?33:a==='1'?58:a==='-'?66:a==='W'?114:100)
 let pos=0;const k=w/(widths.reduce((a,b)=>a+b)+tracking*(widths.length-1))
 for(let j=0;j<str.length;j++){
   const a=str[j],s=widths[j]
   if(!glyph[a])throw Error('Missing traced glyph '+a)
   const adv='1.I:'.includes(a)?100:s
   mark(c,glyph[a],x+(pos+(s-adv)/2)*k,y,k*adv,h,t)
   pos+=s+tracking
 }
}
function main(){
 const {index,filename,width,height,caps}=JSON.parse(fs.readFileSync(0,'utf8'))
 const canvas=createCanvas(width,height)
 const draw=canvas.getContext('2d')
 draw.fillStyle='#000';draw.fillRect(0,0,width,height)
 const plate=require('./press-'+index+'.cjs')
 for(const k of caps){
   const [x,y,w,h]=k.rect
   draw.save()
   draw.translate(x,y);draw.scale(w/(k.w*100),h/(k.h*100))
   draw.strokeStyle=draw.fillStyle='#fff'
   draw.beginPath();draw.rect(0,0,k.w*100,k.h*100);draw.clip()
   plate(draw,k)
   draw.restore()
 }
 fs.writeFileSync(filename,canvas.toBuffer('image/png'))
}
module.exports={mark,row,glyph}
if(require.main===module)main()
