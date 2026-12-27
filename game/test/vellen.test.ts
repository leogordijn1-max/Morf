/** Elk vel uit de Blender-werkplaats moet compleet zijn en precies passen op zijn beschrijving. */
import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import vellen from '../src/data/vellen.json' with { type: 'json' };
import { SOORTEN } from '../src/data/morfjes.ts';

const maat = (u: URL) => { const b = readFileSync(u); return [b.readUInt32BE(16), b.readUInt32BE(20)] as const; };
for (const [id, v] of Object.entries(vellen)) test(`vel van ${id} klopt`, () => {
  assert.ok((SOORTEN as readonly string[]).includes(id), 'onbekende soort');
  const [w, h] = maat(new URL('../public/' + v.bestand, import.meta.url));
  assert.ok(w <= 4096 && h <= 4096, 'te groot voor telefoons'); assert.equal(w % v.kolommen, 0); assert.equal(h % v.rijen, 0);
  assert.ok(Math.abs(w / v.kolommen / 58 - v.breedte) < 0.001 && Math.abs(h / v.rijen / 58 - v.hoogte) < 0.001, 'frames zijn niet 58 pixels per meter');
  for (const n of ['rust', 'loop', 'aanval', 'geraakt', 'winst', 'slaap'] as const) { const a = v.anim[n]; assert.ok(a, `${n} ontbreekt`); assert.equal(a.richtingen, n === 'rust' || n === 'loop' ? 8 : 2); assert.ok(a.kolom + a.n <= v.kolommen && a.rij + a.richtingen <= v.rijen, `${n} valt buiten het vel`); }
  const oud = new URL(`../../px/${id}.png`, import.meta.url); assert.ok(existsSync(oud), 'de originele sprite is de reserve en moet blijven');
  const [pw, ph] = maat(new URL('../public/' + v.bestand.replace('.png', '_prent.png'), import.meta.url)), [ow, oh] = maat(oud); assert.equal(pw % 6, 0); assert.equal(ph % 2, 0);
  assert.ok(Math.abs((pw / 6) * (oh / 2) / (ow / 6) - ph / 2) <= 1, 'het prentje moet dezelfde indeling en verhouding hebben als de oude sprite');
});
