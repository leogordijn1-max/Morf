/** Volgt de speler schuin van boven en zakt voor een gevecht naar een laag zijaanzicht. */
import { PerspectiveCamera, Vector3 } from 'three';
import { U } from './gedeeld.ts';
const zacht = (t: number) => t * t * t * (t * (t * 6 - 15) + 10), mix = (a: number, b: number, t: number) => a + (b - a) * t;
export class Camera {
  readonly cam = new PerspectiveCamera(40, 0.5, 0.5, 70); readonly doel = new Vector3(); readonly kijk = new Vector3();
  private k = 0; private wil = 0; private readonly arena = new Vector3(); private schok = 0; private zoom = 1; zoomDoel = 1; private readonly voor = { x: 0, z: 0 }; private readonly los = new Vector3(); private losK = 0; private losDoel = 0;
  private w = 1; private h = 1; private onder = 0; tijdGevecht = 1.25; private cine = 0; cineDoel = 0; /** van de plek waar je bent: afstand en hoe ver hij naar de horizon kantelt */ plekZoom = 1; plekKantel = 0;
  maat(w: number, h: number) { this.w = w; this.h = h; this.cam.aspect = w / h; }
  spring(x: number, y: number, z: number) { this.doel.set(x, y, z); this.kijk.copy(this.doel); }
  naarGevecht(a: Vector3, onder: number) { this.arena.copy(a); this.onder = onder; this.wil = 1; }
  naarWereld() { this.wil = 0; }
  /** Kijk even ergens anders heen (ontdekking), terug met null. */
  toon(p: Vector3 | null) { if (p) { this.los.copy(p); this.losDoel = 1; } else this.losDoel = 0; }
  schud(k: number) { this.schok = Math.max(this.schok, k); }
  get overgang() { return this.k; }
  /** hoe sterk iets bijzonders in beeld is (0..1): dan mag de achtergrond onscherp worden */ get nadruk() { return Math.max(this.losK * (1 - this.k), this.k * 0.55); }
  /** afstand tot waar het om draait */ get scherp() { return this.cam.position.distanceTo(U.kijkpunt.value); }
  werkBij(dt: number, vx: number, vz: number) {
    this.k = this.wil > this.k ? Math.min(1, this.k + dt / this.tijdGevecht) : Math.max(0, this.k - dt / 0.95); const e = zacht(this.k);
    const r = 1 - Math.exp(-dt * 5), v = this.voor; v.x += (vx * 0.42 - v.x) * (1 - Math.exp(-dt * 2.2)); v.z += (vz * 0.34 - v.z) * (1 - Math.exp(-dt * 2.2)); this.losK += (this.losDoel - this.losK) * (1 - Math.exp(-dt * 2.4)); this.zoom += (this.zoomDoel * this.plekZoom * (1 - 0.24 * this.losDoel) - this.zoom) * (1 - Math.exp(-dt * 2.5)); this.cine += (this.cineDoel - this.cine) * (1 - Math.exp(-dt * 1.6));
    const l = this.losK, tx = mix(this.doel.x + v.x, this.los.x, l), ty = mix(this.doel.y, this.los.y, l), tz = mix(this.doel.z + v.z, this.los.z, l); this.kijk.x += (tx - this.kijk.x) * r; this.kijk.y += (ty - this.kijk.y) * r * 0.6; this.kijk.z += (tz - this.kijk.z) * r;
    const breed = this.w / this.h, helling = mix(0.84 - this.plekKantel - 0.10 * this.losK, 0.17, e) - this.cine * 0.3, afst = mix(14.6 * this.zoom * (breed > 1 ? 0.86 : 1), breed > 0.8 ? 7.6 : 9.6 + Math.max(0, 0.5 - breed) * 11, e) - this.cine * 3, fov = mix(42, 50, e);
    const x = mix(this.kijk.x, this.arena.x, e), y = mix(this.kijk.y + 0.7, this.arena.y + 1.25, e), z = mix(this.kijk.z - 0.5, this.arena.z, e), zij = Math.sin(e * Math.PI) * 1.8; this.schok = Math.max(0, this.schok - dt * 1.9); const s = this.schok * this.schok * 0.5, t = U.tijd.value;
    const c = this.cam; c.fov = fov; c.position.set(x + zij + Math.sin(t * 71) * s, y + Math.sin(helling) * afst + Math.sin(t * 57) * s, z + Math.cos(helling) * afst); c.lookAt(x + Math.sin(t * 71) * s * 0.5, y, z);
    c.setViewOffset(this.w, this.h, 0, this.onder * e + this.h * 0.035 * (1 - e), this.w, this.h); c.updateMatrixWorld();
    U.kijkpunt.value.set(x, y, z); U.oog.value.copy(c.position); U.gevecht.value = e; U.vlak.value = afst - 1.9; U.helling.value = 1 / Math.max(0.55, Math.cos(helling)); U.mistbereik.value.set(mix(17 * Math.max(1, this.zoom), 13, e), mix(35 * Math.max(1, this.zoom), 40, e));
  }
  naarScherm(p: Vector3): [number, number] { const q = p.clone().project(this.cam); return [(q.x * 0.5 + 0.5) * this.w, (-q.y * 0.5 + 0.5) * this.h]; }
}
