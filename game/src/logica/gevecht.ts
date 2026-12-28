/**
 * Het gevecht: ringen, pareren, pantser, combo's, RAMP en fase 2. De regels komen uit de bestaande game.
 * Alles wat je ziet, hoort of aanraakt loopt via `Toneel`, dus dit bestand is los te testen.
 */
import { KRACHT, PATROON, SOORT, ZET, type Element, type SoortId, type ZetId } from '../data/morfjes.ts';
import { aanval, effectief, maxLeven, type Morf } from './team.ts';

export type Oordeel = 'P' | 'G' | 'M';
export type Kant = 'eigen' | 'vijand';
export type Keuze = { soort: 'tik' | 'el' | 'foc' | 'oer' } | { soort: 'wissel'; naar: number } | { soort: 'stop' };
export type Afloop = 'gewonnen' | 'verloren' | 'gestopt';
export type Klank = 'raak' | 'perfect' | 'parade' | 'au' | 'breek' | 'ramp' | 'laad' | 'oer' | 'wissel';
export interface Toneel {
  kies(g: Gevecht, moetWisselen: boolean): Promise<Keuze>;
  ring(doel: Kant, ms: number, verdedigen: boolean, truc: number): Promise<Oordeel>;
  uitval(wie: Kant): void;
  geraakt(wie: Kant, schade: number, oordeel: Oordeel | '', geblokt?: boolean): void;
  effect(soort: Element | 'stoot', van: Kant, kracht: number): Promise<void>;
  verzamel(wie: Kant, el: Element): void;
  zweef(wie: Kant, tekst: string, kleur: string): void;
  groot(tekst: string, kleur?: string): void;
  zeg(tekst: string): void;
  schud(kracht: number): void;
  klank(k: Klank): void;
  bijwerken(g: Gevecht): void;
  oerkracht(m: Morf): Promise<void>;
  fase2(g: Gevecht): Promise<void>;
  uitgeput(wie: Kant): void;
  gewisseld(g: Gevecht): Promise<void>;
  wacht(ms: number): Promise<void>;
}
export interface Vechter { m: Morf; hp: number; max: number; energie: number; schild: boolean }
export interface Vijand { sp: SoortId; lv: number; naam: string; hp: number; max: number }
export interface GevechtOpties { vijand: { sp: SoortId; lv: number; naam?: string }; baas?: boolean; trap: number; moeilijkheid: number; gebied?: number; /** de speler koos zelf voor hulp */ hulp?: boolean }

const WILD_KLAP = 1.85, BAAS_KLAP = 2.3, WILD_LEVEN = 2.3, BAAS_LEVEN = 4.1;

export class Gevecht {
  team: Vechter[]; vijand: Vijand; actief = 0;
  patroon: ZetId[]; stap = 0; pantserMax: number; pantser: number;
  oer = 0; brand = 0; gif = 0; zwak = 0; combo = 0; fase = 0;
  gebroken = false; bevroren = false; laadt = false; kracht = false;
  /** Na een breuk verliest hij een beurt (`versuft`) en krijg jij een klap op zijn open pantser (`benut`). Daarna herstelt hij. */
  private versuft = false; private benut = false;
  tel = { beurten: 0, par: 0, brk: 0, perf: 0, combo: 0, schade: 0, ramp: 0, /** volle oerkracht niet gebruikt op een gebroken vijand */ oerGemist: 0, /** slagen van de RAMP die raak waren */ rampRaak: 0, zwakEl: 0 };
  readonly baas: boolean;
  private readonly t: Toneel; private readonly o: GevechtOpties;

  constructor(team: Morf[], o: GevechtOpties, t: Toneel) {
    this.t = t; this.o = o; this.baas = !!o.baas;
    this.team = team.map((m) => ({ m, hp: maxLeven(m), max: maxLeven(m), energie: 1, schild: false }));
    const v = o.vijand, max = Math.round(maxLeven({ ...v, glans: false, ster: 0 }) * (this.baas ? BAAS_LEVEN : WILD_LEVEN) * (1 + (o.moeilijkheid - 1) * 0.5));
    this.vijand = { sp: v.sp, lv: v.lv, naam: v.naam ?? SOORT[v.sp].naam, hp: max, max };
    this.patroon = this.baas ? ['tik', 'combo', 'laad', 'ult', 'rust', 'hard'] : PATROON[SOORT[v.sp].el];
    this.pantser = this.pantserMax = this.baas ? 6 : SOORT[v.sp].fase + 3;
  }
  get hulp() { return !!this.o.hulp; }
  get moeilijkheid() { return this.o.moeilijkheid; }
  get ik() { return this.team[this.actief]!; }
  get zet() { return this.patroon[this.stap % this.patroon.length]!; }
  get komend() { return [0, 1, 2].map((i) => this.patroon[(this.stap + i) % this.patroon.length]!); }
  get mijnEl() { return SOORT[this.ik.m.sp].el; }
  get zijnEl() { return SOORT[this.vijand.sp].el; }
  /** Schade per slag van een vijandelijke zet. */
  schadeVan(k: ZetId) {
    const z = ZET[k];
    return Math.max(1, Math.round(aanval({ ...this.vijand, glans: false, ster: 0 }) * (z.p ?? 0) * (z.e ? effectief(this.zijnEl, this.mijnEl) : 1) * (this.baas ? BAAS_KLAP : WILD_KLAP)
      * Math.min(1, 0.7 + this.o.trap * 0.08) * this.o.moeilijkheid * (this.zwak ? 0.65 : 1) * (this.ik.schild ? 0.45 : 1)));
  }
  /** Vaste vertraging of versnelling van een ring: te leren, geen toeval. */
  private truc(k: ZetId, i: number) {
    const s = this.tel.beurten + this.o.trap, a = this.o.gebied ?? 0;
    if (this.o.trap < 2) return 0;
    if (k === 'hard') return 1 + (s % 2);
    if (k === 'ult') return i === 2 ? 1 : 0;
    if (k === 'combo') return a > 1 && i === 2 ? 1 : 0;
    return a > 0 && s % 3 === 0 ? 2 : 0;
  }
  private laadOer(n: number) { this.oer = Math.min(100, this.oer + n); }
  private raak(n: number, q: Oordeel | '') { this.vijand.hp = Math.max(0, this.vijand.hp - n); this.t.geraakt('vijand', n, q); }
  private breek(n: number) {
    if (this.pantser < 1 || this.vijand.hp < 1) return;
    this.pantser = Math.max(0, this.pantser - n);
    if (this.pantser) return;
    this.t.groot('GEBROKEN!'); this.t.schud(0.6); this.t.klank('breek');
    this.gebroken = true; this.versuft = this.benut = false; this.tel.brk++; this.ik.m.daden.brk++;
    if (this.laadt) this.tel.ramp++;
    this.laadt = false;
    while (this.zet === 'laad' || this.zet === 'ult') this.stap++;
  }

  /** Speelt het hele gevecht. */
  async speel(): Promise<Afloop> {
    this.t.bijwerken(this);
    for (;;) {
      const k = await this.t.kies(this, this.ik.hp < 1);
      if (k.soort === 'stop') return 'gestopt';
      if (k.soort === 'wissel') {
        if (k.naar === this.actief || !this.team[k.naar]?.hp) continue;
        const vrij = this.ik.hp < 1;
        this.actief = k.naar; this.t.klank('wissel'); this.t.bijwerken(this); await this.t.gewisseld(this);
        if (vrij) continue;
      } else {
        if (k.soort === 'el' && this.ik.energie < 2) continue;
        if (k.soort === 'oer' && this.oer < 100) continue;
        await this.mijnBeurt(k.soort);
        if (this.vijand.hp < 1) return this.win();
        await this.misschienFase2();
      }
      await this.zijnBeurt();
      if (this.vijand.hp < 1) return this.win();
      await this.misschienFase2();
      this.t.bijwerken(this);
      if (this.team.every((v) => v.hp < 1)) return 'verloren';
    }
  }
  private win(): Afloop { for (const v of this.team) v.m.daden.win++; this.t.uitgeput('vijand'); return 'gewonnen'; }
  private async misschienFase2() {
    if (!this.baas || this.fase || this.vijand.hp >= this.vijand.max / 2) return;
    this.fase = 1; this.patroon = ['combo', 'hard', 'laad', 'ult', 'combo', 'tik']; this.stap = 0;
    this.herstel(); this.brand = this.gif = 0;
    this.t.bijwerken(this); await this.t.fase2(this);
  }

  private herstel() { this.gebroken = this.versuft = this.benut = false; this.pantser = this.pantserMax; }

  private async mijnBeurt(k: 'tik' | 'el' | 'foc' | 'oer') {
    const a = this.ik, el = this.mijnEl, t = this.t;
    this.tel.beurten++;
    if (this.gebroken) { this.benut = true; if (this.oer >= 100 && k !== 'oer') this.tel.oerGemist++; }
    if (k === 'foc') {
      a.energie = Math.min(4, a.energie + 2); this.kracht = true;
      t.verzamel('eigen', el); t.klank('laad'); t.zeg(SOORT[a.m.sp].naam + ' verzamelt kracht.'); t.bijwerken(this);
      return t.wacht(650);
    }
    const x = k === 'tik' ? 1 : effectief(el, this.zijnEl), ringen = k === 'tik' ? [800] : k === 'oer' ? [] : KRACHT[el].r;
    if (x < 1 && k === 'el') this.tel.zwakEl++;
    const basis = aanval(a.m) * { tik: 0.85, el: 1.95, oer: 4.6 }[k] * x * (this.kracht ? 1.4 : 1) * (this.gebroken ? (k === 'oer' || (el === 'metaal' && k !== 'tik') ? 2 : 1.5) : 1);
    this.kracht = false;
    let totaal = 0, perfect = 0;
    if (k === 'oer') {
      this.oer = 0; a.m.daden.oer++; t.klank('oer');
      await t.oerkracht(a.m);
      for (let i = 0; i < 3; i++) { void t.effect(el, 'eigen', 2.2); t.schud(0.7); t.klank('raak'); await t.wacht(300); }
      totaal = Math.round(basis); this.raak(totaal, 'P'); this.breek(3); t.bijwerken(this); await t.wacht(650);
    } else {
      a.energie = Math.min(4, a.energie + (k === 'tik' ? 1 : -2)); t.bijwerken(this);
      t.zeg(k === 'tik' ? 'Tik als de ring op de cirkel zit!' : ringen.length > 1 ? `${ringen.length} slagen, blijf tikken!` : 'Eén zware slag, wacht erop...');
      for (let i = 0; i < ringen.length; i++) {
        const q = await t.ring('vijand', ringen[i]!, false, 0);
        if (q === 'P') { perfect++; this.combo++; this.tel.perf++; a.m.daden.perf++; this.tel.combo = Math.max(this.tel.combo, this.combo); this.laadOer(k === 'tik' ? 14 : 9); }
        else { if (q === 'M') this.combo = 0; this.laadOer(q === 'G' ? 6 : 2); }
        t.uitval('eigen');
        if (k === 'tik') await t.wacht(130);
        void t.effect(k === 'tik' ? 'stoot' : el, 'eigen', k === 'tik' ? 0.7 : 1);
        if (k !== 'tik') await t.wacht(ringen.length > 2 ? 110 : 230);
        const n = Math.max(1, Math.round((basis / ringen.length) * { P: 1.5, G: 1, M: 0.35 }[q] * (1 + Math.min(6, this.combo) * 0.05)));
        totaal += n; this.raak(n, q); t.klank(q === 'P' ? 'perfect' : 'raak');
        if (q === 'P') { this.breek(1); if (this.combo > 2) t.zweef('eigen', 'Combo ' + this.combo, '#ffc933'); }
        t.bijwerken(this);
        if (this.vijand.hp < 1) break;
        await t.wacht(k === 'tik' ? 380 : 200);
      }
    }
    if (k !== 'tik' && this.vijand.hp > 0) {
      const genees = (n: number) => { a.hp = Math.min(a.max, a.hp + n); t.zweef('eigen', '+' + n, '#8ff0a0'); };
      if (x > 1) this.breek(1);
      if (el === 'vuur') this.brand = 3;
      if (el === 'gif') this.gif++;
      if (el === 'water') genees(Math.round(a.max * 0.15));
      if (el === 'blad') genees(Math.max(1, Math.round(totaal * 0.35)));
      if (el === 'aarde') a.schild = true;
      if (el === 'storm') this.breek(1);
      if (el === 'wind') a.energie = Math.min(4, a.energie + 1);
      if (el === 'schim') this.zwak = 2;
      if (el === 'kosmos') this.laadOer(18);
      if (el === 'ijs' && ringen.length && perfect === ringen.length) { this.bevroren = true; t.groot('BEVROREN', '#a6ecff'); }
      t.bijwerken(this); await t.wacht(300);
    }
  }

  private async zijnBeurt() {
    const a = this.ik, e = this.vijand, t = this.t;
    if (this.brand || this.gif) {
      const n = Math.max(1, Math.round(aanval(a.m) * ((this.brand ? 0.3 : 0) + this.gif * 0.18)));
      if (this.brand) this.brand--;
      this.raak(n, ''); void t.effect(this.gif ? 'gif' : 'vuur', 'eigen', 0.4); t.bijwerken(this); await t.wacht(420);
      if (e.hp < 1) return;
    }
    if (this.gebroken && this.versuft) { this.herstel(); t.bijwerken(this); }
    const k = this.zet, z = ZET[k];
    if (this.gebroken || this.bevroren) {
      t.zeg(e.naam + (this.gebroken ? ' is gebroken en kan niets doen!' : ' is bevroren!'));
      if (this.gebroken) { this.versuft = true; if (this.benut) this.herstel(); }
      this.bevroren = false; await t.wacht(700);
    } else if (!z.h) {
      this.stap++;
      if (k === 'laad') { this.laadt = true; t.zeg(e.naam + ' laadt een RAMP op. Breek hem nu!'); t.verzamel('vijand', this.zijnEl); t.klank('laad'); }
      else t.zeg(e.naam + ' hapert even. Jouw kans!');
      await t.wacht(850);
    } else {
      const klap = this.schadeVan(k); let par = 0;
      this.stap++; this.laadt = false;
      t.zeg(k === 'ult' ? 'RAMP! Pareer alles!' : z.n + '! Tik om te pareren.');
      if (k === 'ult') { t.groot('RAMP', '#ff6a52'); t.schud(0.7); t.klank('ramp'); await t.wacht(600); }
      for (let i = 0; i < z.h && a.hp > 0; i++) {
        const q = await t.ring('eigen', (z.d ?? 800) / (1 + (this.o.gebied ?? 0) * 0.05 + Math.max(0, this.o.moeilijkheid - 1) * 0.3) * (this.fase ? 0.9 : 1), true, this.truc(k, i));
        t.uitval('vijand');
        if (z.e) void t.effect(this.zijnEl, 'vijand', k === 'ult' ? 1.6 : 1);
        await t.wacht(110);
        if (q === 'P') {
          par++; this.tel.par++; a.m.daden.par++; this.laadOer(12); a.energie = Math.min(4, a.energie + (i ? 0 : 1));
          t.zweef('eigen', 'PARADE!', '#7fe6ff'); t.klank('parade');
        } else {
          const n = Math.max(1, Math.round(klap * (q === 'G' ? 0.5 : 1)));
          a.hp = Math.max(0, a.hp - n); this.tel.schade += n; this.laadOer(5);
          if (q === 'M') this.combo = 0; if (k === 'ult') this.tel.rampRaak++;
          t.geraakt('eigen', n, q, q === 'G'); t.klank('au');
          if (n > a.max * 0.2) t.schud(0.5);
        }
        t.bijwerken(this); await t.wacht(z.h > 1 ? 170 : 380);
      }
      a.schild = false; if (this.zwak) this.zwak--;
      if (par === z.h && a.hp > 0) {
        t.groot('TEGENAANVAL', '#7fe6ff'); t.uitval('eigen'); await t.wacht(150);
        void t.effect('stoot', 'eigen', 1); this.raak(Math.round(aanval(a.m) * 0.8), 'P'); t.klank('perfect'); this.breek(1); t.bijwerken(this); await t.wacht(500);
      }
    }
    if (a.hp < 1) { t.uitgeput('eigen'); t.zeg(SOORT[a.m.sp].naam + ' is uitgeput.'); await t.wacht(500); }
  }
}
