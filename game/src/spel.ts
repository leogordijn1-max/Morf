/** Knoopt alles aan elkaar: verkennen, volger, wilde Morfjes, vangen, vechten en het verhaal van het Fluisterbos. */
import { type Color, Vector3, type Scene } from 'three';
import { KARAKTER, KLEUREN, SOORT, type SoortId } from './data/morfjes.ts';
import { HELD, MORFJE } from './data/figuren.ts';
import { SLUIPSNELHEID, SLUIPZONE, UITLEG, Wild, type Aard } from './logica/gedrag.ts';
import { Volgpad } from './logica/gang.ts';
import { Gevecht, type Afloop, type GevechtOpties } from './logica/gevecht.ts';
import { aantalLichten, doel, vindLicht, type Licht } from './logica/opdracht.ts';
import { evoEis, evolueer, groei, groeiKandidaten, groeilicht, kanEvolueren, maakMorf, naam, teamVan, voegToe, type Morf } from './logica/team.ts';
import { HULP_NA, naWild, verhaalGevecht, verliesTip, type VerhaalId } from './logica/verhaal.ts';
import type { Veld } from './logica/veld.ts';
import { bewaar, nieuw, wis, type Spelstand } from './opslag.ts';
import type { Geluid } from './geluid.ts';
import type { Invoer } from './invoer.ts';
import type { Camera } from './beeld/camera.ts';
import type { Effecten } from './beeld/effecten.ts';
import { Figuur } from './beeld/figuur.ts';
import { U } from './beeld/gedeeld.ts';
import { KEUZES } from './beeld/kwaliteit.ts';
import { Leven } from './beeld/leven.ts';
import { Lichtje } from './beeld/sfeer.ts';
import { GevechtToneel, gevechtsmaat, wacht } from './beeld/toneel.ts';
import type { Wereld } from './beeld/wereld.ts';
import { prent, type Scherm } from './ui/scherm.ts';

/** zo lang moet je stilstaan (seconden) voordat je volger in slaap valt */
const DUT = 9;
const LOOP = 4.1, BOOM = 'De Fluisterboom', GROEN = ['#8ff5d2', '#ffffff', '#c8ffe9'] as const;
interface WildPaar { w: Wild; f: Figuur; lv: number }
export class Spel {
  stand: Spelstand; readonly held = new Figuur(HELD); readonly volger: Figuur; wilden: WildPaar[] = [];
  /** vrij = rondlopen, bezig = verhaal of gevecht */ modus: 'titel' | 'vrij' | 'bezig' = 'titel';
  x: number; z: number; vx = 0; vz = 0; private stil = 0; private stapT = 0; private readonly vz2 = new Volgpad(); private nachtDoel = 0; private zeker = 5; private waterD = 9; private waterT = 0; private onder: Wild | null = null;
  private readonly w: Wereld; private readonly veld: Veld; private readonly c: Camera; private readonly s: Scherm; private readonly g: Geluid; private readonly i: Invoer; private readonly e: Effecten; private readonly scene: Scene; private readonly leven: Leven; /** laat zien welk profiel nu echt draait */ beeldNaam = () => 'auto';
  private readonly lichten: Record<Licht, Lichtje>; private readonly kapjes: { x: number; z: number; aan: number }[]; private kapT = 0; private readonly deksel; private readonly kei; private readonly wortels; private readonly wachter: Figuur; private readonly vorst: Figuur; private keiT = 0; private poortT = 0; private instelling: (s: Spelstand, meten: boolean) => void; meten = false;
  constructor(o: { scene: Scene; wereld: Wereld; camera: Camera; scherm: Scherm; geluid: Geluid; invoer: Invoer; effecten: Effecten; stand: Spelstand; instelling: (s: Spelstand, meten: boolean) => void }) {
    this.scene = o.scene; this.w = o.wereld; this.veld = o.wereld.veld; this.c = o.camera; this.s = o.scherm; this.g = o.geluid; this.i = o.invoer; this.e = o.effecten; this.stand = o.stand; this.instelling = o.instelling; this.leven = new Leven(this.e, this.w.water, this.veld); { const I = this.w.info.inst, rij = (n: string, k: string, s: number, r: number) => (I[n] ?? []).map((p) => [p[0], p[1] + 0.4, p[2] + 0.3, k, s * Math.min(1, p[3] + 0.3), r] as [number, number, number, string, number, number]); this.leven.zetVast([[0, this.veld.terrein(0, -53) + 1, -52.6, '#7dffd0', 0.9, 3.2], ...rij('kristal1', '#a07bff', 0.8, 2.6), ...rij('kristal2', '#a98cff', 0.6, 2.1), ...(I.lantaarn ?? []).map((p) => [p[0], p[1] + 0.9, p[2] + 0.45, '#ffc46a', 0.95, 2.9] as [number, number, number, string, number, number]), ...rij('glimK', '#4fe0c0', 0.5, 1.8), ...rij('glimP', '#b48cff', 0.55, 2)]); } this.x = this.stand.x; this.z = this.stand.z;
    if (!this.veld.vrij(this.x, this.z)) { this.x = 0; this.z = -4.4; }
    const erbij = (f: Figuur) => { this.scene.add(f.groep); return f; }; erbij(this.held); this.volger = erbij(new Figuur(MORFJE.sprietje)); this.volger.dekking = 0;
    const P = this.w.info.plekken; this.lichten = { kring: new Lichtje(), ruine: new Lichtje(), berken: new Lichtje() }; for (const l of Object.values(this.lichten)) this.scene.add(l.mesh);
    this.lichten.kring.sterkte = 0; this.lichten.ruine.plek.set(-11, this.veld.terrein(-11, -21) + 1.9, -21); this.lichten.berken.plek.set(P.berken![0], this.veld.terrein(P.berken![0], P.berken![1]) + 1, P.berken![1]);
    this.kapjes = this.w.info.inst.glim1!.map((p) => ({ x: p[0], z: p[2], aan: 0 }));
    const kist = this.w.info.inst.kist![0]!; this.deksel = this.w.voorwerp('deksel', kist[0], kist[1] + 0.52, kist[2] - 0.3, 1, kist[4]); this.veld.blok.push({ id: 'kist', x: kist[0], z: kist[2], r: 0.75 });
    const [kx, kz] = this.w.info.kei; this.kei = this.w.voorwerp('steen4', kx, this.veld.terrein(kx, kz) - 0.1, kz, 0.95, 0.4); this.wortels = this.w.voorwerp('wortels', -6.2, this.veld.terrein(-6.2, -52), -51.9, 1.15, 0.12); this.veld.blok.push({ id: 'kei', x: kx, z: kz, r: 1.7 }, { id: 'poort', x: -6.2, z: -52.4, r: 1.7 });
    this.wachter = erbij(new Figuur(MORFJE.klinklarf)); this.wachter.zet(-11, this.veld.hoogte(-11, -19.9), -19.9); this.vorst = erbij(new Figuur(MORFJE.knopbeer)); this.vorst.grootte = 1.75; this.vorst.zet(kx, this.veld.hoogte(kx, kz), kz);
    const zaai = (sp: SoortId, a: Aard, x: number, z: number, r: number, lv: number) => { const w = new Wild(sp, a, { x, z, r }, Math.random() < 1 / 40), f = erbij(new Figuur(MORFJE[sp], w.glans)); if (a === 'zwemmer') f.schaduw = false; this.wilden.push({ w, f, lv }); };
    zaai('sprietje', 'slaper', 2.4, -16.4, 1, 3); zaai('sprietje', 'slaper', -5, -36.6, 1.5, 4); zaai('vonkkuiken', 'schrikachtig', -10.4, -36.4, 3.2, 4); zaai('vonkkuiken', 'schrikachtig', 9.6, -15.6, 2, 3); zaai('klinklarf', 'nieuwsgierig', 0.2, -36.2, 2.4, 4); zaai('gifvisje', 'zwemmer', 11.2, -36.6, 2, 4); zaai('gifvisje', 'zwemmer', 4.4, -27.6, 1.8, 3);
    this.i.tik = (a, b) => this.opTik(a, b); this.i.actie = () => { if (this.modus === 'vrij' && !this.s.open) this.s.actie?.(); }; this.s.opMenu = () => void this.menu(); this.s.opVecht = () => { const p = this.wilden.find((q) => q.w === this.onder); if (p && this.modus === 'vrij') void this.wildGevecht(p); };
    this.c.spring(this.x, this.veld.hoogte(this.x, this.z), this.z); this.herstel();
  }
  private get op() { return this.stand.opdracht; }
  private bewaar() { this.stand.x = this.x; this.stand.z = this.z; bewaar(this.stand); }
  /** Zet de wereld in de toestand die bij de voortgang hoort. */
  private herstel() {
    const o = this.op, wakker = o.fase === 'bevrijd' || o.fase === 'klaar'; this.nachtDoel = o.fase === 'ontwaakt' ? 1 : 0; const ontw = wakker || o.fase === 'ontwaakt';
    this.kei.toon(!ontw); this.vorst.dekking = ontw ? 1 : 0; if (wakker) this.poortOpen(true); if (o.lichten.ruine) this.wachter.dekking = 0; if (o.lichten.berken) this.lichten.berken.sterkte = 0; if (o.lichten.ruine) this.lichten.ruine.sterkte = 0; if (o.lichten.kring) this.kapjes.forEach((k) => (k.aan = 1)); if (o.kist) this.deksel.zet({ draai: 0, y: this.w.info.inst.kist![0]![1] + 0.95, z: this.w.info.inst.kist![0]![2] - 0.62 });
  }
  private poortOpen(meteen: boolean) { this.veld.blok = this.veld.blok.filter((b) => b.id !== 'poort'); if (meteen) this.wortels.toon(false); else this.poortT = 0.001; }
  async begin(sp: SoortId | null) {
    if (sp) { this.stand = { ...nieuw(), geluidUit: this.stand.geluidUit, licht: this.stand.licht, kwaliteit: this.stand.kwaliteit ?? 'auto' }; voegToe(this.stand.verz, maakMorf(this.stand.verz, sp, 3)); }
    this.nieuweVolger(); this.modus = 'bezig'; this.g.muziek(this.op.fase === 'ontwaakt' ? 'dreiging' : 'wereld'); await wacht(500);
    if (sp) { this.e.uiteen(this.voor(this.volger), GROEN, 22); this.volger.plof(0.6, 1.5); await wacht(500); await this.s.praat('', ['Vannacht viel er een ster in het bos. Sindsdien is het hier stil. Té stil.', 'Sleep met je duim om te lopen. Loop langs het pad naar de grote boom in het noorden.'], undefined); }
    this.vrij(); this.bewaar(); if (!sp && !this.op.uitleg.gloed) await this.gloei();
  }
  private vrij() { this.modus = 'vrij'; this.i.aan = true; this.s.toonKop(true); this.toonDoel(); }
  private bezig() { this.modus = 'bezig'; this.stil = 0; this.i.aan = false; this.i.laatLos(); this.vx = this.vz = 0; this.held.speel('rust'); this.s.toonKop(false); }
  private toonDoel() { const f = this.op.fase; this.s.doel(doel(this.op), aantalLichten(this.op), f === 'zoek' || f === 'terug', this.stand.verz.mon.some(kanEvolueren) || this.heeftGloed); }
  private voor(f: Figuur) { return new Vector3(f.plek.x, f.plek.y + f.lijf * 0.5, f.plek.z + 0.1); }
  private nieuweVolger() { const m = teamVan(this.stand.verz)[0]; if (!m) return; this.volger.wissel(MORFJE[m.sp], m.glans); this.volger.grootte = SOORT[m.sp].fase ? 0.85 : 0.95; this.volger.dekking = 1; this.vz2.zet(this.x, this.z); for (const [a, b] of [[-0.9, 0.7], [0.9, 0.7], [0, 1], [0, -1], [0, 0]] as const) if (this.veld.vrij(this.x + a, this.z + b)) { this.vz2.zet(this.x + a, this.z + b); break; } }

  /* ---------- elke frame ---------- */
  werkBij(dt: number) {
    const v = this.veld; this.stand.seconden += dt; const vrij = this.modus === 'vrij' && !this.s.open; this.i.aan = vrij; this.i.werkBij(); let ix = vrij ? this.i.x : 0, iz = vrij ? this.i.z : 0, sluipt = false;
    if (vrij) for (const { w } of this.wilden) { const d = w.afstand(this); if (w.actief && d < (w.aard === 'zwemmer' ? 3.4 : 4.7) && ix * (w.x - this.x) + iz * (w.z - this.z) > -0.1 * d) sluipt = true; }
    const top = sluipt ? SLUIPSNELHEID : LOOP, r = 1 - Math.exp(-dt * (ix || iz ? 13 : 18)); this.vx += (ix * top - this.vx) * r; this.vz += (iz * top - this.vz) * r;
    let snel = Math.hypot(this.vx, this.vz); if (snel < 0.05) { this.vx = this.vz = snel = 0; }
    if (snel) { const [a, b] = v.beweeg(this.x, this.z, this.vx * dt, this.vz * dt), echt = Math.hypot(a - this.x, b - this.z) / Math.max(dt, 1e-4); this.x = a; this.z = b; this.held.richting = (Math.round(Math.atan2(this.vx, this.vz) / (Math.PI / 4)) + 8) % 8; if (echt < 0.35 && snel > 1) snel = 0.2; }
    this.stil = snel > 0.25 ? 0 : this.stil + dt; const loopt = snel > 0.35, H = this.held; H.speel(loopt ? 'loop' : 'rust'); H.snelheid = loopt ? (sluipt ? 0.5 : 0.35 + 0.65 * (snel / LOOP)) : 1; const y = v.hoogte(this.x, this.z); H.zet(this.x, H.plek.y + (y - H.plek.y) * Math.min(1, dt * 16), this.z);
    if (loopt && (this.stapT -= dt * (sluipt ? 0.55 : snel / LOOP)) <= 0) { this.stapT = 0.31; const o = v.ondergrond(this.x, this.z); this.g.voetstap(o, sluipt); if (!sluipt) this.e.stof(new Vector3(this.x, y, this.z + 0.1), o === 'gras' ? '#9db45a' : '#b9a27c', 3); }
    this.loopVolger(dt, snel);
    if (this.modus !== 'titel') this.wildStap(dt, vrij, snel);
    this.verhaal(dt, vrij); if (vrij) { this.acties(); this.pijl(); if ((this.zeker -= dt) < 0) { this.zeker = 5; this.bewaar(); } } else this.s.wijs(null);
    for (const f of [H, this.volger, this.wachter, this.vorst]) { f.groep.visible = f.dekking > 0.01; if (f.groep.visible) f.werkBij(dt); }
    U.speler.value.copy(H.plek); U.nacht.value += (this.nachtDoel - U.nacht.value) * (1 - Math.exp(-dt * 1.1)); (this.scene.background as Color).copy(U.mist.value); U.wind.value = 1 + U.nacht.value * 0.5; this.raakWereld(dt);
    this.c.doel.set(this.x, y, this.z); this.c.zoomDoel = this.onder ? 0.84 : 1;
    if ((this.waterT -= dt) < 0) { this.waterT = 0.4; let d = 11; for (const R of [1.5, 3, 5, 7.5, 10]) for (let h = 0; h < 6.2; h += 0.785) if (d > R && v.water(this.x + Math.cos(h) * R, this.z + Math.sin(h) * R)) d = R; this.waterD = d; } this.g.omgeving(dt, this.waterD, this.modus === 'vrij' && U.nacht.value < 0.4);
  }
  /** Wie er rondloopt laat sporen na in gras, water en licht. */
  private raakWereld(dt: number) {
    const L = this.leven, m = teamVan(this.stand.verz)[0]; L.begin(); if (this.held.dekking > 0.3) L.figuur(this.held, null, dt); if (m && this.modus !== 'titel') L.figuur(this.volger, SOORT[m.sp].el, dt);
    for (const { w, f } of this.wilden) if (f.groep.visible) L.figuur(f, SOORT[w.sp].el, dt, { zwemt: w.aard === 'zwemmer' && U.gevecht.value < 0.3 }); if (this.wachter.groep.visible && this.bij(-11, -19.9, 16)) L.figuur(this.wachter, null, dt); if (this.vorst.groep.visible) L.figuur(this.vorst, null, dt);
    for (const l of Object.values(this.lichten)) if (l.sterkte > 0.05 && this.bij(l.plek.x, l.plek.z, 18)) L.licht(l.plek.x, l.plek.y - 0.5, l.plek.z, '#6ff0c4', l.sterkte * 0.9, 3); L.gloeiers(dt, this.x, this.z); L.beek(dt, this.x, this.z);
  }
  private loopVolger(dt: number, snel: number) {
    const f = this.volger, p = this.vz2; if (this.modus === 'titel' || U.gevecht.value > 0.02) return;
    if (p.stap(dt, this.x, this.z, snel, 1.15 + f.def.breedte * 0.25)) f.plof(0.5, 1.5); const loopt = p.loopt; if (loopt) f.kijk(p.rx, p.rz);
    const dut = !loopt && this.modus === 'vrij' && this.stil > DUT && !!f.def.anim.slaap; f.speel(loopt ? 'loop' : dut ? 'slaap' : 'rust'); f.snelheid = loopt ? 0.8 + snel * 0.1 : 1; f.hoog = loopt && !f.levend ? Math.abs(Math.sin(this.stand.seconden * 9)) * 0.07 : 0; const y = this.veld.hoogte(p.x, p.z); f.zet(p.x, f.plek.y + (y - f.plek.y) * Math.min(1, dt * 14), p.z);
  }
  private wildStap(dt: number, vrij: boolean, snel: number) {
    const sp = { x: this.x, z: this.z, snelheid: snel, stil: this.stil }; let dicht: WildPaar | null = null, bd = SLUIPZONE;
    for (const p of this.wilden) {
      const { w, f } = p; if (vrij || !w.bezig) { const g = vrij ? w.stap(dt, sp, this.veld) : null;
        if (g === 'twijfel') this.g.twijfel(); if (g === 'kijk') { this.g.kijk(); f.plof(0.88, 1.16); } if (g === 'nadert') this.g.tik(); if (g === 'sprong') { this.e.element('storm', this.voor(f), this.voor(f), 0.4); f.plof(1.3, 0.7); }
        if (g === 'schrik') { this.g.schrik(); this.e.uiteen(this.voor(f), ['#ffffff', '#ffe27a'], 14); this.s.melding(this.op.uitleg.schrik ? 'Hij schrok en is weg!' : 'Weg! Laat los zodra je ? of ! ziet.'); this.op.uitleg.schrik = 1; } if (g === 'grijp') void this.vang(p); }
      const zwem = w.aard === 'zwemmer', y = zwem ? -0.3 : this.veld.hoogte(w.x, w.z); f.zet(w.x, y, w.z); f.hoog = zwem ? -0.12 + Math.sin(this.stand.seconden * 2 + w.thuis.x) * 0.05 : w.beweegt && !f.levend ? Math.abs(Math.sin(this.stand.seconden * 10)) * 0.1 : 0; f.speel(w.beweegt ? 'loop' : 'rust'); f.slaap(w.stand === 'slaapt'); f.donker = w.stand === 'slaapt' ? 0.12 : 0; if (w.beweegt) f.kijk(w.vx, w.vz); else if (w.stand === 'twijfelt' || w.stand === 'kijkt') f.kijk(this.x - w.x, this.z - w.z);
      const nabij = this.modus === 'bezig' && U.gevecht.value > 0.02 && !w.bezig; if (!w.bezig) f.dekking = nabij ? 0 : w.zichtbaar; f.groep.visible = f.dekking > 0.01 && Math.abs(w.z - this.z) < 24; if (f.groep.visible) f.werkBij(dt); if (zwem && w.beweegt && Math.random() < dt * 5) this.e.stof(new Vector3(w.x, -0.2, w.z + 0.1), '#9fe6e0', 2);
      const d = w.afstand(this); if (vrij && w.actief && d < bd) { bd = d; dicht = p; } const q = vrij && f.groep.visible && w.actief && d < 9 ? this.c.naarScherm(new Vector3(w.x, y + f.lijf + 0.35, w.z)) : null; this.s.teken(w, q);
    }
    const nu = dicht?.w ?? null; if (nu !== this.onder) { this.onder = nu; if (vrij) { this.s.wild(nu, nu ? UITLEG[nu.aard] : '', !!nu && !!this.stand.verz.gevangen[nu.sp]); this.g.muziek(nu ? 'sluip' : this.op.fase === 'ontwaakt' ? 'dreiging' : 'wereld'); if (nu && !this.op.uitleg.sluip) void this.leerSluipen(nu); } } else if (nu && vrij) this.s.wild(nu, UITLEG[nu.aard], !!this.stand.verz.gevangen[nu.sp]);
  }
  private async leerSluipen(w: Wild) { this.op.uitleg.sluip = 1; this.bezig(); this.c.toon(new Vector3(w.x, 0.3, w.z)); await wacht(700); await this.s.praat('', ['Een wild Morfje! Dichtbij ga je vanzelf sluipen.', 'Zie je een <b>?</b> dan kijkt hij zo op. Laat los en sta stil. Bij <b>!</b> ziet hij elke beweging.', 'Kom je dichtbij genoeg, dan verschijnt een ring. Tik op tijd om hem te vangen.'], w.sp); this.c.toon(null); this.vrij(); this.onder = null; }

  /* ---------- vangen en vechten ---------- */
  private async vang(p: WildPaar) {
    const { w, f } = p, d = SOORT[w.sp], v = this.stand.verz; this.bezig(); this.c.toon(new Vector3(w.x, f.plek.y + 0.3, w.z)); this.c.zoomDoel = 0.7; this.s.melding('Nu! Tik als de ring op de cirkel zit', 1300); await wacht(620);
    const q = await this.s.ring(this.c.naarScherm(this.voor(f)), KARAKTER[d.el].q * 1.1, false, 0); this.c.toon(null);
    if (q === 'M') { this.g.mis(); this.s.melding('Net niet! Hij glipt weg.'); w.jaagWeg(this); await wacht(500); this.vrij(); return; }
    this.g.gevangen(); this.e.uiteen(this.voor(f), KLEUREN[d.el], 50, 1.5); this.e.cirkel(this.voor(f), GROEN, 30, 1.1); f.flits(); this.s.groot(q === 'P' ? 'PERFECT' : 'GEVANGEN'); this.volger.plof(0.75, 1.3); f.dekking = 0;
    const eerste = !v.gevangen[w.sp], m = maakMorf(v, w.sp, p.lv, w.glans); if (q === 'P') m.aantal = 2; const o = voegToe(v, m), op = eerste ? groei(v, 5) : []; w.verdwijn(40); await wacht(900);
    if (eerste || w.glans) await this.s.bericht(prent(w.sp, w.glans), `${naam(o)} gaat mee!`, `${d.txt}${q === 'P' ? '<br><br>Perfecte greep: je krijgt er <b>2</b>.' : ''}${op.length ? '<br><br>' + op.join('<br>') : ''}`); else this.s.melding(`${naam(o)} gevangen, je hebt er nu ${o.aantal}`);
    this.vrij(); this.bewaar();
  }
  /** Zoekt een open plek vlakbij voor het gevecht. Wat tussen een Morfje en de camera staat telt zwaar: een stronk mag hem niet verbergen. */
  private arena(x: number, z: number) { let best = [x, z] as [number, number], bs = -99; for (let i = 0; i < 70; i++) { const h = i * 2.4, r = Math.sqrt(i) * 0.5, a = x + Math.cos(h) * r, b = z + Math.sin(h) * r; let s = -r * 0.5; for (const [p, q] of [[0, 0], [1.2, -1.5], [-1.1, 1], [1.8, 0], [-1.8, 0], [0, 2], [0, -2.6], [0, 3.4]] as const) if (this.veld.vrij(a + p, b + q)) s += 1; for (const [p, q] of [[-0.98, 0.9], [-1.5, 1.5], [-0.98, 1.7], [-0.4, 1.5], [-0.98, 2.5], [1, -1.5], [1, -0.7], [1.5, -0.7]] as const) if (!this.veld.vrij(a + p, b + q)) s -= 1.5; if (s > bs) { bs = s; best = [a, b]; } } return best; }
  private async gevecht(o: { verhaal?: VerhaalId; wild?: { sp: SoortId; lv: number }; vijand: Figuur; bij?: [number, number]; vooraf?: string }): Promise<Afloop> {
    for (let hulp = false; ;) {
      const r = await this.strijd(o, o.verhaal ? verhaalGevecht(o.verhaal, hulp) : { vijand: o.wild!, trap: 1, moeilijkheid: this.stand.moeilijkheid }); if (r.uit !== 'verloren' || r.keus === 'terug') return r.uit; hulp = r.keus === 'hulp';
    }
  }
  /** Eén poging. Na verlies kies je meteen: opnieuw, opnieuw met hulp of terug. */
  private async strijd(o: { verhaal?: VerhaalId; vijand: Figuur; bij?: [number, number]; vooraf?: string }, p: GevechtOpties): Promise<{ uit: Afloop; keus: 'opnieuw' | 'hulp' | 'terug' }> {
    this.bezig(); const F = o.vijand, eigen = this.volger, m = teamVan(this.stand.verz)[0]!, [ax, az] = o.bij ?? this.arena(this.x, this.z), ay = this.veld.hoogte(ax, az), start = { x: F.plek.x, y: F.plek.y, z: F.plek.z, g: F.grootte }, mij = { x: this.vz2.x, z: this.vz2.z }, gE = eigen.grootte;
    this.s.gevechtOpen(); this.g.muziek(p.baas ? 'baas' : 'gevecht'); const t = new GevechtToneel(this.s, this.g, this.c, this.e, eigen, F, (aan) => { if (aan && p.baas) this.nachtDoel = 1; }), b = new Gevecht(teamVan(this.stand.verz), p, t), baas = b.baas; let keus: 'opnieuw' | 'hulp' | 'terug' = 'terug';
    this.s.toonKnoppen(b); this.c.tijdGevecht = baas ? 1.5 : 1.15; this.c.naarGevecht(new Vector3(ax, ay, az), (this.s.onderHoogte - this.s.bovenHoogte) / 2 + 6); F.gevecht = eigen.gevecht = true; F.spiegel = false; F.richting = 7; eigen.spiegel = true; eigen.richting = 1; F.hoog = eigen.hoog = 0; F.stil = false; F.donker = 0;
    U.tegen.value.set(ax + 1.0, ay, az - 1.5); const vx = ax + 1.0, vz = az - 1.5, ex = ax - 0.98, ez = az + 0.9, t0 = performance.now(), D = this.c.tijdGevecht * 1000, vy = this.veld.hoogte(vx, vz), ey = this.veld.hoogte(ex, ez), gv = gevechtsmaat(SOORT[p.vijand.sp].fase, !!baas), ge = gevechtsmaat(SOORT[m.sp].fase, false); F.speel('loop'); eigen.speel('loop');
    await new Promise<void>((r) => { const stap = () => { const k = Math.min(1, (performance.now() - t0) / D), e = k * k * (3 - 2 * k); F.zet(start.x + (vx - start.x) * e, start.y + (vy - start.y) * e + Math.sin(e * Math.PI) * 0.5, start.z + (vz - start.z) * e); eigen.zet(mij.x + (ex - mij.x) * e, ey * e + this.veld.hoogte(mij.x, mij.z) * (1 - e) + Math.sin(e * Math.PI) * 0.5, mij.z + (ez - mij.z) * e); F.grootte = start.g + (gv - start.g) * e; eigen.grootte = gE + (ge - gE) * e; this.held.dekking = Math.max(0, 1 - k * 2.2); if (k < 1) requestAnimationFrame(stap); else r(); }; stap(); });
    F.speel('rust'); eigen.speel('rust'); this.e.stof(F.plek, '#b9a27c', 10); this.c.schud(baas ? 0.5 : 0.2);
    if (!this.op.uitleg.vecht) { this.op.uitleg.vecht = 1; await this.s.praat('', ['Elke klap is een ring. Tik als de gekleurde ring precies op de witte cirkel zit.', 'Valt hij aan, dan doe je hetzelfde. Perfect is een parade: geen schade.', 'Bovenin zie je zijn volgende zetten. Perfecte klappen breken zijn pantser. Dan verliest hij een beurt en doe jij extra schade.'], m.sp); }
    t.zeg(o.vooraf ?? 'Jouw beurt.'); const uit = await b.speel();
    if (o.verhaal) { const n = (this.op.verloren ??= {}); if (uit === 'verloren') n[o.verhaal] = (n[o.verhaal] ?? 0) + 1; else if (uit === 'gewonnen') delete n[o.verhaal]; } else this.stand.moeilijkheid = naWild(this.stand.moeilijkheid, uit, b.team.reduce((x, q) => x + q.hp / q.max, 0) / b.team.length);
    this.bewaar();
    if (uit === 'gewonnen') { eigen.juich(); this.g.muziek(''); this.s.groot(baas ? 'BEVRIJD' : 'GEWONNEN'); this.g.wijsje([523, 659, 784, 1047]); await wacht(baas ? 1500 : 1000); } else if (uit === 'verloren') { F.juich(); this.g.muziek(''); await wacht(300); const met = !!o.verhaal && (this.op.verloren?.[o.verhaal] ?? 0) >= HULP_NA, n = await this.s.bericht('', b.vijand.hp / b.vijand.max < 0.2 ? 'Zó dichtbij!' : 'Verslagen', `Hij had nog ${Math.ceil((b.vijand.hp / b.vijand.max) * 100)}% leven over.<br><br><b>Tip:</b> ${verliesTip(b)}${met ? '<br><br>Met hulp van het bos heeft hij iets minder leven en slaat hij zachter. Alleen in dit gevecht.' : ''}`, 'Opnieuw', ...(met ? ['Opnieuw met hulp'] : []), 'Terug'); keus = n === 0 ? 'opnieuw' : met && n === 1 ? 'hulp' : 'terug'; }
    this.s.gevechtDicht(); this.c.naarWereld(); F.gevecht = eigen.gevecht = false; F.grootte = start.g; F.zet(start.x, start.y, start.z); this.vz2.zet(mij.x, mij.z); this.nieuweVolger(); this.held.dekking = 1; this.g.muziek('wereld'); await wacht(700); return { uit, keus };
  }
  private async wildGevecht(p: WildPaar) {
    p.w.bezig = true; const uit = await this.gevecht({ wild: { sp: p.w.sp, lv: p.lv }, vijand: p.f });
    if (uit === 'gewonnen') { const op = groei(this.stand.verz, p.lv + 1); p.w.verdwijn(25); p.f.dekking = 0; this.s.melding(op.join(', ') || 'Gewonnen! Je team is hier al sterk genoeg.'); } else p.w.jaagWeg(this);
    this.vrij(); this.bewaar();
  }
  private async menu() {
    if (this.modus !== 'vrij' || this.s.open) return; const voor = this.stand.verz.team[0], k = await this.s.team(this.stand.verz, { geluidUit: this.stand.geluidUit, kwaliteit: this.beeldNaam(), meten: this.meten, gloed: this.heeftGloed });
    if (k.doe === 'gloed') return this.gloei();
    if (k.doe === 'evo') { await this.s.evolutie(k.m, () => evolueer(this.stand.verz, k.m)); this.nieuweVolger(); } if (k.doe === 'geluid') this.stand.geluidUit = this.g.gedempt = !this.stand.geluidUit; if (k.doe === 'kwaliteit') this.stand.kwaliteit = KEUZES[(KEUZES.indexOf(this.stand.kwaliteit ?? 'auto') + 1) % KEUZES.length]!; if (k.doe === 'meten') this.meten = !this.meten;
    if (k.doe === 'wis' && (await this.s.bericht('', 'Opnieuw beginnen?', 'Je Morfjes en voortgang in dit bos verdwijnen. Je oude Morfjes-game blijft zoals hij is.', 'Nee, terug', 'Ja, wis alles'))) { wis(); this.modus = 'bezig'; location.reload(); return; }
    this.instelling(this.stand, this.meten); if (this.stand.verz.team[0] !== voor) this.nieuweVolger(); this.toonDoel(); this.bewaar(); if (k.doe === 'geluid' || k.doe === 'kwaliteit' || k.doe === 'meten') void this.menu();
  }

  /* ---------- verhaal ---------- */
  private bij(x: number, z: number, r: number) { return Math.hypot(this.x - x, this.z - z) < r; }
  private opTik(a: number, b: number) { if (this.modus !== 'vrij' || !this.s.actie) return; const [x, y] = this.c.naarScherm(this.voor(this.held)); if (Math.hypot(a - x, b - y) < 190) this.s.actie(); }
  private acties() {
    const o = this.op, k = this.w.info.inst.kist![0]!, [kx, kz] = this.w.info.kei;
    if (this.bij(0, -51, 2.6) && o.fase !== 'ontwaakt') this.s.knop(o.fase === 'terug' ? 'Geef de lichtjes' : 'Luister', () => void this.boom()); else if (!o.kist && this.bij(k[0], k[2], 1.7)) this.s.knop('Maak open', () => void this.kist()); else if (o.fase === 'ontwaakt' && this.bij(kx, kz, 4.2)) this.s.knop('Vecht', () => void this.vorstGevecht(true)); else if ((o.fase === 'bevrijd' || o.fase === 'klaar') && this.bij(kx, kz, 2.8)) this.s.knop('Praat', () => void this.metVorst()); else if (o.fase !== 'ontwaakt' && o.fase !== 'bevrijd' && o.fase !== 'klaar' && this.bij(kx, kz, 2.6)) this.s.knop('Bekijk', () => void this.steen()); else if (o.fase !== 'klaar' && !(o.fase === 'bevrijd') && this.bij(-6.2, -51.8, 2.6)) this.s.knop('Bekijk', () => void this.zegt('', ['Dikke wortels sluiten de doorgang af. Erachter ruist water.'])); else if (!o.lichten.ruine && this.bij(-11, -19.9, 2.5)) this.s.knop('Praat', () => void this.wacht_()); else this.s.knop(null);
  }
  private async zegt(wie: string, r: string[], sp?: SoortId) { this.bezig(); await this.s.praat(wie, r, sp); this.vrij(); }
  private async steen() { this.keiT = 0.8; await this.zegt('', ['Een grote mossige kei. Hij voelt warm.', 'Beweegt hij nou?']); }
  private pijl() {
    const o = this.op, P = this.w.info.plekken; let t: [number, number] | null = null; if (o.fase === 'begin' || o.fase === 'terug') t = [0, -50.5]; else if (o.fase === 'bevrijd') t = [-6.2, -51.6]; else if (o.fase === 'ontwaakt') t = this.w.info.kei; else if (o.fase === 'zoek') { let b = 1e9; for (const l of ['kring', 'ruine', 'berken'] as Licht[]) if (!o.lichten[l]) { const [x, z] = P[l]!, d = Math.hypot(x - this.x, z - this.z); if (d < b) { b = d; t = [x, z]; } } }
    if (!t || this.onder || this.bij(t[0], t[1], 5)) { this.s.wijs(null); return; } const [hx, hy] = this.c.naarScherm(this.voor(this.held)), dx = t[0] - this.x, dz = (t[1] - this.z) * 0.8, l = Math.hypot(dx, dz); this.s.wijs({ x: hx + (dx / l) * 74, y: hy + (dz / l) * 74, hoek: Math.atan2(dz, dx) });
  }
  private async pak(l: Licht, van: Lichtje) {
    this.bezig(); const a = van.plek.clone(), t0 = performance.now(); this.g.lichtje(aantalLichten(this.op)); this.held.richting = 0; await new Promise<void>((r) => { const s = () => { const k = Math.min(1, (performance.now() - t0) / 800); van.plek.lerpVectors(a, new Vector3(this.x, this.held.plek.y + 1.9, this.z), k * k * (3 - 2 * k)); if (k < 1) requestAnimationFrame(s); else r(); }; s(); });
    this.e.cirkel(this.voor(this.held), GROEN, 40, 1.2, 1.4); this.e.uiteen(van.plek, GROEN, 30); van.sterkte = 0; const klaar = vindLicht(this.op, l), op = groei(this.stand.verz, 5), n = aantalLichten(this.op); this.bewaar(); this.s.groot(`Lichtje ${n} van 3`, '#8ff5d2'); this.volger.plof(0.75, 1.3); await wacht(900); this.vrij(); this.s.melding(klaar ? 'Alle lichtjes gevonden! Terug naar de boom.' : op.length ? op.join(', ') : 'Het lichtje zweeft met je mee.', 3200); this.bewaar(); if (!this.op.uitleg.gloed) await this.gloei();
  }
  private get heeftGloed() { return this.op.gloed === 'open' && groeiKandidaten(this.stand.verz).length > 0; }
  /** Het groeilicht: één keer een jonge starter laten evolueren, nog voor de baas. Uitstellen kan; dan staat het bij Team. */
  private async gloei() {
    if (!this.heeftGloed) return; this.bezig(); const v = this.stand.verz, k = groeiKandidaten(v), wordt = (m: Morf) => SOORT[evoEis(m)!.naar].naam, wie = k.map((m) => `<b>${naam(m)}</b> level ${m.lv} wordt <b>${wordt(m)}</b> level ${Math.max(m.lv, 6)}${v.team.includes(m.id) ? '' : ' (reserve)'}.`).join('<br>');
    const i = await this.s.bericht(k.length > 1 ? `<div class="gloei">${k.map((m) => prent(m.sp, m.glans)).join('')}</div>` : prent(k[0]!.sp, k[0]!.glans), 'Een groeilicht!', `De lichtjes gloeien samen op en kunnen één jong Morfje laten groeien. Dit kan één keer.<br><br>${wie}`, ...k.map((m) => (k.length > 1 ? `Kies ${naam(m)}` : `Laat ${naam(m)} groeien`)), 'Later'), m = k[i];
    this.op.uitleg.gloed = 1; if (!m) { this.bewaar(); this.vrij(); this.s.melding('Je bewaart het groeilicht. Je vindt het bij Team.', 3400); return; }
    // groei en ontvangst gaan in één keer de opslag in: herladen kan het licht niet kwijtmaken of verdubbelen
    const n = await this.s.evolutie(m, () => { const q = groeilicht(v, m); this.op.gloed = 'klaar'; this.bewaar(); return q; });
    this.nieuweVolger(); this.vrij(); this.bewaar(); this.s.melding(v.team.includes(n.id) ? `Probeer ${naam(n)} uit tegen een wild Morfje!` : `${naam(n)} zit bij je reserve. Zet hem in je team bij Team.`, 3800);
  }
  private verhaal(dt: number, vrij: boolean) {
    const o = this.op, zoek = o.fase === 'zoek', L = this.lichten, schaal = this.c.cam.userData.schaal as number, t = U.tijd.value;
    // paddenstoelenkring: raak de drie grote hoeden aan
    if (zoek && !o.lichten.kring && vrij) { let aan = 0; this.kapT = Math.max(0, this.kapT - dt); this.kapjes.forEach((k, i) => { if (!k.aan && this.bij(k.x, k.z, 1.55)) { k.aan = 1; this.kapT = 14; this.g.paddenstoel(this.kapjes.filter((q) => q.aan).length - 1); this.e.uiteen(new Vector3(k.x, this.veld.terrein(k.x, k.z) + 1, k.z), GROEN, 20); if (!this.op.uitleg.kap) { this.op.uitleg.kap = 1; this.s.melding('De paddenstoel zingt! Raak ze alle drie aan.', 3200); } void i; } aan += k.aan; }); if (aan === 3 && this.kapT > 0) { this.kapT = 0; const [x, z] = this.w.info.plekken.kring!; L.kring.plek.set(x, this.veld.terrein(x, z) + 1.6, z); L.kring.sterkte = 1; void this.pak('kring', L.kring); } else if (aan && this.kapT <= 0) { this.kapjes.forEach((k) => (k.aan = 0)); this.g.mis(); this.s.melding('De paddenstoelen vallen stil. Iets sneller!'); } }
    this.kapjes.forEach((k, i) => { const g = this.w.glim.value[i]; if (g) { g.x = k.x; g.y = k.z; g.z += ((k.aan ? 1.5 : 0.35 + U.nacht.value * 0.5) - g.z) * Math.min(1, dt * 5); } });
    // berkenweide: het lichtje is schuw en komt pas als je stilstaat
    if (!o.lichten.berken) { const l = L.berken; l.sterkte = zoek ? 1 : 0.35; if (zoek && vrij) { const d = Math.hypot(l.plek.x - this.x, l.plek.z - this.z), [cx, cz] = this.w.info.plekken.berken!; if (d < 5.5 && !this.op.uitleg.licht) { this.op.uitleg.licht = 1; this.s.melding('Het lichtje is schuw. Sta eens helemaal stil...', 3600); } if (this.stil > 1.1 && d < 7) { l.plek.x += ((this.x - l.plek.x) / d) * Math.min(d, dt * 1.7); l.plek.z += ((this.z - l.plek.z) / d) * Math.min(d, dt * 1.7); if (d < 0.7) void this.pak('berken', l); } else if (d < 3.6 && this.stil < 0.1) { const a = Math.atan2(l.plek.z - this.z, l.plek.x - this.x) + 0.5; let nx = l.plek.x + Math.cos(a) * dt * 5, nz = l.plek.z + Math.sin(a) * dt * 5; const q = Math.hypot(nx - cx, nz - cz); if (q > 4.4) { nx = cx + ((nx - cx) / q) * 4.4 - Math.sin(a) * dt * 4; nz = cz + ((nz - cz) / q) * 4.4 + Math.cos(a) * dt * 4; } l.plek.x = nx; l.plek.z = nz; } l.plek.y = this.veld.terrein(l.plek.x, l.plek.z) + 1.1; } }
    if (!o.lichten.ruine) L.ruine.sterkte = zoek ? 1 : 0.35; this.wachter.spiegel = this.x > -11; this.wachter.richting = this.x > -11 ? 1 : 7; for (const l of Object.values(L)) l.werkBij(schaal);
    // de kei ademt, en schudt als je hem aanraakt
    const [kx, kz] = this.w.info.kei; if (o.fase !== 'ontwaakt' && o.fase !== 'bevrijd' && o.fase !== 'klaar' && this.bij(kx, kz, 14)) { this.keiT = Math.max(0, this.keiT - dt); const y = this.veld.terrein(kx, kz) - 0.1; this.kei.zet({ schaal: 0.95 * (1 + Math.sin(t * 1.5) * 0.012), y: y + Math.sin(t * 1.5) * 0.02, x: kx + (this.keiT > 0 ? Math.sin(t * 60) * 0.05 : 0) }); }
    if (this.poortT) { this.poortT += dt; this.wortels.zet({ y: this.veld.terrein(-6.2, -52) - this.poortT * 1.4 }); if (this.poortT > 2.6) { this.poortT = 0; this.wortels.toon(false); } }
    if (vrij && o.fase === 'bevrijd' && this.bij(-6.2, -52.2, 1.7)) void this.einde();
  }
  private async boom() {
    const o = this.op; if (o.fase === 'terug') return this.ontwaken(); this.bezig(); this.c.toon(new Vector3(0, 2.4, -52.6));
    if (o.fase === 'begin') { await this.s.praat(BOOM, ['Jij... hoort mij? Mooi. Het is lang geleden dat iemand luisterde.', 'Toen de ster viel, zijn mijn drie lichtjes weggevlucht. Zonder licht kan ik dit bos niet beschermen.', 'Eén verstopt zich in de zingende kring in het oosten. Eén bij de oude ruïne in het westen. En één danst tussen de berken.', 'En ook dit: waar stenen in het water liggen, slaapt iets dat uit de hemel kwam.']); o.fase = 'zoek'; this.g.wijsje([392, 494, 587], 0.14); }
    else if (o.fase === 'zoek') await this.s.praat(BOOM, [[!o.lichten.kring && 'In het oosten zingen de paddenstoelen. Raak ze alle drie aan.', !o.lichten.ruine && 'Bij de ruïne in het westen bewaakt iemand mijn licht.', !o.lichten.berken && 'Het licht tussen de berken is bang. Sta stil, dan komt het.'].filter(Boolean).join(' ') as string]);
    else await this.s.praat(BOOM, [o.kist ? 'Alle geheimen van dit bos ken je nu. Bijna alle.' : 'Het bos ademt weer. Heb je de stenen in het water al gevonden?']);
    this.c.toon(null); this.vrij(); this.bewaar();
  }
  private async wacht_() {
    const o = this.op; if (o.fase === 'begin') return this.zegt('', ['Een Klinklarf zit op iets glimmends. Hij kijkt je boos aan.'], 'klinklarf'); this.bezig(); this.c.toon(new Vector3(-11, 1, -20)); await this.s.praat('Klinklarf', ['Mijn! Glimt! Van mij!', 'Hij klemt zijn kaken om het lichtje en zet zich schrap.'], 'klinklarf'); this.c.toon(null);
    if ((await this.gevecht({ verhaal: 'wachter', vijand: this.wachter })) !== 'gewonnen') { this.wachter.dekking = 1; this.vrij(); this.bewaar(); return; }
    this.wachter.dekking = 1; const v = this.stand.verz, m = voegToe(v, maakMorf(v, 'klinklarf', 5)); groei(v, 5); await this.s.praat('Klinklarf', ['...Jij bent sterk. Glimmer mag weg.', 'Mag ik mee? Misschien vind jij nog meer glimmers.'], 'klinklarf'); this.g.gevangen(); this.e.uiteen(this.voor(this.wachter), KLEUREN.metaal, 30); this.wachter.dekking = 0; await this.s.bericht(prent('klinklarf'), `${naam(m)} gaat mee!`, SOORT.klinklarf.txt); await this.pak('ruine', this.lichten.ruine);
  }
  private async kist() {
    this.bezig(); const k = this.w.info.inst.kist![0]!, y = k[1]; this.g.kist(); this.c.toon(new Vector3(k[0], y + 0.4, k[2])); const t0 = performance.now(); await new Promise<void>((r) => { const s = () => { const q = Math.min(1, (performance.now() - t0) / 600); this.deksel.zet({ y: y + 0.52 + q * 0.43, z: k[2] - 0.3 - q * 0.32 }); if (q < 1) requestAnimationFrame(s); else r(); }; s(); });
    const p = new Vector3(k[0], y + 0.8, k[2]); this.e.uiteen(p, KLEUREN.kosmos, 60, 1.6); this.e.cirkel(p, KLEUREN.kosmos, 40, 1.2, 1.6); this.c.schud(0.25); await wacht(700); this.op.kist = true; const v = this.stand.verz, m = voegToe(v, maakMorf(v, 'sterrups', 5)); this.g.gevangen();
    await this.s.bericht(prent('sterrups'), 'Een Sterrups!', `Hij sliep in de kist, opgerold om een splinter van de gevallen ster.<br><br>${SOORT.sterrups.txt}<br><br><b>Geheim gevonden.</b> ${v.team.includes(m.id) ? 'Hij zit nu in je team.' : 'Je vindt hem bij je reserve.'}`); this.c.toon(null); this.vrij(); this.bewaar();
  }
  /** De onverwachte gebeurtenis: de kei waar je steeds langsliep, wordt wakker. */
  private async ontwaken() {
    this.bezig(); const top = new Vector3(0, 6.5, -53.4), van = new Vector3(this.x, this.held.plek.y + 1.6, this.z), L = Object.values(this.lichten); this.c.toon(new Vector3(0, 3, -52)); this.g.lichtje(3); const t0 = performance.now(); L.forEach((l) => (l.sterkte = 1));
    await new Promise<void>((r) => { const s = () => { const k = Math.min(1, (performance.now() - t0) / 2300); L.forEach((l, i) => { const e = k * k * (3 - 2 * k), h = i * 2.09 + k * 9; l.plek.lerpVectors(van, top, e).add(new Vector3(Math.cos(h) * (1.4 * Math.sin(k * 3.14) + 0.4), 0, Math.sin(h) * 0.7)); l.sterkte = 1 - Math.max(0, k - 0.85) * 6.6; }); if (k < 1) requestAnimationFrame(s); else r(); }; s(); }); this.e.uiteen(top, GROEN, 80, 2.4); await wacht(500);
    await this.s.praat(BOOM, ['Ahh... ik voel mijn wortels weer. Dank je, kleine luisteraar.', 'Maar... wat is dat? De ster. Ze roept hem. Pas op, achter je!']); this.op.fase = 'ontwaakt'; this.bewaar(); this.nachtDoel = 1; this.g.muziek('dreiging'); const [kx, kz] = this.w.info.kei; this.c.toon(new Vector3(kx, 0.8, kz)); this.g.beving(); this.keiT = 3; for (let i = 0; i < 7; i++) { this.c.schud(0.35 + i * 0.07); this.e.stof(new Vector3(kx + Math.random() * 3 - 1.5, this.vorst.plek.y, kz + 1), '#8f9a6a', 8); this.kei.zet({ x: kx + (i % 2 ? 0.08 : -0.08) }); await wacht(210); }
    this.g.gevecht('breek'); this.s.flits(true); await wacht(220); this.kei.toon(false); this.vorst.dekking = 1; this.vorst.flits('#c8ffb0'); this.e.uiteen(this.voor(this.vorst), ['#8f9a8c', '#5f8d3c', '#c0c7b0'], 70, 2.2); await this.s.film('intro/knopbeer.mp4', 'De Oude Mospantser'); this.s.flits(false); this.c.toon(null); await this.vorstGevecht(false);
  }
  private async vorstGevecht(opnieuw: boolean) {
    if (opnieuw) this.bezig(); this.nachtDoel = 1; const uit = await this.gevecht({ verhaal: 'vorst', vijand: this.vorst, bij: [0, -47.2], vooraf: 'Breek zijn pantser voordat de RAMP komt!' }); this.vorst.dekking = 1;
    if (uit !== 'gewonnen') { this.g.muziek('dreiging'); this.vrij(); this.s.melding('Hij blijft op je wachten. Verken gerust eerst.', 3400); this.bewaar(); return; }
    this.op.fase = 'bevrijd'; this.nachtDoel = 0; const v = this.stand.verz, [kx, kz] = this.w.info.kei; v.gezien.knopbeer = 1; const op = [...groei(v, 7), ...groei(v, 7)]; this.bewaar(); this.c.toon(new Vector3(kx, 1, kz)); this.e.cirkel(this.voor(this.vorst), GROEN, 60, 2, 1.4); await wacht(900);
    await this.s.praat('De Oude Mospantser', ['Zijn blik wordt helder. "De ster... zij fluistert," bromt hij. "Honderd jaar sliep ik, en zij maakte me boos wakker."', '"Er zijn er nog vijf zoals ik. Red de anderen."'], 'knopbeer'); this.c.toon(new Vector3(-6.2, 1, -52)); this.poortOpen(false); this.g.beving(); this.c.schud(0.5); await wacht(2300); this.c.toon(null);
    await this.s.bericht(prent('knopbeer'), 'Het bos is wakker', `De wortelpoort is open.${op.length ? '<br><br>' + [...new Map(op.map((q) => [q.split(' is ')[0], q])).values()].join('<br>') : ''}`); await this.evoluties(); this.vrij(); this.bewaar();
  }
  private async evoluties() { for (const m of teamVan(this.stand.verz)) if (kanEvolueren(m) && !(await this.s.bericht(prent(m.sp, m.glans), naam(m) + ' kan evolueren!', 'Hij gloeit van top tot teen.', 'Evolueren', 'Later'))) { await this.s.evolutie(m, () => evolueer(this.stand.verz, m)); this.nieuweVolger(); } }
  private metVorst() { return this.zegt('De Oude Mospantser', ['"Het mos groeit weer," bromt hij tevreden. "Ga maar. Ik pas op het bos."'], 'knopbeer'); }
  private async einde() {
    this.bezig(); this.op.fase = 'klaar'; this.g.wijsje([523, 659, 784, 1047, 1319], 0.13); this.s.flits(true); await wacht(500); this.s.flits(false); const v = this.stand.verz, n = Object.keys(v.gevangen).length, min = Math.max(1, Math.round(this.stand.seconden / 60));
    await this.s.bericht(prent(teamVan(v)[0]!.sp, teamVan(v)[0]!.glans), 'Wordt vervolgd', `Achter de poort glinstert het Spiegelmeer.<br><br>Je speelde ${min} ${min === 1 ? 'minuut' : 'minuten'} en vond ${n} soorten.<br>${this.op.kist ? 'Je vond ook het geheim van het bos.' : 'Er ligt nog een geheim in het bos...'}`, 'Verder verkennen'); this.x = -5; this.z = -49.6; this.nieuweVolger(); this.vrij(); this.bewaar();
  }
  /** Alleen voor testen. */
  verplaats(x: number, z: number) { this.x = x; this.z = z; this.c.spring(x, this.veld.hoogte(x, z), z); this.held.plek.y = this.veld.hoogte(x, z); this.nieuweVolger(); }
}
