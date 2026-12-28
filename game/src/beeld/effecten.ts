/** Een vaste voorraad pixeldeeltjes voor klappen, elementen, stof en vangsten. Een tekenopdracht, geen nieuwe objecten tijdens het spelen. */
import { AdditiveBlending, BufferAttribute, BufferGeometry, Color, Points, ShaderMaterial, Vector3 } from 'three';
import { KLEUREN, KRACHT, type Element } from '../data/morfjes.ts';
const N = 700, rnd = (n: number) => Math.random() * n, C = new Color();
interface Deel { x: number; y: number; z: number; vx: number; vy: number; vz: number; g: number; t: number; duur: number; wacht: number; s: number; baan: number; hoek: number; ox: number; oy: number; oz: number }
export class Effecten {
  readonly mesh: Points; private readonly d: Deel[] = []; private i = 0; private readonly p = new Float32Array(N * 3); private readonly k = new Float32Array(N * 4); private readonly s = new Float32Array(N); private readonly schaal = { value: 900 }; private leeg = true;
  constructor() {
    for (let i = 0; i < N; i++) this.d.push({ x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, g: 0, t: 9, duur: 0, wacht: 0, s: 0, baan: 0, hoek: 0, ox: 0, oy: 0, oz: 0 });
    const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(this.p, 3)); g.setAttribute('kleur', new BufferAttribute(this.k, 4)); g.setAttribute('maat', new BufferAttribute(this.s, 1));
    this.mesh = new Points(g, new ShaderMaterial({ transparent: true, depthWrite: false, blending: AdditiveBlending, uniforms: { schaal: this.schaal }, vertexShader: `attribute vec4 kleur; attribute float maat; uniform float schaal; varying vec4 vK; void main(){ vK = kleur; vec4 mv = modelViewMatrix*vec4(position,1.); gl_Position = projectionMatrix*mv; gl_Position.z -= .01*gl_Position.w; gl_PointSize = maat*schaal/-mv.z; }`, fragmentShader: `varying vec4 vK; void main(){ if(vK.a<.01) discard; vec2 q = abs(gl_PointCoord-.5); float r = step(max(q.x,q.y),.34); gl_FragColor = vec4(vK.rgb*vK.a*(r+.28*(1.-r)), 1.);
    #include <colorspace_fragment>
    }` })); this.mesh.frustumCulled = false; this.mesh.renderOrder = 10; this.mesh.visible = false;
  }
  private add(o: Partial<Deel>, kleur: string) { const j = (this.i = (this.i + 1) % N), d = this.d[j]!; Object.assign(d, { vx: 0, vy: 0, vz: 0, g: 0, t: 0, duur: 0.5, wacht: 0, s: 0.12, baan: 0, hoek: 0 }, o); C.set(kleur); this.k[j * 4] = C.r; this.k[j * 4 + 1] = C.g; this.k[j * 4 + 2] = C.b; this.leeg = false; }
  uiteen(v: Vector3, kl: readonly string[], n: number, k = 1) { for (let i = 0; i < n; i++) { const a = rnd(6.283), b = rnd(1) - 0.25, r = (0.8 + rnd(3)) * k; this.add({ x: v.x, y: v.y, z: v.z, vx: Math.cos(a) * r, vy: b * r + 1.2, vz: Math.sin(a) * r * 0.5, g: -5, duur: 0.3 + rnd(0.45), s: (0.06 + rnd(0.11)) * Math.sqrt(k) }, kl[i % kl.length]!); } }
  stof(v: Vector3, kleur = '#c9b48a', n = 5) { for (let i = 0; i < n; i++) this.add({ x: v.x + rnd(0.3) - 0.15, y: v.y + 0.05, z: v.z, vx: rnd(1) - 0.5, vy: 0.5 + rnd(0.5), g: -1.6, duur: 0.35 + rnd(0.2), s: 0.05 + rnd(0.05) }, kleur); }
  /** Opspattend water. */ spat(v: Vector3, n = 6) { for (let i = 0; i < n; i++) { const h = rnd(6.283), q = 0.35 + rnd(0.7); this.add({ x: v.x + Math.cos(h) * 0.1, y: v.y, z: v.z + Math.sin(h) * 0.06, vx: Math.cos(h) * q, vy: 1 + rnd(1.2), vz: Math.sin(h) * q * 0.6, g: -6, duur: 0.35 + rnd(0.2), s: 0.045 + rnd(0.04) }, i % 3 ? '#bff2ec' : '#ffffff'); } }
  /** Stofwolkje onder een zware poot: laag, breed en traag. */ wolk(v: Vector3, kleur: string, n: number) { for (let i = 0; i < n; i++) { const h = rnd(6.283), q = 0.5 + rnd(0.7); this.add({ x: v.x + Math.cos(h) * 0.25, y: v.y, z: v.z + Math.sin(h) * 0.12, vx: Math.cos(h) * q, vy: 0.25 + rnd(0.35), vz: Math.sin(h) * q * 0.5, g: -0.5, duur: 0.5 + rnd(0.35), s: 0.08 + rnd(0.07) }, kleur); } }
  /** Koude damp en een ijskristalletje dat blijft liggen. */ kou(v: Vector3, b: number) { this.add({ x: v.x + (rnd(1) - 0.5) * b * 0.8, y: v.y + 0.05 + rnd(0.3), z: v.z + 0.15 + rnd(0.2), vx: (rnd(1) - 0.5) * 0.25, vy: 0.12 + rnd(0.15), g: -0.12, duur: 1.1 + rnd(0.7), s: 0.05 + rnd(0.045) }, rnd(1) < 0.5 ? '#d8f6ff' : '#7fcfff'); }
  /** Vonkje dat opstijgt. */ vonk(v: Vector3, b: number) { this.add({ x: v.x + (rnd(1) - 0.5) * b * 0.6, y: v.y, z: v.z + 0.12, vx: (rnd(1) - 0.5) * 0.3, vy: 0.6 + rnd(0.6), g: 0.2, duur: 0.6 + rnd(0.5), s: 0.04 + rnd(0.03) }, rnd(1) < 0.5 ? '#ff9a2e' : '#ff5a1c'); }
  cirkel(v: Vector3, kl: readonly string[], n = 26, r = 1, omhoog = 0.8) { for (let i = 0; i < n; i++) this.add({ ox: v.x, oy: v.y - 0.3, oz: v.z, baan: r, hoek: (i / n) * 6.283 * 2, vy: omhoog, duur: 0.7, wacht: i * 0.012, s: 0.08 + rnd(0.08) }, kl[i % kl.length]!); }
  lijn(a: Vector3, b: Vector3, kleur: string, zig = 0, n = 22, wacht = 0, s = 0.13) { for (let i = 0; i < n; i++) { const t = i / (n - 1), z = Math.sin(t * Math.PI) * zig; this.add({ x: a.x + (b.x - a.x) * t + (rnd(2) - 1) * z, y: a.y + (b.y - a.y) * t + (rnd(2) - 1) * z * 0.6, z: a.z + (b.z - a.z) * t, duur: 0.2 + rnd(0.1), wacht: wacht + t * 0.03, s }, kleur); } }
  /** Elementeffect in dezelfde vormen als de oude game. */
  element(el: Element | 'stoot', A: Vector3, Z: Vector3, k = 1) {
    const kl = KLEUREN[el], m = el === 'stoot' ? 'hit' : KRACHT[el].m, n = Math.round(22 * k), T = 0.3;
    if (m === 'stream' || m === 'wave') for (let i = 0; i < n * 1.6; i++) { const w = i * 0.008; this.add({ x: A.x + rnd(0.3) - 0.15, y: A.y + rnd(0.3) - 0.15, z: A.z, vx: (Z.x - A.x) / T + rnd(0.6) - 0.3, vy: (Z.y - A.y) / T + (m === 'wave' ? 2.1 : rnd(0.6) - 0.3), vz: (Z.z - A.z) / T, g: m === 'wave' ? -14 : 0, duur: T + 0.05, wacht: w, s: 0.12 + rnd(0.12) * k }, kl[i % 3]!); }
    if (m === 'fall') for (let i = 0; i < n; i++) this.add({ x: Z.x + rnd(1.8) - 0.5, y: Z.y + 3 + rnd(1), z: Z.z, vx: -0.9, vy: -9 - rnd(2), duur: 0.34, wacht: i * 0.012, s: 0.13 + rnd(0.16) * k }, kl[i % 3]!);
    if (m === 'bolt') for (let j = 0; j < 3 + k; j++) this.lijn(new Vector3(Z.x + rnd(1) - 0.5, Z.y + 4.5, Z.z), Z, kl[j % 3]!, 0.35, 30, j * 0.06, 0.14 * Math.sqrt(k));
    if (m === 'slash') for (let j = 0; j < 3 + k * 2; j++) { const a = rnd(1) - 0.5, r = 0.8 + rnd(0.5) * k; this.lijn(new Vector3(Z.x - r, Z.y + a * r, Z.z + 0.2), new Vector3(Z.x + r, Z.y - a * r, Z.z + 0.2), kl[j % 3]!, 0.03, 20, j * 0.05, 0.12); }
    if (m === 'swirl') this.cirkel(Z, kl, Math.round(n * 1.5), 0.8 + 0.5 * k, 1.1);
    setTimeout(() => this.uiteen(Z, kl, Math.round(n * 1.2), 0.8 + k * 0.3), m === 'hit' ? 0 : 240);
  }
  werkBij(dt: number, schaal: number) {
    this.schaal.value = schaal; if (this.leeg) { this.mesh.visible = false; return; } let bezig = false;
    for (let i = 0; i < N; i++) {
      const d = this.d[i]!; if (d.t >= d.duur) { if (this.s[i]) { this.s[i] = 0; this.k[i * 4 + 3] = 0; } continue; } bezig = true;
      if (d.wacht > 0) { d.wacht -= dt; this.s[i] = 0; continue; }
      d.t += dt; const f = Math.max(0, 1 - d.t / d.duur); d.vy += d.g * dt;
      if (d.baan) { d.hoek += dt * 9; d.x = d.ox + Math.cos(d.hoek) * d.baan * f * 1.2; d.z = d.oz + Math.sin(d.hoek) * d.baan * f * 0.6; d.y = d.oy + d.t * d.vy + 0.2; } else { d.x += d.vx * dt; d.y += d.vy * dt; d.z += d.vz * dt; }
      this.p[i * 3] = d.x; this.p[i * 3 + 1] = d.y; this.p[i * 3 + 2] = d.z; this.k[i * 4 + 3] = Math.min(1, f * 1.8); this.s[i] = d.s * (0.45 + 0.55 * f) * 1.4;
    }
    this.leeg = !bezig; this.mesh.visible = bezig; for (const a of ['position', 'kleur', 'maat']) this.mesh.geometry.getAttribute(a).needsUpdate = true;
  }
}
