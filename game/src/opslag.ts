/** Bewaart de voortgang op dit apparaat. Staat los van de opslag van de bestaande game. */
import { nieuweVerzameling, type Verzameling } from './logica/team.ts';
import { geefGloed, nieuweVoortgang, type Voortgang } from './logica/opdracht.ts';
export interface Spelstand { v: 1; verz: Verzameling; opdracht: Voortgang; x: number; z: number; geluidUit: boolean; licht: boolean; /** beeldkwaliteit; ontbreekt in oude opslag */ kwaliteit?: 'auto' | 'laag' | 'midden' | 'hoog'; moeilijkheid: number; seconden: number }
const SLEUTEL = 'morfjes-bos-v1';
export const nieuw = (): Spelstand => ({ v: 1, verz: nieuweVerzameling(), opdracht: nieuweVoortgang(), x: 0, z: -4.4, geluidUit: false, licht: false, kwaliteit: 'auto', moeilijkheid: 1, seconden: 0 });
export function laad(): Spelstand | null { try { const s = JSON.parse(localStorage.getItem(SLEUTEL) ?? 'null') as Spelstand | null; if (s?.v !== 1 || !s.verz.mon.length) return null; geefGloed(s.opdracht); return s; } catch { return null; } }
export function bewaar(s: Spelstand) { try { localStorage.setItem(SLEUTEL, JSON.stringify(s)); } catch { /* priv\u00e9venster of vol: spelen kan gewoon door */ } }
export function wis() { try { localStorage.removeItem(SLEUTEL); } catch { /* niets te wissen */ } }
