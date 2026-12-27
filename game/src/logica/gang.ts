/** Hoe een Morfje loopt: de stap volgt de echt afgelegde afstand, zodat de steunvoet op zijn plek blijft. Geen weergave. */
export interface Gang { n: number; fps: number; /** meters per lus op grootte 1 */ pas?: number; /** meters per lus zolang hij de grond raakt (sprong) */ grond?: number; /** deel van de lus dat hij los is */ lucht?: number[]; /** frames waarop hij stevig staat */ steun?: number[] }
/** Meer lussen per seconde ziet het oog niet meer als stappen. Wie harder gaat, maakt grotere, verende passen. */
export const HOOGSTE = 5;
/** Korte pootjes mogen sneller trippelen: tot 6,5 lussen per seconde bij een pas onder de halve meter. */
export const hoogste = (pas: number) => HOOGSTE + (pas > 0 ? Math.min(1.5, Math.max(0, (0.7 - pas) * 7.5)) : 0);
/** Zo lang mag hij stilstaan en toch in dezelfde stap verder lopen. */
const ONTHOUD = 0.35;
export class Loper {
  /** plek in de lus, telt door */ fase = 0; loopt = false; private pauze = 9; /** hoeveel sneller hij gaat dan zijn hoogste tempo */ over = 0;
  private naar(g: Gang) { const s = g.steun; if (!s?.length) return Math.ceil(this.fase - 1e-6); const u = this.fase * g.n, b = Math.floor(this.fase) * g.n; let d = 1e9; for (const r of [0, g.n]) for (const k of s) if (b + r + k >= u - 1e-6) d = Math.min(d, b + r + k); return d / g.n; }
  private staat(g: Gang) { return !g.steun?.length || g.steun.includes(Math.floor(this.fase * g.n + 1e-6) % g.n); }
  start(g: Gang) { if (this.loopt) return; if (this.pauze > ONTHOUD) this.fase = (g.steun?.[0] ?? 0) / g.n; this.loopt = true; }
  /** Zet de lus verder. wil = hij is echt onderweg. Geeft false zodra hij na het stoppen weer stevig staat. */
  stap(dt: number, afstand: number, grootte: number, g: Gang, wil: boolean): boolean {
    if (wil) this.start(g); if (!this.loopt) { this.pauze += dt; return false; } this.pauze = 0;
    const p = g.pas ? g.pas * grootte : 0, q = p ? afstand / p : (dt * g.fps) / g.n, max = hoogste(p) * dt;
    this.over += ((p && dt > 0 ? Math.max(0, q / max - 1) : 0) - this.over) * Math.min(1, dt * 10);
    if (wil) { this.fase += p ? Math.min(q, max) : q; return true; }
    // gestopt: de pas afmaken tot er een poot staat
    if (this.staat(g)) { this.loopt = false; return false; }
    const doel = this.naar(g); this.fase = Math.min(doel, this.fase + dt * Math.max(1.2, g.fps / g.n)); return true;
  }
  frame(g: Gang) { return Math.floor(this.fase * g.n + 1e-6) % g.n; }
  /** Sprong: zoveel meter (grootte 1) loopt het lijf voor op de gelijkmatige beweging. Zo staat hij op de grond stil en gaat hij in de lucht vooruit. */
  voor(g: Gang): number {
    if (!g.pas || !g.lucht) return 0; const [a, b] = g.lucht as [number, number], u = this.fase % 1, gr = g.grond ?? 0, l = b - a, v = (g.pas - gr * (1 - l)) / l; const x = u < a ? gr * u : u < b ? gr * a + v * (u - a) : gr * a + v * l + gr * (u - b);
    return x - g.pas * u - (gr - g.pas) * (a / 2);
  }
  /** Extra hoogte (0..1) bij hard rennen: nul op de steunframes, zodat de voet dan echt op de grond is. */
  veer(g: Gang): number { const s = g.steun; if (!g.pas || g.lucht || !s?.length || s.length > g.n / 2 || this.over < 0.05) return 0; const u = this.fase - (s[0]! + 0.5) / g.n; return Math.min(1, this.over) * (0.5 - 0.5 * Math.cos(u * Math.PI * 4)); }
}
/** Kijkrichting in achtsten. Vlak bij een grens blijft hij staan waar hij stond, een echte draai gaat meteen. */
export function draai(nu: number, dx: number, dz: number, marge = 0.16): number {
  const h = Math.atan2(dx, dz) / (Math.PI / 4), v = ((((h - nu) % 8) + 12) % 8) - 4; return Math.abs(v) <= 0.5 + marge ? nu : (Math.round(h) + 8) % 8;
}
export const naarRechts = (r: number, anders: boolean) => (r % 4 === 0 ? anders : r < 4);

/** Je volger loopt jouw spoor na: hij snijdt lussen af, haalt je rustig in en begint of stopt niet om de haverklap. */
export class Volgpad {
  x: number; z: number; loopt = false; snelheid = 0; /** looprichting, iets uitgesmeerd zodat hij in een bocht niet heen en weer kijkt */ rx = 0; rz = 0; private p: [number, number][] = [];
  constructor(x = 0, z = 0) { this.x = x; this.z = z; }
  zet(x: number, z: number) { this.x = x; this.z = z; this.p = []; this.snelheid = 0; this.loopt = false; }
  /** Geeft true als hij te ver weg was en naar je toe sprong. */
  stap(dt: number, px: number, pz: number, snel: number, wil: number): boolean {
    const P = this.p, l = P.at(-1); if (!l || Math.hypot(l[0] - px, l[1] - pz) > 0.18) P.push([px, pz]);
    const afst = Math.hypot(px - this.x, pz - this.z); if (afst > 9) { this.zet(px, pz); return true; }
    for (let i = P.length - 1; i > 0; i--) if (Math.hypot(P[i]![0] - this.x, P[i]![1] - this.z) < 0.3) { P.splice(0, i); break; }   // een later punt is al vlakbij: de lus overslaan
    if (P.length > 140) P.splice(0, P.length - 140);
    const nieuw = !this.loopt; if (this.loopt ? afst < (snel > 0.5 ? wil * 0.6 : wil) : afst > wil + 0.4) this.loopt = !this.loopt;
    const v = this.loopt ? Math.min(8, Math.max(1.2, snel) + (afst - wil - 0.25) * 1.3) : 0; this.snelheid += (v - this.snelheid) * (1 - Math.exp(-dt * (v ? 9 : 22)));
    if (!this.loopt) return false;
    const x0 = this.x, z0 = this.z; let s = this.snelheid * dt; while (s > 1e-6) { const [a, b] = P[0] ?? [px, pz], dx = a - this.x, dz = b - this.z, d = Math.hypot(dx, dz); if (d <= s) { this.x = a; this.z = b; s -= d; if (!P.length) break; P.shift(); } else { this.x += (dx / d) * s; this.z += (dz / d) * s; s = 0; } }
    const w = Math.exp(-dt * 14), h = Math.max(1e-6, dt * 4); if (nieuw) { this.rx = this.rz = 0; } this.rx = this.rx * w + ((this.x - x0) / h) * (1 - w); this.rz = this.rz * w + ((this.z - z0) / h) * (1 - w);
    return false;
  }
}
