// Silkscreen on the side armour, rear lens and the recessed rubber pads.
const path=require('node:path'),fs=require('node:fs')
const {createCanvas}=require('@napi-rs/canvas')
const {mark,row}=require('./traces.cjs')
const dir=process.argv[2]
function mask(file,w,h,draw){
 const cn=createCanvas(w,h),ctx=cn.getContext('2d')
 ctx.fillStyle='#000';ctx.fillRect(0,0,w,h)
 ctx.fillStyle=ctx.strokeStyle='#fff';draw(ctx)
 fs.writeFileSync(path.join(dir,file+'.png'),cn.toBuffer('image/png'))
}
mask('side3',1572,122,c=>{
  row(c,'EVANGELION',78,27,674,68,16,12)
  row(c,'TEST',801,27,257,68,16,12)
  row(c,'TYPE-01',1106,27,394,68,16,13)
  mark(c,'M92 2L4 50 92 98Z',10,36,43,49,0)
  mark(c,'M4 2L92 50 4 98Z',1518,36,43,49,0)
})
mask('edge3',3072,236,c=>{
 for(const x of [517,1007,2065,2555])row(c,'EMERGENCY',x-95,17,190,19,14,16)
})
mask('pads3',624,273,c=>row(c,'EMERGENCY',61,105,502,61,14,10))
