/** Laadt het gebied dat Blender maakt (blender/fluisterbos/wereld.py) en tekent het met een klein aantal tekenopdrachten. */
import { BufferAttribute, BufferGeometry, DoubleSide, Group, ImageBitmapLoader, InstancedBufferAttribute, InstancedBufferGeometry, LinearFilter, Mesh, NearestFilter, NoColorSpace, PlaneGeometry, ShaderMaterial, SRGBColorSpace, Texture, TextureLoader, type IUniform } from 'three';
import { Veld, type VeldInfo } from '../logica/veld.ts';
import { GLSL, U, gedeeld } from './gedeeld.ts';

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

const plantVs = /* glsl */ `
attribute vec4 plaats; attribute vec3 extra; attribute vec4 kl; varying vec2 vUv; varying vec3 vK, vW; varying float vD;
${GLSL}
void main(){
  vec3 p = position*.001*plaats.w; float c = cos(extra.x), s = sin(extra.x); p.xz = vec2(p.x*c+p.z*s, -p.x*s+p.z*c); vec3 n = normalize(vec3(normal.x*c+normal.z*s, normal.y, -normal.x*s+normal.z*c));
  float w = kl.a*wind; vec2 b = plaats.xz; float vlaag = .55+.45*sin(b.x*.22+b.y*.17-tijd*.8);
  p.x += w*(.16*sin(tijd*1.7+b.x*.8+b.y*.6)+.10*vlaag+.05*sin(tijd*4.1+position.x*.004+b.x))*plaats.w; p.y += w*.05*sin(tijd*2.3+position.x*.003+b.y)*plaats.w;
  if(kl.a>0. && p.y<1.3){ vec2 d = b-speler.xz; float a = length(d); p.xz += d/max(a,.1)*(1.-smoothstep(.15,.95,a))*.5*kl.a*2.; p.y *= 1.-.45*kl.a*2.*(1.-smoothstep(.1,.7,a)); }
  float l = texture2D(licht, veldUv(b)).r; l = mix(l, 1., smoothstep(1.2, 4.2, p.y)*.85)*wolk(b); float nl = clamp(dot(n, normalize(vec3(-.5,.8,.45)))*.6+.45, 0., 1.);
  vK = kl.rgb*2.*extra.y*zon(l*(.35+.65*nl)); vK = mix(vK, kl.rgb*2.*(1.1+.35*sin(tijd*1.6+b.x*3.)+nacht*.8), extra.z);
  p += plaats.xyz; vW = p; vUv = uv; vec4 mv = viewMatrix*vec4(p, 1.); vD = -mv.z; gl_Position = projectionMatrix*mv;
}`;
const plantFs = /* glsl */ `
uniform sampler2D kaart; varying vec2 vUv; varying vec3 vK, vW; varying float vD;
${GLSL}
void main(){
  vec4 t = texture2D(kaart, vUv); if(t.a<.5) discard;
  /* bomen tussen camera en speler lossen op, zodat je jezelf altijd ziet */
  float d = dith(gl_FragCoord.xy); vec3 naar = cameraPosition-speler; float len = length(naar); vec3 r = naar/len; vec3 q = vW-speler-vec3(0.,.7,0.); float langs = dot(q, r); float af = length(q-r*langs);
  float weg = smoothstep(.7, 1.6, langs)*(1.-smoothstep(1.5, 2.7, af))*smoothstep(.75, 1.2, vW.y-speler.y+.35); if(weg*(1.-gevecht)>d) discard;
  if(gevecht>.01){ float v = 1.-smoothstep(vlak-1.2, vlak-.2, vD); if(v*gevecht>d) discard; }
  if(vD<2.6 && smoothstep(2.6, 1.2, vD)>d) discard;
  gl_FragColor = vec4(metMist(t.rgb*vK, vD, vW.y), 1.);
  #include <colorspace_fragment>
}`;
const grondVs = /* glsl */ `varying vec2 vUv; varying vec3 vW; varying float vD; void main(){ vUv = uv; vW = position; vec4 mv = viewMatrix*vec4(position,1.); vD = -mv.z; gl_Position = projectionMatrix*mv; }`;
const grondFs = /* glsl */ `
uniform sampler2D kaart; uniform vec3 glim[3]; varying vec2 vUv; varying vec3 vW; varying float vD;
${GLSL}
void main(){
  vec4 l = texture2D(licht, vUv); float s = l.r*wolk(vW.xz); vec3 k = texture2D(kaart, vUv).rgb*zon(s);
  float nat = 1.-smoothstep(-.3,.35,(l.g-.5)*4.); k *= 1.-.35*nat;
  for(int i=0;i<3;i++){ float a = length(vW.xz-glim[i].xy); k += texture2D(kaart, vUv).rgb*vec3(.15,.95,.8)*glim[i].z*(1.-smoothstep(0.,2.6,a))*(.8+.2*sin(tijd*1.6+glim[i].x*3.)); }
  gl_FragColor = vec4(metMist(k, vD, vW.y), 1.);
  #include <colorspace_fragment>
}`;
const waterFs = /* glsl */ `
varying vec2 vUv; varying vec3 vW; varying float vD; uniform vec2 val;
${GLSL}
float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
void main(){
  vec2 p = floor(vW.xz*16.)/16.; float pi = p.x; vec4 l = texture2D(licht, veldUv(p)); float d = (l.g-.5)*4.; if(d>.42) discard;
  vec2 st = pi>9.5 ? vec2(-.12,.42) : vec2(-.55,.03); float a = n(p*vec2(1.6,3.1)-st*tijd*1.4), b = n(p*vec2(3.3,5.7)-st*tijd*2.1+7.); float rim = a*.62+b*.38;
  float diep = smoothstep(.3,-1.1,d); vec3 k = mix(vec3(.10,.42,.40), vec3(.015,.13,.20), diep); k = mix(k, vec3(.10,.46,.50), step(.56,rim)*.55); k = mix(k, vec3(.42,.82,.78), step(.70,rim)*.6);
  float s = l.r*wolk(p); k *= zon(clamp(s+.12,0.,1.))*1.05;
  float gl = step(.965, h(floor(p*8.)+floor(tijd*2.5)))*step(.35,s)*step(.5,rim); k += vec3(1.,.93,.62)*gl*(1.-nacht*.5);
  float sch = smoothstep(.42,.0,abs(d-.12+.10*sin(tijd*1.3+p.x*2.+p.y)))*step(.42,b+.12); k = mix(k, vec3(.72,.93,.86)*zon(max(s,.35)), sch*.62);
  float v = length((p-val)*vec2(.8,1.)); float r = sin(v*7.-tijd*7.); k = mix(k, vec3(.85,.98,.95)*zon(.8), (1.-smoothstep(.5,2.6,v))*(.35+.5*step(.2,r+b-.4)));
  gl_FragColor = vec4(metMist(k, vD, 0.), 1.);
  #include <colorspace_fragment>
}`;
const valFs = /* glsl */ `
varying vec2 vUv; varying vec3 vW; varying float vD;
${GLSL}
float h(float p){ return fract(sin(p*127.1)*43758.5453); }
void main(){
  float x = floor(vUv.x*38.), y = floor(vUv.y*56.)/56.; float r = h(x), sn = 1.1+r*.9; float s = fract(y*1.3+tijd*sn+r*7.); float rand = min(vUv.x, 1.-vUv.x)*2.;
  if(rand < .10+.10*h(x+floor(y*7.+tijd*3.))) discard;
  vec3 k = mix(vec3(.16,.55,.60), vec3(.50,.86,.86), step(.45,s)); k = mix(k, vec3(.93,1.,.98), step(.78,s)); k = mix(k, vec3(.9,1.,.97), smoothstep(.16,.0,vUv.y)*.8+smoothstep(.93,1.,vUv.y)*.5);
  gl_FragColor = vec4(metMist(k*zon(.72)*.92, vD, vW.y), 1.);
  #include <colorspace_fragment>
}`;

interface Soort { geo: InstancedBufferGeometry; mesh: Mesh; alle: Plaats[]; gloei: number }
export class Wereld {
  readonly groep = new Group(); readonly info: WereldInfo; readonly veld: Veld; readonly atlas: Texture; readonly plantMat: ShaderMaterial;
  private soorten: Record<string, Soort> = {}; private cel = ''; private verborgen = new Set<string>(); private readonly geos: Record<string, BufferGeometry> = {};
  readonly glim: { value: import('three').Vector3[] };
  private constructor(info: WereldInfo, veld: Veld, modellen: ArrayBuffer, grond: Texture, atlas: Texture, licht: Texture, glim: { value: import('three').Vector3[] }) {
    this.info = info; this.veld = veld; this.atlas = atlas; this.glim = glim;
    U.licht.value = licht; U.veld.value.set(info.x0, info.y0, info.bx, info.by);
    this.plantMat = new ShaderMaterial({ vertexShader: plantVs, fragmentShader: plantFs, uniforms: { ...gedeeld(), kaart: { value: atlas } }, side: DoubleSide });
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
    const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(P, 3)); g.setAttribute('uv', new BufferAttribute(V, 2)); g.setIndex(new BufferAttribute(I, 1));
    const gm = new Mesh(g, new ShaderMaterial({ vertexShader: grondVs, fragmentShader: grondFs, uniforms: { ...gedeeld(), kaart: { value: grond }, glim } })); gm.frustumCulled = false; gm.renderOrder = 1; this.groep.add(gm);
    // water en waterval
    const w = new PlaneGeometry(bx, 22); w.rotateX(-Math.PI / 2); w.translate(x0 + bx / 2, -0.27, -31.5);
    const wm = new Mesh(w, new ShaderMaterial({ vertexShader: grondVs, fragmentShader: waterFs, uniforms: { ...gedeeld(), val: { value: { x: info.waterval[0], y: info.waterval[1] + 0.5 } } as IUniform } })); wm.renderOrder = 2; this.groep.add(wm);
    const v = new PlaneGeometry(2.7, 1, 1, 12), vp = v.getAttribute('position'), [wx, wz] = info.waterval;
    for (let i = 0; i < vp.count; i++) { const t = vp.getY(i) + 0.5; vp.setXYZ(i, wx + vp.getX(i) * (1 + (1 - t) * 0.16), t > 0.85 ? 2.82 + (t - 0.85) * 1.4 : -0.35 + (t / 0.85) * 3.17, t > 0.85 ? wz - 0.05 - (t - 0.85) * 9 : wz + 0.32 - t * t * 0.42); }
    this.groep.add(new Mesh(v, new ShaderMaterial({ vertexShader: grondVs, fragmentShader: valFs, uniforms: gedeeld(), side: DoubleSide })));
  }
  static async laad(basis: string, glim: { value: import('three').Vector3[] }) {
    const [info, veld, mod, grond, atlas, licht] = await Promise.all([haal(basis + 'wereld.json').then((r) => r.json() as Promise<WereldInfo>), haal(basis + 'veld.bin').then((r) => r.arrayBuffer()), haal(basis + 'modellen.bin').then((r) => r.arrayBuffer()), beeld(basis + 'grond.png'), beeld(basis + 'atlas.png'), beeld(basis + 'licht.png', false, false)]);
    return new Wereld(info, new Veld(info, veld), mod, grond, atlas, licht, glim);
  }
  private voegSoort(naam: string, alle: Plaats[]) {
    const g = new InstancedBufferGeometry(), b = this.geos[naam]!;
    for (const a of ['position', 'uv', 'kl', 'normal']) g.setAttribute(a, b.getAttribute(a)); g.setIndex(b.index);
    g.setAttribute('plaats', new InstancedBufferAttribute(new Float32Array(alle.length * 4), 4)); g.setAttribute('extra', new InstancedBufferAttribute(new Float32Array(alle.length * 3), 3)); g.instanceCount = 0;
    const m = new Mesh(g, this.plantMat); m.frustumCulled = false; this.groep.add(m); this.soorten[naam] = { geo: g, mesh: m, alle, gloei: naam.startsWith('glim') ? 1 : 0 };
  }
  /** Los voorwerp dat kan bewegen of verdwijnen (deksel, wortels, kei). */
  voorwerp(model: string, x: number, y: number, z: number, schaal = 1, draai = 0) {
    const sleutel = `los-${model}-${Math.random()}`; this.geos[sleutel] = this.geos[model]!; const p: Plaats = [x, y, z, schaal, draai, 1]; this.voegSoort(sleutel, [p]); this.cel = '';
    return { zet: (d: Partial<{ x: number; y: number; z: number; schaal: number; draai: number }>) => { if (d.x !== undefined) p[0] = d.x; if (d.y !== undefined) p[1] = d.y; if (d.z !== undefined) p[2] = d.z; if (d.schaal !== undefined) p[3] = d.schaal; if (d.draai !== undefined) p[4] = d.draai; this.cel = ''; }, toon: (aan: boolean) => { if (aan) this.verborgen.delete(sleutel); else this.verborgen.add(sleutel); this.cel = ''; } };
  }
  /** Zet alleen de planten rond de camera in de buffers; gebeurt elke 2 m of als er iets verandert. */
  werkBij(x: number, z: number, ver: boolean) {
    const c = `${Math.round(x / 2)},${Math.round(z / 2)},${ver}`; if (c === this.cel) return; this.cel = c;
    const voor = ver ? 11 : 9, achter = ver ? 36 : 21, bx = ver ? 15 : 10.5;
    for (const [naam, s] of Object.entries(this.soorten)) {
      let n = 0; const a = s.geo.getAttribute('plaats') as InstancedBufferAttribute, e = s.geo.getAttribute('extra') as InstancedBufferAttribute, gras = /^g\d$/.test(naam), R = naam === 'fluisterboom' ? 8 : 0;
      if (!this.verborgen.has(naam)) for (const p of s.alle) {
        const dz = p[2] - z; if (Math.abs(p[0] - x) > bx + R + (dz < 0 ? -dz * 0.22 : 0) || dz > voor || -dz > (gras && ver ? 20 : achter + R)) continue;
        a.setXYZW(n, p[0], p[1], p[2], p[3]); e.setXYZ(n, p[4], p[5], s.gloei); n++;
      }
      s.geo.instanceCount = n; s.mesh.visible = n > 0; a.clearUpdateRanges(); a.addUpdateRange(0, n * 4); e.clearUpdateRanges(); e.addUpdateRange(0, n * 3); a.needsUpdate = e.needsUpdate = true;
    }
  }
}
