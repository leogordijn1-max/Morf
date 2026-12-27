import { Color, Scene, Vector3, WebGLRenderer } from 'three';
import { Camera } from './beeld/camera.ts';
import { Effecten } from './beeld/effecten.ts';
import { U } from './beeld/gedeeld.ts';
import { Sfeer } from './beeld/sfeer.ts';
import { beeld, Wereld } from './beeld/wereld.ts';
import { spriteVel } from './beeld/figuur.ts';
import { MORFJE, meldKapot } from './data/figuren.ts';
import { Meter } from './debug.ts';
import { Geluid } from './geluid.ts';
import { Invoer } from './invoer.ts';
import { laad, nieuw, type Spelstand } from './opslag.ts';
import { Spel } from './spel.ts';
import { Scherm } from './ui/scherm.ts';

const el = <T extends HTMLElement>(q: string) => document.querySelector<T>(q)!;
async function start() {
  const doek = el<HTMLCanvasElement>('#doek'), ui = el('#ui'), spelEl = el('#spel'), oud = laad(), stand = oud ?? nieuw(), geluid = new Geluid(stand.geluidUit), scherm = new Scherm(ui, geluid), invoer = new Invoer(doek, ui);
  const r = new WebGLRenderer({ canvas: doek, antialias: false, powerPreference: 'high-performance', stencil: false }); r.info.autoReset = false; const scene = new Scene(); scene.background = new Color('#4f8f8a');
  const glim = { value: [new Vector3(), new Vector3(), new Vector3()] }; ui.insertAdjacentHTML('beforeend', '<div class="melding" id="laden">Het bos wordt wakker…</div>');
  const [wereld, bg] = await Promise.all([Wereld.laad('wereld/', glim), beeld('bg/0.webp'), ...(['klinklarf', 'knopbeer', 'sprietje', 'vonkkuiken', 'gifvisje'] as const).map((s) => { const d = MORFJE[s]; return spriteVel(d.bestand).catch((e: unknown) => { if (!d.reserve) throw e; meldKapot(d); return spriteVel(d.reserve.bestand); }); })]);
  const camera = new Camera(), sfeer = new Sfeer(wereld, bg), effecten = new Effecten(), meter = new Meter(ui); scene.add(wereld.groep, sfeer.groep, effecten.mesh);
  let dpr = 1, factor = 1, licht = stand.licht;
  const maat = () => { const w = spelEl.clientWidth, h = spelEl.clientHeight; dpr = Math.max(0.9, Math.min(devicePixelRatio || 1, licht ? 1.25 : 2) * factor); r.setPixelRatio(dpr); r.setSize(w, h, false); camera.maat(w, h); };
  const instelling = (s: Spelstand, meten: boolean) => { licht = s.licht; sfeer.licht(licht); meter.aan = meten; maat(); };
  const spel = new Spel({ scene, wereld, camera, scherm, geluid, invoer, effecten, stand, instelling }); spel.meten = new URLSearchParams(location.search).has('debug'); instelling(stand, spel.meten); addEventListener('resize', maat); new ResizeObserver(maat).observe(spelEl);
  let vorig = 0, traag = 0, n = 0, rest = 0;
  const frame = (dt: number) => {
    U.tijd.value += dt; spel.werkBij(dt); camera.werkBij(dt, spel.vx, spel.vz); const px = r.domElement.height, schaal = px / (2 * Math.tan((camera.cam.fov * Math.PI) / 360)); camera.cam.userData.schaal = schaal; effecten.werkBij(dt, schaal); sfeer.werkBij(U.kijkpunt.value, px, camera.cam.fov);
    const k = U.kijkpunt.value; wereld.werkBij(k.x, k.z, U.gevecht.value > 0.02); r.info.reset(); r.render(scene, camera.cam);
  };
  camera.werkBij(0.016, 0, 0); frame(0.016); await r.compileAsync(scene, camera.cam); el('#laden').remove();
  const lus = (t: number) => {
    requestAnimationFrame(lus); if (document.hidden) { vorig = t; return; } const echt = t - (vorig || t); if (licht && echt < 31) return; vorig = t; const t0 = performance.now(); frame(Math.min(0.05, echt / 1000)); meter.frame(echt, performance.now() - t0, r, dpr);
    // te traag? dan stap voor stap minder scherp
    if (echt < 200 && echt > 0) { rest += echt; n++; if (n >= 90) { const g = rest / n; traag = g > (licht ? 40 : 21) ? traag + 1 : 0; n = rest = 0; if (traag >= 2 && factor > 0.6) { factor *= 0.82; traag = 0; maat(); } } }
  };
  requestAnimationFrame(lus); if (import.meta.env.DEV || new URLSearchParams(location.search).has('debug')) Object.assign(window, { spel, U, renderer: r, meter, camera });
  addEventListener('keydown', (e) => { if (e.code === 'F3') { e.preventDefault(); spel.meten = !spel.meten; meter.aan = spel.meten; } });
  await spel.begin(await scherm.start(oud?.verz ?? null));
}
start().catch((e: unknown) => { console.error(e); const d = document.createElement('div'); d.className = 'scherm'; d.innerHTML = '<div class="in"><h2>Het bos laadt niet</h2><p>Controleer je verbinding en probeer het opnieuw. Werkt dat niet, dan ondersteunt deze browser geen WebGL 2.</p><button class="btn">Opnieuw proberen</button></div>'; d.querySelector('button')!.onclick = () => location.reload(); document.querySelector('#ui')!.append(d); });
