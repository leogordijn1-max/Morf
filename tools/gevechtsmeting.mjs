// Speelt duizenden gevechten met de echte regels, zonder beeld. Vaste zaden, dus altijd dezelfde uitkomst.
// node tools/gevechtsmeting.mjs [map met spelbron, standaard game/src] [moeilijkheid] [--json]
// Zo vergelijk je met een oudere versie: git archive <commit> game/src | tar -x -C .werk/oud, en geef dan .werk/oud/game/src mee.
import path from 'node:path'; import { pathToFileURL } from 'node:url';
const args = process.argv.slice(2).filter((a) => a !== "--json"), json = process.argv.includes('--json'), bron = path.resolve(args[0] ?? 'game/src'), m = args[1] === undefined ? undefined : +args[1], N = 200;
const haal = (f) => import(pathToFileURL(path.join(bron, 'logica', f)).href), { Gevecht } = await haal('gevecht.ts'), { maakMorf, nieuweVerzameling } = await haal('team.ts');
const EVO = { kooltje: 'smeulvos', drupsel: 'plonsotter', sprietje: 'knopbeer' };
/** Kans op perfect en goed per ring. "gewoon" is de verdeling uit GAMEPLAY_AUDIT.md. */
export const HAND = { gewoon: [0.2, 0.6], geoefend: [0.35, 0.5] };
const zwakst = (g) => g.team.findIndex((v) => v.hp > 0);
export const STIJL = {
  tik: () => 'tik',
  mix: (g) => (g.oer >= 100 ? 'oer' : g.ik.energie >= 2 ? 'el' : 'tik'),
  // wacht met oerkracht op een breuk of een RAMP die hij ermee kan breken, en laadt als de vijand hapert
  slim: (g) => { const k = g.zet, laadt = k === 'laad' || k === 'ult', vol = g.oer >= 100; if (g.gebroken) return vol ? 'oer' : g.ik.energie >= 2 ? 'el' : 'tik'; if (vol && ((laadt && g.pantser <= 3) || g.vijand.hp < g.vijand.max * 0.15 || g.ik.hp < g.ik.max * 0.3)) return 'oer'; if (k === 'rust' && g.ik.energie < 3) return 'foc'; return g.ik.energie >= 2 ? 'el' : 'tik'; },
};
export async function meet({ team, vijand, stijl, hand, moeilijkheid = m ?? vijand.moeilijkheid ?? 1 }) {
  let win = 0, beurten = 0, breuk = 0, over = 0; const [P, G] = HAND[hand];
  for (let i = 1; i <= N; i++) {
    let zaad = i * 1027, n = 0; const v = nieuweVerzameling(), t = new Proxy({ kies(g, moet) { if (++n > 200) throw Error('blijft hangen'); return moet ? { soort: 'wissel', naar: zwakst(g) } : { soort: STIJL[stijl](g) }; }, ring() { zaad = (Math.imul(zaad, 1664525) + 1013904223) >>> 0; const r = zaad / 4294967296; return r < P ? 'P' : r < P + G ? 'G' : 'M'; } }, { get: (a, k) => a[k] ?? (() => {}) });
    const g = new Gevecht(team.map(([s, l]) => maakMorf(v, s, l)), { ...vijand, moeilijkheid }, t); if (await g.speel() === 'gewonnen') win++; else over += g.vijand.hp / g.vijand.max; beurten += g.tel.beurten; if (g.tel.brk) breuk++;
  }
  return { win: win / N, beurten: beurten / N, breuk: breuk / N, over: win < N ? over / (N - win) : 0 };
}
// Een nieuwe versie heeft vaste verhaalgevechten; de oude gebruikte de opgeslagen moeilijkheid.
const vast = await haal('verhaal.ts').then((v) => v.VERHAAL, () => null);
export const VORST = vast?.vorst ?? { vijand: { sp: 'knopbeer', lv: 6 }, baas: true, trap: 4 }, WACHTER = vast?.wachter ?? { vijand: { sp: 'klinklarf', lv: 4 }, trap: 2 };
if (path.resolve(process.argv[1]) === path.resolve(import.meta.filename)) {
  const rijen = [], pct = (x) => String(Math.round(x * 100)).padStart(4) + '%';
  for (const s of Object.keys(EVO)) for (const [naam, vijand, team] of [
    ['wachter, alleen starter lv3', WACHTER, [[s, 3]]], ['wachter, met Vonkkuiken lv4', WACHTER, [[s, 4], ['vonkkuiken', 4]]],
    ['baas, geen evolutie', VORST, [[s, 5], ['klinklarf', 5], ['vonkkuiken', 5]]], ['baas, starter achteraan', VORST, [['klinklarf', 5], ['vonkkuiken', 5], [s, 5]]], ['baas, met evolutie', VORST, [[EVO[s], 6], ['klinklarf', 5], ['vonkkuiken', 5]]], ['baas, evolutie en Gifvisje', VORST, [[EVO[s], 6], ['gifvisje', 5], ['klinklarf', 5]]], ['baas, evolutie, 2 dieren', VORST, [[EVO[s], 6], ['klinklarf', 5]]],
  ]) { const r = { starter: s, situatie: naam }; for (const [stijl, hand] of [['tik', 'gewoon'], ['mix', 'gewoon'], ['slim', 'gewoon'], ['mix', 'geoefend'], ['slim', 'geoefend']]) r[stijl + ' ' + hand] = await meet({ team, vijand, stijl, hand }); rijen.push(r); }
  if (json) console.log(JSON.stringify({ bron: args[0] ?? 'game/src', moeilijkheid: m ?? (vast ? 'vast per verhaalgevecht' : 1), gevechtenPerVak: N, rijen }, null, 1));
  else { console.log(`moeilijkheid ${m ?? (vast ? 'vast per verhaalgevecht' : 1)}, ${N} gevechten per vak (winst)\n` + ''.padEnd(40) + Object.keys(rijen[0]).slice(2).map((k) => k.padStart(15)).join('')); for (const r of rijen) console.log((r.starter + ': ' + r.situatie).padEnd(40) + Object.values(r).slice(2).map((x) => pct(x.win).padStart(15)).join('')); }
}
