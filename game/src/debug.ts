/** Meetgegevens: FPS, frametijd, tekenopdrachten en driehoeken. Aan via Team > Instellingen, F3 of ?debug in de link. */
import type { WebGLRenderer } from 'three';
export class Meter {
  private readonly d = document.createElement('div'); private t: number[] = []; private c: number[] = []; private wacht = 0; laatste = { fps: 0, p95: 0, max: 0, cpu: 0, draws: 0, tris: 0, dpr: 0 };
  constructor(ui: HTMLElement) { this.d.className = 'fps'; this.d.hidden = true; ui.append(this.d); }
  set aan(v: boolean) { this.d.hidden = !v; }
  frame(ms: number, cpu: number, r: WebGLRenderer, dpr: number, profiel = '') {
    if (ms <= 0 || ms > 1000) return; this.t.push(ms); this.c.push(cpu); if (this.t.length > 120) { this.t.shift(); this.c.shift(); } if ((this.wacht += ms) < 400) return; this.wacht = 0;
    const s = [...this.t].sort((a, b) => a - b), g = s.reduce((a, b) => a + b, 0) / s.length; this.laatste = { fps: Math.round(1000 / g), p95: +s[Math.floor(s.length * 0.95)]!.toFixed(1), max: +s.at(-1)!.toFixed(1), cpu: +(this.c.reduce((a, b) => a + b, 0) / this.c.length).toFixed(2), draws: r.info.render.calls, tris: r.info.render.triangles, dpr: +dpr.toFixed(2) };
    if (!this.d.hidden) { const l = this.laatste; this.d.textContent = `${l.fps} fps  ${g.toFixed(1)} ms\np95 ${l.p95}  max ${l.max} ms\ncpu ${l.cpu} ms\n${l.draws} tekenopdrachten\n${l.tris.toLocaleString('nl')} driehoeken\nscherpte ${l.dpr}x ${profiel}`; }
  }
}
