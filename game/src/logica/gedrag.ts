/** Gedrag van wilde Morfjes in de wereld, met het sluipsysteem uit de bestaande game erin verwerkt. Geen weergave. */
import { KARAKTER, SOORT, type SoortId } from '../data/morfjes.ts';

export type Aard = 'slaper' | 'schrikachtig' | 'nieuwsgierig' | 'zwemmer';
export type Stand = 'slaapt' | 'rust' | 'dwaalt' | 'twijfelt' | 'kijkt' | 'nadert' | 'vlucht' | 'weg';
export type Gebeurtenis = 'twijfel' | 'kijk' | 'schrik' | 'grijp' | 'sprong' | 'nadert' | 'terug';
export interface Omgeving { vrij(x: number, z: number): boolean; water(x: number, z: number): boolean; beweeg(x: number, z: number, dx: number, dz: number, mag?: (a: number, b: number) => boolean): [number, number] }
export interface Speler { x: number; z: number; snelheid: number; stil: number }
export const SLUIPZONE = 6.2, SLUIPSNELHEID = 1.2, GRIJP = 1.35, GRIJP_WATER = 2.3;
export const UITLEG: Record<Aard, string> = {
  slaper: 'Hij slaapt. Sluip dichterbij en sta stil als hij opkijkt.',
  schrikachtig: 'Hij schiet telkens weg. Volg hem rustig.',
  nieuwsgierig: 'Hij is nieuwsgierig. Blijf stilstaan, dan komt hij zelf.',
  zwemmer: 'Ga aan de oever staan en beweeg niet.',
};

export class Wild {
  stand: Stand; x: number; z: number; vx = 0; vz = 0; kijktLinks = true;
  argwaan = 0; zichtbaar = 1; bezig = false;
  private u = 1 + Math.random() * 2; private dx: number; private dz: number; private kijktijd = 0; private schijn = false;
  readonly sp: SoortId; readonly aard: Aard; readonly thuis: { x: number; z: number; r: number }; readonly glans: boolean;
  private readonly rnd: () => number;
  constructor(sp: SoortId, aard: Aard, thuis: { x: number; z: number; r: number }, glans = false, rnd: () => number = Math.random) {
    this.sp = sp; this.aard = aard; this.thuis = thuis; this.glans = glans; this.rnd = rnd;
    this.x = this.dx = thuis.x; this.z = this.dz = thuis.z; this.stand = aard === 'slaper' ? 'slaapt' : 'rust';
  }
  get actief() { return this.stand !== 'weg' && this.stand !== 'vlucht'; }
  get beweegt() { return Math.hypot(this.vx, this.vz) > 0.15; }
  afstand(s: { x: number; z: number }) { return Math.hypot(this.x - s.x, this.z - s.z); }
  private mag = (o: Omgeving) => (a: number, b: number) => (this.aard === 'zwemmer' ? o.water(a, b) : o.vrij(a, b));
  private nieuwDoel(o: Omgeving, R = this.thuis.r) {
    for (let i = 0; i < 12; i++) {
      const h = this.rnd() * 6.283, r = Math.sqrt(this.rnd()) * R, x = this.thuis.x + Math.cos(h) * r, z = this.thuis.z + Math.sin(h) * r;
      if (this.mag(o)(x, z)) { this.dx = x; this.dz = z; return; }
    }
  }
  private loop(dt: number, v: number, o: Omgeving, x = this.dx, z = this.dz) {
    const a = x - this.x, b = z - this.z, d = Math.hypot(a, b);
    if (d < 0.12) { this.vx = this.vz = 0; return true; }
    const s = Math.min(d, v * dt), [nx, nz] = o.beweeg(this.x, this.z, (a / d) * s, (b / d) * s, this.mag(o));
    this.vx = (nx - this.x) / Math.max(dt, 1e-4); this.vz = (nz - this.z) / Math.max(dt, 1e-4);
    if (Math.abs(this.vx) > 0.1) this.kijktLinks = this.vx < 0;
    this.x = nx; this.z = nz;
    return Math.hypot(this.vx, this.vz) < v * 0.15;
  }
  /** Zet het wezen terug na een mislukte greep of een gewonnen gevecht. */
  jaagWeg(s: { x: number; z: number }) { const h = Math.atan2(this.z - s.z, this.x - s.x); this.dx = this.x + Math.cos(h) * 9; this.dz = this.z + Math.sin(h) * 9; this.stand = 'vlucht'; this.u = 1.6; this.bezig = false; }
  verdwijn(sec: number) { this.stand = 'weg'; this.zichtbaar = 0; this.u = sec; this.bezig = false; this.argwaan = 0; }

  stap(dt: number, s: Speler, o: Omgeving): Gebeurtenis | null {
    this.u -= dt;
    if (this.bezig) { this.vx = this.vz = 0; return null; }
    if (this.stand === 'weg') {
      this.zichtbaar = 0;
      if (this.u > 0 || Math.hypot(s.x - this.thuis.x, s.z - this.thuis.z) < 9) return null;
      this.nieuwDoel(o); this.x = this.dx; this.z = this.dz; this.argwaan = 0; this.stand = this.aard === 'slaper' ? 'slaapt' : 'rust'; return 'terug';
    }
    if (this.stand === 'vlucht') {
      this.loop(dt, 6.5, o); this.zichtbaar = Math.max(0, Math.min(1, this.u / 0.6));
      if (this.u <= 0) this.verdwijn(18);
      return null;
    }
    this.zichtbaar = Math.min(1, this.zichtbaar + dt * 2);
    const d = this.afstand(s), T = KARAKTER[SOORT[this.sp].el], slaper = this.aard === 'slaper';
    if (d > SLUIPZONE) {                                    // gewoon zijn eigen gang gaan
      this.argwaan = Math.max(0, this.argwaan - dt * 0.4);
      if (slaper) { this.stand = 'slaapt'; this.vx = this.vz = 0; return null; }
      if (this.stand !== 'dwaalt' && this.stand !== 'rust') { this.stand = 'rust'; this.u = 1; }
      if (this.stand === 'rust') { this.vx = this.vz = 0; if (this.u <= 0) { this.nieuwDoel(o); this.stand = 'dwaalt'; this.u = 6; } }
      else if (this.loop(dt, this.aard === 'schrikachtig' ? 2.6 : 1.1, o) || this.u <= 0) { this.stand = 'rust'; this.u = this.aard === 'schrikachtig' ? 0.4 + this.rnd() : 1.5 + this.rnd() * 3; }
      return null;
    }
    // sluipzone: rust, twijfel (?), kijken (!)
    const loopt = s.snelheid > 0.25; let g: Gebeurtenis | null = null;
    if (this.stand === 'slaapt' || this.stand === 'dwaalt') { this.stand = 'rust'; this.u = T.r[0] + this.rnd() * (T.r[1] - T.r[0]) + (slaper ? 0.6 : 0); }
    if (this.stand === 'nadert') {
      if (loopt) { this.stand = 'kijkt'; this.u = T.k; this.kijktijd = 0; this.argwaan += 0.22; g = 'kijk'; }
      else { const v = this.aard === 'zwemmer' ? 1.5 : 1.25; if (this.loop(dt, v, o, s.x, s.z) && this.u < -4) { this.stand = 'rust'; this.u = 2; } }
    } else if (this.stand === 'rust') {
      if (this.aard === 'schrikachtig' && Math.hypot(this.dx - this.x, this.dz - this.z) > 0.2) this.loop(dt, 5.5, o); else this.vx = this.vz = 0;
      if ((this.aard === 'nieuwsgierig' || this.aard === 'zwemmer') && s.stil > 0.9) { this.stand = 'nadert'; this.u = 0; g = 'nadert'; }
      else if (this.u <= 0) { this.stand = 'twijfelt'; this.u = T.t * 0.95; g = 'twijfel'; }
    } else {
      this.vx = this.vz = 0; this.kijktLinks = s.x < this.x;
      if (this.stand === 'twijfelt' && this.u <= 0) {
        if (this.rnd() < T.f && !this.schijn) { this.schijn = true; this.stand = 'rust'; this.u = T.r[0]; }
        else { this.schijn = false; this.stand = 'kijkt'; this.u = T.k * (0.8 + this.rnd() * 0.5); this.kijktijd = 0; g = 'kijk'; }
      } else if (this.stand === 'kijkt') {
        this.kijktijd += dt;
        if (loopt && this.kijktijd > 0.14) this.argwaan += dt * 2.6 * Math.min(1, 0.5 + s.snelheid / 2);
        if (this.u <= 0) {
          this.stand = 'rust'; this.u = T.r[0] + this.rnd() * (T.r[1] - T.r[0]);
          if (this.aard === 'schrikachtig') { this.nieuwDoel(o); g = 'sprong'; }
        }
      }
    }
    if (this.argwaan >= 1) { this.jaagWeg(s); return 'schrik'; }
    if (!loopt) this.argwaan = Math.max(0, this.argwaan - dt * 0.06);
    if (d < (this.aard === 'zwemmer' ? GRIJP_WATER : GRIJP) && this.stand !== 'kijkt') { this.bezig = true; return 'grijp'; }
    return g;
  }
}
