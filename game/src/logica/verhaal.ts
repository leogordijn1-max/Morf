/** Verhaalgevechten hebben een vaste sterkte. Wat je in het wild doet, maakt ze nooit zwaarder of lichter. */
import { ELEMENT, SOORT } from '../data/morfjes.ts';
import type { Afloop, Gevecht, GevechtOpties } from './gevecht.ts';

export type VerhaalId = 'wachter' | 'vorst';
export const VERHAAL: Record<VerhaalId, GevechtOpties> = {
  wachter: { vijand: { sp: 'klinklarf', lv: 4 }, trap: 2, moeilijkheid: 1 },
  vorst: { vijand: { sp: 'knopbeer', lv: 6, naam: 'De Oude Mospantser' }, baas: true, trap: 4, moeilijkheid: 0.9 },
};
/** Na zoveel nederlagen in hetzelfde verhaalgevecht mag je hulp kiezen. */
export const HULP_NA = 2;
const HULP = 0.8;
export const verhaalGevecht = (id: VerhaalId, hulp = false): GevechtOpties => ({ ...VERHAAL[id], moeilijkheid: VERHAAL[id].moeilijkheid * (hulp ? HULP : 1), hulp });
/** Alleen wilde gevechten bewegen mee met hoe goed het gaat. `leven` is het gemiddelde deel leven dat je team overhield. */
export const naWild = (moeilijkheid: number, uit: Afloop, leven: number) => (uit === 'gewonnen' ? Math.min(1.8, moeilijkheid + (leven > 0.8 ? 0.08 : 0.02)) : uit === 'verloren' ? Math.max(0.7, moeilijkheid - 0.12) : moeilijkheid);

/** Een korte zin bij jouw beurt, over wat er nu op het spel staat. Leeg als er niets bijzonders is. */
export function beurtUitleg(g: Gevecht): string {
  const wissel = g.team.filter((v) => v.hp > 0).length > 1 ? ' Wisselen kost je beurt.' : '';
  if (g.gebroken) return `Zijn pantser is open! ${g.oer >= 100 ? 'Oerkracht doet nu dubbele schade.' : 'Je volgende klap doet extra schade.'}`;
  if (g.zet === 'ult') return `RAMP komt! Nog ${g.pantser} pantser.${wissel}`;
  if (g.zet === 'laad') return `Hij gaat opladen. Nog ${g.pantser} pantser.${wissel}`;
  if (g.zet === 'rust') return 'Hij hapert: nu valt hij niet aan.';
  return '';
}
/** Eén tip na verlies: de belangrijkste kans die je liet liggen. */
export function verliesTip(g: Gevecht): string {
  const t = g.tel, el = g.zijnEl, sterk = (Object.keys(ELEMENT) as (keyof typeof ELEMENT)[]).filter((e) => ELEMENT[e].sterkTegen.includes(el));
  if (t.oerGemist) return 'Zijn pantser was open en je oerkracht was vol. Gebruik hem juist dan: dat is dubbele schade.';
  if (g.oer >= 100) return 'Je oerkracht was nog vol. Gebruik hem voordat je laatste Morfje valt.';
  if (g.team.length < 3) return 'Je had nog plek in je team. Vang eerst nog een Morfje.';
  if (!t.brk) return 'Zijn pantser brak niet. Een perfecte klap haalt er één af. Is het op, dan verliest hij een beurt en doe jij extra schade.';
  if (t.rampRaak) return 'De RAMP kwam hard aan. Haal zijn pantser weg voordat hij komt, dan gaat hij niet door.';
  if (t.zwakEl > 1 && !g.team.some((v) => sterk.includes(SOORT[v.m.sp].el))) return `Tegen ${ELEMENT[el].naam.toLowerCase()} heb je meer aan ${sterk.map((e) => ELEMENT[e].naam.toLowerCase()).join(', ').replace(/, ([^,]*)$/, ' of $1')}.`;
  if (!t.par) return 'Tik bij zijn aanval precies op de cirkel. Een parade kost je geen leven.';
  return 'Laden maakt je volgende klap sterker. Doe dat als hij hapert.';
}
