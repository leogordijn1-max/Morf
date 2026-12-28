/** Een bewegende pixelsprite in de 3D-wereld, met schaduw op de grond en licht van de plek waar hij staat. */
import { BufferAttribute, BufferGeometry, Color, Group, DoubleSide, Mesh, type ShaderMaterial, Vector2, Vector3, type Texture } from 'three';
import { meldKapot, type AnimNaam, type FiguurDef } from '../data/figuren.ts';
import { draai, Loper, naarRechts } from '../logica/gang.ts';
import { GLSL, maakMat } from './gedeeld.ts';
import { SPIEGELLAAG } from './water.ts';
import { beeld } from './wereld.ts';

const cache = new Map<string, Promise<Texture>>();
export const spriteVel = (u: string) => { let t = cache.get(u); if (!t) cache.set(u, (t = beeld(u))); return t; };
const quad = () => { const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(new Float32Array([-0.5, 0, 0, 0.5, 0, 0, 0.5, 1, 0, -0.5, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); return g; };
const Q = quad();
const vs = /* glsl */ `
uniform vec3 plek; uniform vec2 maat, rek; uniform float voet, kantel, helling; varying vec2 vUv; varying vec3 vW, vG; varying float vL, vD, vH, vO;
${GLSL}
void main(){
  vec3 p = position; float y = (p.y-voet)*maat.y*rek.y; float x = p.x*maat.x*rek.x+kantel*y; vUv = vec2(p.x+.5, p.y); vH = p.y;
  vec3 w = plek+vec3(x, y*helling, 0.); vW = w; vec3 m = plek+vec3(0.,.1,.25); vL = (zonOp(m+vec3(0.,.35,0.))+zonOp(m+vec3(-.15,1.,0.))+zonOp(m+vec3(.15,.7,0.)))/3.*wolk(plek.xz); vO = hemel(m); vG = gloedOp(plek+vec3(0.,.4,1.)); vec4 mv = viewMatrix*vec4(w, 1.); vD = -mv.z; gl_Position = projectionMatrix*mv;
  /* iets naar voren in de diepte, zodat gras en helling de voeten niet wegsnijden */
  vec4 v2 = projectionMatrix*(mv+vec4(0.,0.,.28,0.)); gl_Position.z = v2.z/v2.w*gl_Position.w;
}`;
const fs = /* glsl */ `
uniform sampler2D kaart; uniform vec4 uit; uniform vec3 flitskleur; uniform float flits, zicht, glans, donker, gloei, nat; uniform vec2 texel; varying vec2 vUv; varying vec3 vW, vG; varying float vL, vD, vH, vO;
${GLSL}
vec3 draai(vec3 c, float a){ const vec3 k = vec3(.57735); float s = sin(a), q = cos(a); return c*q+cross(k,c)*s+k*dot(k,c)*(1.-q); }
void main(){
  vec4 t = texture2D(kaart, uit.xy+vec2(vUv.x, vUv.y)*uit.zw); if(t.a<.5) discard; if(zicht<.99 && dith(gl_FragCoord.xy)>zicht) discard;
  vec3 k = t.rgb; if(glans>.5){ k = max(draai(k, 2.62), 0.)*1.15; k += .25*smoothstep(.93,1.,sin(vUv.x*5.+vUv.y*7.-tijd*2.4)); }
  /* licht van de plek: koel in de schaduw, warm in de zon, met zachte bladschaduw over het lijf */
  float zon = vL;
#if KWAL > 1
  zon = mix(vL, zonOp(floor(vW*29.)/29.+vec3(0.,0.,.3))*wolk(vW.xz), .45);
#endif
  vec3 z = mix(mix(vec3(.62,.72,.80), schaduwkleur*1.45, .45)*(.72+.34*vO), mix(vec3(1.10,1.04,.94), zonkleur*.78, .5), zon); z = mix(z, mix(vec3(.42,.38,.72), vec3(.74,.68,1.0), vL), nacht); z = mix(z, vec3(1.02), gevecht*.75);
  k *= mix(z, vec3(1.15), gloei); k *= 1.-.26*(1.-smoothstep(0.,.20,vH)); k *= 1.-donker;
  /* een pixel zonlicht langs de rand aan de zonkant */
  vec2 kant = vec2(-sign(uit.z), 1.)*texel*1.5; float rand = 1.-step(.5, texture2D(kaart, uit.xy+vUv*uit.zw+kant).a); k += rand*mix(zonkleur*(.05+.30*zon), vec3(.20,.20,.52), nacht)*(.35+k)*(1.-donker)*(1.-gloei*.6); k += t.rgb*vG*.7+rand*vG*.16; k = mix(k, flitskleur, flits);
  gl_FragColor = vec4(mix(k, metMist(k, vD, vec3(vW.x, vW.y+.5, vW.z)), 1.-gevecht), 1.);
  #include <colorspace_fragment>
}`;
const schaduwVs = /* glsl */ `
uniform vec3 plek; uniform vec2 maat, rek; uniform float voet, hoog, rond; varying vec2 vUv; varying float vL;
${GLSL}
void main(){
  vec3 p = position; vUv = vec2(p.x+.5, p.y); vL = zonOp(plek+vec3(.1,.12,0.))*wolk(plek.xz); float y = (p.y-voet)*maat.y; vec3 w = plek; w.y -= hoog;
  if(rond>.5) w += vec3(p.x*maat.x*.82, .05, -(p.y-.5)*maat.x*.40); else w += vec3(p.x*maat.x*rek.x+y*.62, .07, -y*.52);
  gl_Position = projectionMatrix*viewMatrix*vec4(w, 1.); gl_Position.z -= .0012*gl_Position.w;
}`;
const schaduwFs = /* glsl */ `
uniform sampler2D kaart; uniform vec4 uit; uniform float rond, zicht; varying vec2 vUv; varying float vL;
${GLSL}
void main(){
  float a; if(rond>.5){ float e = length(vUv-.5)*2.; a = (1.-smoothstep(.25,1.,e))*.34+(1.-smoothstep(.15,.55,e))*.30; } else { if(texture2D(kaart, uit.xy+vUv*uit.zw).a<.5) discard; a = .46*smoothstep(.15,.75,vL)*(1.-nacht*.7); }
  gl_FragColor = vec4(.02,.06,.09, a*zicht);
}`;

/** In elk aanvalsvel: hier staat hij klaar om te slaan, en hier raakt hij. */
const KLAAR = 0.3, RAAK = 0.62;
export class Figuur {
  /** in een gevecht schuift een figuur met een vlam of lange staart iets op, zodat alles in beeld blijft */ gevecht = false; zij = 0;
  readonly groep = new Group(); readonly plek = new Vector3(); def: FiguurDef;
  private readonly m: ShaderMaterial; private readonly s1: ShaderMaterial; private readonly s2: ShaderMaterial;
  private t = Math.random() * 3; private anim: AnimNaam = 'rust'; private eenmaal = 0; richting = 0; spiegel = false;
  /** hoogte boven de grond (sprong, zweven) */ hoog = 0; snelheid = 1; stil = false; dekking = 1;
  private readonly loper = new Loper(); private vorig = { x: 0, z: 0, eerst: true }; private weg2 = { x: 0, z: 0 }; private voorop = { x: 0, z: 0 }; private slag = { p: 1, stand: 'uit' as 'uit' | 'op' | 'sla' | 'na', duur: 0.3, raak: 0.13, wacht: 0 }; private straks = 0;
  private vervorm = { x: 1, y: 1 }; private uitv = { t: 9, duur: 0.32, dx: 0, dz: 0 }; private tril = 0; private basis = 0;
  constructor(def: FiguurDef, glans = false) {
    this.def = def; const deel = { kaart: { value: null as Texture | null }, uit: { value: { x: 0, y: 0, z: 1, w: 1 } }, plek: { value: new Vector3() }, maat: { value: new Vector2(def.breedte, def.hoogte) }, rek: { value: new Vector2(1, 1) }, voet: { value: def.voet }, zicht: { value: 1 } };
    this.m = maakMat({ vertexShader: vs, fragmentShader: fs, side: DoubleSide, uniforms: { ...deel, texel: { value: new Vector2(0.001, 0.001) }, kantel: { value: 0 }, flits: { value: 0 }, flitskleur: { value: new Color(1, 1, 1) }, glans: { value: glans ? 1 : 0 }, donker: { value: 0 }, gloei: { value: 0 }, nat: { value: 0 } } });
    const sch = (rond: number) => maakMat({ vertexShader: schaduwVs, fragmentShader: schaduwFs, uniforms: { ...deel, hoog: { value: 0 }, rond: { value: rond } }, transparent: true, depthWrite: false });
    this.s1 = sch(1); this.s2 = sch(0);
    const a = new Mesh(Q, this.s1), b = new Mesh(Q, this.s2), c = new Mesh(Q, this.m); a.renderOrder = 3; b.renderOrder = 3; c.renderOrder = 4; c.layers.enable(SPIEGELLAAG); for (const x of [a, b, c]) { x.frustumCulled = false; this.groep.add(x); }
    this.groep.visible = false; void this.laad(def);
  }
  private async laad(d: FiguurDef) { let t: Texture; try { t = await spriteVel(d.bestand); } catch (e) { if (!d.reserve) throw e; meldKapot(d); if (this.def === d) { const k = this.grootte; this.wissel(d.reserve, this.m.uniforms.glans!.value > 0.5); this.grootte = k; } return; }
    if (this.def !== d) return; this.m.uniforms.kaart!.value = t; { const b = t.image as { width: number; height: number }; this.m.uniforms.texel!.value.set(1 / b.width, 1 / b.height); } this.s1.uniforms.kaart!.value = t; this.s2.uniforms.kaart!.value = t; this.groep.visible = true; }
  wissel(d: FiguurDef, glans = false) { this.def = d; this.m.uniforms.maat!.value.set(d.breedte, d.hoogte); this.m.uniforms.voet!.value = d.voet; this.s1.uniforms.voet!.value = d.voet; this.s2.uniforms.voet!.value = d.voet; this.m.uniforms.glans!.value = glans ? 1 : 0; void this.laad(d); }
  set schaduw(aan: boolean) { this.groep.children[0]!.visible = this.groep.children[1]!.visible = aan; }
  set donker(v: number) { this.m.uniforms.donker!.value = v; }
  set gloei(v: number) { this.m.uniforms.gloei!.value = v; }
  set grootte(k: number) { this.m.uniforms.maat!.value.set(this.def.breedte * k, this.def.hoogte * k); }
  get grootte(): number { return this.m.uniforms.maat!.value.x / this.def.breedte; }
  flits(kleur = '#ffffff', k = 1) { this.m.uniforms.flitskleur!.value.set(kleur); this.m.uniforms.flits!.value = k; }
  speel(a: AnimNaam) { if (this.anim !== a && !this.eenmaal) { this.anim = a; if (!this.levend) this.t = 0; } }
  /** Eigen aanvalsframes als die er zijn; anders alleen een uitval. */
  aanval(dx: number, dz: number, raak = 0.13) {
    this.straks = 0; const d = this.def.anim.aanval, s = this.slag; this.uitv = { t: 0, duur: this.duur('aanval') ?? 0.34, dx, dz }; if (!d) return;
    if (s.stand !== 'op') s.p = KLAAR; s.stand = 'sla'; s.raak = raak; s.duur = (raak * (s.p - KLAAR)) / (RAAK - KLAAR); this.eenmalig('aanval'); this.eenmaal = 9;
  }
  /** Haalt vast uit terwijl de ring loopt, zodat de klap precies op tijd valt. */
  opladen(ms: number) { if (!this.def.anim.aanval) return; if (this.eenmaal) { this.straks = ms; return; } this.straks = 0; this.eenmalig('aanval'); this.eenmaal = 9; this.slag = { p: 0, stand: 'op', duur: Math.min(0.45, ms / 1600), raak: 0.13, wacht: ms / 1000 + 0.5 }; }
  private slaStap(dt: number) {
    const s = this.slag, na = this.duur('aanval') ?? 0.6; if (this.anim !== 'aanval') { s.stand = 'uit'; return; }
    if (s.stand === 'op') { s.p = Math.min(KLAAR, s.p + (dt / s.duur) * KLAAR); if ((s.wacht -= dt) < 0) { s.stand = 'uit'; this.eenmaal = 0; this.anim = 'rust'; } }
    else if (s.stand === 'sla') { s.p += (dt / s.raak) * (RAAK - KLAAR); if (s.p >= RAAK) { s.p = RAAK; s.stand = 'na'; } }
    else if ((s.p += dt / na) >= 1) { s.stand = 'uit'; this.eenmaal = 0; this.anim = 'rust'; }
  }
  klap() { this.tril = 0.32; this.flits(); this.eenmalig('geraakt'); this.vervorm.x = 1.16; this.vervorm.y = 0.86; }
  plof(x = 1.18, y = 0.8) { this.vervorm.x = x; this.vervorm.y = y; }
  /** Juicht als daar een animatie voor is, anders een hupje. */
  juich() { if (this.def.anim.winst) { this.eenmaal = 0; this.eenmalig('winst', 2); } else this.plof(0.86, 1.2); }
  /** Slaapt met eigen frames, of staat stil. */
  slaap(aan: boolean) { const eigen = !!this.def.anim.slaap; if (aan && eigen) { if (this.anim !== 'slaap') this.opzij(); this.speel('slaap'); } this.stil = aan && !eigen; }
  /** Beweegt het lijf in het vel zelf al genoeg? Dan hoeft de game geen hupjes toe te voegen. */
  get levend() { return this.def.richtingen === 8; }
  /** Zichtbare hoogte boven de grond in meters. */
  get lijf() { return (this.def.lijf ?? this.def.hoogte) * this.grootte; }
  private duur(a: AnimNaam) { const d = this.def.anim[a]; return d && d.n / d.fps; }
  /** Een houding met alleen links en rechts: daarna kijkt hij ook echt die kant op, zonder sprong terug. */
  private opzij() { if (this.levend) { this.spiegel = naarRechts(this.richting, this.spiegel); this.richting = this.spiegel ? 1 : 7; } }
  private eenmalig(a: AnimNaam, keer = 1) { const d = this.def.anim[a]; if (d) { this.opzij(); this.anim = a; this.t = 0; this.eenmaal = (d.n / d.fps) * keer; } }
  /** Draait naar een kant. richting telt altijd in achtsten; een vel met 4 richtingen of met 1 (gespiegeld) kiest zelf de dichtstbijzijnde. */
  kijk(dx: number, dz: number) { if (Math.abs(dx) + Math.abs(dz) < 0.02) return; this.richting = draai(this.richting, dx, dz); if (Math.abs(dx) > 0.02) this.spiegel = dx > 0; }
  zet(x: number, y: number, z: number) { this.plek.set(x, y, z); }
  werkBij(dt: number) {
    // eenmalige beelden en slapen lopen op echte tijd, lopen op afstand, vleugels op de klok
    if (!this.stil) this.t += dt * (this.eenmaal || this.anim !== 'loop' ? 1 : this.snelheid); if (this.eenmaal && (this.eenmaal -= dt) <= 0) { this.eenmaal = 0; this.anim = 'rust'; this.t = 0; } if (this.straks > 0) { this.straks -= dt * 1000; if (!this.eenmaal && this.straks > 60) this.opladen(this.straks); } this.slaStap(dt);
    const d = this.def, V = this.vorig, G = d.anim.loop; let mx = this.plek.x - V.x, mz = this.plek.z - V.z, weg = Math.hypot(mx, mz); if (V.eerst || weg > Math.max(0.5, dt * 16)) weg = 0; V.x = this.plek.x; V.z = this.plek.z; V.eerst = false;
    let nu = this.anim, kol = 0, op = 0; const L = this.loper;
    if (this.levend && !this.eenmaal && (nu === 'loop' || nu === 'rust')) { if (weg > 1e-5) { this.weg2.x = mx / weg; this.weg2.z = mz / weg; } const was = L.loopt; if (L.stap(dt, weg, this.grootte, G, nu === 'loop')) { nu = 'loop'; kol = L.frame(G); op = L.veer(G) * 0.12 * this.grootte; } else { nu = 'rust'; if (was) this.t = 0; } } else L.loopt = false;
    mx = nu === 'loop' ? L.voor(G) * this.grootte : 0; mz = mx * this.weg2.z; mx *= this.weg2.x; { const W = this.voorop, r = nu === 'loop' ? 1 - Math.exp(-dt * 40) : 1 - Math.exp(-dt * 12); W.x += (mx - W.x) * r; W.z += (mz - W.z) * r; }
    const a = d.anim[nu] ?? d.anim.rust; if (nu !== 'loop' || !this.levend) kol = nu === 'aanval' && this.slag.stand !== 'uit' ? Math.min(a.n - 1, Math.floor(this.slag.p * a.n)) : Math.floor(this.t * a.fps + 1e-6) % a.n;
    const f = a.kolom + kol, n = a.richtingen ?? d.richtingen, rij = a.rij + (n === 2 ? +(this.levend ? naarRechts(this.richting, this.spiegel) : this.spiegel) : Math.round((this.richting * n) / 8) % n), u = this.m.uniforms, uit = u.uit!.value as { x: number; y: number; z: number; w: number };
    const kw = 1 / d.kolommen, kh = 1 / d.rijen, e = 0.0004; uit.x = f * kw + e; uit.y = 1 - (rij + 1) * kh + e; uit.z = kw - 2 * e; uit.w = kh - 2 * e;
    if (d.spiegelen && this.spiegel) { uit.x += uit.z; uit.z = -uit.z; }
    const v = this.vervorm, r = Math.min(1, dt * 11); v.x += (1 - v.x) * r; v.y += (1 - v.y) * r; this.basis += dt;
    const adem = this.anim === 'rust' && !this.stil && !this.levend ? Math.sin(this.basis * 2.6) * 0.012 : 0; u.rek!.value.set(v.x - adem, v.y + adem);
    let ox = 0, oz = 0; const q = this.uitv; if (q.t < q.duur) { q.t += dt; const e = this.slag.p, S = this.slag.stand, k = S === 'sla' ? Math.sin((Math.max(0, e - KLAAR) / (RAAK - KLAAR)) * Math.PI / 2) : S === 'na' ? 0.5 + 0.5 * Math.cos((Math.min(1, (e - RAAK) / 0.33)) * Math.PI) : this.levend ? 0 : Math.sin(Math.min(1, q.t / q.duur) * Math.PI); ox = q.dx * k; oz = q.dz * k; u.kantel!.value = Math.sign(q.dx) * -0.16 * k * -1; } else u.kantel!.value = 0;
    if (this.tril > 0) { this.tril -= dt; ox += Math.sin(this.tril * 75) * 0.13; }
    u.flits!.value = Math.max(0, u.flits!.value - dt * 7); u.zicht!.value = this.dekking; const w = u.plek!.value as Vector3; this.zij += ((this.gevecht ? (this.def.opzij ?? 0) * this.grootte * (this.richting === 1 ? 1 : -1) : 0) - this.zij) * Math.min(1, dt * 5); w.set(this.plek.x + ox + this.zij + this.voorop.x, this.plek.y + this.hoog + op, this.plek.z + oz + this.voorop.z); this.s1.uniforms.hoog!.value = this.s2.uniforms.hoog!.value = this.hoog + op;
  }
  weg() { this.groep.removeFromParent(); this.m.dispose(); this.s1.dispose(); this.s2.dispose(); }
}
