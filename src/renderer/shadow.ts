import * as T from 'three'
import {ContactDetail} from './occlusion'

const screenVertex='varying vec2 q; void main(){q=uv; gl_Position=vec4(position.xy,.99999,1.);}'
const filterCode=`
uniform sampler2D inputMap;
uniform vec2 direction;
varying vec2 q;
void main() {
  vec4 c = texture2D(inputMap,q)*.227027;
  c += (texture2D(inputMap,q+direction*1.384615)+texture2D(inputMap,q-direction*1.384615))*.316216;
  c += (texture2D(inputMap,q+direction*3.230769)+texture2D(inputMap,q-direction*3.230769))*.070270;
  gl_FragColor=c;
}
`
// Project the actual moving parts onto a seamless studio sweep. The viewer
// can inspect the underside without looking through a solid floor.
export class StudioShadow {
  private detail:ContactDetail
  private a=new T.WebGLRenderTarget(512,512)
  private b=new T.WebGLRenderTarget(512,512,{depthBuffer:false})
  private mask=new T.MeshBasicMaterial({color:0xffffff,side:T.DoubleSide})
  private geom=new T.PlaneGeometry(2,2)
  private filter=new T.ShaderMaterial({
    uniforms:{inputMap:{value:this.a.texture},direction:{value:new T.Vector2()}},
    vertexShader:screenVertex,fragmentShader:filterCode,
    depthTest:false,depthWrite:false
  })
  private blur=new T.Mesh(this.geom,this.filter)
  private shade=new T.ShaderMaterial({
    uniforms:{soft:{value:this.a.texture},delta:{value:new T.Vector2()},gain:{value:.28}},
    vertexShader:screenVertex,
    fragmentShader:`
      uniform sampler2D soft;
      uniform vec2 delta;
      uniform float gain;
      varying vec2 q;
      void main() {
        float a=texture2D(soft,q+delta).r;
        float b=texture2D(soft,q+delta*.36).r;
        float vignette=smoothstep(.0,.08,min(min(q.x,q.y),min(1.-q.x,1.-q.y)));
        gl_FragColor=vec4(.016,.013,.023,(a*.64+b*.5)*gain*vignette);
      }
    `,transparent:true,depthWrite:false,depthTest:true
  })
  private plane=new T.Mesh(this.geom,this.shade)
  private camera=new T.OrthographicCamera(-1,1,1,-1,0,2)
  constructor(private scene:T.Scene,private r:T.WebGLRenderer){
    this.blur.frustumCulled=this.plane.frustumCulled=false
    this.plane.renderOrder=-1000
    this.plane.visible=false
    scene.add(this.plane)
    this.detail=new ContactDetail(scene)
  }
  make(camera:T.PerspectiveCamera,zoom:number,direction:number,light:boolean,clear=false){
    this.detail.configure(camera,this.r)
    const w=Math.max(128,Math.min(640,Math.round(336*camera.aspect)))
    const h=Math.round(w/camera.aspect)
    if(this.a.width!==w||this.a.height!==h){this.a.setSize(w,h);this.b.setSize(w,h)}
    const {r,scene}=this,old=r.getRenderTarget(),bg=scene.background
    this.plane.visible=false
    this.detail.layer.visible=false
    scene.background=null
    scene.overrideMaterial=this.mask
    r.setRenderTarget(this.detail.target);r.render(scene,camera)
    scene.overrideMaterial=null
    scene.background=bg
    this.detail.layer.visible=true
    if(clear||zoom>2.8){r.setRenderTarget(old);return}
    for(const scale of [1.22,2.9,4.65]){
      this.filter.uniforms.direction.value.set(scale/w,0)
      this.filter.uniforms.inputMap.value=scale===1.22?this.detail.target.texture:this.a.texture
      r.setRenderTarget(this.b);r.render(this.blur,this.camera)
      this.filter.uniforms.direction.value.set(0,scale/h)
      this.filter.uniforms.inputMap.value=this.b.texture
      r.setRenderTarget(this.a);r.render(this.blur,this.camera)
    }
    r.setRenderTarget(old)
    const off=Math.sin(T.MathUtils.degToRad(direction))
    this.shade.uniforms.delta.value.set(off*.018/camera.aspect,.039)
    this.shade.uniforms.gain.value=(light?.22:.53)*Math.min(1,(2.8-zoom)/.95)
    this.plane.visible=true
  }
  dispose(){
    this.detail.dispose()
    this.plane.removeFromParent()
    for(const res of [this.a,this.b,this.geom,this.filter,this.mask,this.shade])res.dispose()
  }
}
