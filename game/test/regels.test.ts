import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { Gevecht, type GevechtOpties, type Keuze, type Oordeel, type Toneel } from '../src/logica/gevecht.ts';
import { evolueer, groei, groeiKandidaten, groeilicht, kanEvolueren, maakMorf, nieuweVerzameling, teamVan, voegToe } from '../src/logica/team.ts';
import { SLUIPSNELHEID, Wild } from '../src/logica/gedrag.ts';
import { Veld, type VeldInfo } from '../src/logica/veld.ts';
import { doel, geefGloed, nieuweVoortgang, vindLicht, type Licht, type Voortgang } from '../src/logica/opdracht.ts';
import { beurtUitleg, naWild, verhaalGevecht, verliesTip, type VerhaalId } from '../src/logica/verhaal.ts';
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
/** Speelt met vaste oordelen en schrijft alles op wat de speler merkt: leven, schade en ringduur. */
async function verslag(o: GevechtOpties, team: [SoortId, number][], kies: (g: Gevecht) => Keuze['soort'], q: (n: number, verdedigen: boolean) => Oordeel) {
  const v = nieuweVerzameling(), r: unknown[] = []; for (const [s, l] of team) voegToe(v, maakMorf(v, s, l)); let n = 0, g!: Gevecht;
  const t: Toneel = { ...speler(0, 0, () => 0), kies: async (x, moet) => { r.push([x.vijand.hp, x.pantser, ...x.komend.map((k) => x.schadeVan(k)), beurtUitleg(x)]); return moet ? { soort: 'wissel', naar: x.team.findIndex((y) => y.hp > 0) } : ({ soort: kies(x) } as Keuze); }, ring: async (_d, ms, verdedigen) => { const oordeel = q(n++, verdedigen); r.push([ms, verdedigen, oordeel]); return oordeel; }, geraakt: (wie, schade) => { r.push([wie, schade]); } };
  g = new Gevecht(teamVan(v), o, t); r.unshift(g.vijand.max); const uit = await g.speel(); return { uit, r, g };
}
const mix = (g: Gevecht): Keuze['soort'] => (g.oer >= 100 ? 'oer' : g.ik.energie >= 2 ? 'el' : 'tik');
test('verhaalgevechten zijn even zwaar na nul of vier ruime zeges', async () => {
  let na = 1; for (let i = 0; i < 4; i++) na = naWild(na, 'gewonnen', 1); assert.ok(na > 1.3); assert.equal(naWild(1.79, 'gewonnen', 1), 1.8); assert.equal(naWild(0.75, 'verloren', 0), 0.7); assert.equal(naWild(1.2, 'gestopt', 1), 1.2);
  // het verhaalgevecht krijgt de opgeslagen waarde niet eens mee; spel.ts gebruikt alleen deze functie
  const spel = fs.readFileSync(new URL('../src/spel.ts', import.meta.url), 'utf8'); assert.match(spel, /o\.verhaal \? verhaalGevecht\(o\.verhaal, hulp\) : \{ vijand: o\.wild!, trap: 1, moeilijkheid: this\.stand\.moeilijkheid \}/);
  for (const id of ['wachter', 'vorst'] as VerhaalId[]) for (const s of ['kooltje', 'drupsel', 'sprietje'] as SoortId[]) {
    const team: [SoortId, number][] = [[s, 5], ['klinklarf', 5], ['vonkkuiken', 5]], q = (n: number): Oordeel => (n % 5 === 0 ? 'P' : n % 5 === 4 ? 'M' : 'G');
    assert.deepEqual((await verslag(verhaalGevecht(id), team, mix, q)).r, (await verslag(verhaalGevecht(id), team, mix, q)).r);
    const gewoon = await verslag(verhaalGevecht(id), team, mix, q), hulp = await verslag(verhaalGevecht(id, true), team, mix, q); assert.ok(hulp.g.vijand.max < gewoon.g.vijand.max); assert.ok(hulp.g.schadeVan('tik') <= gewoon.g.schadeVan('tik')); assert.ok(hulp.g.hulp && !gewoon.g.hulp);
  }
});
test('de baas is met elke starter te doen, en voorbereiden loont', async () => {
  const kans = async (team: [SoortId, number][], p: number, g: number) => (await winkans(team[0]![0], team, verhaalGevecht('vorst'), p, g)).kans, evo = { kooltje: 'smeulvos', drupsel: 'plonsotter', sprietje: 'knopbeer' } as const, uit: Record<string, number[]> = {};
  for (const s of ['kooltje', 'drupsel', 'sprietje'] as const) {
    const zonder = await kans([[s, 5], ['klinklarf', 5], ['vonkkuiken', 5]], 0.2, 0.6), met = await kans([[evo[s], 6], ['klinklarf', 5], ['vonkkuiken', 5]], 0.2, 0.6), gif = await kans([[evo[s], 6], ['gifvisje', 5], ['klinklarf', 5]], 0.2, 0.6), geoefend = await kans([[s, 5], ['klinklarf', 5], ['vonkkuiken', 5]], 0.35, 0.5);
    uit[s] = [zonder, met, gif, geoefend]; assert.ok(zonder > 0.25 && zonder < 0.8, `${s} zonder ${zonder}`); assert.ok(met > zonder + 0.08, `${s} evolutie ${zonder} -> ${met}`); assert.ok(gif > 0.65, `${s} met gifvisje ${gif}`); assert.ok(geoefend > 0.75, `${s} geoefend ${geoefend}`);
  }
  console.log(JSON.stringify(uit));
});
test('een breuk geeft een beurt rust en één klap op open pantser', async () => {
  const stand: string[] = []; let zag = 0;
  await verslag(verhaalGevecht('vorst'), [['kooltje', 6], ['klinklarf', 6]], (g) => { stand.push((g.gebroken ? 'open' : 'dicht') + g.pantser); if (g.gebroken) { zag++; assert.match(beurtUitleg(g), /open/); } return mix(g); }, (_n, verdedigen) => (verdedigen ? 'G' : 'P'));
  assert.ok(zag > 0); for (let i = 1; i < stand.length; i++) assert.ok(!(stand[i]!.startsWith('open') && stand[i - 1]!.startsWith('open')), 'het pantser blijft maar één beurt open'); assert.ok(stand.every((s) => s.startsWith('open') ? s === 'open0' : s !== 'dicht0'));
});
test('uitleg bij je beurt en één tip na verlies', async () => {
  const g = (await verslag(verhaalGevecht('vorst'), [['drupsel', 5], ['klinklarf', 5], ['vonkkuiken', 5]], () => 'tik', () => 'M')).g; assert.match(verliesTip(g), /pantser brak niet/);
  g.team[1]!.hp = g.team[2]!.hp = 1; g.stap = g.patroon.indexOf('laad'); g.gebroken = false; g.pantser = 4; assert.equal(beurtUitleg(g), 'Hij gaat opladen. Nog 4 pantser. Wisselen kost je beurt.'); g.stap++; assert.equal(beurtUitleg(g), 'RAMP komt! Nog 4 pantser. Wisselen kost je beurt.'); g.team[1]!.hp = g.team[2]!.hp = 0; assert.ok(!beurtUitleg(g).includes('Wisselen'));
  g.oer = 100; assert.match(verliesTip(g), /oerkracht was nog vol/); g.tel.oerGemist = 1; assert.match(verliesTip(g), /dubbele schade/); g.gebroken = true; assert.match(beurtUitleg(g), /Oerkracht doet nu dubbele/);
  const rnd = zaad(9), oer = await verslag(verhaalGevecht('vorst'), [['drupsel', 5], ['klinklarf', 5], ['vonkkuiken', 5]], (x) => (x.ik.energie >= 2 ? 'el' : 'tik'), () => (rnd() < 0.3 ? 'P' : 'G')); if (oer.uit === 'verloren') assert.match(verliesTip(oer.g), /oerkracht/);
  assert.ok(!/<|undefined/.test(verliesTip(oer.g)));
});
test('dubbele komen op een stapel en evolutie houdt de plek in het team', () => {
  const v = nieuweVerzameling(), a = voegToe(v, maakMorf(v, 'sprietje', 6)); voegToe(v, maakMorf(v, 'vonkkuiken', 3)); voegToe(v, maakMorf(v, 'sprietje', 3));
  assert.equal(a.aantal, 2); assert.ok(kanEvolueren(a));
  const n = evolueer(v, a); assert.equal(n.sp, 'knopbeer'); assert.equal(v.team[0], n.id); assert.equal(v.mon.length, 3);
});
test('evolueren kost geen teamplek als de nieuwe vorm er al is', () => {
  const v = nieuweVerzameling(), a = voegToe(v, maakMorf(v, 'sprietje', 6)); voegToe(v, maakMorf(v, 'knopbeer', 6)); voegToe(v, maakMorf(v, 'klinklarf', 5)); const r = voegToe(v, maakMorf(v, 'gifvisje', 5)); a.daden.par = 7;
  const n = evolueer(v, a); assert.equal(n.aantal, 2); assert.equal(n.daden.par, 7); assert.equal(v.team.length, 3); assert.equal(v.team[0], n.id); assert.ok(v.team.includes(r.id)); assert.equal(teamVan(v).length, 3);
});
test('groeilicht: één keer, in elke volgorde van lichtjes', () => {
  const L: Licht[] = ['kring', 'ruine', 'berken'];
  for (const a of L) for (const b of L) for (const c of L) { if (new Set([a, b, c]).size < 3) continue;
    const v = nieuweVoortgang(); v.fase = 'zoek'; vindLicht(v, a); vindLicht(v, a); assert.equal(v.gloed, undefined); vindLicht(v, b); assert.equal(v.gloed, 'open'); v.gloed = 'klaar'; assert.equal(vindLicht(v, c), true); assert.equal(v.gloed, 'klaar'); geefGloed(v); assert.equal(v.gloed, 'klaar');
  }
});
test('groeilicht in een oud opgeslagen spel', () => {
  const oud = (fase: Voortgang['fase'], n: number) => { const v = JSON.parse(JSON.stringify({ fase, lichten: Object.fromEntries((['kring', 'ruine', 'berken'] as const).slice(0, n).map((l) => [l, 1])), kist: false, uitleg: {} })) as Voortgang; geefGloed(v); return v.gloed; };
  assert.equal(oud('zoek', 1), undefined); assert.equal(oud('zoek', 2), 'open'); assert.equal(oud('terug', 3), 'open'); assert.equal(oud('ontwaakt', 3), 'open'); assert.equal(oud('bevrijd', 3), undefined); assert.equal(oud('klaar', 3), undefined);
});
test('groeilicht laat precies één Morfje groeien en bewaakt stapel en team', () => {
  for (const [s, naar] of [['kooltje', 'smeulvos'], ['drupsel', 'plonsotter'], ['sprietje', 'knopbeer']] as [SoortId, SoortId][]) {
    const v = nieuweVerzameling(), m = voegToe(v, maakMorf(v, s, 4)); voegToe(v, maakMorf(v, 'vonkkuiken', 5)); assert.deepEqual(groeiKandidaten(v), [m]); const n = groeilicht(v, m); assert.equal(n.sp, naar); assert.equal(n.lv, 6); assert.equal(v.team[0], n.id); assert.equal(v.team.length, 2); assert.equal(groeiKandidaten(v).length, 0); assert.equal(groeilicht(v, n), n); assert.equal(groeilicht(v, m), m); assert.equal(v.mon.length, 2);
  }
  // stapel van drie: één groeit, twee blijven op hun eigen level; glans is een eigen stapel
  const v = nieuweVerzameling(), m = maakMorf(v, 'sprietje', 5); m.aantal = 3; voegToe(v, m); const g = voegToe(v, maakMorf(v, 'sprietje', 3, true)); assert.deepEqual(groeiKandidaten(v), [m, g]);
  const n = groeilicht(v, m); assert.deepEqual([n.lv, n.aantal, m.lv, m.aantal], [6, 1, 5, 2]); assert.ok(v.mon.includes(m)); const ng = groeilicht(v, g); assert.ok(ng.glans && ng !== n); assert.ok(!v.mon.some((x) => x.sp === 'sprietje' && kanEvolueren(x)));
  // een sterker Morfje zakt nooit
  const w2 = nieuweVerzameling(), h = voegToe(w2, maakMorf(w2, 'drupsel', 8)); assert.equal(groeilicht(w2, h).lv, 8); groei(w2, 5); assert.equal(w2.mon[0]!.lv, 8);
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
