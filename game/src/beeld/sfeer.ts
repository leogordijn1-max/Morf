/** Lucht en leven: stemming per plek, zwevend stof in de zon, vuurvliegjes, blaadjes, vlinders, lichtstralen en mist. */
import { AdditiveBlending, BufferAttribute, BufferGeometry, Color, DynamicDrawUsage, Group, InstancedBufferAttribute, InstancedBufferGeometry, Mesh, PlaneGeometry, Points, ShaderMaterial, Vector3, type Texture } from 'three';
import { BOS, PLEK, type Stemming } from '../data/plekken.ts';
import { GLSL, MIST_NACHT, U, maakMat } from './gedeeld.ts';
import type { Nabewerking } from './nabewerking.ts';
import type { Profiel } from './kwaliteit.ts';
import type { Wereld } from './wereld.ts';

/* soort 0 = vuurvliegje, 1 = blaadje, 2 = stof, pollen of sporen; stof licht alleen op waar echt zon valt */
const vliegVs = /* glsl */ `
attribute vec4 zaad; uniform float schaal, soort, sterkte, stijg; uniform vec3 mid, tint; varying float vA, vR; varying vec3 vK;
${GLSL}
void main(){
  vec3 p; float t = tijd*(.25+zaad.w*.3)+zaad.w*40., maat; vR = zaad.w; float vl = vlaag(mid.xz);
  if(soort<.5){ p = vec3(zaad.x*24.+sin(t*1.3+zaad.y*6.)*1.4, .35+zaad.y*1.9+sin(t*2.1)*.35, zaad.z*30.+cos(t+zaad.x*6.)*1.4); vA = pow(max(0., sin(t*2.6+zaad.x*20.)), 2.)*(.8+.2*nacht)*step(zaad.w*.98, max(sterkte, nacht*.9)); vK = mix(vec3(1.,.83,.35), vec3(.75,.7,1.), step(.75,zaad.y)*nacht); maat = .30; }
  else if(soort<1.5){ float v = fract(zaad.y-tijd*(.035+zaad.w*.03)); p = vec3(zaad.x*24.+sin(t*3.)*.8+(1.-v)*3.5+vl*1.2, v*7.5, zaad.z*30.+cos(t*2.)*.6); vA = smoothstep(0.,.06,v)*smoothstep(1.,.85,v)*.95*step(zaad.w*.98,sterkte); vK = mix(vec3(.55,.70,.20), vec3(.96,.70,.20), step(.45,zaad.w)); maat = .12; }
  else { float v = fract(zaad.y+tijd*.03*stijg*(.5+zaad.w)); p = vec3(zaad.x*24.+sin(t*.9+zaad.y*9.)*.7+tijd*.10, .1+v*4.2+sin(t*1.4)*.25, zaad.z*30.+cos(t*.8)*.6); vA = step(zaad.w*.98,sterkte)*smoothstep(0.,.08,v)*smoothstep(1.,.8,v)*(.55+.45*sin(t*3.+zaad.x*30.)); vK = tint; maat = .055+.04*step(.8,zaad.w); }
  p.x = mod(p.x-mid.x+12., 24.)-12.+mid.x; p.z = mod(p.z-mid.z+18., 30.)-18.+mid.z;
  if(soort>.5 && soort<1.5) vK *= belicht(zonOp(p), 1., .9); if(soort>1.5) vA *= mix(mix(.10,.55,stijg), 1., zonOp(p))*(1.-nacht*.5)*(1.-gevecht);
  vec4 mv = viewMatrix*vec4(p, 1.); float d = -mv.z; vA *= smoothstep(2.,4.,d); gl_Position = projectionMatrix*mv; gl_PointSize = clamp(maat*schaal/d, 2., 60.);
}`;
const vliegFs = /* glsl */ `uniform float soort, tijd; varying float vA, vR; varying vec3 vK; void main(){ if(vA<.02) discard; vec2 q = gl_PointCoord-.5;
  if(soort>.5 && soort<1.5){ float h = tijd*(1.+vR)+vR*30.; q = mat2(cos(h),-sin(h),sin(h),cos(h))*q; q = floor(q*7.)/7.+.07; float kant = abs(cos(tijd*2.2+vR*20.))*.7+.3; if(abs(q.x)*1.6+abs(q.y)*(2.2/kant)>.62) discard; gl_FragColor = vec4(vK*(q.y>0.?.82:1.12), vA); }
  else { q = floor(gl_PointCoord*9.)/9.+.055-.5; float d = length(q)*2.; float a = soort<.5 ? (1.-smoothstep(.0,1.,d))*.45+step(d,.26) : step(d,.75)*(1.-.5*d); gl_FragColor = vec4(vK*a*vA*(soort<.5?1.6:.85), 1.); }
  #include <colorspace_fragment>
}`;
const straalVs = /* glsl */ `attribute vec4 plaats; varying vec2 vUv; varying float vF; uniform float sterkte;
${GLSL}
void main(){ vUv = uv; vec3 p = vec3(position.x*plaats.w, 0., 0.)+vec3(-.62,1.,.5)*uv.y*7.5+plaats.xyz; vec4 mv = viewMatrix*vec4(p,1.); float d = length(plaats.xz-kijkpunt.xz); vF = sterkte*(.6+.4*sin(tijd*.45+plaats.x*1.7+plaats.z))*wolk(plaats.xz)*smoothstep(.1,.9,zonOp(plaats.xyz+vec3(0.,.3,0.)))*(1.-smoothstep(9.,16.,d))*(1.-nacht)*(1.-gevecht*.5)*(.2+.8*smoothstep(.8,3.2,length(plaats.xz-speler.xz))); gl_Position = projectionMatrix*mv; }`;
const straalFs = /* glsl */ `varying vec2 vUv; varying float vF; uniform float tijd; uniform vec3 zonkleur; void main(){ float x = abs(vUv.x-.5)*2.; float s = (1.-smoothstep(.2,1.,x))*(.65+.35*sin(vUv.x*19.+tijd*.35)*sin(vUv.x*7.-tijd*.2)); float a = s*smoothstep(0.,.14,vUv.y)*(1.-smoothstep(.40,1.,vUv.y))*vF*.20; gl_FragColor = vec4(zonkleur*.72*a, 1.);
  #include <colorspace_fragment>
}`;
const mistVs = /* glsl */ `attribute vec4 plaats; varying vec2 vUv; varying float vS, vA;
${GLSL}
void main(){ vUv = uv; vS = plaats.w; vec3 p = vec3(position.x*plaats.w*2.3+sin(tijd*.11+plaats.x)*1.4, position.y*1.7+.5, 0.)+plaats.xyz; vec4 mv = viewMatrix*vec4(p,1.); vA = (1.-smoothstep(11.,18.,length(plaats.xz-kijkpunt.xz)))*(.25+laagmist)*smoothstep(1.,4.,length(plaats.xz-speler.xz))*(1.-gevecht*.6); gl_Position = projectionMatrix*mv; }`;
const mistFs = /* glsl */ `varying vec2 vUv; varying float vS, vA;
${GLSL}
void main(){ vec2 q = (vUv-.5)*2.; float n = ruis(vUv*vec2(5.,2.6)+vec2(tijd*.16+vS*9.,vS*3.)); n = n*.65+.35*ruis(vUv*vec2(11.,5.)-vec2(tijd*.2,vS)); float a = (1.-smoothstep(.1,1.,length(q)))*smoothstep(.28,.75,n)*.22*vA*(1.+nacht); gl_FragColor = vec4(mix(mix(mist,vec3(.80,.95,.90),.55), vec3(.42,.34,.75), nacht), a);
  #include <colorspace_fragment>
}`;
const achterVs = /* glsl */ `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`;
const achterFs = /* glsl */ `uniform sampler2D kaart; varying vec2 vUv;
${GLSL}
void main(){ vec2 u = vec2(vUv.x*.8+.12, mix(.31, .985, vUv.y)); vec3 k = texture2D(kaart, u).rgb; k = mix(k, mist, .30+.35*(1.-smoothstep(0.,.35,vUv.y))); k = mix(k, k*vec3(.35,.28,.75), nacht); gl_FragColor = vec4(k, 1.); if(dith(gl_FragCoord.xy)>gevecht*1.05) discard;
  #include <colorspace_fragment>
}`;
const vlinderVs = /* glsl */ `attribute vec4 plaats; attribute vec4 kleur; varying vec2 vUv; varying vec3 vK;
${GLSL}
void main(){ vUv = uv; float s = sign(position.x), h = plaats.w, f = sin(tijd*(15.+kleur.a*4.)+kleur.a*40.)*.95; vec2 q = vec2(abs(position.x)*cos(f), position.y); vec3 p = vec3(s*q.x, abs(position.x)*sin(f)+.02, -q.y)*.40; p = vec3(p.x*cos(h)-p.z*sin(h), p.y, p.x*sin(h)+p.z*cos(h))+plaats.xyz; vK = kleur.rgb*(.45+.40*zonOp(p)); gl_Position = projectionMatrix*viewMatrix*vec4(p,1.); }`;
const vlinderFs = /* glsl */ `varying vec2 vUv; varying vec3 vK; void main(){ vec2 q = floor(vec2(abs(vUv.x-.5)*2., vUv.y)*vec2(6.,10.))/vec2(6.,10.)+vec2(.08,.05); float boven = length((q-vec2(.52,.68))*vec2(1.,1.35)), onder = length((q-vec2(.38,.28))*vec2(1.25,1.3)); float d = min(boven-.42, onder-.30); if(d>0. && q.x>.12) discard; if(q.x<.12 && abs(q.y-.5)>.32) discard; vec3 k = q.x<.12 ? vec3(.06,.05,.08) : mix(vK, vec3(.07,.06,.10), step(-.10,d)); k = mix(k, vK*1.35+.04, step(length(q-vec2(.55,.7)),.13)); gl_FragColor = vec4(k,1.);
  #include <colorspace_fragment>
}`;

function verspreid(vorm: BufferGeometry, plekken: number[][]) { const g = new InstancedBufferGeometry(); g.index = vorm.index; for (const a of ['position', 'uv']) g.setAttribute(a, vorm.getAttribute(a)); g.setAttribute('plaats', new InstancedBufferAttribute(new Float32Array(plekken.flat()), 4)); g.instanceCount = plekken.length; return g; }
const KL = ['zon', 'schaduw', 'mist', 'licht', 'donker', 'stofkleur'] as const, GT = ['zonKracht', 'verzadiging', 'contrast', 'vignet', 'straal', 'laagmist', 'stof', 'vlieg', 'blad', 'vlinder', 'stijg', 'zoom', 'kantel'] as const;
type Nu = Record<(typeof KL)[number], Color> & Record<(typeof GT)[number], number>;
const zetOm = (s: Stemming): Nu => Object.fromEntries([...KL.map((k) => [k, new Color(s[k])]), ...GT.map((k) => [k, s[k]])]) as Nu;
const VLINDERS = 9;
interface Vlinder { x: number; y: number; z: number; vx: number; vy: number; vz: number; tx: number; ty: number; tz: number; h: number; rust: number }
export class Sfeer {
  readonly groep = new Group(); readonly nu: Nu = zetOm(BOS); private readonly gewicht: { x: number; z: number; r: number; s: Nu; voor: number }[] = []; private readonly basis = zetOm(BOS); private readonly doelK = new Color(); private eerst = true;
  private readonly schaal = { value: 900 }; private readonly mid = { value: new Vector3() }; private readonly mist: Mesh; private readonly wolkjes: { p: Points; n: number; sterkte: { value: number } }[] = []; private readonly tint = { value: new Color() }; private readonly stijg = { value: 0 }; private readonly straalK = { value: 1 }; private readonly achter: Mesh; private readonly straalMesh: Mesh;
  private readonly vl: Vlinder[] = []; private readonly vlMesh: Mesh; private readonly bloemen: number[][]; private p: Profiel | null = null; private readonly w: Wereld;
  constructor(w: Wereld, bg: Texture) {
    this.w = w; const P = w.info.plekken; for (const [n, q] of Object.entries(PLEK)) { const p = q.op ?? P[n]; if (p) this.gewicht.push({ x: p[0], z: p[1], r: p[2] * q.ruim, s: zetOm({ ...BOS, ...q }), voor: q.op ? 5 : 1 }); }
    const wolkje = (n: number, soort: number) => { const g = new BufferGeometry(), z = new Float32Array(n * 4).map(() => Math.random()), sterkte = { value: 0 }; g.setAttribute('position', new BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('zaad', new BufferAttribute(z, 4)); const p = new Points(g, maakMat({ vertexShader: vliegVs, fragmentShader: vliegFs, uniforms: { schaal: this.schaal, mid: this.mid, soort: { value: soort }, sterkte, tint: this.tint, stijg: this.stijg }, transparent: true, depthWrite: false, ...(soort === 1 ? {} : { blending: AdditiveBlending }) })); p.frustumCulled = false; p.renderOrder = 8; this.groep.add(p); this.wolkjes.push({ p, n, sterkte }); };
    wolkje(90, 0); wolkje(70, 1); wolkje(420, 2);
    const stralen: number[][] = [], h = (x: number, z: number) => w.veld.terrein(x, z);
    for (const [n, [x, z, r]] of Object.entries(P)) for (let i = 0; i < (r > 4 ? 6 : 3); i++) { const a = i * 2.4 + n.length, f = 0.35 + 0.18 * (i % 4), X = x + Math.cos(a) * r * f, Z = z + Math.sin(a) * r * f; stralen.push([X, h(X, Z) - 0.1, Z, 0.7 + (i % 3) * 0.45]); }
    const add = (g: InstancedBufferGeometry, v: string, f: string, extra: object, uniforms = {}) => { const m = new Mesh(g, maakMat({ vertexShader: v, fragmentShader: f, uniforms, transparent: true, depthWrite: false, ...extra })); m.frustumCulled = false; m.renderOrder = 7; this.groep.add(m); return m; };
    this.straalMesh = add(verspreid(new PlaneGeometry(1, 1), stralen), straalVs, straalFs, { blending: AdditiveBlending, side: 2 }, { sterkte: this.straalK });
    const mist: number[][] = []; for (const [x, z, s] of [[-12, -26, 3], [-7, -28, 3.4], [-1.5, -27, 2.6], [4.5, -27.5, 3], [9.5, -29, 2.8], [12.5, -35, 3.2], [14, -38.6, 3], [11, -39.4, 2.4], [-14, -21.5, 3], [6, -14, 2.6], [-5, -44, 3], [5, -44.5, 3], [-4, -53, 3], [4, -53, 3], [15, -27.4, 2.4], [-3.4, -10, 2.4], [9, -10, 3], [12.5, -7.5, 3], [8, -5, 2.6], [-12, -9.5, 2.6], [-9, -6.5, 2.4]] as const) mist.push([x, h(x, z), z, s]);
    this.mist = add(verspreid(new PlaneGeometry(1, 1), mist), mistVs, mistFs, {});
    this.achter = new Mesh(new PlaneGeometry(46, 21), maakMat({ vertexShader: achterVs, fragmentShader: achterFs, uniforms: { kaart: { value: bg } } })); this.achter.visible = false; this.groep.add(this.achter);
    this.bloemen = ['blP', 'blW', 'blG', 'blR', 'blB'].flatMap((n) => w.info.inst[n] ?? []); const g = verspreid(new PlaneGeometry(1, 1, 2, 1), Array.from({ length: VLINDERS }, () => [0, -9, 0, 0])), kl = ['#ffd23f', '#7fd8ff', '#ff9a5c', '#f4f0ff', '#c79bff']; (g.getAttribute('plaats') as InstancedBufferAttribute).setUsage(DynamicDrawUsage);
    g.setAttribute('kleur', new InstancedBufferAttribute(new Float32Array(Array.from({ length: VLINDERS }, (_, i) => { const c = new Color(kl[i % kl.length]); return [c.r, c.g, c.b, i / VLINDERS]; }).flat()), 4)); this.vlMesh = new Mesh(g, maakMat({ vertexShader: vlinderVs, fragmentShader: vlinderFs, side: 2 })); this.vlMesh.frustumCulled = false; this.groep.add(this.vlMesh);
    for (let i = 0; i < VLINDERS; i++) this.vl.push({ x: 0, y: -9, z: 0, vx: 0, vy: 0, vz: 0, tx: 0, ty: 1, tz: 0, h: 0, rust: Math.random() * 3 });
  }
  zetProfiel(p: Profiel) { this.p = p; this.mist.visible = p.niveau > 0; for (const w of this.wolkjes) w.p.geometry.setDrawRange(0, Math.round(w.n * p.deeltjes)); }
  /** Mengt de stemming van de plekken in de buurt en laat hem rustig overlopen. */
  private meng(x: number, z: number, dt: number) {
    let som = 0; const g = this.gewicht.map((q) => { const d = Math.hypot(q.x - x, q.z - z) / q.r, k = Math.max(0, Math.min(1, (1.15 - d) / 0.6)) * q.voor; som += k; return k; }), rest = Math.max(0, 1 - som), tot = som + rest, e = this.eerst ? 1 : 1 - Math.exp(-dt * 1.3), N = this.nu; this.eerst = false;
    for (const k of KL) { const c = this.doelK.copy(this.basis[k]).multiplyScalar(rest / tot); this.gewicht.forEach((q, i) => { if (g[i]) { const s = q.s[k], f = g[i]! / tot; c.r += s.r * f; c.g += s.g * f; c.b += s.b * f; } }); N[k].lerp(c, e); }
    for (const k of GT) { let v = (this.basis[k] * rest) / tot; this.gewicht.forEach((q, i) => { v += (q.s[k] * g[i]!) / tot; }); N[k] += (v - N[k]) * e; }
  }
  /** Meteen de juiste stemming, zonder overgang (na een sprong). */ spring() { this.eerst = true; }
  werkBij(dt: number, kijk: Vector3, pixels: number, fov: number, na: Nabewerking | null) {
    this.schaal.value = pixels / (2 * Math.tan((fov * Math.PI) / 360)); this.mid.value.copy(kijk); this.meng(kijk.x, kijk.z, dt); const N = this.nu, nacht = U.nacht.value, gv = U.gevecht.value;
    U.zonkleur.value.copy(N.zon).multiplyScalar(N.zonKracht); U.schaduwkleur.value.copy(N.schaduw); U.mist.value.copy(N.mist).lerp(MIST_NACHT, nacht); U.laagmist.value = Math.min(1, N.laagmist + nacht * 0.4); this.tint.value.copy(N.stofkleur); this.stijg.value = N.stijg; this.straalK.value = N.straal * (na ? 0.8 : 1.7); this.wolkjes[0]!.sterkte.value = N.vlieg; this.wolkjes[1]!.sterkte.value = N.blad * (1 - gv); this.wolkjes[2]!.sterkte.value = N.stof;
    if (na) { const u = na.u; u.lichttint.value.copy(N.licht).lerp(this.doelK.set('#e8e0ff'), nacht); u.schaduwtint.value.copy(N.donker).lerp(this.doelK.set('#c8c4ff'), nacht); u.straalkleur.value.copy(U.zonkleur.value).multiplyScalar(0.105 * (1 - nacht)).add(this.doelK.setRGB(0.05 * nacht, 0.04 * nacht, 0.12 * nacht)); u.verzadiging.value = N.verzadiging; u.contrast.value = N.contrast * (1 - gv * 0.5); u.vignet.value = N.vignet * (1 - gv * 0.6); u.straal.value = N.straal * (1 - gv * 0.75); }
    this.achter.visible = gv > 0.01; if (this.achter.visible) this.achter.position.set(kijk.x, kijk.y + 7.2, kijk.z - 27); this.vlinders(dt, kijk, gv, nacht);
  }
  private vlinders(dt: number, kijk: Vector3, gv: number, nacht: number) {
    const aan = Math.round(VLINDERS * this.nu.vlinder * (nacht > 0.4 || gv > 0.3 ? 0 : 1) * (this.p?.niveau ? 1 : 0.5)), a = (this.vlMesh.geometry as InstancedBufferGeometry).getAttribute('plaats') as InstancedBufferAttribute; let zicht = 0; const S = U.speler.value;
    this.vl.forEach((v, i) => {
      const ver = Math.hypot(v.x - kijk.x, v.z - kijk.z); if (v.y < -5 || ver > 13) { if (i >= aan) { v.y = -9; a.setXYZW(i, 0, -9, 0, 0); return; } const dicht = this.bloemen.filter((b) => { const d = Math.hypot(b[0]! - kijk.x, b[2]! - kijk.z); return d > 2.5 && d < 11; }); if (!dicht.length) { a.setXYZW(i, 0, -9, 0, 0); return; } const b = dicht[Math.floor(Math.random() * dicht.length)]!; v.x = v.tx = b[0]!; v.z = v.tz = b[2]!; v.y = b[1]! + 0.6; v.ty = b[1]! + 0.55; }
      zicht++; const dx = v.x - S.x, dz = v.z - S.z, d = Math.hypot(dx, dz) || 1; // schrikt op van de speler en fladdert met een boog weg
      if (d < 1.7) { const k = (1.7 - d) * 26 * dt; v.vx += (dx / d) * k; v.vz += (dz / d) * k; v.vy += k * 0.7; v.rust = 0; v.tx = v.x + (dx / d) * 3; v.tz = v.z + (dz / d) * 3; v.ty = v.y + 0.8; }
      if ((v.rust -= dt) < 0 && Math.hypot(v.tx - v.x, v.tz - v.z) < 0.35) { if (i >= aan) v.ty = v.y + 6; const dicht = this.bloemen.filter((b) => Math.hypot(b[0]! - v.x, b[2]! - v.z) < 4.5 && Math.hypot(b[0]! - S.x, b[2]! - S.z) > 2); const b = dicht[Math.floor(Math.random() * dicht.length)]; if (b) { v.tx = b[0]!; v.tz = b[2]!; v.ty = b[1]! + 0.5; } v.rust = 0.6 + Math.random() * 2.4; }
      const t = U.tijd.value + i * 7; v.vx += ((v.tx - v.x) * 1.5 + Math.sin(t * 2.7) * 1.7 - v.vx * 1.8) * dt; v.vz += ((v.tz - v.z) * 1.5 + Math.cos(t * 2.1) * 1.7 - v.vz * 1.8) * dt; v.vy += ((v.ty - v.y) * 3 + Math.sin(t * 5.3) * 2.4 - v.vy * 2.2) * dt; v.x += v.vx * dt; v.y = Math.max(this.w.veld.terrein(v.x, v.z) + 0.2, v.y + v.vy * dt); v.z += v.vz * dt; v.h += (Math.atan2(Math.sin(Math.atan2(v.vx, -v.vz) - v.h), Math.cos(Math.atan2(v.vx, -v.vz) - v.h))) * Math.min(1, dt * 5); a.setXYZW(i, v.x, v.y, v.z, v.h);
    }); a.needsUpdate = true; this.vlMesh.visible = zicht > 0; void this.straalMesh;
  }
}

/** Een zwevend lichtje (opdracht). */
export class Lichtje {
  readonly mesh: Points; readonly plek = new Vector3(); private readonly a = { value: 1 }; private readonly schaal = { value: 900 };
  constructor(kleur = '#8ff5d2') {
    const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(new Float32Array(3), 3));
    this.mesh = new Points(g, new ShaderMaterial({ transparent: true, depthWrite: false, blending: AdditiveBlending, uniforms: { tijd: U.tijd, a: this.a, schaal: this.schaal, k: { value: new Color(kleur) } },
      vertexShader: `uniform float schaal; void main(){ vec4 mv = modelViewMatrix*vec4(0.,0.,0.,1.); gl_Position = projectionMatrix*mv; gl_PointSize = min(200., 1.9*schaal/-mv.z); }`,
      fragmentShader: `uniform float a, tijd; uniform vec3 k; void main(){ vec2 q = (floor(gl_PointCoord*40.)+.5)/40.-.5; float d = length(q)*2.; float h = atan(q.y,q.x); float s = pow(max(0.,1.-d),2.4)*(.8+.2*sin(tijd*3.)); s += (1.-smoothstep(.10,.15,d))*1.4; s += pow(max(0.,1.-d*1.3),2.)*pow(abs(cos(h*2.+tijd*.5)),22.)*.8; gl_FragColor = vec4(k*s*a + vec3(1.)*(1.-smoothstep(.04,.13,d))*a, 1.);
      #include <colorspace_fragment>
      }` }));
    this.mesh.frustumCulled = false; this.mesh.renderOrder = 9;
  }
  werkBij(schaal: number) { this.schaal.value = schaal; this.mesh.position.set(this.plek.x, this.plek.y + Math.sin(U.tijd.value * 2.2 + this.plek.x) * 0.12, this.plek.z); }
  get sterkte() { return this.a.value; }
  set sterkte(v: number) { this.a.value = v; this.mesh.visible = v > 0.01; }
}
