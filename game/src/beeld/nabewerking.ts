/** Beeldketen na de wereld: licht tussen de bomen en gloed op kwart resolutie, daarna scherptediepte en kleurstemming per plek. */
import { BufferAttribute, BufferGeometry, Color, DepthTexture, HalfFloatType, LinearFilter, Matrix4, Mesh, NearestFilter, NoBlending, OrthographicCamera, Scene, ShaderMaterial, UnsignedByteType, UnsignedIntType, Vector2, WebGLRenderTarget, type PerspectiveCamera, type WebGLRenderer } from 'three';
import { GLSL, maakMat } from './gedeeld.ts';
const vs = /* glsl */ `varying vec2 vUv; void main(){ vUv = position.xy*.5+.5; gl_Position = vec4(position.xy, 0., 1.); }`;
/* rgb = wat zelf licht geeft, a = zonlicht dat onderweg in de lucht blijft hangen */
const lichtFs = /* glsl */ `
varying vec2 vUv; uniform sampler2D beeld, diepte; uniform mat4 terug; uniform float drempel, straal;
${GLSL}
void main(){
  vec3 k = min(texture2D(beeld, vUv).rgb, vec3(4.)); float m = max(k.r, max(k.g, k.b)); k *= smoothstep(drempel, drempel+.55, m);
  float s = 0.;
#if STAPPEN > 0
  if(straal>.01){
    vec4 w = terug*vec4(vec3(vUv, texture2D(diepte, vUv).r)*2.-1., 1.); vec3 r = w.xyz/w.w-oog; float ver = min(length(r), 34.); r = normalize(r);
    float t0 = max(1.5, (oog.y-9.)/max(.05,-r.y)); float stap = max(0., ver-t0)/float(STAPPEN); float ruisje = fract(52.9829189*fract(dot(gl_FragCoord.xy, vec2(.06711056,.00583715))));
    for(int i=0;i<STAPPEN;i++){ vec3 p = oog+r*(t0+stap*(float(i)+ruisje)); s += zonOp(p)*(.35+.65*(1.-smoothstep(1.,8.,p.y))); }
    s = s/float(STAPPEN)*smoothstep(2.,16.,ver-t0); /* het mooist waar licht en schaduw elkaar afwisselen; in het open veld blijft de lucht helder */ s = smoothstep(.06,.46,s)*(1.-.94*smoothstep(.40,.85,s))*wolk(kijkpunt.xz)*straal;
  }
#endif
  gl_FragColor = vec4(k, s);
}`;
const waasFs = /* glsl */ `varying vec2 vUv; uniform sampler2D beeld; uniform vec2 stap; void main(){ vec4 s = texture2D(beeld, vUv)*.227; s += (texture2D(beeld, vUv+stap*1.385)+texture2D(beeld, vUv-stap*1.385))*.316; s += (texture2D(beeld, vUv+stap*3.231)+texture2D(beeld, vUv-stap*3.231))*.0703; gl_FragColor = s; }`;
const eindFs = /* glsl */ `
varying vec2 vUv; uniform sampler2D beeld, gloei, wazig, diepte; uniform vec3 lichttint, schaduwtint, straalkleur; uniform float verzadiging, contrast, gloeikracht, scherp, dof, nabij, verweg, vignet;
void main(){
  vec3 k = texture2D(beeld, vUv).rgb;
  if(dof>.01){ float z = texture2D(diepte, vUv).r*2.-1.; float d = 2.*nabij*verweg/(verweg+nabij-z*(verweg-nabij)); float c = smoothstep(1.6, 7., abs(d-scherp))*dof; k = mix(k, texture2D(wazig, vUv).rgb, c*.92); }
  vec4 g = texture2D(gloei, vUv); k += g.rgb*gloeikracht; k = k*(1.-g.a*.08)+straalkleur*g.a;
  k = mix(k, .72+.28*(1.-exp(-(k-.72)/.28)), step(.72, k));
  float l = dot(k, vec3(.26,.62,.12)); k = mix(vec3(l), k, verzadiging); k *= mix(schaduwtint, lichttint, smoothstep(.015,.42,l)); k = max(k, 0.); k = mix(k, k*k*(3.-2.*min(k,1.)), contrast);
  vec2 q = vUv-.5; k *= 1.-vignet*smoothstep(.22,.78,dot(q,q)*1.9);
  k += (fract(52.9829189*fract(dot(gl_FragCoord.xy, vec2(.06711056,.00583715))))-.5)/420.;
  gl_FragColor = vec4(k, 1.);
  #include <colorspace_fragment>
}`;
export class Nabewerking {
  /** stuurt sfeer.ts en camera.ts aan */ readonly u = { lichttint: { value: new Color(1, 1, 1) }, schaduwtint: { value: new Color(1, 1, 1) }, straalkleur: { value: new Color(1, 0.8, 0.45) }, verzadiging: { value: 1 }, contrast: { value: 0 }, gloeikracht: { value: 0.6 }, vignet: { value: 0.3 }, straal: { value: 0.5 }, dof: { value: 0 }, scherp: { value: 14 } };
  doel: WebGLRenderTarget; private readonly a: WebGLRenderTarget; private readonly b: WebGLRenderTarget; private readonly w1: WebGLRenderTarget; private readonly w2: WebGLRenderTarget;
  private readonly scene = new Scene(); private readonly cam = new OrthographicCamera(); private readonly vlak: Mesh; private readonly licht: ShaderMaterial; private readonly waas: ShaderMaterial; private readonly eind: ShaderMaterial; private readonly pv = new Matrix4();
  constructor(r: WebGLRenderer) {
    const hdr = r.extensions.has('EXT_color_buffer_float') || r.extensions.has('EXT_color_buffer_half_float'), type = hdr ? HalfFloatType : UnsignedByteType, klein = () => new WebGLRenderTarget(4, 4, { type, depthBuffer: false, minFilter: LinearFilter, magFilter: LinearFilter });
    const d = new DepthTexture(4, 4, UnsignedIntType); d.minFilter = d.magFilter = NearestFilter; this.doel = new WebGLRenderTarget(4, 4, { type, depthTexture: d, minFilter: LinearFilter, magFilter: LinearFilter }); this.a = klein(); this.b = klein(); this.w1 = klein(); this.w2 = klein();
    const vast = { vertexShader: vs, depthTest: false, depthWrite: false, blending: NoBlending };
    this.licht = maakMat({ ...vast, fragmentShader: lichtFs, defines: { STAPPEN: 8 }, uniforms: { beeld: { value: this.doel.texture }, diepte: { value: d }, terug: { value: new Matrix4() }, drempel: { value: hdr ? 0.95 : 0.8 }, straal: this.u.straal } });
    this.waas = new ShaderMaterial({ ...vast, fragmentShader: waasFs, uniforms: { beeld: { value: null }, stap: { value: new Vector2() } } });
    this.eind = new ShaderMaterial({ ...vast, fragmentShader: eindFs, uniforms: { ...this.u, beeld: { value: this.doel.texture }, gloei: { value: this.a.texture }, wazig: { value: this.w1.texture }, diepte: { value: d }, nabij: { value: 0.5 }, verweg: { value: 70 } } });
    const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); this.vlak = new Mesh(g, this.eind); this.vlak.frustumCulled = false; this.scene.add(this.vlak);
  }
  maat(w: number, h: number) { this.doel.setSize(w, h); for (const t of [this.a, this.b, this.w1, this.w2]) t.setSize(Math.max(1, w >> 2), Math.max(1, h >> 2)); }
  stappen(n: number) { if (this.licht.defines!.STAPPEN !== n) { this.licht.defines!.STAPPEN = n; this.licht.needsUpdate = true; } }
  private pas(r: WebGLRenderer, m: ShaderMaterial, naar: WebGLRenderTarget | null) { this.vlak.material = m; r.setRenderTarget(naar); r.render(this.scene, this.cam); }
  private vervaag(r: WebGLRenderer, t: WebGLRenderTarget, hulp: WebGLRenderTarget, keer: number, wijd: number) { const u = this.waas.uniforms; for (let i = 0; i < keer; i++) { u.beeld!.value = t.texture; u.stap!.value.set(wijd * (1 + i) / t.width, 0); this.pas(r, this.waas, hulp); u.beeld!.value = hulp.texture; u.stap!.value.set(0, wijd * (1 + i) / t.height); this.pas(r, this.waas, t); } }
  render(r: WebGLRenderer, scene: Scene, cam: PerspectiveCamera) {
    r.setRenderTarget(this.doel); r.render(scene, cam); const L = this.licht.uniforms; L.terug!.value.copy(this.pv.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)).invert(); L.beeld!.value = this.doel.texture;
    this.pas(r, this.licht, this.a); this.vervaag(r, this.a, this.b, 2, 1); const e = this.eind.uniforms; e.nabij!.value = cam.near; e.verweg!.value = cam.far;
    if (this.u.dof.value > 0.01) { this.waas.uniforms.beeld!.value = this.doel.texture; this.waas.uniforms.stap!.value.set(1.2 / this.doel.width, 1.2 / this.doel.height); this.pas(r, this.waas, this.w1); this.vervaag(r, this.w1, this.w2, 2, 1); }
    this.pas(r, this.eind, null);
  }
}
