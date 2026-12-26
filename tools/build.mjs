import fs from 'node:fs'
import {build} from 'vite'
import {prepare} from './prepare.mjs'
prepare()
await build({
  base:'./',publicDir:false,
  build:{
    lib:{entry:'src/main.ts',name:'Gallery',formats:['iife'],fileName:()=> 'gallery.js',cssFileName:'gallery'},
    target:'es2022',outDir:'runtime',emptyOutDir:false,reportCompressedSize:false,
    rollupOptions:{output:{inlineDynamicImports:true}}
  }
})
const html=fs.readFileSync('index.html','utf8').replace(
  '<script type="module" src="/src/main.ts"></script>',
  '<link rel="stylesheet" href="./runtime/gallery.css"><script defer src="./runtime/gallery.js"></script>'
)
if(html.includes('/src/main.ts'))throw Error('本地入口生成失败')
fs.writeFileSync('打开收藏馆.html',html)
fs.copyFileSync('node_modules/three/LICENSE','runtime/three-LICENSE.txt')
