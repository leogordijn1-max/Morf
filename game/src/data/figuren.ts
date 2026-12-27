/**
 * Alle bewegende figuren op een plek. Nieuwe tekeningen toevoegen = bestand in public/figuren/ zetten en hier de regel aanpassen.
 * Een vel is een raster van frames. `rij` is de eerste rij van een animatie; bij 8 of 4 richtingen volgt per richting een rij.
 * Richtingen lopen tegen de klok in vanaf "naar de camera": voor, rechtsvoor, rechts, rechtsachter, achter, linksachter, links, linksvoor.
 * Ontbreekt `aanval`, `geraakt`, `winst` of `slaap`, dan gebruikt de game beweging, vervorming en een flits.
 * Morfjes uit de Blender-werkplaats (blender/morfjes/) staan in vellen.json. De oude sprite blijft hun reserve: hij springt in als
 * het nieuwe vel niet laadt, en met ?origineel in de link speel je helemaal met de oude sprites om te vergelijken.
 */
import vellen from './vellen.json' with { type: 'json' };
import { SOORTEN, VEL, type SoortId } from './morfjes.ts';
export type AnimNaam = 'rust' | 'loop' | 'aanval' | 'geraakt' | 'winst' | 'slaap';
export interface Anim { rij: number; kolom: number; n: number; fps: number; /** alleen als het afwijkt van het vel; 2 = links en rechts */ richtingen?: number; /** gang uit de werkplaats, zie logica/gang.ts */ pas?: number; grond?: number; lucht?: number[]; steun?: number[] }
export interface FiguurDef {
  bestand: string; kolommen: number; rijen: number;
  /** maat van een frame in meters, en waar de voeten staan (deel van de framehoogte, vanaf onder) */
  breedte: number; hoogte: number; voet: number;
  /** hoogte van het lijf zelf in meters, als het frame veel lucht heeft */ lijf?: number;
  /** zoveel meter schuift hij in een gevecht naar het midden */ opzij?: number;
  richtingen: number;
  /** kijkt naar links getekend; de game spiegelt voor rechts */
  spiegelen: boolean;
  anim: { rust: Anim; loop: Anim } & Partial<Record<AnimNaam, Anim>>;
  /** vel dat inspringt als dit niet laadt */ reserve?: FiguurDef;
}
export const HELD: FiguurDef = {
  bestand: 'wereld/held.png', kolommen: 12, rijen: 8, breedte: 1.72, hoogte: 1.72, voet: 0.17, richtingen: 8, spiegelen: false,
  anim: { rust: { rij: 0, kolom: 0, n: 4, fps: 4 }, loop: { rij: 0, kolom: 4, n: 8, fps: 13 } },
};
type Vel = Omit<FiguurDef, 'spiegelen' | 'reserve' | 'richtingen'>;
const NIEUW = vellen as Partial<Record<SoortId, Vel>>, origineel = typeof location !== 'undefined' && new URLSearchParams(location.search).has('origineel');
const M = 1 / 58;
export const MORFJE = Object.fromEntries(SOORTEN.map((s) => {
  const [z, w, h] = VEL[s], b = z * M;
  const oud: FiguurDef = { bestand: `px/${s}.png`, kolommen: 6, rijen: 2, breedte: b, hoogte: (b * h) / w, voet: 0.03, richtingen: 1, spiegelen: true, anim: { rust: { rij: 0, kolom: 0, n: 6, fps: 5.5 }, loop: { rij: 1, kolom: 0, n: 6, fps: 11 } } }, n = origineel ? undefined : NIEUW[s];
  return [s, n ? { ...n, richtingen: 8, spiegelen: false, reserve: oud } : oud];
})) as Record<SoortId, FiguurDef>;
const kapot = new Set<string>();
export const meldKapot = (d: FiguurDef) => { kapot.add(d.bestand); };
/** Portretje voor menu's: zes frames naast elkaar, twee rijen. */
export const prentBestand = (s: SoortId) => { const d = MORFJE[s]; return d.reserve && !kapot.has(d.bestand) ? d.bestand.replace('.png', '_prent.png') : `px/${s}.png`; };
