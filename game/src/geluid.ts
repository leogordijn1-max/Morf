/** Alle klanken, gemaakt met WebAudio. Muziek en gevechtsklanken komen uit de bestaande game; stappen, vogels, wind en water zijn nieuw. */
import type { Klank } from './logica/gevecht.ts';
export type Muziek = '' | 'wereld' | 'sluip' | 'gevecht' | 'baas' | 'fase2' | 'dreiging';
const noot = (n: number, b = 110) => b * 2 ** (n / 12);
export class Geluid {
  private ctx: AudioContext | null = null; private uit!: GainNode; private ruisBuf!: AudioBuffer; private beek!: GainNode; private wind!: GainNode; private stil: boolean; private modus: Muziek = ''; private timer = 0; private stap = 0; private vogel = 3;
  constructor(stil: boolean) {
    this.stil = stil; const maak = () => { try { this.maak(); } catch { /* geen geluid beschikbaar */ } };
    // alvast klaarzetten na het laden: aanmaken tijdens een tik gaf in de oude game een hapering tot 0,5 s
    (window.requestIdleCallback ?? ((f: () => void) => setTimeout(f, 300)))(maak, { timeout: 900 }); addEventListener('pointerdown', () => { maak(); void this.ctx?.resume(); }, { passive: true }); addEventListener('keydown', () => { maak(); void this.ctx?.resume(); }, { passive: true });
    document.addEventListener('visibilitychange', () => { if (document.hidden) void this.ctx?.suspend(); else void this.ctx?.resume(); });
  }
  get gedempt() { return this.stil; }
  set gedempt(v: boolean) { this.stil = v; if (this.ctx) this.uit.gain.setTargetAtTime(v ? 0 : 0.9, this.ctx.currentTime, 0.05); }
  private maak() {
    if (this.ctx) return; const c = (this.ctx = new AudioContext()); this.uit = c.createGain(); this.uit.gain.value = this.stil ? 0 : 0.9; const k = c.createDynamicsCompressor(); this.uit.connect(k).connect(c.destination);
    const b = (this.ruisBuf = c.createBuffer(1, c.sampleRate * 2, c.sampleRate)), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    const laag = (type: BiquadFilterType, f: number, q: number) => { const s = c.createBufferSource(), fl = c.createBiquadFilter(), g = c.createGain(); s.buffer = b; s.loop = true; fl.type = type; fl.frequency.value = f; fl.Q.value = q; g.gain.value = 0; s.connect(fl).connect(g).connect(this.uit); s.start(); return g; };
    this.beek = laag('bandpass', 1150, 0.5); this.wind = laag('lowpass', 340, 0.4);
  }
  private toon(f: number, d: number, type: OscillatorType, vol: number, naar?: number, wacht = 0) {
    const c = this.ctx; if (!c || this.stil || c.state !== 'running') return; const o = c.createOscillator(), g = c.createGain(), t = c.currentTime + wacht; o.type = type; o.frequency.setValueAtTime(f, t); if (naar) o.frequency.exponentialRampToValueAtTime(naar, t + d); g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(vol, t + 0.006); g.gain.exponentialRampToValueAtTime(0.0008, t + d); o.connect(g).connect(this.uit); o.start(t); o.stop(t + d + 0.02);
  }
  private ruis(d: number, f: number, vol: number, type: BiquadFilterType = 'bandpass', naar?: number, wacht = 0) {
    const c = this.ctx; if (!c || this.stil || c.state !== 'running') return; const s = c.createBufferSource(), fl = c.createBiquadFilter(), g = c.createGain(), t = c.currentTime + wacht; s.buffer = this.ruisBuf; fl.type = type; fl.frequency.setValueAtTime(f, t); if (naar) fl.frequency.exponentialRampToValueAtTime(naar, t + d); g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.0008, t + d); s.connect(fl).connect(g).connect(this.uit); s.start(t, Math.random() * 1.5); s.stop(t + d + 0.02);
  }
  wijsje(a: number[], tussen = 0.11, vol = 0.12) { a.forEach((n, i) => this.toon(n, 0.26, 'triangle', vol, undefined, i * tussen)); }
  gevangen() { this.wijsje([523, 659, 784, 1047]); this.toon(1568, 0.5, 'sine', 0.05, undefined, 0.44); }
  lichtje(n: number) { [0, 4, 7, 12].forEach((k, i) => this.toon(noot(k + n * 2, 523), 0.7, 'sine', 0.07, undefined, i * 0.08)); }
  paddenstoel(i: number) { this.toon(noot([0, 4, 7][i] ?? 0, 392), 0.9, 'sine', 0.13); this.toon(noot([0, 4, 7][i] ?? 0, 784), 0.5, 'triangle', 0.04); }
  tik() { this.toon(420, 0.07, 'triangle', 0.08, 560); } praat(i: number) { this.toon(300 + (i % 4) * 45, 0.07, 'triangle', 0.06); }
  mis() { this.toon(300, 0.25, 'triangle', 0.1, 150); } twijfel() { this.toon(520, 0.09, 'triangle', 0.1); this.toon(620, 0.09, 'triangle', 0.08, undefined, 0.09); } kijk() { this.toon(300, 0.16, 'square', 0.07, 240); } schrik() { this.toon(500, 0.35, 'triangle', 0.11, 1400); this.ruis(0.3, 2500, 0.05); }
  kist() { this.ruis(0.35, 400, 0.12, 'lowpass', 900); this.wijsje([392, 523, 659, 784, 1047], 0.09); } beving() { this.toon(48, 1.8, 'sine', 0.3, 30); this.ruis(1.8, 160, 0.3, 'lowpass', 60); }
  voetstap(o: 'gras' | 'hout' | 'steen', zacht: boolean) { const v = zacht ? 0.35 : 1; if (o === 'hout') { this.toon(150 + Math.random() * 30, 0.07, 'sine', 0.09 * v, 90); this.ruis(0.04, 700, 0.05 * v); } else if (o === 'steen') this.ruis(0.045, 2100 + Math.random() * 500, 0.045 * v); else this.ruis(0.085, 900 + Math.random() * 350, 0.042 * v, 'bandpass', 500); }
  gevecht(k: Klank) {
    switch (k) {
      case 'raak': this.toon(170, 0.2, 'square', 0.1, 60); this.ruis(0.1, 1200, 0.1); break;
      case 'perfect': this.toon(260, 0.2, 'square', 0.12, 60); this.ruis(0.14, 2600, 0.12); this.toon(1320, 0.14, 'triangle', 0.06); break;
      case 'parade': this.toon(900, 0.18, 'triangle', 0.12, 1500); this.toon(2400, 0.3, 'sine', 0.05); this.ruis(0.06, 5200, 0.08, 'highpass'); break;
      case 'au': this.toon(140, 0.22, 'sawtooth', 0.11, 60); this.ruis(0.12, 500, 0.12, 'lowpass'); break;
      case 'breek': this.toon(90, 0.6, 'sawtooth', 0.18, 30); this.toon(700, 0.35, 'square', 0.08, 90); this.ruis(0.4, 3000, 0.14, 'bandpass', 500); break;
      case 'ramp': this.toon(60, 1, 'sawtooth', 0.16, 240); break; case 'laad': this.toon(200, 0.5, 'sine', 0.12, 800); break; case 'oer': this.toon(80, 1, 'sawtooth', 0.18, 400); break; case 'wissel': this.toon(400, 0.15, 'triangle', 0.12, 600); break;
    }
  }
  /** Omgeving: hoe dichter bij het water, hoe harder de beek. */
  omgeving(dt: number, water: number, rust: boolean) {
    const c = this.ctx; if (!c || c.state !== 'running') return; const t = c.currentTime; this.beek.gain.setTargetAtTime(Math.max(0, 1 - water / 11) ** 2 * 0.075, t, 0.3); this.wind.gain.setTargetAtTime(0.028 + 0.016 * Math.sin(t * 0.4), t, 0.5);
    if (rust && (this.vogel -= dt) < 0) { this.vogel = 2.5 + Math.random() * 6; const b = 2100 + Math.random() * 1500, n = 2 + Math.floor(Math.random() * 4); for (let i = 0; i < n; i++) this.toon(b * (1 + 0.12 * (i % 2)), 0.08, 'sine', 0.014, b * (1.25 - 0.2 * (i % 2)), i * 0.12); }
  }
  muziek(m: Muziek) {
    if (m === this.modus) return; this.modus = m; clearInterval(this.timer); this.stap = 0; if (!m) return; const T = { sluip: 240, wereld: 270, gevecht: 128, baas: 112, fase2: 94, dreiging: 300 }[m];
    this.timer = window.setInterval(() => {
      const i = this.stap++, maat = (i >> 4) % 4, t = (f: number, d: number, y: OscillatorType, v: number, n?: number) => this.toon(f, d, y, v, n);
      if (m === 'dreiging') { if (i % 6 === 0) t(noot([0, 1][maat % 2]!, 55), 2.2, 'sawtooth', 0.04); if (i % 6 === 3) t(noot([12, 13][maat % 2]!, 110), 1.4, 'sine', 0.05); return; }
      if (m === 'sluip') { if (i % 8 === 0) t(noot([0, 1, 0, -2][maat]!), 2.4, 'sine', 0.05); if (i % 8 === 5) t(noot([12, 13, 15, 10][maat]!, 220), 0.5, 'triangle', 0.018); return; }
      if (m === 'wereld') { const ch = [[0, 7, 12, 15], [-4, 3, 8, 12], [3, 10, 15, 19], [-2, 5, 10, 14]][maat]!; t(noot(ch[i % 4]!, 220), 0.7, 'triangle', 0.024); if (i % 16 === 0) t(noot(ch[0]!, 55), 2.6, 'sine', 0.06); if (i % 32 === 12) t(noot(ch[2]!, 440), 1.6, 'sine', 0.02); return; }
      const r = [0, 0, -4, -2][maat]!, k = m === 'gevecht' ? 0.035 : 0.045; if (i % 4 === 0) t(130, 0.14, 'sine', 0.16, 38); if (i % 8 === 4) { t(220, 0.09, 'square', 0.03, 70); this.ruis(0.09, 3200, 0.035); } t(noot(r + (i % 8 === 6 ? 12 : 0), 55), 0.12, 'sawtooth', k); if (m !== 'gevecht' || i % 2 === 0) t(noot(r + [0, 3, 7, 12, 15, 12, 7, 3][i % 8]!, 220), 0.11, 'square', 0.017); if (m !== 'gevecht' && i % 16 === 0) t(noot(r + [12, 15, 8, 10][maat]!, 220), 1.3, 'sawtooth', 0.03);
    }, T);
  }
}
