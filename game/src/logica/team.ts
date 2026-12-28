/** Regels voor je eigen Morfjes: kracht, dubbele, evolutie. Geen weergave. */
import { DAAD_TEKST, ELEMENT, EVO_DAAD, EVO_LEVEL, SOORT, SOORTEN, type Daad, type Element, type SoortId } from '../data/morfjes.ts';

export interface Morf { id: number; sp: SoortId; lv: number; glans: boolean; ster: number; aantal: number; daden: Record<Daad, number> }
export interface Verzameling { mon: Morf[]; team: number[]; gezien: Partial<Record<SoortId, 1>>; gevangen: Partial<Record<SoortId, 1>>; volgendId: number }

export const nieuweVerzameling = (): Verzameling => ({ mon: [], team: [], gezien: {}, gevangen: {}, volgendId: 1 });
export const maakMorf = (v: Verzameling, sp: SoortId, lv: number, glans = false): Morf => ({ id: v.volgendId++, sp, lv, glans, ster: 0, aantal: 1, daden: { par: 0, brk: 0, oer: 0, win: 0, perf: 0 } });
const factor = (m: Pick<Morf, 'glans' | 'ster'>) => (m.glans ? 1.1 : 1) * (1 + m.ster * 0.07);
export const maxLeven = (m: Pick<Morf, 'sp' | 'lv' | 'glans' | 'ster'>) => Math.round((SOORT[m.sp].hp + m.lv * 6) * factor(m));
export const aanval = (m: Pick<Morf, 'sp' | 'lv' | 'glans' | 'ster'>) => (SOORT[m.sp].atk + m.lv * 1.5) * factor(m);
export const naam = (m: Pick<Morf, 'sp' | 'glans'>) => SOORT[m.sp].naam + (m.glans ? ' ✦' : '');
export const effectief = (a: Element, d: Element) => (ELEMENT[a].sterkTegen.includes(d) ? 1.6 : ELEMENT[d].sterkTegen.includes(a) ? 0.65 : 1);
export const teamVan = (v: Verzameling) => v.team.map((id) => v.mon.find((m) => m.id === id)).filter((m): m is Morf => !!m);

/** Voegt een Morfje toe; een dubbele komt op de stapel. Geeft het Morfje terug dat je nu hebt. */
export function voegToe(v: Verzameling, m: Morf): Morf {
  v.gezien[m.sp] = v.gevangen[m.sp] = 1;
  const oud = v.mon.find((x) => x !== m && x.sp === m.sp && x.glans === m.glans);
  if (oud) { oud.aantal += m.aantal; oud.lv = Math.max(oud.lv, m.lv); return oud; }
  v.mon.push(m);
  if (v.team.length < 3) v.team.push(m.id);
  return m;
}
export interface EvoEis { naar: SoortId; eisen: { tekst: string; nu: number; nodig: number }[] }
export function evoEis(m: Morf): EvoEis | null {
  const d = SOORT[m.sp];
  if (d.fase === 2) return null;
  const lv = EVO_LEVEL[d.fase][d.el], eisen = [{ tekst: 'Level ' + lv, nu: m.lv, nodig: lv }];
  if (d.fase) { const [k, n] = EVO_DAAD[d.el]; eisen.push({ tekst: `${n} ${DAAD_TEKST[k]}`, nu: m.daden[k], nodig: n }); }
  return { naar: SOORTEN[SOORTEN.indexOf(m.sp) + 1]!, eisen };
}
export const kanEvolueren = (m: Morf) => evoEis(m)?.eisen.every((e) => e.nu >= e.nodig) ?? false;
/** Heb je er meer, dan evolueert er een en blijft de rest. */
export function evolueer(v: Verzameling, m: Morf): Morf {
  const eis = evoEis(m);
  if (!eis || !kanEvolueren(m)) return m;
  const plek = v.team.indexOf(m.id), nieuw: Morf = { ...m, id: v.volgendId++, sp: eis.naar, aantal: 1, daden: { ...m.daden } };
  if (m.aantal > 1) { m.aantal--; nieuw.ster = 0; } else v.mon = v.mon.filter((x) => x !== m);
  const team = v.team.slice(), o = voegToe(v, nieuw);
  v.team = team;
  if (plek >= 0) v.team[plek] = o.id;
  v.team = [...new Set(v.team)];
  if (o !== nieuw) for (const d of Object.keys(nieuw.daden) as Daad[]) o.daden[d] = Math.max(o.daden[d], nieuw.daden[d]);
  // stond de nieuwe vorm al in je team, dan schuift je sterkste reserve in de lege plek
  if (v.team.length < team.length) { const rest = v.mon.filter((x) => !v.team.includes(x.id)).sort((a, b) => b.lv - a.lv)[0]; if (rest) v.team.push(rest.id); }
  return o;
}
/** Het groeilicht: jonge startervormen die er klaar voor zijn, je team eerst. */
const STARTERS: SoortId[] = ['kooltje', 'drupsel', 'sprietje'];
export function groeiKandidaten(v: Verzameling): Morf[] {
  const plek = (m: Morf) => { const i = v.team.indexOf(m.id); return i < 0 ? 9 : i; };
  return v.mon.filter((m) => STARTERS.includes(m.sp)).sort((a, b) => plek(a) - plek(b) || b.lv - a.lv);
}
/** Brengt één Morfje naar zijn evolutielevel en laat hem evolueren. De rest van zijn stapel houdt zijn eigen level. */
export function groeilicht(v: Verzameling, m: Morf): Morf {
  const eis = evoEis(m); if (!eis || !STARTERS.includes(m.sp) || !v.mon.includes(m)) return m;
  const lv = m.lv; m.lv = Math.max(lv, eis.eisen[0]!.nodig); const n = evolueer(v, m); m.lv = lv; return n;
}
/** Het hele team groeit mee tot een maximum, zodat grinden niet nodig is. */
export function groei(v: Verzameling, tot: number): string[] {
  const op: string[] = [];
  for (const m of v.mon) {
    const inTeam = v.team.includes(m.id), max = tot + (inTeam ? 0 : -2);
    if (m.lv < max) { m.lv += max - m.lv > 3 ? 2 : 1; if (inTeam) op.push(`${SOORT[m.sp].naam} is nu level ${m.lv}`); }
  }
  return op;
}
