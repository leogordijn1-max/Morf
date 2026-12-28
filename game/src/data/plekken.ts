/** Elke plek in het bos heeft een eigen licht, lucht en leven. Zo is nooit alles tegelijk even sterk aanwezig. */
export interface Stemming {
  /** kleur van zonlicht en van schaduw */ zon: string; zonKracht: number; schaduw: string; mist: string;
  /** kleurstemming van het eindbeeld */ licht: string; donker: string; verzadiging: number; contrast: number; vignet: number;
  /** sterkte 0..1 van zonnestralen, slierten mist, zwevend stof, vuurvliegjes, vallend blad en vlinders */ straal: number; laagmist: number; stof: number; vlieg: number; blad: number; vlinder: number;
  /** kleur en stijgen van het stof: pollen, sporen of vonkjes magie */ stofkleur: string; stijg: number;
  /** camera: afstand en hoe ver hij naar de horizon kantelt */ zoom: number; kantel: number;
}
export const BOS: Stemming = { zon: '#ffeac8', zonKracht: 1.66, schaduw: '#7ea2a6', mist: '#5d9a90', licht: '#fff6e6', donker: '#e6f2f6', verzadiging: 1.13, contrast: 0.32, vignet: 0.34, straal: 0.42, laagmist: 0.23, stof: 0.45, vlieg: 0.25, blad: 0.35, vlinder: 0.3, stofkleur: '#ffe9b0', stijg: 0, zoom: 1, kantel: 0 };
/** straal is hier de afstand in meters waarbinnen de stemming geldt; plekken zelf komen uit wereld.json */
export const PLEK: Record<string, { ruim: number; /** eigen middelpunt en straal als wereld.json hem niet kent */ op?: [number, number, number] } & Partial<Stemming>> = {
  start: { ruim: 1.25, straal: 0.5, blad: 0.25 },
  kruising: { ruim: 1, straal: 0.4 },
  donker: { ruim: 1.75, zon: '#c9e6b8', zonKracht: 1.2, schaduw: '#4f7f96', mist: '#2f6470', licht: '#eefcf4', donker: '#cfe6f6', verzadiging: 1.03, contrast: 0.38, vignet: 0.6, straal: 0.62, laagmist: 1, stof: 0.15, vlieg: 1, blad: 0.05, vlinder: 0, zoom: 0.93, kantel: 0.04 },
  altaar: { ruim: 1.7, zon: '#f3d3ff', zonKracht: 1.3, schaduw: '#7c86c4', mist: '#6a78b0', licht: '#fff2ff', donker: '#dfe0ff', verzadiging: 1.07, contrast: 0.34, vignet: 0.5, straal: 0.5, laagmist: 0.7, stof: 0.9, stofkleur: '#c9a6ff', stijg: 0.5, vlieg: 0.45, blad: 0.05, vlinder: 0, zoom: 0.9 },
  ruine: { ruim: 1.35, zon: '#ffe2b4', zonKracht: 1.75, schaduw: '#8a9ca8', mist: '#86a596', licht: '#fff2d8', donker: '#e2ecf4', verzadiging: 1.13, contrast: 0.32, straal: 0.55, laagmist: 0.16, stof: 1, vlieg: 0.1, blad: 0.3, vlinder: 0.1 },
  kring: { ruim: 1.35, zon: '#e4f2c0', zonKracht: 1.3, schaduw: '#5f9db0', mist: '#3f8a90', licht: '#f2fff4', donker: '#d2ecfa', verzadiging: 1.10, contrast: 0.32, vignet: 0.5, straal: 0.35, laagmist: 0.75, stof: 0.95, stofkleur: '#8ff5d2', stijg: 0.55, vlieg: 0.5, blad: 0, vlinder: 0, zoom: 0.97 },
  beek: { ruim: 1, zon: '#fff0d0', zonKracht: 1.70, schaduw: '#7fb0b8', mist: '#7fb8b4', licht: '#fdfaee', verzadiging: 1.15, straal: 0.38, laagmist: 0.33, stof: 0.3, vlieg: 0.1, blad: 0.55, vlinder: 0.3 },
  geheim: { ruim: 1.5, zon: '#ffe9b0', schaduw: '#6fa6ae', mist: '#6cb0a8', straal: 0.6, laagmist: 0.45, stof: 0.7, vlieg: 0.55, vlinder: 0.7, zoom: 0.95 },
  wei: { ruim: 1.35, zon: '#fff0c8', zonKracht: 1.90, schaduw: '#92b8ae', mist: '#a4c79c', licht: '#fff8e2', donker: '#eef6ee', verzadiging: 1.18, contrast: 0.24, vignet: 0.2, straal: 0.2, laagmist: 0.03, stof: 0.6, vlieg: 0, blad: 0.1, vlinder: 1, zoom: 1.05, kantel: 0.03 },
  oever: { ruim: 1.3, zon: '#ffe8bc', zonKracht: 1.87, schaduw: '#7fb2bc', mist: '#9ccfca', licht: '#f8fcf4', verzadiging: 1.15, straal: 0.45, laagmist: 0.36, stof: 0.35, stofkleur: '#e6fff8', vlieg: 0, blad: 0.2, vlinder: 0.4, zoom: 1.04, kantel: 0.06 },
  berken: { ruim: 1.35, zon: '#ffe8c0', zonKracht: 1.75, schaduw: '#9a9aa8', mist: '#c0b07c', licht: '#fff0cc', donker: '#ece8f2', verzadiging: 1.19, contrast: 0.28, straal: 0.6, laagmist: 0.13, stof: 0.5, vlieg: 0.05, blad: 1, vlinder: 0.2 },
  aankomst: { ruim: 1, op: [-1.8, -42.4, 4.6], zon: '#ffecc4', zonKracht: 1.75, schaduw: '#76a4a6', mist: '#7fb8a0', licht: '#fff8e4', donker: '#dcf0ee', verzadiging: 1.17, contrast: 0.32, vignet: 0.45, straal: 1, laagmist: 0.29, stof: 0.8, stofkleur: '#c8ffd8', stijg: 0.2, vlieg: 0.5, blad: 0.5, vlinder: 0.1, zoom: 1.34, kantel: 0.36 },
  plein: { ruim: 1.15, zon: '#ffecc4', zonKracht: 1.73, schaduw: '#76a4a6', mist: '#76b09a', licht: '#fff8e0', donker: '#dcf2ee', verzadiging: 1.17, contrast: 0.32, vignet: 0.42, straal: 0.85, laagmist: 0.26, stof: 0.8, stofkleur: '#c8ffd8', stijg: 0.25, vlieg: 0.7, blad: 0.4, vlinder: 0.15, zoom: 1.17, kantel: 0.15 },
};
