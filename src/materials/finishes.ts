import * as T from 'three'

// A switch housing spans the full switch plate, while each key moves on
// its own. Sorting both by their object centres makes rear switches bleed
// over the printing on the front keys. Sort by actual layer, then distance.
export function tune(root:T.Group,anisotropy:number){
  const done=new Set<T.Material>()
  root.traverse(o=>{
    if(!(o instanceof T.Mesh))return
    for(const m of Array.isArray(o.material)?o.material:[o.material]){
      if(m.transparent){
        if(/switch housing/i.test(m.name))o.renderOrder=1
        else if(/PC •/i.test(m.name))o.renderOrder=2
        else if(/Rolled rim/i.test(m.name))o.renderOrder=3
        else if(/Crown/i.test(m.name))o.renderOrder=4
      }
      if(done.has(m))continue
      done.add(m)
      for(const tex of [m.map,m.emissiveMap,m.normalMap,m.roughnessMap])if(tex)tex.anisotropy=anisotropy
      // One-sided refractive mouldings carry their actual inner and cut edges.
      // Path lengths are metres. The front panel diffuses the insert more than
      // the polished key lens. Keep depth writes on for moving controls.
      if(m instanceof T.MeshPhysicalMaterial&&m.name.startsWith('Cipher •')){
        m.thickness=/moulded/.test(m.name)?.00148:/flange/.test(m.name)?.00126:/letter/.test(m.name)?.00063:.0009
        m.attenuationDistance=.009
        m.attenuationColor.copy(m.color).lerp(new T.Color(0xffffff),.23)
        m.depthWrite=true
        m.side=T.FrontSide
      }
      if(m instanceof T.MeshPhysicalMaterial&&/^PC • (drafted shell|polished lip)/.test(m.name)){
        m.thickness=m.name.includes('lip')?.00058:.00083
        m.attenuationDistance=.0047
        m.attenuationColor.copy(m.color).lerp(new T.Color(0xffffff),.19)
        m.side=T.FrontSide
      }
      if(/Crown • UV-printed|PC • inside|PC • diffused insert/.test(m.name)&&m.transparent)m.depthWrite=true
    }
  })
}
