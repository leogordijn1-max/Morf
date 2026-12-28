/** Beek, poel en waterval: stroming, zichtbare bodem, spiegeling van bomen en Morfjes, schuim, kringen en zonlicht op de bodem. */
import { BufferAttribute, Color, DataTexture, DoubleSide, LinearFilter, LinearMipmapLinearFilter, Matrix4, Mesh, PerspectiveCamera, PlaneGeometry, RepeatWrapping, ShaderMaterial, SRGBColorSpace, Vector2, Vector4, WebGLRenderTarget, type Group, type Scene, type Texture, type WebGLRenderer } from 'three';
import { GLSL, U, maakMat } from './gedeeld.ts';
import type { WereldInfo } from './wereld.ts';
export const WATERHOOGTE = -0.27, KRINGEN = 10;
/** laag waarin alles staat dat in het water weerspiegelt */ export const SPIEGELLAAG = 1;
/** Herhalend golfpatroon: rg = helling, b = hoogte, a = lichtnetje voor op de bodem. Eenmalig berekend. */
function golfjes(): Texture {
  const N = 128, H = new Float32Array(N * N), L = new Float32Array(N * N), D = new Uint8Array(N * N * 4), R = (() => { let s = 7; return () => (s = (s * 16807) % 2147483647) / 2147483647; })(), W = Array.from({ length: 22 }, () => { const h = R() * 6.283, f = 2 + R() * 7; return [Math.round(Math.cos(h) * f), Math.round(Math.sin(h) * f), R() * 6.283, 1 / (1 + f * 0.45)] as const; }), P = Array.from({ length: 26 }, () => [R() * N, R() * N] as const);
  let lo = 9, hi = -9; for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { let h = 0; for (const [a, b, f, k] of W) h += Math.sin(((a * x + b * y) / N) * 6.2832 + f) * k; H[y * N + x] = h; lo = Math.min(lo, h); hi = Math.max(hi, h); const wx = x + Math.sin(y * 0.147) * 3, wy = y + Math.sin(x * 0.0982) * 3; let d1 = 1e9, d2 = 1e9; for (const [a, b] of P) { let dx = Math.abs(wx - a) % N, dy = Math.abs(wy - b) % N; dx = Math.min(dx, N - dx); dy = Math.min(dy, N - dy); const d = Math.hypot(dx, dy); if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) d2 = d; } L[y * N + x] = Math.max(0, 1 - (d2 - d1) / 5) ** 2; }
  const h = (x: number, y: number) => (H[((y + N) % N) * N + ((x + N) % N)]! - lo) / (hi - lo);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) D.set([128 + (h(x + 1, y) - h(x - 1, y)) * 900, 128 + (h(x, y + 1) - h(x, y - 1)) * 900, h(x, y) * 255, L[y * N + x]! * 255].map((v) => Math.max(0, Math.min(255, v))), (y * N + x) * 4);
  const t = new DataTexture(D, N, N); t.wrapS = t.wrapT = RepeatWrapping; t.magFilter = LinearFilter; t.minFilter = LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}
const vlakVs = /* glsl */ `varying vec2 vUv; varying vec3 vW; varying float vD; void main(){ vUv = uv; vW = position; vec4 mv = viewMatrix*vec4(position,1.); vD = -mv.z; gl_Position = projectionMatrix*mv; }`;
const waterFs = /* glsl */ `
varying vec2 vUv; varying vec3 vW; varying float vD; uniform vec2 val, scherm; uniform sampler2D golfkaart, stroomkaart, spiegel; uniform vec4 kringen[${KRINGEN}]; uniform float spiegelen;
${GLSL}
/* golven reizen mee met de stroom; twee fasen wisselen elkaar af zodat ze nooit uitrekken */
vec4 stroomt(vec2 p, vec2 v, float maat, float snel){ float a = fract(tijd*snel), b = fract(a+.5); vec4 x = texture2D(golfkaart, (p-v*a/snel)*maat), y = texture2D(golfkaart, (p-v*b/snel)*maat+vec2(.37,.61)); return mix(x, y, abs(a*2.-1.)); }
void main(){
  vec2 p = (floor(vW.xz*26.)+.5)/26.; vec2 u = veldUv(p); vec4 l = texture2D(licht, u); float d = (l.g-.5)*4.; if(d>.42) discard;
  vec4 st = texture2D(stroomkaart, u); vec2 v = (st.xy-.5)*2.6; float steen = st.z; float snelheid = length(v);
  vec4 g1 = stroomt(p, v, .20, .32), g2 = stroomt(p+3.7, v*1.25, .47, .45); vec2 n = (g1.xy-.5)*1.1+(g2.xy-.5)*.7; float h = g1.z*.6+g2.z*.4;
  /* kringen van zwemmers, stappen en druppels */
  float ring = 0.; for(int i=0;i<${KRINGEN};i++){ vec4 q = kringen[i]; float t = tijd-q.z; if(t<0.||t>2.6||q.w<=0.) continue; vec2 e = p-q.xy; float a = length(e*vec2(1.,1.25)), r = t*1.05+.08; float w = exp(-pow((a-r)*7.,2.))+.55*exp(-pow((a-r*.55)*8.,2.)); w *= q.w*(1.-t/2.6); ring += w; n += e/max(a,.05)*w*.5; }
  float diep = smoothstep(.22,-1.05,d); float z = zonOp(vec3(vW.x,-.2,vW.z), n*.12)*wolk(p); vec3 lt = belicht(z*.95, l.b, 1.);
  vec3 k = mix(vec3(.05,.46,.46), vec3(.004,.150,.285), diep); k = mix(k, k*1.35+vec3(.0,.035,.03), step(.555,h)*.62); k = mix(k, k*1.5+vec3(.05,.12,.10), step(.655,h+(g2.z-.5)*.25)*.6); k = mix(k, k*.70, step(h,.40)*.55); k *= mix(vec3(1.), lt, .82)*.92;
  float dek = mix(.34, .90, smoothstep(.0,.95,diep));
  /* spiegeling: het echte bos op zijn kop, uitgesmeerd door de golfjes; zonder spiegelbeeld een lucht met donkere oever */
  vec3 lucht = mix(mix(vec3(.07,.36,.46), vec3(.62,.70,.58), .28*z), vec3(.16,.13,.36), nacht); vec3 sp = lucht;
#if KWAL > 0
  vec2 su = gl_FragCoord.xy/scherm+vec2(n.x*.030, n.y*.055); vec4 s = texture2D(spiegel, su); sp = mix(lucht, s.rgb*vec3(.48,.86,.92), s.a*spiegelen);
#else
  sp = mix(lucht, vec3(.05,.16,.13), smoothstep(-1.2,.1,d+n.y*.8)*.8);
#endif
  float kijk = 1.-clamp(normalize(oog-vW).y,0.,1.); float fres = clamp(.16+.70*kijk*kijk+n.y*.55, .08, .52)*(.35+.65*diep); k = mix(k, sp, fres); dek = max(dek, fres*.95);
  /* zon op de golftoppen */
  float gl = smoothstep(.60,.72,h+n.x*.45)*step(.80, hak(floor(p*26.)+floor(tijd*3.)))*z; k += vec3(1.3,1.12,.74)*gl*(1.-nacht*.6)*.75; dek = max(dek, gl*.8);
  /* schuim: smal lijntje langs de oever, kraagjes om stenen, slierten waar het hard stroomt */
  float r2 = g2.z*.6+g1.z*.4; float rand = d-.10+.09*sin(tijd*1.1+p.x*1.7+p.y*1.3); float sch = smoothstep(.20,.02,abs(rand))*step(.46,r2); sch = max(sch, smoothstep(.05,-.02,abs(rand+.34)-.03)*step(.60,r2)*.6);
  sch = max(sch, smoothstep(.45,.95,steen+(r2-.5)*.9)*step(d,.3)*.85); sch = max(sch, smoothstep(.70,.78,g2.z)*smoothstep(.75,1.25,snelheid)*.45);
  float a = length((p-val)*vec2(.78,1.)); sch = max(sch, (1.-smoothstep(.4,2.9,a+.5*sin(tijd*2.+p.x*3.)))*(.35+.65*step(.42,r2+.18*sin(a*7.-tijd*7.)))); sch = max(sch, smoothstep(.35,.8,ring)*.75);
  k = mix(k, vec3(.80,.96,.90)*belicht(max(z,.35),1.,.85), sch*.80); dek = max(dek, sch*.88);
  dek *= smoothstep(.42,.20,d+(r2-.5)*.25); gl_FragColor = vec4(metMist(k+gloedOp(vW)*.25, vD, vec3(vW.x,.2,vW.z)), dek);
  #include <colorspace_fragment>
}`;
const valFs = /* glsl */ `
varying vec2 vUv; varying vec3 vW; varying float vD;
${GLSL}
void main(){
  float x = floor(vUv.x*46.), y = floor(vUv.y*70.)/70.; float baan = hak(vec2(x,3.)), sn = .95+baan*.8, val = pow(1.-y,.7); float s = fract(val*1.5-tijd*sn+baan*7.); float rand = min(vUv.x, 1.-vUv.x)*2.;
  if(rand < .08+.12*ruis(vec2(vUv.x*20., y*6.+tijd*4.))) discard;
  float bundel = ruis(vec2(vUv.x*9., val*2.2-tijd*1.9)); vec3 k = mix(vec3(.10,.44,.50), vec3(.42,.80,.82), smoothstep(.30,.62,bundel*.6+s*.4)); k = mix(k, vec3(.90,1.,.98), step(.80,s)*step(.35,bundel)); k = mix(k, vec3(.94,1.,.98), smoothstep(.20,.0,vUv.y+.08*bundel)*.9+smoothstep(.90,1.,vUv.y)*.5);
  gl_FragColor = vec4(metMist(k*belicht(zonOp(vW)*.8+.1,1.,.9), vD, vW), 1.);
  #include <colorspace_fragment>
}`;
export class Water {
  readonly golfkaart = golfjes(); private readonly kringen = Array.from({ length: KRINGEN }, () => new Vector4(0, 0, -99, 0)); private ki = 0; private readonly doel: WebGLRenderTarget; private readonly m: ShaderMaterial; private readonly cam = new PerspectiveCamera(); private readonly spiegelM = new Matrix4().set(1, 0, 0, 0, 0, -1, 0, 2 * WATERHOOGTE, 0, 0, 1, 0, 0, 0, 0, 1); private tel = 0; private readonly leeg = new Color(0, 0, 0);
  constructor(groep: Group, info: WereldInfo, stroom: Texture) {
    this.doel = new WebGLRenderTarget(4, 4, { minFilter: LinearFilter, magFilter: LinearFilter }); this.doel.texture.colorSpace = SRGBColorSpace; const { x0, bx } = info, w = new PlaneGeometry(bx, 22); w.rotateX(-Math.PI / 2); w.translate(x0 + bx / 2, WATERHOOGTE, -31.5);
    this.m = maakMat({ vertexShader: vlakVs, fragmentShader: waterFs, transparent: true, depthWrite: false, uniforms: { val: { value: new Vector2(info.waterval[0], info.waterval[1] + 0.5) }, scherm: { value: new Vector2(1, 1) }, golfkaart: { value: this.golfkaart }, stroomkaart: { value: stroom }, spiegel: { value: this.doel.texture }, spiegelen: { value: 0 }, kringen: { value: this.kringen } } });
    const wm = new Mesh(w, this.m); wm.renderOrder = 2; wm.frustumCulled = false; groep.add(wm);
    const v = new PlaneGeometry(2.7, 1, 1, 12), vp = v.getAttribute('position') as BufferAttribute, [wx, wz] = info.waterval;
    for (let i = 0; i < vp.count; i++) { const t = vp.getY(i) + 0.5; vp.setXYZ(i, wx + vp.getX(i) * (1 + (1 - t) * 0.16), t > 0.85 ? 2.82 + (t - 0.85) * 1.4 : -0.35 + (t / 0.85) * 3.17, t > 0.85 ? wz - 0.05 - (t - 0.85) * 9 : wz + 0.32 - t * t * 0.42); }
    const val = new Mesh(v, maakMat({ vertexShader: vlakVs, fragmentShader: valFs, side: DoubleSide })); val.layers.enable(SPIEGELLAAG); val.frustumCulled = false; groep.add(val);
  }
  /** Een kring die uitdijt, op de plek waar iets het water raakt. */
  kring(x: number, z: number, k = 1) { this.kringen[(this.ki = (this.ki + 1) % KRINGEN)]!.set(x, z, U.tijd.value, k); }
  maat(w: number, h: number, deel: number) { this.m.uniforms.scherm!.value.set(w, h); if (deel) this.doel.setSize(Math.max(1, Math.round(w * deel)), Math.max(1, Math.round(h * deel))); this.m.uniforms.spiegelen!.value = 0; }
  /** Tekent bomen, stenen, de waterval en de figuren op hun kop. Alleen als er water in beeld is. */
  spiegel(r: WebGLRenderer, scene: Scene, cam: PerspectiveCamera, deel: number, stap: number) {
    const z = U.kijkpunt.value.z; if (!deel || z > -12 || z < -50) { this.tel = 0; return; } if (this.tel++ % stap) return;
    const c = this.cam; c.matrixAutoUpdate = c.matrixWorldAutoUpdate = false; c.projectionMatrix.copy(cam.projectionMatrix); c.projectionMatrixInverse.copy(cam.projectionMatrixInverse); c.matrixWorldInverse.multiplyMatrices(cam.matrixWorldInverse, this.spiegelM); c.matrixWorld.copy(c.matrixWorldInverse).invert(); c.layers.set(SPIEGELLAAG);
    const bg = scene.background; scene.background = null; r.getClearColor(this.leeg); const a = r.getClearAlpha(); r.setClearColor(0, 0); r.setRenderTarget(this.doel); r.clear(); r.render(scene, c); r.setRenderTarget(null); r.setClearColor(this.leeg, a); scene.background = bg; this.m.uniforms.spiegelen!.value = 1;
  }
}
