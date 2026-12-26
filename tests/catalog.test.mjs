import {test} from 'node:test'
import assert from 'node:assert/strict'
import {loadCatalog,checkInfo,glb} from '../tools/check.mjs'
import fs from 'node:fs'
const {catalog,hdr}=loadCatalog()
const byId=Object.fromEntries(catalog.map(o=>[o.id,o]))
const groups={
  keyboards:'centauri80-rei centauri80-mari centauri60-asuka made68-eva01 made68-drg falchion-hfx scope98-white ev63-shell-core ace75-v2x-lava',
  mice:'deathadder4-eva01 viper4-pokemon viper3-eva02 v2-white gpw2-pink gpw2-white horus-asuka horus-rei viper4-faker',
  consoles:'switch2-zelda40 switch-oled-totk lite-hyrule lite-turquoise',
  controllers:'edge-midnight dualsense-astro-joyful dualsense-yotei-gold dualsense-yotei-black dualsense-wilds dualsense-30 dualsense-pearl dualsense-indigo dualsense-teal elite2-core-white elite2-core-red elite2-core-blue xbox-pulse-cipher xbox-ghost-cipher xbox-sky-cipher xbox-doom pro2-black pro2-zelda40 pro2-requiem pro-smash pro-splatoon3 pro-totk apex4-dynasty apex5-wuchang apex5-asuka vader4pro-black-flag apex4-wukong g7pro-xiaohai g7pro-wuchang ultimate2-wuchang',
  headphones:'momentum4-white momentum4-80 wh1000xm6-black qc-ultra-plum'
}
const baseline=Object.values(groups).join(' ').split(' ')
test('当前馆藏 56 件独立标识、分类与品牌',()=>{
  assert.equal(new Set(catalog.map(i=>i.id)).size,catalog.length)
  assert.equal(baseline.length,56)
  assert.deepEqual(catalog.map(i=>i.id).sort(),baseline.toSorted())
  for(const [type,ids]of Object.entries(groups))for(const id of ids.split(' '))assert.equal(byId[id].category,type)
  const brands=Object.groupBy(baseline,id=>byId[id].info.brand.split(' ')[0])
  assert.deepEqual(Object.fromEntries(Object.entries(brands).map(([k,v])=>[k,v.length])),{MelGeek:7,ROG:3,IQUNIX:1,Razer:5,Logitech:2,Nintendo:10,Sony:10,Microsoft:7,Flydigi:5,GameSir:2,'8BitDo':1,Sennheiser:2,Bose:1})
})
test('源目录、索引和离线模型逐件对应，无多余的载荷',()=>{
  const files=fs.globSync('collections/*/*/product.json').map(f=>f.replaceAll('\\','/')).sort()
  assert.deepEqual(files,catalog.map(i=>'collections/'+i.category+'/'+i.id+'/product.json').sort())
  const payloads=fs.readdirSync('runtime/payload').filter(f=>f.endsWith('.js')).sort()
  assert.deepEqual(payloads,[...catalog.map(i=>i.id),...Object.keys(hdr)].map(id=>id+'.js').sort())
})
test('七项信息与容易混淆的版本',()=>{
  for(const item of catalog)checkInfo(item)
  const info=id=>byId[id].info
  assert.equal(info('apex4-wukong').edition,'《黑神话：悟空》联名款')
  assert.equal(info('apex4-wukong').series,'')
  assert.equal(groups.controllers.split(' ').length,30)
  assert.equal(groups.headphones.split(' ').length,4)
  assert.match(info('v2-white').model,/待确认/)
  assert.match(info('viper4-faker').color,/白金/)
  assert.match(info('viper4-pokemon').edition,/30/)
  assert.match(info('scope98-white').edition,/98/)
  assert.match(info('scope98-white').color,/白/)
  assert.match(info('ace75-v2x-lava').model,/V2X/)
  assert.equal(info('ace75-v2x-lava').color,'熔岩红')
  assert.equal(info('ev63-shell-core').series,'Shell Core')
  assert.match(info('switch2-zelda40').series,/40th/)
  assert.equal(info('lite-turquoise').series+info('lite-turquoise').work,'')
})
test('主机部件、键帽和鼠标活动件',()=>{
  for(const id of baseline){
    const item=byId[id]
    assert.ok(item.image&&item.hash,id)
    const m=glb(fs.readFileSync('collections/'+item.category+'/'+id+'/model/display.glb'))
    const a=m.actions
    if(item.category==='mice')assert.ok(a.wheel===1&&a.press>=4,id)
    if(item.category==='keyboards'){
      assert.ok(a.press>=60,id)
      if(id==='scope98-white')assert.ok(a.press>=98&&a.wheel===1)
      if(id.startsWith('centauri80'))assert.ok(a.screen===1&&a.dial===1)
    }
    if(item.category==='controllers')assert.ok(a.press>=12&&a.stick===2,id)
    if(item.category==='headphones'){
      assert.ok(a.extend===2&&a.swivel===2&&a.press,id)
      assert.equal(a.fold??0,id.startsWith('momentum4-')?0:1,id)
    }
    if(item.category==='consoles'){
      assert.ok(a.press&&a.stick===2&&a.screen===1)
      if(id.startsWith('lite-'))assert.ok(!a.stand&&!a.releaseL&&!a.releaseR&&!m.parts.length&&!m.cover)
      else{
        assert.ok(a.releaseL&&a.releaseR&&a.stand&&m.cover)
        assert.deepEqual(m.parts,['body','dock','left','right'])
      }
    }
  }
})
