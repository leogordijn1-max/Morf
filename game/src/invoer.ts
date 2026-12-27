/** Bediening: een zwevende stick onder je duim, tikken, en WASD of pijltjes op een toetsenbord. */
export class Invoer {
  x = 0; z = 0; aan = false; tik: (x: number, y: number) => void = () => {}; actie: () => void = () => {};
  private id = -1; private sx = 0; private sy = 0; private t0 = 0; private ver = 0; private dx = 0; private dy = 0; private readonly toets = new Set<string>(); private readonly stick: HTMLElement; private readonly knop: HTMLElement;
  static readonly R = 58;
  constructor(doek: HTMLElement, ui: HTMLElement) {
    this.stick = document.createElement('div'); this.stick.className = 'stick'; this.knop = document.createElement('i'); this.stick.append(this.knop); ui.append(this.stick);
    doek.addEventListener('pointerdown', (e) => { if (this.id >= 0) return; e.preventDefault(); this.id = e.pointerId; try { doek.setPointerCapture(e.pointerId); } catch { /* synthetische aanraking */ } const r = doek.getBoundingClientRect(); this.sx = e.clientX - r.left; this.sy = e.clientY - r.top; this.t0 = performance.now(); this.ver = this.dx = this.dy = 0; });
    doek.addEventListener('pointermove', (e) => { if (e.pointerId !== this.id) return; const r = doek.getBoundingClientRect(); let a = e.clientX - r.left - this.sx, b = e.clientY - r.top - this.sy; const d = Math.hypot(a, b); this.ver = Math.max(this.ver, d); if (d > Invoer.R) { const m = d - Invoer.R; this.sx += (a / d) * m; this.sy += (b / d) * m; a *= Invoer.R / d; b *= Invoer.R / d; } this.dx = a / Invoer.R; this.dy = b / Invoer.R; this.teken(); });
    const los = (e: PointerEvent) => { if (e.pointerId !== this.id) return; this.id = -1; this.dx = this.dy = 0; this.teken(); if (e.type === 'pointerup' && this.ver < 12 && performance.now() - this.t0 < 320) { const r = doek.getBoundingClientRect(); this.tik(e.clientX - r.left, e.clientY - r.top); } };
    doek.addEventListener('pointerup', los); doek.addEventListener('pointercancel', los); doek.addEventListener('lostpointercapture', los); doek.addEventListener('contextmenu', (e) => e.preventDefault());
    addEventListener('keydown', (e) => { if (e.repeat) return; this.toets.add(e.code); if (e.code === 'Space' || e.code === 'KeyE' || e.code === 'Enter') { if ((e.target as HTMLElement).tagName !== 'BUTTON') { e.preventDefault(); this.actie(); } } });
    addEventListener('keyup', (e) => this.toets.delete(e.code)); addEventListener('blur', () => { this.toets.clear(); this.laatLos(); });
  }
  laatLos() { this.id = -1; this.dx = this.dy = 0; this.teken(); }
  private teken() { const zien = this.aan && this.id >= 0 && this.ver > 7; this.stick.style.opacity = zien ? '1' : '0'; if (zien) { this.stick.style.transform = `translate(${this.sx}px,${this.sy}px)`; this.knop.style.transform = `translate(${this.dx * Invoer.R}px,${this.dy * Invoer.R}px)`; } }
  werkBij() {
    const k = (...c: string[]) => c.some((q) => this.toets.has(q)); let x = +k('KeyD', 'ArrowRight') - +k('KeyA', 'ArrowLeft'), z = +k('KeyS', 'ArrowDown') - +k('KeyW', 'ArrowUp'); const d = Math.hypot(x, z); if (d > 1) { x /= d; z /= d; }
    if (!d) { const m = Math.hypot(this.dx, this.dy); if (m > 0.16) { const f = Math.min(1, (m - 0.16) / 0.6) / m; x = this.dx * f; z = this.dy * f; } }
    this.x = this.aan ? x : 0; this.z = this.aan ? z : 0;
  }
}
