/** Hoogte, water en botsing van een gebied. x = rechts, z = naar de camera toe. */
export interface VeldInfo { x0: number; y0: number; bx: number; by: number; stap: number; nx: number; ny: number; cel: number; cx: number; cy: number; stapstenen: [number, number][]; brug: [number, number] }
export class Veld {
  private readonly h: Uint16Array; private readonly c: Uint8Array; readonly i: VeldInfo;
  /** Losse obstakels die kunnen verdwijnen, zoals de slapende kei. */
  blok: { id: string; x: number; z: number; r: number }[] = [];
  constructor(i: VeldInfo, data: ArrayBuffer) { this.i = i; this.h = new Uint16Array(data, 0, i.nx * i.ny); this.c = new Uint8Array(data, i.nx * i.ny * 2, i.cx * i.cy); }
  terrein(x: number, z: number) {
    const { x0, y0, stap, nx, ny } = this.i, u = Math.min(nx - 1.001, Math.max(0, (x - x0) / stap)), v = Math.min(ny - 1.001, Math.max(0, (-z - y0) / stap)), i = u | 0, j = v | 0, a = u - i, b = v - j, g = (p: number, q: number) => this.h[q * nx + p]! / 1000 - 2;
    return (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b;
  }
  opBrug(x: number, z: number) { return Math.abs(x - this.i.brug[0]) < 1.05 && Math.abs(z - this.i.brug[1]) < 2.75; }
  opSteen(x: number, z: number) { return this.i.stapstenen.some(([a, b]) => Math.hypot(x - a, z - b) < 0.75); }
  /** Hoogte waarop je staat: brug en stapstenen tellen mee. */
  hoogte(x: number, z: number) {
    const t = this.terrein(x, z);
    if (this.opBrug(x, z)) return Math.max(t, 0.22 + 0.3 * Math.max(0, 1 - ((2 * (z - this.i.brug[1])) / 5.2) ** 2));
    return this.opSteen(x, z) ? Math.max(t, -0.13) : t;
  }
  private cel(x: number, z: number) { const { x0, y0, cel, cx, cy } = this.i, i = Math.floor((x - x0) / cel), j = Math.floor((-z - y0) / cel); return i < 0 || j < 0 || i >= cx || j >= cy ? 0 : this.c[j * cx + i]!; }
  vrij(x: number, z: number) { return (this.cel(x, z) & 1) === 1 && !this.blok.some((b) => Math.hypot(x - b.x, z - b.z) < b.r); }
  water(x: number, z: number) { return (this.cel(x, z) & 2) === 2 && !this.opBrug(x, z); }
  ondergrond(x: number, z: number): 'hout' | 'steen' | 'gras' { return this.opBrug(x, z) ? 'hout' : this.opSteen(x, z) || Math.hypot(x + 11, z + 19.4) < 3.4 || Math.hypot(x, z + 47.5) < 4.2 ? 'steen' : 'gras'; }
  /** Beweegt en glijdt langs obstakels. Kleine stappen, dus je schiet nergens doorheen. */
  beweeg(x: number, z: number, dx: number, dz: number, mag = (a: number, b: number) => this.vrij(a, b)): [number, number] {
    const n = Math.max(1, Math.ceil(Math.hypot(dx, dz) / 0.1)), sx = dx / n, sz = dz / n;
    for (let i = 0; i < n; i++) {
      if (mag(x + sx, z + sz)) { x += sx; z += sz; continue; }
      // zoek de kant waar het eerst weer open is, zodat je om hoekjes heen loopt in plaats van heen en weer te trillen
      const l = Math.hypot(sx, sz) || 1, ux = sx / l, uz = sz / l; let kant = 1, open = false;
      zoek: for (let o = 0.1; o < 0.95; o += 0.1) for (const k of [1, -1]) if (mag(x - uz * o * k, z + ux * o * k) && mag(x - uz * o * k + ux * 0.25, z + ux * o * k + uz * 0.25)) { kant = k; open = true; break zoek; }
      let ok = false;
      for (const h of open ? [0.4, 0.8, 1.2, 1.5, 1.7, -0.4, -0.8, -1.2] : [0.4, -0.4, 0.8, -0.8, 1.2, -1.2]) {
        const c = Math.cos(h), t = Math.sin(h * kant), m = open ? Math.max(c, 0.35) : c, a = (sx * c - sz * t) * m, b = (sx * t + sz * c) * m;
        if (mag(x + a, z + b)) { x += a; z += b; ok = true; break; }
      }
      if (!ok) break;
    }
    return [x, z];
  }
}
