/** Lopen: de steunvoet blijft op zijn plek, ongeacht snelheid en beeldtempo, en de volger hapert niet. */
import test from 'node:test';
import assert from 'node:assert/strict';
import { draai, hoogste, HOOGSTE, Loper, naarRechts, Volgpad, type Gang } from '../src/logica/gang.ts';
import vellen from '../src/data/vellen.json' with { type: 'json' };

const G: Gang = { n: 8, fps: 11, pas: 0.8, steun: [0, 4] }, S: Gang = { n: 10, fps: 13, pas: 0.7, grond: 0, lucht: [0.25, 0.85], steun: [0, 1, 8, 9] };
for (const fps of [30, 60]) test(`stap volgt de afstand bij ${fps} beelden per seconde`, () => {
  for (const v of [1.2, 2, 3]) { const L = new Loper(), dt = 1 / fps; for (let i = 0; i < fps * 3; i++) L.stap(dt, v * dt, 1, G, true); assert.ok(Math.abs(L.fase - (v * 3) / 0.8) < 0.02, `${v} m/s: ${L.fase}`); }
  const L = new Loper(); L.stap(1 / fps, 4 / fps, 0.3, G, true); assert.ok(L.fase <= hoogste(G.pas! * 0.3) / fps + 1e-9, 'nooit sneller dan het oog volgt'); assert.equal(hoogste(0.9), HOOGSTE); assert.equal(hoogste(0.3), 6.5);
});
test('stoppen eindigt op een steunbeeld en een korte stop houdt de stap vast', () => {
  const L = new Loper(), dt = 1 / 60; for (let i = 0; i < 23; i++) L.stap(dt, 2 * dt, 1, G, true); let k = 0; while (L.stap(dt, 0, 1, G, false)) k++; assert.ok(k < 30); assert.ok(G.steun!.includes(L.frame(G))); const f = L.fase; for (let i = 0; i < 6; i++) L.stap(dt, 0, 1, G, false); L.stap(dt, 0, 1, G, true); assert.equal(L.fase, f);
  for (let i = 0; i < 60; i++) L.stap(dt, 0, 1, G, false); L.stap(dt, 0, 1, G, true); assert.equal(L.frame(G), 0);
});
test('een sprong staat stil op de grond en landt voordat hij stopt', () => {
  const L = new Loper(), dt = 1 / 120; let x = 0, vast = 0; for (let i = 0; i < 400; i++) { const u0 = L.fase % 1, a = x + L.voor(S); x += 1.5 * dt; L.stap(dt, 1.5 * dt, 1, S, true); const u = L.fase % 1; if ((u < 0.25 || u0 > 0.85) && u > u0) { vast++; assert.ok(Math.abs(x + L.voor(S) - a) < 1e-6); } }
  assert.ok(vast > 50); L.fase = 3.5; L.loopt = true; while (L.stap(dt, 0, 1, S, false)); assert.ok(S.steun!.includes(L.frame(S)));
});
test('richting flikkert niet op een grens en een echte ommekeer gaat meteen', () => {
  let r = 0, n = 0; for (let i = 0; i < 100; i++) { const h = Math.PI / 8 + (i % 2 ? 0.08 : -0.08), q = draai(r, Math.sin(h), Math.cos(h)); if (q !== r) n++; r = q; } assert.ok(n <= 1); assert.equal(draai(0, 0, -1), 4); assert.equal(draai(7, 0, 1), 0); assert.equal(draai(2, -1, 0), 6);
  assert.equal(naarRechts(3, false), true); assert.equal(naarRechts(5, true), false); assert.equal(naarRechts(4, true), true);
});
for (const fps of [30, 60]) test(`volger: inhalen, bocht, kruising en remmen (${fps})`, () => {
  const V = new Volgpad(-1.4, 0), dt = 1 / fps; let x = 0, z = 0, wissels = 0, was = false, verst = 0;
  const loop = (vx: number, vz: number, s: number) => { for (let i = 0; i < s * fps; i++) { x += vx * dt; z += vz * dt; const a = V.x, b = V.z; V.stap(dt, x, z, Math.hypot(vx, vz), 1.4); assert.ok(Math.hypot(V.x - a, V.z - b) <= 8.01 * dt); if (V.loopt !== was) { wissels++; was = V.loopt; } verst = Math.max(verst, Math.hypot(V.x - x, V.z - z)); } };
  loop(4.1, 0, 2); assert.equal(wissels, 1, 'blijft doorlopen'); loop(0, 0, 1); assert.equal(wissels, 2, 'stopt een keer'); loop(1.2, 0, 3); assert.equal(wissels, 3, 'sluipen zonder haperen');
  loop(0, 4.1, 1); loop(-4.1, 0, 1); loop(0, -4.1, 2); loop(4.1, 0, 2); loop(0, 0, 2); assert.ok(verst < 3.2, `te ver weg: ${verst}`); assert.ok(Math.hypot(V.x - x, V.z - z) < 1.8); assert.equal(V.loopt, false); assert.ok(wissels <= 8, String(wissels));
});
test('elk loopvel weet hoe ver een pas is, of vliegt', () => { for (const [id, v] of Object.entries(vellen)) { const l = v.anim.loop as Gang; if (l.pas === undefined) continue; assert.ok(l.pas > 0.1 && l.pas < 2.5, `${id}: ${l.pas}`); assert.ok((l.steun ?? []).every((k) => k >= 0 && k < l.n)); } });
