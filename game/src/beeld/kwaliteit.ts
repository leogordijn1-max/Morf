/** Drie kwaliteitsprofielen. Alleen hier staat wat een profiel kost. */
import type { Niveau } from './gedeeld.ts';
export type Keus = 'auto' | 'laag' | 'midden' | 'hoog';
export interface Profiel { niveau: Niveau; naam: Keus; /** hoogste pixeldichtheid */ dpr: number; /** 30 beelden per seconde */ half: boolean; /** pixels per meter */ schaduw: number; grond: number; /** deel van de schermresolutie; 0 = geen spiegeling */ spiegel: number; /** spiegeling om de zoveel beelden */ spiegelStap: number; nabewerking: boolean; /** stappen door het licht */ stralen: number; /** deel van het gras */ gras: number; deeltjes: number }
export const PROFIEL: Record<Exclude<Keus, 'auto'>, Profiel> = {
  laag: { niveau: 0, naam: 'laag', dpr: 1.25, half: true, schaduw: 0, grond: 16, spiegel: 0, spiegelStap: 1, nabewerking: false, stralen: 0, gras: 0.55, deeltjes: 0.35 },
  midden: { niveau: 1, naam: 'midden', dpr: 1.75, half: false, schaduw: 24, grond: 32, spiegel: 0.22, spiegelStap: 2, nabewerking: true, stralen: 7, gras: 0.85, deeltjes: 0.7 },
  hoog: { niveau: 2, naam: 'hoog', dpr: 2, half: false, schaduw: 36, grond: 32, spiegel: 0.3, spiegelStap: 1, nabewerking: true, stralen: 13, gras: 1, deeltjes: 1 },
};
export const KEUZES: Keus[] = ['auto', 'laag', 'midden', 'hoog'];
/** Eerste gok op grond van het toestel. Daarna corrigeert de gemeten frametijd. */
export function gok(gl: WebGL2RenderingContext): Exclude<Keus, 'auto'> {
  const e = gl.getExtension('WEBGL_debug_renderer_info'), gpu = String(e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : ''), kernen = navigator.hardwareConcurrency || 4, geheugen = (navigator as { deviceMemory?: number }).deviceMemory ?? 4, mobiel = matchMedia('(pointer: coarse)').matches;
  if (/SwiftShader|llvmpipe|Basic Render|Mali-(4|T|G3|G5[12])|Adreno \(TM\) [345]|PowerVR (SGX|Rogue)/i.test(gpu) || geheugen <= 2 || kernen <= 3) return 'laag';
  return (!mobiel && !/Intel|Radeon\(TM\) Graphics/i.test(gpu)) || /Adreno \(TM\) (7[3-9]|8)|Apple (GPU|A1[5-9]|M)|Immortalis|Mali-G7(1[05]|2)/i.test(gpu) ? 'hoog' : 'midden';
}
