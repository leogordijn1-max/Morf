import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { Gevecht, type GevechtOpties, type Keuze, type Oordeel, type Toneel } from '../src/logica/gevecht.ts';
import { evolueer, kanEvolueren, maakMorf, nieuweVerzameling, teamVan, voegToe } from '../src/logica/team.ts';
import { SLUIPSNELHEID, Wild } from '../src/logica/gedrag.ts';
import { Veld, type VeldInfo } from '../src/logica/veld.ts';
import { doel, nieuweVoortgang, vindLicht } from '../src/logica/opdracht.ts';
import type { SoortId } from '../src/data/morfjes.ts';

const niks = () => {}, dicht = async () => {};
/** Speelt met een vaste kans op perfect en goed. */
const speler = (perfect: number, goed: number, rnd: () => number): Toneel => ({
  kies: async (g, moet): Promise<Keuze> => { if (moet) return { soort: 'wissel', naar: g.team.findIndex((v) => v.hp > 0) }; return { soort: g.oer >= 100 ? 'oer' : g.ik.energie >= 2 ? 'el' : 'tik' }; },
  ring: async (): Promise<Oordeel> => { const r = rnd(); return r < perfect ? 'P' : r < perfect + goed ? 'G' : 'M'; },
  uitval: niks, geraakt: niks, effect: dicht, verzamel: niks, zweef: niks, groot: niks, zeg: niks, schud: niks, klank: niks, bijwerken: niks, oerkracht: dicht, fase2: dicht, uitgeput: niks, gewisseld: dicht, wacht: dicht,
});
const zaad = (s: number) => () => { s = (s * 1664525 + 1013904223) % 4294967296; return s / 4294967296; };
async function winkans(start: SoortId, team: [SoortId, number][], o: GevechtOpties, p: number, g: number) {
  let w = 0, beurten = 0;
  for (let i = 0; i < 200; i++) { const v = nieuweVerzameling(); for (const [s, l] of [[start, team[0]![1]] as [SoortId, number], ...team.slice(1)]) voegToe(v, maakMorf(v, s, l)); const b = new Gevecht(teamVan(v), o, speler(p, g, zaad(i * 77 + 5))); if (await b.speel() === 'gewonnen') w++; beurten += b.tel.beurten; }
  return { kans: w / 200, beurten: beurten / 200 };
}
test('balans: eerste gevecht en de Vorst', async () => {
  const r: Record<string, unknown> = {};
  for (const s of ['kooltje', 'drupsel', 'sprietje'] as SoortId[]) {
    const klein: GevechtOpties = { vijand: { sp: 'klinklarf', lv: 4 }, trap: 2, moeilijkheid: 1 }, vorst: GevechtOpties = { vijand: { sp: 'knopbeer', lv: 6 }, baas: true, trap: 4, moeilijkheid: 1 };
    const a = await winkans(s, [[s, 4], ['vonkkuiken', 4]], klein, 0.3, 0.45), b = await winkans(s, [[s, 6], ['vonkkuiken', 5], ['klinklarf', 5]], vorst, 0.4, 0.4), slecht = await winkans(s, [[s, 6], ['vonkkuiken', 5]], vorst, 0.05, 0.3);
    r[s] = { eerste: a, vorst: b, vorstSlecht: slecht };
    assert.ok(a.kans > 0.8, `${s} eerste gevecht ${a.kans}`);
    assert.ok(b.kans > 0.5, `${s} vorst ${b.kans}`);
    assert.ok(slecht.kans < b.kans);
  }
  console.log(JSON.stringify(r));
});
test('dubbele komen op een stapel en evolutie houdt de plek in het team', () => {
  const v = nieuweVerzameling(), a = voegToe(v, maakMorf(v, 'sprietje', 6)); voegToe(v, maakMorf(v, 'vonkkuiken', 3)); voegToe(v, maakMorf(v, 'sprietje', 3));
  assert.equal(a.aantal, 2); assert.ok(kanEvolueren(a));
  const n = evolueer(v, a); assert.equal(n.sp, 'knopbeer'); assert.equal(v.team[0], n.id); assert.equal(v.mon.length, 3);
});
test('opdracht loopt door', () => {
  const v = nieuweVoortgang(); assert.equal(vindLicht(v, 'kring'), false); assert.ok(!v.lichten.kring);
  v.fase = 'zoek'; assert.equal(vindLicht(v, 'kring'), false); assert.equal(vindLicht(v, 'kring'), false); assert.match(doel(v), /1\/3/); vindLicht(v, 'ruine'); assert.equal(vindLicht(v, 'berken'), true); assert.equal(v.fase, 'terug');
});
const w = JSON.parse(fs.readFileSync(new URL('../public/wereld/wereld.json', import.meta.url), 'utf8')) as VeldInfo & { plekken: Record<string, [number, number, number]> };
const buf = fs.readFileSync(new URL('../public/wereld/veld.bin', import.meta.url)), veld = new Veld(w, buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength) as ArrayBuffer);
test('alle plekken zijn begaanbaar en verbonden', () => {
  const zien = new Set<string>(), rij: [number, number][] = [[0, -6]], k = (x: number, z: number) => `${Math.round(x * 4)},${Math.round(z * 4)}`;
  while (rij.length) { const [x, z] = rij.pop()!; if (zien.has(k(x, z)) || !veld.vrij(x, z)) continue; zien.add(k(x, z)); rij.push([x + 0.25, z], [x - 0.25, z], [x, z + 0.25], [x, z - 0.25]); }
  for (const [n, [x, z]] of Object.entries(w.plekken)) assert.ok(zien.has(k(x, z)), n + ' onbereikbaar');
  assert.ok(!veld.vrij(-6, -28), 'beek'); assert.ok(veld.vrij(1, -27), 'brug');
});
test('je kunt nooit buiten het begaanbare deel komen', () => {
  const r = zaad(3); let x = 0, z = -6;
  for (let i = 0; i < 20000; i++) { const h = Math.floor(i / 40) * 2.4 + r(); [x, z] = veld.beweeg(x, z, Math.cos(h) * 0.12, Math.sin(h) * 0.12); assert.ok(veld.vrij(x, z)); }
});
test('sluipen: stilstaan bij ! is veilig, doorlopen jaagt weg', () => {
  const open = { vrij: () => true, water: () => true, beweeg: (x: number, z: number, a: number, b: number): [number, number] => [x + a, z + b] };
  const speel = (slim: boolean, sp: SoortId, aard: 'slaper' | 'schrikachtig' | 'nieuwsgierig' | 'zwemmer', n: number) => {
    const c = new Wild(sp, aard, { x: 0, z: 0, r: 2 }, false, zaad(n)); const s = { x: 5.5, z: 0, snelheid: 0, stil: 0 };
    for (let i = 0; i < 60 * 60; i++) { const stil = slim && (c.stand === 'kijkt' || c.stand === 'twijfelt' || c.stand === 'nadert' || aard === 'nieuwsgierig' || aard === 'zwemmer'); s.snelheid = stil ? 0 : SLUIPSNELHEID; s.stil = stil ? s.stil + 1 / 60 : 0; if (!stil) { const d = c.afstand(s) || 1; s.x += ((c.x - s.x) / d) * SLUIPSNELHEID / 60; s.z += ((c.z - s.z) / d) * SLUIPSNELHEID / 60; } const g = c.stap(1 / 60, s, open); if (g === 'grijp' || g === 'schrik') return g; }
    return 'niets';
  };
  const uit: Record<string, string> = {};
  for (const [sp, a] of [['sprietje', 'slaper'], ['vonkkuiken', 'schrikachtig'], ['klinklarf', 'nieuwsgierig'], ['gifvisje', 'zwemmer']] as [SoortId, 'slaper'][]) { const t = (s: boolean) => Array.from({ length: 40 }, (_, i) => speel(s, sp, a, i * 31 + 7)).filter((x) => x === 'grijp').length; const slim = t(true), dom = t(false); uit[sp] = `slim ${slim}/40, rennen ${dom}/40`; assert.ok(slim >= 34, `${sp} slim ${slim}`); }
  console.log(JSON.stringify(uit));
});
test('over de stapstenen lopen lukt zonder ergens achter te haken', () => {
  const s = [...veld.i.stapstenen].sort((a, b) => a[0] - b[0]), heen = [...s, [15.4, -28.1]] as [number, number][];
  for (const route of [heen, [...heen].reverse()]) for (const af of [-0.35, 0, 0.35]) {
    let [x, z] = route[0]!;
    for (const [a, b] of route.slice(1)) { const bz = b + (veld.vrij(a, b + af) ? af : 0); let n = 0; while (Math.hypot(a - x, bz - z) > 0.45) { const d = Math.hypot(a - x, bz - z); [x, z] = veld.beweeg(x, z, ((a - x) / d) * 0.068, ((bz - z) / d) * 0.068); assert.ok(++n < 300, `vast bij ${x.toFixed(2)},${z.toFixed(2)} richting ${a},${bz}`); } }
  }
});
test('met acht richtingen kom je op elke route door het bos', () => {
  const q = 0.5, k = (a: number, b: number) => a + ',' + b, r = zaad(7), P = [...Object.values((veld.i as unknown as { plekken: Record<string, [number, number]> }).plekken), [13.5, -28.4], [15.4, -28.1]] as [number, number][];
  const pad = (x: number, z: number, tx: number, tz: number) => {
    const s = [Math.round(x / q), Math.round(z / q)] as [number, number], rij = [s], van = new Map<string, [number, number] | null>([[k(...s), null]]); let best = s, bd = 1e9;
    for (let i = 0; i < rij.length; i++) { const [a, c] = rij[i]!, d = Math.hypot(a * q - tx, c * q - tz); if (d < bd) { bd = d; best = rij[i]!; } if (d < 0.4) break; for (const [e, f] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) { const n: [number, number] = [a + e, c + f]; if (van.has(k(...n)) || !veld.vrij(n[0] * q, n[1] * q)) continue; van.set(k(...n), rij[i]!); rij.push(n); } }
    const p: [number, number][] = []; for (let n: [number, number] | null | undefined = best; n; n = van.get(k(...n))) p.unshift([n[0] * q, n[1] * q]); return p;
  };
  let [x, z] = P[0]!;
  for (let i = 0; i < 300; i++) {
    const [tx, tz] = P[Math.floor(r() * P.length)]!; if (!veld.vrij(tx, tz)) continue; const p = pad(x, z, tx, tz);
    for (const [a, b] of p) { let n = 0, h = 0; while (Math.hypot(a - x, b - z) > 0.4) { if (n % 12 === 0) h = Math.round(Math.atan2(b - z, a - x) / (Math.PI / 4)) * (Math.PI / 4); [x, z] = veld.beweeg(x, z, Math.cos(h) * 0.068, Math.sin(h) * 0.068); assert.ok(++n < 200, `vast bij ${x.toFixed(2)},${z.toFixed(2)} naar ${a},${b}`); } }
  }
});
