/** De opdracht van het Fluisterbos: drie lichtjes, de slapende Vorst en de poort. */
import type { VerhaalId } from './verhaal.ts';
export type Licht = 'kring' | 'ruine' | 'berken';
export type Fase = 'begin' | 'zoek' | 'terug' | 'ontwaakt' | 'bevrijd' | 'klaar';
export interface Voortgang { fase: Fase; lichten: Partial<Record<Licht, 1>>; kist: boolean; uitleg: Partial<Record<string, 1>>; /** nederlagen op rij per verhaalgevecht; ontbreekt in oude opslag */ verloren?: Partial<Record<VerhaalId, number>>; /** groeilicht na het tweede lichtje: te gebruiken of gebruikt */ gloed?: 'open' | 'klaar' }
export const LICHTEN: Licht[] = ['kring', 'ruine', 'berken'];
export const nieuweVoortgang = (): Voortgang => ({ fase: 'begin', lichten: {}, kist: false, uitleg: {} });
export const aantalLichten = (v: Voortgang) => LICHTEN.filter((l) => v.lichten[l]).length;
/** Geeft true als dit het laatste licht was. */
export function vindLicht(v: Voortgang, l: Licht): boolean {
  if (v.fase !== 'zoek' || v.lichten[l]) return false;
  v.lichten[l] = 1;
  geefGloed(v);
  if (aantalLichten(v) < LICHTEN.length) return false;
  v.fase = 'terug';
  return true;
}
/** Geeft het groeilicht één keer, ook aan een opgeslagen spel dat al twee of drie lichtjes had. */
export function geefGloed(v: Voortgang) { if (!v.gloed && aantalLichten(v) > 1 && (v.fase === 'zoek' || v.fase === 'terug' || v.fase === 'ontwaakt')) v.gloed = 'open'; }
export function doel(v: Voortgang): string {
  switch (v.fase) {
    case 'begin': return 'Volg het pad naar de Fluisterboom';
    case 'zoek': return `Vind de verloren lichtjes (${aantalLichten(v)}/3)`;
    case 'terug': return 'Breng de lichtjes naar de Fluisterboom';
    case 'ontwaakt': return 'Bevrijd de Oude Mospantser';
    case 'bevrijd': return 'Loop door de wortelpoort naast de boom';
    case 'klaar': return 'Het bos is wakker. Verken en vang alles!';
  }
}
