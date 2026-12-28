/** Laadt het gebied dat Blender maakt (blender/fluisterbos/wereld.py) en tekent het met een klein aantal tekenopdrachten. */
import { BufferAttribute, BufferGeometry, DepthTexture, DoubleSide, Group, ImageBitmapLoader, InstancedBufferAttribute, InstancedBufferGeometry, LessEqualCompare, LinearFilter, LinearMipmapLinearFilter, Mesh, NearestFilter, NoColorSpace, OrthographicCamera, RedFormat, Scene, ShaderMaterial, SRGBColorSpace, Texture, TextureLoader, UnsignedShortType, Vector3, WebGLRenderTarget, type WebGLRenderer } from 'three';
import { Veld, type VeldInfo } from '../logica/veld.ts';
import { GLSL, LOPERS, U, maakMat } from './gedeeld.ts';
import type { Profiel } from './kwaliteit.ts';
import { SPIEGELLAAG, Water, WATERHOOGTE } from './water.ts';

type Plaats = [x: number, y: number, z: number, schaal: number, draai: number, licht: number];
export interface WereldInfo extends VeldInfo { modellen: Record<string, [number, number, number]>; inst: Record<string, Plaats[]>; plekken: Record<string, [number, number, number]>; kei: [number, number]; waterval: [number, number] }
const tl = new TextureLoader(), bl = new ImageBitmapLoader().setOptions({ imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
/** Pakt het plaatje uit buiten de hoofddraad, zodat een groot sprite-vel de game niet even stilzet. Kan een browser dat niet, dan op de gewone manier. */
async function laadBeeld(url: string): Promise<Texture> {
  if (typeof createImageBitmap === 'function') try { const t = new Texture(await bl.loadAsync(url) as unknown as HTMLImageElement); t.flipY = false; t.needsUpdate = true; return t; } catch { /* hieronder nog een keer */ }
  return tl.loadAsync(url);
}
export async function beeld(url: string, pixel = true, kleur = true): Promise<Texture> {
  const t = await laadBeeld(url);
  t.colorSpace = kleur ? SRGBColorSpace : NoColorSpace; t.magFilter = pixel ? NearestFilter : LinearFilter; t.minFilter = pixel ? NearestFilter : LinearFilter; t.generateMipmaps = false;
  return t;
}
const haal = async (u: string) => { const r = await fetch(u); if (!r.ok) throw new Error(`${u}: ${r.status}`); return r; };

/* Stand van een plant: draaien, waaien (zware takken traag, blad snel) en opzij buigen voor wie erlangs loopt. */
const STAND = /* glsl */ `
attribute vec4 plaats; attribute vec3 extra; attribute vec4 kl;
vec3 stand(vec3 q, out float w){
  vec3 p = q*.001*plaats.w; float c = cos(extra.x), s = sin(extra.x); p.xz = vec2(p.x*c+p.z*s, -p.x*s+p.z*c); w = kl.a*wind; vec2 b = plaats.xz; float vl = vlaag(b), fase = b.x*.8+b.y*.6;
  float zwaai = .10*sin(tijd*1.1+fase)+.05*sin(tijd*2.3+fase*1.7)+vl*(.16+.07*sin(tijd*3.1+fase)); float tril = .035*sin(tijd*5.3+q.x*.006+b.x)*(.35+vl);
  p.x += w*(zwaai+tril)*plaats.w; p.z += w*(.35*zwaai*sin(fase)+tril*.6)*plaats.w; p.y += w*(.045*sin(tijd*2.3+q.x*.003+b.y)-.10*zwaai*zwaai)*plaats.w; return p;
}`;
const plantVs = /* glsl */ `
uniform vec4 lopers[${LOPERS}]; varying vec2 vUv; varying vec3 vK, vW, vN, vL; varying float vD, vB, vG, vH, vS; varying vec3 vLucht;
${GLSL}
${STAND}
void main(){
  float w; vec3 p = stand(position, w); vH = p.y; vec2 b = plaats.xz;
  if(kl.a>0. && p.y<1.5){ for(int i=0;i<${LOPERS};i++){ vec4 q = lopers[i]; if(q.w<=0.) continue; vec2 d = b-q.xy; float a = length(d), k = (1.-smoothstep(q.z*.2,q.z,a))*q.w*kl.a*2.; p.xz += d/max(a,.1)*k*.5; p.y *= 1.-.5*k; } }
  float c = cos(extra.x), s = sin(extra.x); vN = vec3(normal.x*c+normal.z*s, normal.y, -normal.x*s+normal.z*c); vK = kl.rgb*2.*extra.y; vG = extra.z*(1.05+.35*sin(tijd*1.6+b.x*3.)+nacht*.8); vB = step(.01, kl.a); vS = step(.002, kl.a)*(1.-vB);
  p += plaats.xyz; vW = p; vUv = uv; vec4 mv = viewMatrix*vec4(p, 1.); vD = -mv.z; gl_Position = projectionMatrix*mv;
  /* wat langzaam verloopt hoeft niet per pixel: wolken, hemellicht, mist en gloed */
  vL = gloedOp(p); vLucht = vec3(wolk(b), hemel(p)*mix(1., .55+.45*smoothstep(0.,.5,vH), vB), mistDeel(vD, p));
}`;
const plantFs = /* glsl */ `
uniform sampler2D kaart; varying vec2 vUv; varying vec3 vK, vW, vN, vL; varying float vD, vB, vG, vH, vS; varying vec3 vLucht;
${GLSL}
void main(){
  vec4 t = texture2D(kaart, vUv); if(t.a<.5) discard;
  /* bomen tussen camera en speler worden doorschijnend, zodat je jezelf altijd ziet */
  float d = dith(gl_FragCoord.xy); vec3 naar = oog-speler; float len = length(naar); vec3 r = naar/len; vec3 q = vW-speler-vec3(0.,.7,0.); float langs = dot(q, r); float af = length((q-r*langs)*vec3(1.,.8,.8));
  float weg = smoothstep(.6, 1.7, langs)*(1.-smoothstep(1.5, 3.1, af))*smoothstep(1.2, 2., vW.y-speler.y+.35)*1.04; if(weg*(1.-gevecht)>d) discard;
  if(gevecht>.01){ float v = 1.-smoothstep(vlak-1.2, vlak-.2, vD); if(v*gevecht>d) discard;
    /* en wat schuin voor de tegenstander staat */ vec3 nt = oog-tegen; nt /= length(nt); vec3 qt = vW-tegen-vec3(0.,.75,0.); float lt = dot(qt, nt), at = length((qt-nt*lt)*vec3(1.,.8,1.)); if(smoothstep(.35, .8, lt)*(1.-smoothstep(1.2, 1.9, at))*smoothstep(.12, .4, vW.y-tegen.y)*gevecht*1.04>d) discard; }
  if(vD<3.4 && smoothstep(3.4, 1.6, vD)>d) discard;
  vec3 n = normalize(vN); float nl = clamp(dot(n, ZON)*.62+.42, 0., 1.), zon = (vB>.5 ? zonOp(vW+ZON*.2) : zonZacht(vW+ZON*.06, vec2(0.), .05))*vLucht.x, ao = vLucht.y; vec3 verf = t.rgb*vK;
  /* mos op steen: bovenop, laag bij de grond en in vochtige hoeken, met een rafelige pixelrand */
  if(vS>.5){ vec3 w = floor(vW*32.)/32.; float r1 = ruis(w.xz*2.1+w.y*1.7), r2 = ruis(w.xz*7.+w.y*6.); float mos = max(0.,n.y)*.42+(1.-smoothstep(.1,.9,vH))*.16+(r1-.5)*1.15+(r2-.5)*.5; float m = step(.66,mos); vec3 mk = mix(vec3(.045,.11,.035), vec3(.17,.29,.06), floor((r2*.6+t.g*.9+n.y*.25)*5.)/5.); verf = mix(verf, mk*vK*1.15, m); verf *= 1.-.30*step(.59,mos)*(1.-m); }
  vec3 l = belicht(zon, ao, trap(nl));
  /* zon door het blad: warm geelgroen aan de kant die van de zon af staat */
  l += vec3(.62,.78,.16)*vB*zon*(1.-trap(nl))*(1.-nacht)*.85;
  /* smal randje licht op stammen, stenen en kroonranden */
  float rim = pow(1.-clamp(dot(n, normalize(oog-vW)),0.,1.), 3.)*(1.-vB*.6); l += mix(vec3(.55,.62,.42), vec3(.30,.34,.75), nacht)*rim*(.18+.55*zon)*max(0.,n.y+.35);
  vec3 k = verf*l; k = mix(k, t.rgb*vK*vG, step(.01,vG)); k += verf*vL*1.5;
  gl_FragColor = vec4(mix(k, mist, vLucht.z), 1.);
  #include <colorspace_fragment>
}`;
const schaduwVs = /* glsl */ `
varying vec2 vUv; varying float vS;
${GLSL}
${STAND}
void main(){ vUv = uv; float c = cos(extra.x), s = sin(extra.x); vec3 p = position*.001*plaats.w; p.xz = vec2(p.x*c+p.z*s, -p.x*s+p.z*c); vS = kl.a*2.*clamp(p.y/6.,0.,1.); p += plaats.xyz; vec2 u = veldUv(p.xz+vec2(.62,-.5)*p.y); gl_Position = vec4(u*2.-1., 1.-(p.y+2.)/8., 1.); }`;
const schaduwFs = /* glsl */ `uniform sampler2D kaart; varying vec2 vUv; varying float vS; void main(){ if(texture2D(kaart, vUv).a<.5) discard; gl_FragColor = vec4(vS); }`;
const vlakVs = /* glsl */ `varying vec2 vUv; void main(){ vUv = position.xy*.5+.5; gl_Position = vec4(position.xy, 0., 1.); }`;
/* Schildert de hele bodem een keer op de videokaart: acht getekende grondsoorten, gemengd op afstand tot pad, bos en water. */
const schilderFs = /* glsl */ `
precision highp int; varying vec2 vUv; uniform sampler2D stof, splat; uniform float maatwerk;
${GLSL}
vec3 s0(int laag, ivec2 t){ return texelFetch(stof, ivec2(t.x&255, (t.y&255)+laag*256), 0).rgb; }
/* twee verschoven en gekantelde lagen, gekozen met ruis: geen zichtbare herhaling */
vec3 stofje(int laag, vec2 w){ ivec2 t = ivec2(floor(w*32.)); vec2 krom = vec2(ruis(w*1.1+4.), ruis(w*1.1+37.))*1.3; float n = ruis((w+krom)*.55+float(laag)*9.)+.30*(ruis(w*2.3)-.5)+.34*(ruis(w*7.3)-.5); return s0(laag, n>.5 ? t : t+ivec2(97,141)); }
float lum(vec3 k){ return dot(k, vec3(.3,.6,.1)); }
void main(){
  vec2 w = vec2(vUv.x*veld.z+veld.x, vUv.y*veld.w+veld.y); w = (floor(w*32.)+.5)/32.; vec2 u = (w-veld.xy)/veld.zw; vec4 s = texture2D(splat, u); float oever = (texture2D(licht, u).g-.5)*4., pad = (s.r-.5)*4., bos = (s.g-.5)*8., rots = s.b;
  vec2 wk = w+vec2(ruis(w*1.9+4.)-.5, ruis(w*1.9+37.)-.5)*1.1+vec2(ruis(w*7.+9.)-.5, ruis(w*7.+51.)-.5)*.34;
  float groot = ruis(w*.21+3.), midden = ruis(wk*.8+11.), fijn = ruis(w*3.1);
  vec3 gras = stofje(0, w), klaver = stofje(7, w); gras = mix(gras, klaver, step(.60, midden+.25*(fijn-.5))); gras *= mix(vec3(.80,.94,.92), vec3(1.16,1.06,.80), smoothstep(.25,.75,groot)); 
  vec3 bosg = stofje(1, w)*mix(vec3(.84,.92,1.), vec3(1.12,1.02,.90), groot), mos = stofje(5, w), aarde = stofje(2, w)*mix(vec3(.90,.92,.96), vec3(1.10,1.03,.92), ruis(w*.6)), oe = stofje(3, w), steen = stofje(4, w), bed = stofje(6, w);
  vec3 k = gras; float rafel = (lum(gras)-.12)*2.6+(fijn-.5)*.5;
  float b = bos+.55*(midden-.5)*2.+rafel*.4; k = mix(k, mos, step(-.62, b)*step(.42, ruis(wk*1.7+5.))); k = mix(k, bosg, step(.12, b)); k = mix(k, mos, step(.12,b)*step(.70, ruis(wk*.9+30.)+.12*(fijn-.5)));
  /* gebaande paden: aarde in het midden, gras dat over de rand hangt en een donkere kier eronder */
  float q = pad+rafel*.34+.25*(midden-.5); float ip = step(q, .0); vec3 pa = aarde*(.80+.26*smoothstep(.0,-.55,q)); pa = mix(pa, oe, step(oever, 1.15+.5*(fijn-.5))*.65); pa = mix(pa, gras*.86, step(.99, ruis(w*2.6+60.)*.75+.42*smoothstep(-.75,-.05,q)+.55*(lum(gras)-.12)));
  k = mix(k, pa, ip); k *= 1.-.34*step(0.,q)*step(q,.10); k *= 1.-.12*step(.10,q)*step(q,.26);
  k = mix(k, steen, step(.72, rots+.3*(fijn-.5)));
  /* nat land: gras wordt mos, dan modder, dan de kiezels van de beekbodem */
  float o = oever+rafel*.22+.35*(midden-.5); k = mix(k, k*vec3(.72,.86,.80), smoothstep(1.7,.5,o)); k = mix(k, oe, step(o, .46)); k *= 1.-.25*step(.40,o)*step(o,.52); k = mix(k, oe*vec3(.62,.66,.62), step(o,.16)); k = mix(k, bed, step(o, -.12+.3*(fijn-.5)));
  gl_FragColor = vec4(k, 1.);
}`;
const grondVs = /* glsl */ `varying vec2 vUv; varying vec3 vW, vN; varying float vD; void main(){ vUv = uv; vW = position; vN = normal; vec4 mv = viewMatrix*vec4(position,1.); vD = -mv.z; gl_Position = projectionMatrix*mv; }`;
const grondFs = /* glsl */ `
uniform sampler2D kaart, waaikaart, golfkaart, stof; uniform vec3 glim[3]; varying vec2 vUv; varying vec3 vW, vN; varying float vD;
${GLSL}
void main(){
  float onder = smoothstep(${WATERHOOGTE.toFixed(2)}, ${(WATERHOOGTE - 0.06).toFixed(2)}, vW.y); vec2 u = vUv;
#if KWAL > 0
  if(onder>0.){ vec2 g = texture2D(golfkaart, vW.xz*.22+vec2(tijd*.05,-tijd*.04)).xy-.5; u += g*onder*vec2(.0052,.0032); }
#endif
  vec3 k = texture2D(kaart, u).rgb; vec3 nn = normalize(vN);
  /* steile wanden krijgen rots van opzij, anders rekt de tekening uit */
  if(nn.y<.86){ vec3 q = floor(vW*32.); float kant = step(abs(nn.z), abs(nn.x)); ivec2 t = ivec2(int(mix(q.x,q.z,kant))&255, (int(q.y)&255)+1024); vec3 ro = texelFetch(stof, t, 0).rgb*(.80+.35*smoothstep(-.3,2.6,vW.y)); float gr = ruis(q.xz*.045+q.y*.03); vec2 zk = vec2(mix(q.x,q.z,kant), q.y); float laagje = ruis(vec2(zk.x*.018, zk.y*.13+ruis(zk*.05)*1.6)); ro *= .52+.30*step(.42,laagje)+.18*step(.62,laagje); vec3 mw = texelFetch(stof, ivec2(t.x, t.y+256), 0).rgb*.62; ro = mix(ro, mw, step(.60, ruis(zk*vec2(.085,.05))+.22*(ruis(zk*.4)-.5))); k = mix(k, ro, step(nn.y+.24*(gr-.5), .76)); }
  vec4 l = texture2D(licht, vUv); vec2 schuif = vec2(0.);
#if KWAL > 0
  /* schaduw van bladeren beweegt mee met de wind, die van stammen en stenen staat stil */
  float los = texture2D(waaikaart, vUv).r; float vl = vlaag(vW.xz); schuif = los*wind*vec2(.10*sin(tijd*1.1+vW.x*.8+vW.z*.6)+vl*.20+.03*sin(tijd*4.3+vW.x*3.1), .06*sin(tijd*1.7+vW.x*1.3)+.03*sin(tijd*3.7+vW.z*2.7));
#endif
  float nl = clamp(dot(nn, ZON)*1.28, 0., 1.1), zon = zonZacht(vW+vec3(0.,.05,0.), schuif, .055)*wolk(vW.xz); float ao = l.b;
  float nat = 1.-smoothstep(-.2,.55,(l.g-.5)*4.); k = mix(k, k*k*1.5+k*.35, nat*.55*(1.-onder)); vec3 li = belicht(zon, ao, nl);
#if KWAL > 0
  if(onder>0.){ float c = min(texture2D(golfkaart, vW.xz*.26+vec2(tijd*.035,tijd*.02)).a, texture2D(golfkaart, vW.xz*.21-vec2(tijd*.03,tijd*.028)+.5).a); li += vec3(1.5,1.7,1.2)*smoothstep(.10,.55,c)*onder*(.25+zon)*(1.-nacht*.7); }
#endif
  vec3 r = k*li+k*gloedOp(vW)*1.6; for(int i=0;i<3;i++){ float a = length(vW.xz-glim[i].xy); r += (k*.9+.02)*vec3(.12,.95,.80)*glim[i].z*(1.-smoothstep(0.,2.8,a))*(.8+.2*sin(tijd*1.6+glim[i].x*3.)); }
  gl_FragColor = vec4(metMist(r, vD, vW), 1.);
  #include <colorspace_fragment>
}`;

interface Soort { geo: InstancedBufferGeometry; mesh: Mesh; alle: Plaats[]; gloei: number; gras: boolean; ruim: number }
export class Wereld {
  readonly groep = new Group(); readonly info: WereldInfo; readonly veld: Veld; readonly atlas: Texture; readonly plantMat: ShaderMaterial; readonly water: Water;
  private soorten: Record<string, Soort> = {}; private cel = ''; private verborgen = new Set<string>(); private readonly geos: Record<string, BufferGeometry> = {}; private readonly planten = new Group();
  readonly glim: { value: Vector3[] }; private readonly kaart: { value: Texture | null } = { value: null }; private readonly stof: Texture; private readonly splat: Texture; private grondDoel: WebGLRenderTarget | null = null; private zonDoel: WebGLRenderTarget | null = null; private readonly zonMat: ShaderMaterial; private readonly tussen = new Scene(); private readonly platCam = new OrthographicCamera(); private p: Profiel | null = null; /** true: er is iets verdwenen of verschenen, dus de schaduwen kloppen niet meer */ private oud = true;
  private constructor(info: WereldInfo, veld: Veld, modellen: ArrayBuffer, atlas: Texture, licht: Texture, stroom: Texture, stof: Texture, splat: Texture, glim: { value: Vector3[] }) {
    this.info = info; this.veld = veld; this.atlas = atlas; this.glim = glim; this.stof = stof; this.splat = splat; this.groep.add(this.planten);
    U.licht.value = licht; U.veld.value.set(info.x0, info.y0, info.bx, info.by);
    this.plantMat = maakMat({ vertexShader: plantVs, fragmentShader: plantFs, uniforms: { kaart: { value: atlas } }, side: DoubleSide }); this.zonMat = maakMat({ vertexShader: schaduwVs, fragmentShader: schaduwFs, uniforms: { kaart: { value: atlas } }, side: DoubleSide });
    for (const [naam, [s, nv, ni]] of Object.entries(info.modellen)) {
      const g = new BufferGeometry(); let o = s;
      g.setAttribute('position', new BufferAttribute(new Int16Array(modellen, o, nv * 4), 4)); o += nv * 8;
      g.setAttribute('uv', new BufferAttribute(new Uint16Array(modellen, o, nv * 2), 2, true)); o += nv * 4;
      g.setAttribute('kl', new BufferAttribute(new Uint8Array(modellen, o, nv * 4), 4, true)); o += nv * 4;
      g.setAttribute('normal', new BufferAttribute(new Int8Array(modellen, o, nv * 4), 4, true)); o += nv * 4;
      g.setIndex(new BufferAttribute(new Uint16Array(modellen, o, ni), 1)); this.geos[naam] = g;
    }
    for (const [naam, lijst] of Object.entries(info.inst)) this.voegSoort(naam, lijst);
    // grond
    const { nx, ny, stap, x0, y0, bx, by } = info, P = new Float32Array(nx * ny * 3), V = new Float32Array(nx * ny * 2), I = new Uint32Array((nx - 1) * (ny - 1) * 6);
    for (let j = 0, k = 0; j < ny; j++) for (let i = 0; i < nx; i++, k++) { const x = x0 + i * stap, z = -(y0 + j * stap); P.set([x, veld.terrein(x, z), z], k * 3); V.set([(i * stap) / bx, (j * stap) / by], k * 2); }
    for (let j = 0, q = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) { const a = j * nx + i; I.set([a, a + 1, a + nx + 1, a, a + nx + 1, a + nx], q); q += 6; }
    this.water = new Water(this.groep, info, stroom);
    const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(P, 3)); g.setAttribute('uv', new BufferAttribute(V, 2)); g.setIndex(new BufferAttribute(I, 1)); g.computeVertexNormals();
    const gm = new Mesh(g, maakMat({ vertexShader: grondVs, fragmentShader: grondFs, uniforms: { kaart: this.kaart, glim, golfkaart: { value: this.water.golfkaart }, stof: { value: stof } } })); gm.frustumCulled = false; gm.renderOrder = 1; this.groep.add(gm);
  }
  static async laad(basis: string, glim: { value: Vector3[] }) {
    const [info, veld, mod, atlas, licht, stroom, stof, splat] = await Promise.all([haal(basis + 'wereld.json').then((r) => r.json() as Promise<WereldInfo>), haal(basis + 'veld.bin').then((r) => r.arrayBuffer()), haal(basis + 'modellen.bin').then((r) => r.arrayBuffer()), beeld(basis + 'atlas.png'), beeld(basis + 'licht.png', false, false), beeld(basis + 'stroom.png', false, false), beeld(basis + 'stof.png'), beeld(basis + 'splat.png', false, false)]);
    return new Wereld(info, new Veld(info, veld), mod, atlas, licht, stroom, stof, splat, glim);
  }
  private voegSoort(naam: string, lijst: Plaats[]) {
    const alle = [...lijst].sort((a, b) => b[2] - a[2]); // dichtbij eerst: wat erachter staat hoeft dan niet getekend
    const g = new InstancedBufferGeometry(), b = this.geos[naam]!, gras = /^g\d$/.test(naam);
    for (const a of ['position', 'uv', 'kl', 'normal']) g.setAttribute(a, b.getAttribute(a)); g.setIndex(b.index);
    g.setAttribute('plaats', new InstancedBufferAttribute(new Float32Array(alle.length * 4), 4)); g.setAttribute('extra', new InstancedBufferAttribute(new Float32Array(alle.length * 3), 3)); g.instanceCount = 0;
    const m = new Mesh(g, this.plantMat); m.frustumCulled = false; if (!gras) m.layers.enable(SPIEGELLAAG); this.planten.add(m); b.computeBoundingSphere(); const ruim = (b.boundingSphere!.center.length() + b.boundingSphere!.radius) / 1000;
    this.soorten[naam] = { geo: g, mesh: m, alle, gloei: /glim|kristal/.test(naam) ? 1 : 0, gras, ruim: ruim > 1.6 ? ruim : 0 };
  }
  /** Los voorwerp dat kan bewegen of verdwijnen (deksel, wortels, kei). */
  voorwerp(model: string, x: number, y: number, z: number, schaal = 1, draai = 0) {
    const sleutel = `los-${model}-${Math.random()}`; this.geos[sleutel] = this.geos[model]!; const p: Plaats = [x, y, z, schaal, draai, 1]; this.voegSoort(sleutel, [p]); this.cel = '';
    return { zet: (d: Partial<{ x: number; y: number; z: number; schaal: number; draai: number }>) => { if (d.x !== undefined) p[0] = d.x; if (d.y !== undefined) p[1] = d.y; if (d.z !== undefined) p[2] = d.z; if (d.schaal !== undefined) p[3] = d.schaal; if (d.draai !== undefined) p[4] = d.draai; /* alleen dit ene ding bijwerken: de kei ademt elke frame */ const s = this.soorten[sleutel]!, a = s.geo.getAttribute('plaats') as InstancedBufferAttribute, e = s.geo.getAttribute('extra') as InstancedBufferAttribute; a.setXYZW(0, p[0], p[1], p[2], p[3]); e.setXYZ(0, p[4], p[5], s.gloei); a.needsUpdate = e.needsUpdate = true; }, toon: (aan: boolean) => { if (aan === !this.verborgen.has(sleutel)) return; if (aan) this.verborgen.delete(sleutel); else this.verborgen.add(sleutel); this.cel = ''; this.oud = true; } };
  }
  /** Schildert de bodem en legt de schaduwkaart aan voor dit profiel. Kost eenmalig een paar milliseconden. */
  bereid(r: WebGLRenderer, p: Profiel) {
    const { bx, by } = this.info;
    if (this.p?.grond !== p.grond) {
      this.grondDoel?.dispose(); const t = (this.grondDoel = new WebGLRenderTarget(bx * p.grond, by * p.grond, { depthBuffer: false, magFilter: NearestFilter, minFilter: LinearMipmapLinearFilter, generateMipmaps: true })); t.texture.colorSpace = SRGBColorSpace;
      const m = maakMat({ vertexShader: vlakVs, fragmentShader: schilderFs, depthTest: false, uniforms: { stof: { value: this.stof }, splat: { value: this.splat } } }), g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); const v = new Mesh(g, m); v.frustumCulled = false; this.tussen.add(v); r.setRenderTarget(t); r.render(this.tussen, this.platCam); r.setRenderTarget(null); this.tussen.remove(v); m.dispose(); g.dispose(); this.kaart.value = t.texture;
    }
    if (this.p?.schaduw !== p.schaduw) {
      this.zonDoel?.dispose(); this.zonDoel = null; U.schaduw.value = U.waaikaart.value = null;
      if (p.schaduw) { const w = bx * p.schaduw, h = by * p.schaduw, d = new DepthTexture(w, h, UnsignedShortType); d.compareFunction = LessEqualCompare; d.magFilter = d.minFilter = LinearFilter; const t = (this.zonDoel = new WebGLRenderTarget(w, h, { format: RedFormat, depthTexture: d, magFilter: LinearFilter, minFilter: LinearFilter })); U.schaduw.value = d; U.waaikaart.value = t.texture; }
      this.oud = true;
    }
    this.p = p; this.cel = ''; this.schaduwen(r);
  }
  /** Tekent alle bomen en stenen een keer vanuit de zon. Daarna kost echte schaduw per beeld alleen nog opzoeken. */
  private schaduwen(r: WebGLRenderer) {
    this.oud = false; if (!this.zonDoel) return; this.vul(0, 0, true, true); const o = this.planten.parent!; this.tussen.add(this.planten); this.tussen.overrideMaterial = this.zonMat; const s = U.schaduw.value, k = U.waaikaart.value; U.schaduw.value = U.waaikaart.value = null; r.setRenderTarget(this.zonDoel); r.clear(); r.render(this.tussen, this.platCam); r.setRenderTarget(null); U.schaduw.value = s; U.waaikaart.value = k; this.tussen.overrideMaterial = null; o.add(this.planten); this.cel = '';
  }
  /** Zet alleen de planten rond de camera in de buffers; gebeurt elke 2 m of als er iets verandert. */
  werkBij(r: WebGLRenderer, x: number, z: number, ver: boolean) {
    if (this.oud) this.schaduwen(r); const c = `${Math.round(x / 2)},${Math.round(z / 2)},${ver}`; if (c !== this.cel) { this.cel = c; this.vul(x, z, ver, false); }
  }
  private vul(x: number, z: number, ver: boolean, alles: boolean) {
    const voor = ver ? 11 : 9, achter = ver ? 36 : 25, bx = ver ? 15 : 10.5, deel = this.p?.gras ?? 1;
    for (const [naam, s] of Object.entries(this.soorten)) {
      let n = 0; const a = s.geo.getAttribute('plaats') as InstancedBufferAttribute, e = s.geo.getAttribute('extra') as InstancedBufferAttribute, R = s.ruim;
      if (!this.verborgen.has(naam) && !(alles && s.gras)) for (let i = 0; i < s.alle.length; i++) {
        const p = s.alle[i]!; let k = p[3]; if (!alles) { const dz = p[2] - z; if (Math.abs(p[0] - x) > bx + R + (dz < 0 ? -dz * 0.24 : 0) || dz > voor + R * 0.4 || -dz > achter + R) continue; if (s.gras) { const f = ((i * 7919) % 101) / 101, ver2 = -dz > 13 ? 0.5 : 1; if (f > deel * ver2) continue; if (ver2 < 1) k *= 1.25; } }
        a.setXYZW(n, p[0], p[1], p[2], k); e.setXYZ(n, p[4], p[5], s.gloei); n++;
      }
      s.geo.instanceCount = n; s.mesh.visible = n > 0; a.clearUpdateRanges(); a.addUpdateRange(0, n * 4); e.clearUpdateRanges(); e.addUpdateRange(0, n * 3); a.needsUpdate = e.needsUpdate = true;
    }
  }
}
