import * as T from 'three'

// A small, millimetre-scale ambient occlusion pass. Reconstruct the surface
// normal using the nearer neighbour on each axis to avoid dark silhouettes.
const kernel=`
uniform sampler2D depthField;
uniform vec2 texel;
uniform vec2 clips;
uniform float radius;
uniform mat4 invProjection;
varying vec2 q;
vec3 positionAt(vec2 uv){
  float d=texture2D(depthField,uv).x;
  vec4 p=invProjection*vec4(uv*2.-1.,d*2.-1.,1.);
  return p.xyz/p.w;
}
void main(){
  vec3 center=positionAt(q);
  if(-center.z>clips.y*.99)discard;
  vec3 dx=positionAt(q+vec2(texel.x,0.))-center;
  vec3 dy=positionAt(q+vec2(0.,texel.y))-center;
  vec3 nx=center-positionAt(q-vec2(texel.x,0.));
  vec3 ny=center-positionAt(q-vec2(0.,texel.y));
  vec3 normal=normalize(cross(abs(dx.z)<abs(nx.z)?dx:nx,abs(dy.z)<abs(ny.z)?dy:ny));
  float pixel=max(1.e-7,abs(dy.y));
  float samples=clamp(radius/pixel,3.,86.);
  float ao=0.;
  vec2 angle=vec2(.92388,.382683);
  const mat2 rotate=mat2(-.737369,.675490,-.675490,-.737369);
  for(int i=0;i<28;i++){
    float k=(float(i)+.5)/28.;
    vec2 offset=round(angle*(1.3+k*k*samples))*texel;
    vec3 d=positionAt(q+offset)-center;
    float len=max(.0000001,length(d));
    float proximity=1.-smoothstep(radius*.24,radius*1.35,len);
    float facing=max(0.,(dot(d,normal)-pixel*.08)/len-.055);
    ao+=proximity*facing;
    angle=rotate*angle;
  }
  gl_FragColor=vec4(.018,.013,.026,clamp(ao*.058,0.,.44));
}
`
export class ContactDetail{
  readonly target=new T.WebGLRenderTarget(1,1,{depthTexture:new T.DepthTexture(1,1,T.UnsignedIntType)})
  private material=new T.ShaderMaterial({
    uniforms:{depthField:{value:this.target.depthTexture},texel:{value:new T.Vector2()},clips:{value:new T.Vector2()},radius:{value:.006},invProjection:{value:new T.Matrix4()}},
    transparent:true,depthWrite:false,depthTest:false,
    vertexShader:'varying vec2 q; void main(){q=uv; gl_Position=vec4(position.xy,0.0,1.0);}',
    fragmentShader:kernel
  })
  readonly layer=new T.Mesh(new T.PlaneGeometry(2,2),this.material)
  constructor(scene:T.Scene){
    this.layer.frustumCulled=false
    this.layer.visible=false
    this.layer.renderOrder=9999
    scene.add(this.layer)
  }
  configure(c:T.PerspectiveCamera,renderer:T.WebGLRenderer){
    const size=renderer.getDrawingBufferSize(new T.Vector2())
    const scale=Math.min(1,2880/Math.max(size.width,size.height))
    const w=Math.max(1,Math.round(size.width*scale)),h=Math.max(1,Math.round(size.height*scale))
    this.target.setSize(w,h)
    const u=this.material.uniforms
    u.texel.value.set(1/w,1/h)
    u.clips.value.set(c.near,c.far)
    u.invProjection.value.copy(c.projectionMatrixInverse)
    u.radius.value=Math.max(.0028,Math.min(.007,c.position.z*.009))
  }
  dispose(){
    this.layer.removeFromParent();this.layer.geometry.dispose()
    this.material.dispose();this.target.dispose()
  }
}
