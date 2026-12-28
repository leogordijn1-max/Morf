import { Color, Scene, Vector3, WebGLRenderer } from 'three';
import { Camera } from './beeld/camera.ts';
import { Effecten } from './beeld/effecten.ts';
import { U, zetNiveau } from './beeld/gedeeld.ts';
import { gok, PROFIEL, type Keus, type Profiel } from './beeld/kwaliteit.ts';
import { Nabewerking } from './beeld/nabewerking.ts';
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
  const doek = el<HTMLCanvasElement>('#doek'), ui = el('#ui'), spelEl = el('#spel'), oud = laad(), stand = oud ?? nieuw(), geluid = new Geluid(stand.geluidUit), scherm = new Scherm(ui, geluid), invoer = new Invoer(doek, ui), vraag = new URLSearchParams(location.search);
  const r = new WebGLRenderer({ canvas: doek, antialias: false, powerPreference: 'high-performance', stencil: false }); r.info.autoReset = false; const scene = new Scene(); scene.background = new Color('#4f8f8a');
  const glim = { value: [new Vector3(), new Vector3(), new Vector3()] }; ui.insertAdjacentHTML('beforeend', '<div class="melding" id="laden">Het bos wordt wakker…</div>');
  const [wereld, bg] = await Promise.all([Wereld.laad('wereld/', glim), beeld('bg/0.webp'), ...(['klinklarf', 'knopbeer', 'sprietje', 'vonkkuiken', 'gifvisje'] as const).map((s) => { const d = MORFJE[s]; return spriteVel(d.bestand).catch((e: unknown) => { if (!d.reserve) throw e; meldKapot(d); return spriteVel(d.reserve.bestand); }); })]);
  const camera = new Camera(), effecten = new Effecten(), sfeer = new Sfeer(wereld, bg), meter = new Meter(ui); scene.add(wereld.groep, sfeer.groep, effecten.mesh);
  // kwaliteit: de speler kiest, of de game gokt en stelt bij op gemeten frametijd
  if (stand.licht && !stand.kwaliteit) stand.kwaliteit = 'laag'; const eersteGok = gok(r.getContext() as WebGL2RenderingContext), test = vraag.get('kwaliteit') as Keus | null; let auto = eersteGok, keus: Keus = test ?? stand.kwaliteit ?? 'auto', p: Profiel = PROFIEL[eersteGok], na: Nabewerking | null = null, dpr = 1, factor = 1, actief = '', klaar: Promise<unknown> = Promise.resolve();
  const maat = () => { const w = spelEl.clientWidth, h = spelEl.clientHeight, vol = Math.min(devicePixelRatio || 1, p.dpr); dpr = Math.max(0.9, vol * factor); const pd = na ? vol : dpr, el2 = r.domElement; /* opnieuw zetten maakt het canvas leeg: alleen doen als de maat echt verandert */ if (r.getPixelRatio() !== pd || el2.width !== Math.floor(w * pd) || el2.height !== Math.floor(h * pd)) { r.setPixelRatio(pd); r.setSize(w, h, false); } camera.maat(w, h); const pw = Math.round(w * dpr), ph = Math.round(h * dpr); na?.maat(pw, ph); wereld.water.maat(na ? pw : r.domElement.width, na ? ph : r.domElement.height, p.spiegel); };
  const kies = () => { p = PROFIEL[keus === 'auto' ? auto : keus]; if (actief === p.naam) return maat(); actief = p.naam; zetNiveau(p.niveau); if (p.nabewerking) { na ??= new Nabewerking(r); na.stappen(p.stralen); } else na = null; /* alle shaders naast elkaar laten bouwen, terwijl hieronder de bodem geschilderd wordt */ r.setRenderTarget(na?.doel ?? null); klaar = r.compileAsync(scene, camera.cam); r.setRenderTarget(null); wereld.bereid(r, p); sfeer.zetProfiel(p); maat(); };
  const instelling = (s: Spelstand, meten: boolean) => { const k = test ?? s.kwaliteit ?? 'auto'; if (k !== keus) { keus = k; factor = 1; auto = eersteGok; } meter.aan = meten; kies(); };
  const spel = new Spel({ scene, wereld, camera, scherm, geluid, invoer, effecten, stand, instelling }); spel.beeldNaam = () => (keus === 'auto' ? `automatisch (${p.naam})` : keus); spel.meten = vraag.has('debug'); instelling(stand, spel.meten); addEventListener('resize', maat); new ResizeObserver(maat).observe(spelEl);
  let vorig = 0, traag = 0, n = 0, rest = 0;
  const frame = (dt: number) => {
    U.tijd.value += dt; spel.werkBij(dt); camera.plekZoom = sfeer.nu.zoom; camera.plekKantel = sfeer.nu.kantel; camera.werkBij(dt, spel.vx, spel.vz); const px = na ? na.doel.height : r.domElement.height, schaal = px / (2 * Math.tan((camera.cam.fov * Math.PI) / 360)); camera.cam.userData.schaal = schaal; effecten.werkBij(dt, schaal);
    const k = U.kijkpunt.value; sfeer.werkBij(dt, k, px, camera.cam.fov, na); r.info.reset(); wereld.werkBij(r, k.x, k.z, U.gevecht.value > 0.02); wereld.water.spiegel(r, scene, camera.cam, p.spiegel, p.spiegelStap);
    if (na) { na.u.dof.value = camera.nadruk; na.u.scherp.value = camera.scherp; na.render(r, scene, camera.cam); } else { r.setRenderTarget(null); r.render(scene, camera.cam); }
  };
  camera.werkBij(0.016, 0, 0); await klaar; frame(0.016); el('#laden').remove();
  const lus = (t: number) => {
    requestAnimationFrame(lus); if (document.hidden) { vorig = t; return; } if (!vorig) { vorig = t; return; } const echt = t - vorig; if (p.half && echt < 31) return; vorig = t; const t0 = performance.now(); frame(Math.min(0.05, echt / 1000)); meter.frame(echt, performance.now() - t0, r, dpr, p.naam);
    // te traag? eerst stap voor stap minder scherp, en op automatisch daarna een profiel lager
    if (echt < 200 && echt > 0) { rest += echt; n++; if (n >= 90) { const g = rest / n; traag = g > (p.half ? 40 : 21) ? traag + 1 : 0; n = rest = 0; if (traag >= 2) { traag = 0; if (factor > 0.7) { factor *= 0.85; maat(); } else if (keus === 'auto' && p.naam !== 'laag') { auto = p.naam === 'hoog' ? 'midden' : 'laag'; factor = 1; kies(); } } } }
  };
  requestAnimationFrame(lus); if (import.meta.env.DEV || vraag.has('debug')) Object.assign(window, { spel, U, renderer: r, meter, camera, sfeer, tekenFrame: frame, bosNa: () => na });
  addEventListener('keydown', (e) => { if (e.code === 'F3') { e.preventDefault(); spel.meten = !spel.meten; meter.aan = spel.meten; } });
  await spel.begin(await scherm.start(oud?.verz ?? null));
}
start().catch((e: unknown) => { console.error(e); const d = document.createElement('div'); d.className = 'scherm'; d.innerHTML = '<div class="in"><h2>Het bos laadt niet</h2><p>Controleer je verbinding en probeer het opnieuw. Werkt dat niet, dan ondersteunt deze browser geen WebGL 2.</p><button class="btn">Opnieuw proberen</button></div>'; d.querySelector('button')!.onclick = () => location.reload(); document.querySelector('#ui')!.append(d); });
