/**
 * Alle bewegende figuren op een plek. Nieuwe tekeningen toevoegen = bestand in public/figuren/ zetten en hier de regel aanpassen.
 * Een vel is een raster van frames. `rij` is de eerste rij van een animatie; bij 8 of 4 richtingen volgt per richting een rij.
 * Richtingen lopen tegen de klok in vanaf "naar de camera": voor, rechtsvoor, rechts, rechtsachter, achter, linksachter, links, linksvoor.
 * Ontbreekt `aanval` of `geraakt`, dan gebruikt de game beweging, vervorming en een flits.
 */
import { SOORTEN, VEL, type SoortId } from './morfjes.ts';
export type AnimNaam = 'rust' | 'loop' | 'aanval' | 'geraakt';
export interface Anim { rij: number; kolom: number; n: number; fps: number; eenmalig?: boolean }
export interface FiguurDef {
  bestand: string; kolommen: number; rijen: number;
  /** maat van een frame in meters, en waar de voeten staan (deel van de framehoogte, vanaf onder) */
  breedte: number; hoogte: number; voet: number;
  richtingen: 1 | 4 | 8;
  /** kijkt naar links getekend; de game spiegelt voor rechts */
  spiegelen: boolean;
  anim: { rust: Anim; loop: Anim } & Partial<Record<AnimNaam, Anim>>;
}
export const HELD: FiguurDef = {
  bestand: 'wereld/held.png', kolommen: 12, rijen: 8, breedte: 1.72, hoogte: 1.72, voet: 0.17, richtingen: 8, spiegelen: false,
  anim: { rust: { rij: 0, kolom: 0, n: 4, fps: 4 }, loop: { rij: 0, kolom: 4, n: 8, fps: 13 } },
};
/** Afwijkende vellen per soort, bijvoorbeeld met meer richtingen of een aanvalshouding. */
const EIGEN: Partial<Record<SoortId, FiguurDef>> = {};
const M = 1 / 58;
export const MORFJE = Object.fromEntries(SOORTEN.map((s) => {
  const [z, w, h] = VEL[s], b = z * M;
  return [s, EIGEN[s] ?? { bestand: `px/${s}.png`, kolommen: 6, rijen: 2, breedte: b, hoogte: (b * h) / w, voet: 0.03, richtingen: 1, spiegelen: true, anim: { rust: { rij: 0, kolom: 0, n: 6, fps: 5.5 }, loop: { rij: 1, kolom: 0, n: 6, fps: 11 } } }];
})) as Record<SoortId, FiguurDef>;
