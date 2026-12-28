/** Laat figuren de wereld aanraken: gras wijkt, water rimpelt, vuur kleurt de grond, ijs laat koude lucht achter en zware poten doen stof opwaaien. */
import { Vector3 } from 'three';
import type { Element } from '../data/morfjes.ts';
import type { Veld } from '../logica/veld.ts';
import type { Effecten } from './effecten.ts';
import type { Figuur } from './figuur.ts';
import { GLOED, LOPERS, U } from './gedeeld.ts';
import type { Water } from './water.ts';
/** kleur en sterkte van het licht dat een element om zich heen geeft */
const GLOEI: Partial<Record<Element, [string, number, number]>> = { vuur: ['#ff7a24', 0.95, 2.5], storm: ['#ffd84a', 0.4, 2], kosmos: ['#a27bff', 0.5, 2.2], ijs: ['#8fdcff', 0.35, 1.9] };
interface Spoor { x: number; z: number; weg: number; t: number }
export class Leven {
  private n = 0; private g = 0; private readonly spoor = new Map<Figuur, Spoor>(); private readonly e: Effecten; private readonly water: Water; private readonly veld: Veld; private readonly p = new Vector3(); private druppel = 1; private vast: [number, number, number, string, number, number][] = []; private keusT = 0; private keus: Leven['vast'] = [];
  constructor(e: Effecten, water: Water, veld: Veld) { this.e = e; this.water = water; this.veld = veld; }
  begin() { this.n = this.g = 0; for (const v of U.lopers.value) v.w = 0; for (const c of U.gloedkleur.value) c.setRGB(0, 0, 0); }
  licht(x: number, y: number, z: number, kleur: string, k: number, r: number) { if (this.g >= GLOED || k <= 0.01) return; U.gloed.value[this.g]!.set(x, y, z, r); U.gloedkleur.value[this.g]!.set(kleur).multiplyScalar(k); this.g++; }
  /** Voor elk zichtbaar figuur, elke frame. De belangrijkste eerst: er zijn een paar vaste plekken. */
  figuur(f: Figuur, el: Element | null, dt: number, o: { zwemt?: boolean; stil?: boolean } = {}) {
    if (f.dekking < 0.3) return; const { x, y, z } = f.plek, B = f.def.breedte * f.grootte; let s = this.spoor.get(f); if (!s) this.spoor.set(f, (s = { x, z, weg: 0, t: Math.random() }));
    const d = Math.hypot(x - s.x, z - s.z); s.x = x; s.z = z; if (d < 1) s.weg += d; s.t -= dt; const nat = o.zwemt || this.veld.opSteen(x, z);
    if (!o.zwemt && this.n < LOPERS) U.lopers.value[this.n++]!.set(x, z, 0.55 + B * 0.32, Math.max(0, 1 - f.hoog * 1.5));
    if (nat && s.weg > (o.zwemt ? 0.45 : 0.6)) { s.weg = 0; this.water.kring(x, z, o.zwemt ? 0.8 : 0.45); if (o.zwemt) this.e.spat(this.p.set(x, -0.2, z + 0.1), 3); } else if (o.zwemt && s.t < 0) { s.t = 1.4 + Math.random(); this.water.kring(x, z, 0.45); }
    if (!nat && B > 1.55 && s.weg > 0.85) { s.weg = 0; this.e.wolk(this.p.set(x, y + 0.05, z + 0.1), this.veld.ondergrond(x, z) === 'gras' ? '#a9b070' : '#c9b48a', Math.min(7, 2 + B * 1.6)); }
    const q = el && GLOEI[el]; if (q) this.licht(x, y + 0.5, z + 0.25, q[0], q[1] * f.dekking * (0.86 + 0.09 * Math.sin(U.tijd.value * 9 + x) + 0.05 * Math.sin(U.tijd.value * 23)) * (0.75 + U.nacht.value * 0.6), q[2] * (0.7 + B * 0.3));
    if (!o.zwemt && s.t < 0) { s.t = 0.16 + Math.random() * 0.2; if (el === 'ijs') this.e.kou(this.p.set(x, y, z), B); else if (el === 'vuur') { if (Math.random() < 0.5) this.e.vonk(this.p.set(x, y + f.lijf * 0.5, z), B); } }
  }
  /** Losse druppels en springende visjes: het water leeft ook zonder iemand erin. */
  beek(dt: number, x: number, z: number) {
    if ((this.druppel -= dt) > 0) return; this.druppel = 0.5 + Math.random() * 1.6; for (let i = 0; i < 6; i++) { const a = x + (Math.random() - 0.5) * 13, b = z + 4 - Math.random() * 16; if (!this.veld.water(a, b) || this.veld.terrein(a, b) > -0.42) continue; this.water.kring(a, b, 0.5); if (Math.random() < 0.16) this.e.spat(this.p.set(a, -0.2, b), 9); return; }
  }
  /** Vaste lichtjes: kristallen, lantaarns en lichtgevende paddenstoelen. De dichtstbijzijnde krijgen de plaatsen die over zijn. */
  zetVast(l: [number, number, number, string, number, number][]) { this.vast = l; }
  gloeiers(dt: number, x: number, z: number) {
    if ((this.keusT -= dt) < 0) { this.keusT = 0.25; this.keus = this.vast.map((q) => [Math.hypot(q[0] - x, q[2] - z + 2), q] as const).filter(([d]) => d < 12).sort((a, b) => a[0] - b[0]).slice(0, GLOED).map(([, q]) => q); }
    for (const q of this.keus) { const d = Math.hypot(q[0] - x, q[2] - z + 2); this.licht(q[0], q[1], q[2], q[3], q[4] * Math.min(1, (12 - d) / 3) * (0.85 + 0.15 * Math.sin(U.tijd.value * 1.7 + q[0] * 3)) * (1 + U.nacht.value), q[5]); }
  }
  weg(f: Figuur) { this.spoor.delete(f); }
}
