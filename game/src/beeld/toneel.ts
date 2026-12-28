/** Laat een gevecht zien in de 3D-wereld. De regels staan in logica/gevecht.ts. */
import { Vector3 } from 'three';
import { KLEUREN, SOORT, type Element } from '../data/morfjes.ts';
import { MORFJE } from '../data/figuren.ts';
import type { Gevecht, Kant, Keuze, Klank, Oordeel, Toneel } from '../logica/gevecht.ts';
import { beurtUitleg } from '../logica/verhaal.ts';
import type { Morf } from '../logica/team.ts';
import type { Geluid } from '../geluid.ts';
import type { Scherm } from '../ui/scherm.ts';
import type { Camera } from './camera.ts';
import type { Effecten } from './effecten.ts';
import type { Figuur } from './figuur.ts';

export const wacht = (ms: number) => new Promise<void>((r) => setTimeout(r, ms));
export const gevechtsmaat = (fase: number, baas: boolean) => (baas ? 1.62 : [1.62, 1.22, 1][fase]!);
export class GevechtToneel implements Toneel {
  private readonly s: Scherm; private readonly g: Geluid; private readonly c: Camera; private readonly e: Effecten; private readonly f: Record<Kant, Figuur>; private readonly nacht: (aan: boolean) => void;
  constructor(s: Scherm, g: Geluid, c: Camera, e: Effecten, eigen: Figuur, vijand: Figuur, nacht: (aan: boolean) => void) { this.s = s; this.g = g; this.c = c; this.e = e; this.f = { eigen, vijand }; this.nacht = nacht; }
  midden(k: Kant, deel = 0.5) { const f = this.f[k]; return new Vector3(f.plek.x + f.zij, f.plek.y + f.lijf * deel, f.plek.z + 0.15); }
  private scherm(k: Kant, deel = 0.5) { return this.c.naarScherm(this.midden(k, deel)); }
  kies(g: Gevecht, moet: boolean): Promise<Keuze> { if (moet) this.zeg('Wie neemt het over? Dit kost geen beurt.'); else { const u = beurtUitleg(g); if (u || g.tel.beurten) this.zeg(u || 'Jouw beurt.'); } return this.s.keuze(g, moet); }
  ring(doel: Kant, ms: number, verdedigen: boolean, truc: number): Promise<Oordeel> { this.f[doel === 'eigen' ? 'vijand' : 'eigen'].opladen(ms); return this.s.ring(this.scherm(doel), ms, verdedigen, truc); }
  uitval(k: Kant) { const a = this.f[k], b = this.f[k === 'eigen' ? 'vijand' : 'eigen']; a.aanval((b.plek.x - a.plek.x) * 0.48, (b.plek.z - a.plek.z) * 0.48); }
  geraakt(k: Kant, n: number, q: Oordeel | '', geblokt = false) { this.f[k].klap(); this.s.zweef((k === 'eigen' ? (geblokt ? 'Geblokt -' : '-') : '') + n + (q === 'P' ? '!' : ''), k === 'eigen' ? '#ff9c94' : q === 'P' ? '#ffc933' : '#fff', this.scherm(k, 0.8)); if (q === 'P') this.c.schud(0.22); }
  async effect(el: Element | 'stoot', van: Kant, k: number) { this.e.element(el, this.midden(van), this.midden(van === 'eigen' ? 'vijand' : 'eigen'), k); await wacht(260); }
  verzamel(k: Kant, el: Element) { this.e.cirkel(this.midden(k, 0.3), KLEUREN[el], 40, k === 'vijand' ? 1.5 : 1.1, 1.3); this.f[k].plof(1.12, 0.9); }
  zweef(k: Kant, t: string, kleur: string) { this.s.zweef(t, kleur, this.scherm(k, 0.9)); if (t === 'PARADE!') this.e.uiteen(this.midden(k), KLEUREN.ijs, 14, 0.8); }
  groot(t: string, kleur?: string) { this.s.groot(t, kleur); if (t === 'GEBROKEN!') this.e.uiteen(this.midden('vijand'), ['#ffffff', '#bcd4e6', '#7fa8c4'], 34, 1.4); }
  zeg(t: string) { this.s.zeg(t); } schud(k: number) { this.c.schud(k); } klank(k: Klank) { this.g.gevecht(k); } bijwerken(g: Gevecht) { this.s.gevecht(g); } oerkracht(m: Morf) { return this.s.oerkracht(m); } wacht(ms: number) { return wacht(ms); }
  async fase2(g: Gevecht) { this.g.muziek('fase2'); this.nacht(true); this.c.schud(1); this.e.uiteen(this.midden('vijand'), KLEUREN[SOORT[g.vijand.sp].el], 70, 2); this.f.vijand.flits('#ff6a4a', 1); this.groot('FASE 2', '#ff6a52'); this.g.beving(); this.zeg('Zijn pantser herstelt. Nu wordt hij boos!'); await wacht(1400); }
  uitgeput(k: Kant) { const f = this.f[k]; f.plof(1.3, 0.55); const t0 = performance.now(), stap = () => { const p = Math.min(1, (performance.now() - t0) / 420); f.dekking = 1 - p; if (p < 1) requestAnimationFrame(stap); }; stap(); this.e.uiteen(this.midden(k, 0.4), k === 'vijand' ? ['#8ff5d2', '#ffffff', '#ffe27a'] : ['#8fa3a0', '#c9d6d2', '#ffffff'], 26, 1); }
  async gewisseld(g: Gevecht) { const m = g.ik.m, f = this.f.eigen; f.wissel(MORFJE[m.sp], m.glans); f.grootte = gevechtsmaat(SOORT[m.sp].fase, false); f.dekking = 1; f.plof(0.6, 1.4); this.e.uiteen(this.midden('eigen'), ['#ffffff', '#8ff5d2'], 16, 0.8); this.zeg(SOORT[m.sp].naam + ' neemt het over!'); await wacht(480); }
}
