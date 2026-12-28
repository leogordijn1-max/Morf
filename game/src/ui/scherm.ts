/** Alle bediening en teksten boven de 3D-wereld. Kent geen spelregels. */
import './stijl.css';
import { ELEMENT, KRACHT, SOORT, VEL, ZET, type Element, type SoortId } from '../data/morfjes.ts';
import { prentBestand } from '../data/figuren.ts';
import { effectief, evoEis, kanEvolueren, maxLeven, aanval, naam, teamVan, type Morf, type Verzameling } from '../logica/team.ts';
import type { Gevecht, Keuze, Oordeel } from '../logica/gevecht.ts';
import type { Geluid } from '../geluid.ts';
import type { Wild } from '../logica/gedrag.ts';

const meng = (c: string, d: string, t: number) => { const h = (s: string) => [1, 3, 5].map((i) => parseInt(s.slice(i, i + 2), 16)), a = h(c), b = h(d); return `rgb(${a.map((v, i) => Math.round(v + (b[i]! - v) * t)).join(',')})`; };
export const bleek = (el: Element) => `radial-gradient(circle at 50% 38%,${meng(ELEMENT[el].kleur, '#23303a', 0.3)},${meng(ELEMENT[el].kleur, '#141b20', 0.76)})`;
export const label = (el: Element) => `<span class="el" style="background:${ELEMENT[el].kleur}">${ELEMENT[el].naam}</span>`;
export const prent = (sp: SoortId, glans = false) => { const [z, w, h] = VEL[sp]; return `<div class="spr ${glans ? 'gl' : ''}"><i role="img" aria-label="${SOORT[sp].naam}" style="width:${z}%;left:${50 - z / 2}%;aspect-ratio:${w}/${h};background-image:url(${prentBestand(sp)})"></i></div>`; };
const kleurHp = (w: number) => (w > 50 ? '#37c48e' : w > 25 ? '#f0a51f' : '#e8453c');
const balk = (v: number, m: number) => { const w = (v / m) * 100; return `<div class="balk"><u style="width:${w}%"></u><i style="width:${w}%;background:${kleurHp(w)}"></i></div>`; };

export class Scherm {
  readonly ui: HTMLElement; private readonly g: Geluid; actie: (() => void) | null = null; opMenu: () => void = () => {}; opVecht: () => void = () => {};
  private readonly kop: HTMLElement; private readonly doelEl: HTMLElement; private readonly actieEl: HTMLButtonElement; private readonly wildEl: HTMLElement; private readonly wijzer: HTMLElement; private readonly tekens = new Map<Wild, HTMLElement>(); private doelTekst = ''; private wildNu: Wild | null = null; private meldT = 0; private meldEl: HTMLElement | null = null;
  private boven: HTMLElement | null = null; private onder: HTMLElement | null = null; private zegEl: HTMLElement | null = null; private kiezer: ((k: Keuze) => void) | null = null; private sub = false; private gv: Gevecht | null = null; private balken: Record<string, HTMLElement> = {};
  open = 0;
  constructor(ui: HTMLElement, g: Geluid) {
    this.ui = ui; this.g = g; const maak = <T extends HTMLElement = HTMLElement>(k: string, h = '', tag = 'div') => { const d = document.createElement(tag) as T; d.className = k; d.innerHTML = h; ui.append(d); return d; };
    this.kop = maak('kop weg', '<div class="doel" role="status"><span></span><div class="lampjes"><b></b><b></b><b></b></div></div><button class="kn">Team</button>'); this.doelEl = this.kop.querySelector('.doel')!; this.kop.querySelector('button')!.onclick = () => { this.g.tik(); this.opMenu(); };
    this.wildEl = maak('wildkaart weg', '<div class="rij"><b class="t"></b><span class="lab"></span><button class="btn w r">Vecht</button></div><p></p><div class="balk"><i style="background:var(--heet);width:0"></i></div>'); this.wildEl.querySelector('button')!.onclick = () => this.opVecht();
    this.actieEl = maak<HTMLButtonElement>('btn actie weg', '', 'button'); this.actieEl.onclick = () => this.actie?.(); this.wijzer = maak('wijzer');
  }
  toonKop(aan: boolean) { this.kop.classList.toggle('weg', !aan); if (!aan) { this.wild(null); this.knop(null); this.wijs(null); for (const e of this.tekens.values()) e.style.opacity = '0'; } }
  doel(t: string, lichten: number, toon: boolean, stip: boolean) {
    if (t !== this.doelTekst) { this.doelTekst = t; this.doelEl.firstElementChild!.textContent = t; this.doelEl.classList.remove('nieuw'); void this.doelEl.offsetWidth; this.doelEl.classList.add('nieuw'); }
    const l = this.doelEl.lastElementChild as HTMLElement; l.style.display = toon ? '' : 'none'; [...l.children].forEach((b, i) => b.classList.toggle('aan', i < lichten)); const kn = this.kop.querySelector('button')!; if (stip !== !!kn.querySelector('.stip')) kn.innerHTML = 'Team' + (stip ? '<i class="stip"></i>' : '');
  }
  knop(tekst: string | null, doe?: () => void) { this.actie = tekst ? doe! : null; this.actieEl.classList.toggle('weg', !tekst); this.actieEl.tabIndex = tekst ? 0 : -1; if (tekst && this.actieEl.textContent !== tekst) this.actieEl.textContent = tekst; }
  wild(w: Wild | null, uitleg = '', bekend = false) {
    if (w !== this.wildNu) { this.wildNu = w; this.wildEl.classList.toggle('weg', !w); if (w) { this.wildEl.querySelector('.t')!.textContent = bekend ? SOORT[w.sp].naam : '???'; this.wildEl.querySelector('.lab')!.innerHTML = label(SOORT[w.sp].el) + (w.glans ? ' ✦' : ''); this.wildEl.querySelector('p')!.textContent = uitleg; } }
    if (w) (this.wildEl.querySelector('.balk i') as HTMLElement).style.width = Math.min(1, w.argwaan) * 100 + '%';
  }
  /** Vraagteken, uitroepteken of Zzz boven een Morfje. */
  teken(w: Wild, plek: [number, number] | null) {
    let e = this.tekens.get(w); const t = !plek ? '' : w.stand === 'twijfelt' ? '?' : w.stand === 'kijkt' ? '!' : w.stand === 'slaapt' ? 'z Z' : w.stand === 'nadert' ? '♪' : '';
    if (!t) { if (e) e.style.opacity = '0'; return; } if (!e) { e = document.createElement('div'); e.style.left = e.style.top = '0'; this.ui.append(e); this.tekens.set(w, e); }
    if (e.textContent !== t) { e.textContent = t; e.className = 'teken ' + w.stand; } e.style.opacity = '1'; e.style.transform = `translate(${plek![0]}px,${plek![1]}px)`;
  }
  wijs(p: { x: number; y: number; hoek: number } | null) { this.wijzer.style.opacity = p ? '.9' : '0'; if (p) this.wijzer.style.transform = `translate(${p.x}px,${p.y}px) rotate(${p.hoek}rad)`; }
  melding(t: string, ms = 2600) { this.meldEl?.remove(); clearTimeout(this.meldT); const d = document.createElement('div'); d.className = 'melding'; d.textContent = t; d.setAttribute('role', 'status'); this.ui.append(d); this.meldEl = d; this.meldT = window.setTimeout(() => { d.style.opacity = '0'; setTimeout(() => d.remove(), 300); }, ms); }
  async praat(wie: string, regels: string[], sp?: SoortId) {
    this.open++; const d = document.createElement('button'); d.className = 'praat'; this.ui.append(d);
    for (let i = 0; i < regels.length; i++) { d.innerHTML = `${sp ? `<div class="gez">${prent(sp)}</div>` : ''}<div class="kader">${wie ? `<h3>${wie}</h3>` : ''}${regels[i]}<small>Tik om verder te gaan</small></div>`; this.g.praat(i); d.focus({ preventScroll: true }); const t = performance.now(); await new Promise<void>((r) => { d.onclick = () => { if (performance.now() - t > 140) r(); }; }); }
    d.remove(); this.open--;
  }
  bericht(pic: string, kop: string, tekst: string, ...knoppen: string[]): Promise<number> {
    this.open++; return new Promise((r) => { const d = document.createElement('div'); d.className = 'scherm'; d.innerHTML = `<div class="in">${pic ? `<div class="pic">${pic}</div>` : ''}<h2>${kop}</h2><div>${tekst}</div>${(knoppen.length ? knoppen : ['Verder']).map((b, i) => `<button class="btn ${i ? 'w' : ''}">${b}</button>`).join('')}</div>`; this.ui.append(d); d.querySelectorAll<HTMLButtonElement>('.btn').forEach((b, i) => { b.onclick = () => { this.g.tik(); d.remove(); this.open--; r(i); }; }); d.querySelector<HTMLButtonElement>('.btn')!.focus({ preventScroll: true }); });
  }
  start(bestaand: Verzameling | null): Promise<SoortId | null> {
    return new Promise((r) => { const d = document.createElement('div'); d.className = 'titel'; const t = bestaand && teamVan(bestaand)[0];
      d.innerHTML = `<div><h1>Morfjes</h1><p>Het Fluisterbos</p></div><div><p class="kies">${t ? `${SOORT[t.sp].naam} wacht op je.` : 'Wie gaat er met je mee?'}</p>${t ? '<button class="btn" data-v>Verder spelen</button>' : `<div class="gr">${(['kooltje', 'drupsel', 'sprietje'] as SoortId[]).map((s) => `<button class="krt" data-s="${s}">${prent(s)}<span class="t">${SOORT[s].naam}</span>${label(SOORT[s].el)}</button>`).join('')}</div>`}</div>`;
      this.ui.append(d); const klaar = (s: SoortId | null) => { this.g.wijsje([392, 523, 659]); d.style.opacity = '0'; d.style.pointerEvents = 'none'; d.querySelectorAll('button').forEach((b) => (b.disabled = true)); setTimeout(() => d.remove(), 600); r(s); };
      d.querySelectorAll<HTMLButtonElement>('[data-s]').forEach((b) => (b.onclick = () => klaar(b.dataset.s as SoortId))); const v = d.querySelector<HTMLButtonElement>('[data-v]'); if (v) v.onclick = () => klaar(null); });
  }
  /** Teamscherm. Geeft terug wat er moet gebeuren. */
  team(v: Verzameling, o: { geluidUit: boolean; kwaliteit: string; meten: boolean; gloed: boolean }): Promise<{ doe: 'gloed' | 'dicht' | 'geluid' | 'kwaliteit' | 'meten' | 'wis' } | { doe: 'evo'; m: Morf }> {
    this.open++; return new Promise((r) => { const d = document.createElement('div'); d.className = 'scherm'; this.ui.append(d); const sluit = (x: { doe: 'gloed' | 'dicht' | 'geluid' | 'kwaliteit' | 'meten' | 'wis' } | { doe: 'evo'; m: Morf }) => { this.g.tik(); d.remove(); this.open--; r(x); };
      const krt = (m: Morf) => `<button class="krt" style="--c:${bleek(SOORT[m.sp].el)}" data-m="${m.id}">${kanEvolueren(m) ? '<span class="tag">Evolueert!</span>' : ''}${prent(m.sp, m.glans)}<span class="t">${naam(m)}</span>Level ${m.lv}${m.aantal > 1 ? ` · ${m.aantal}x` : ''}</button>`;
      const lijst = () => { const team = teamVan(v), rest = v.mon.filter((m) => !v.team.includes(m.id)).sort((a, b) => b.lv - a.lv); d.innerHTML = `<div class="rij"><h2>Jouw team</h2><button class="mb r" data-k="dicht">Sluiten</button></div><p style="margin:6px 0 10px">De eerste loopt met je mee. Tik op een Morfje voor meer.</p>${o.gloed ? '<button class="btn" data-k="gloed" style="width:100%;margin-bottom:12px">Groeilicht gebruiken</button>' : ''}<div class="gr">${team.map(krt).join('')}</div>${rest.length ? `<h3>Reserve</h3><div class="gr">${rest.map(krt).join('')}</div>` : ''}<h3>Instellingen</h3><div style="display:grid;gap:9px"><button class="btn w" data-k="geluid">Geluid: ${o.geluidUit ? 'uit' : 'aan'}</button><button class="btn w" data-k="kwaliteit">Beeld: ${o.kwaliteit}</button><button class="btn w" data-k="meten">Meetgegevens: ${o.meten ? 'aan' : 'uit'}</button><button class="btn w" data-k="wis">Opnieuw beginnen</button></div>`; d.querySelectorAll<HTMLElement>('[data-m]').forEach((b) => (b.onclick = () => { this.g.tik(); blad(v.mon.find((m) => m.id === +b.dataset.m!)!); })); d.querySelectorAll<HTMLElement>('[data-k]').forEach((b) => (b.onclick = () => sluit({ doe: b.dataset.k as 'dicht' }))); };
      const blad = (m: Morf) => { const s = SOORT[m.sp], e = evoEis(m), i = v.team.indexOf(m.id), kn: [string, () => void][] = []; if (kanEvolueren(m)) kn.push(['Evolueren', () => sluit({ doe: 'evo', m })]); if (i > 0) kn.push(['Voorop zetten', () => { v.team = [m.id, ...v.team.filter((x) => x !== m.id)]; lijst(); }]); if (i < 0) { if (v.team.length < 3) kn.push(['In team', () => { v.team.push(m.id); lijst(); }]); else teamVan(v).forEach((q, j) => kn.push([`Wissel met ${naam(q)}`, () => { v.team[j] = m.id; lijst(); }])); } if (i >= 0 && v.team.length > 1) kn.push(['Uit team', () => { v.team = v.team.filter((x) => x !== m.id); lijst(); }]); kn.push(['Terug', lijst]);
        d.innerHTML = `<div class="in"><div class="pic">${prent(m.sp, m.glans)}</div><h2>${naam(m)}</h2><p>${label(s.el)} Level ${m.lv} · Leven ${maxLeven(m)} · Kracht ${Math.round(aanval(m))}</p><p>${s.txt}</p><p><b>${ELEMENT[s.el].naam}kracht:</b> ${KRACHT[s.el].t}.<br>Sterk tegen ${ELEMENT[s.el].sterkTegen.map((x) => ELEMENT[x].naam.toLowerCase()).join(', ')}.</p>${e ? `<p>Evolueert bij: ${e.eisen.map((q) => `<b>${q.tekst}</b> (${Math.min(q.nu, q.nodig)}/${q.nodig})`).join(' en ')}</p>` : ''}${kn.map(([t], j) => `<button class="btn ${j || t !== 'Evolueren' ? 'w' : ''}" data-j="${j}">${t}</button>`).join('')}</div>`; d.scrollTop = 0; d.querySelectorAll<HTMLElement>('[data-j]').forEach((b) => (b.onclick = () => { this.g.tik(); kn[+b.dataset.j!]![1](); })); };
      lijst(); });
  }
  async evolutie(oud: Morf, doe: () => Morf): Promise<Morf> { this.open++; const d = document.createElement('div'); d.className = 'scherm'; d.innerHTML = `<div class="in"><div class="pic" style="animation:evo 1.7s ease-in forwards">${prent(oud.sp, oud.glans)}</div><h2>${naam(oud)} verandert…</h2></div>`; this.ui.append(d); this.g.wijsje([300, 380, 460, 560, 700, 900], 0.26); await new Promise((r) => setTimeout(r, 1700)); const n = doe(); d.remove(); this.open--; this.g.gevangen(); await this.bericht(prent(n.sp, n.glans), naam(n) + '!', SOORT[n.sp].txt); return n; }
  flits(aan: boolean) { let e = this.ui.querySelector('.wissel'); if (!e) { e = document.createElement('div'); e.className = 'wissel'; this.ui.append(e); void (e as HTMLElement).offsetWidth; } e.classList.toggle('aan', aan); }
  /** Baas-intro uit Blender. Overslaan kan met een tik; lukt de video niet, dan gaat het verhaal gewoon door. */
  async film(url: string, titel: string) {
    this.open++; const d = document.createElement('button'), v = document.createElement('video'); d.className = 'film'; d.innerHTML = `<h2>${titel}</h2><small>Tik om over te slaan</small>`; v.src = url; v.muted = v.playsInline = true; v.setAttribute('playsinline', ''); d.prepend(v); this.ui.append(d);
    const op = window.setTimeout(() => d.classList.add('op'), 700); await new Promise<void>((r) => { let t = window.setTimeout(r, 2500); v.onplaying = () => { clearTimeout(t); t = window.setTimeout(r, 5200); }; v.onended = () => setTimeout(r, 500); v.onerror = () => r(); d.onclick = () => r(); v.play().catch(() => r()); }); clearTimeout(op); v.pause(); d.remove(); this.open--;
  }
  /* ---------- gevecht ---------- */
  gevechtOpen() { const m = (k: string) => { const d = document.createElement('div'); d.className = k; this.ui.append(d); return d; }; this.boven = m('gk boven weg'); this.onder = m('gk onder weg uit'); this.zegEl = m('zeg'); this.balken = {}; requestAnimationFrame(() => requestAnimationFrame(() => { this.boven?.classList.remove('weg'); this.onder?.classList.remove('weg'); })); }
  gevechtDicht() { this.boven?.remove(); this.onder?.remove(); this.zegEl?.remove(); this.boven = this.onder = this.zegEl = null; this.gv = null; this.kiezer = null; }
  get onderHoogte() { return this.onder?.offsetHeight ?? 0; } get bovenHoogte() { return this.boven?.offsetHeight ?? 0; }
  private hp(houder: HTMLElement, sleutel: string, v: number, m: number) { let e = this.balken[sleutel]; if (!e?.isConnected) { houder.innerHTML = balk(v, m); e = this.balken[sleutel] = houder.firstElementChild as HTMLElement; } const w = (v / m) * 100; (e.children[0] as HTMLElement).style.width = w + '%'; const i = e.children[1] as HTMLElement; i.style.width = w + '%'; i.style.background = kleurHp(w); }
  gevecht(g: Gevecht) {
    this.gv = g; if (!this.boven || !this.onder) return; const e = g.vijand, a = g.ik;
    if (!this.boven.firstChild) this.boven.innerHTML = '<div class="rij a"></div><div class="lv"></div><div class="rij zt"></div><div class="rij st"></div>'; if (!this.onder.firstChild) { this.onder.innerHTML = '<div class="rij a"></div><div class="lv"></div><div class="ub"><i style="width:0"></i></div><div class="keuze"></div>'; }
    const B = (k: string) => this.boven!.querySelector(k) as HTMLElement, O = (k: string) => this.onder!.querySelector(k) as HTMLElement;
    B('.a').innerHTML = `<b class="t">${e.naam}</b>${label(SOORT[e.sp].el)}<span>lv ${e.lv}</span><span class="ps r" aria-label="Pantser ${g.pantser}">${Array.from({ length: g.pantserMax }, (_, i) => `<i class="${i < g.pantser ? 'aan' : ''}"></i>`).join('')}</span>`; this.hp(B('.lv'), 'v', e.hp, e.max);
    B('.zt').innerHTML = g.komend.map((k) => `<span class="${ZET[k].e ? 'h' : ''} ${k === 'ult' ? 'u' : ''}">${ZET[k].n}${ZET[k].h ? ` ${ZET[k].h > 1 ? ZET[k].h + 'x' : ''}${g.schadeVan(k)}` : ''}</span>`).join(''); B('.st').textContent = [g.hulp ? 'Hulp van het bos' : '', g.brand ? 'Brandt ' + g.brand : '', g.gif ? 'Gif ' + g.gif : '', g.zwak ? 'Verzwakt' : ''].filter(Boolean).join(' · ');
    O('.a').innerHTML = `<b class="t">${naam(a.m)}</b><span class="en" aria-label="Energie ${a.energie}">${[0, 1, 2, 3].map((i) => `<i class="${i < a.energie ? 'aan' : ''}"></i>`).join('')}</span><span class="r">${a.hp}/${a.max}${a.schild ? ' schild' : ''}</span>${g.team.length > 1 ? '<button class="mb" data-w>Wissel</button>' : ''}<button class="mb" data-s>Stop</button>`; this.hp(O('.lv'), 'e', a.hp, a.max); O('.ub i').style.width = g.oer + '%';
    const w = O('[data-w]') as HTMLElement | null; if (w) w.onclick = () => { this.sub = !this.sub; const t = this.zegTekst; if (this.sub) { this.zeg('Wisselen kost je beurt.'); this.zegTekst = t; } else this.zeg(t); this.knoppen(false); }; O('[data-s]').onclick = () => this.kies({ soort: 'stop' });
  }
  private kies(k: Keuze) { const f = this.kiezer; if (!f) return; this.kiezer = null; this.sub = false; this.onder?.classList.add('uit'); this.g.tik(); f(k); }
  private knoppen(moet: boolean) {
    const g = this.gv!, a = g.ik, el = SOORT[a.m.sp].el, x = effectief(el, SOORT[g.vijand.sp].el), q = this.onder!.querySelector('.keuze')!;
    if (moet || this.sub) q.innerHTML = `<div class="sw">${g.team.map((t, i) => (i === g.actief ? '' : `<button data-i="${i}" ${t.hp < 1 ? 'disabled' : ''}>${prent(t.m.sp, t.m.glans)}<span><b>${SOORT[t.m.sp].naam}</b><br>${t.hp < 1 ? 'uitgeput' : `${t.hp}/${t.max}`}</span></button>`)).join('')}</div>`;
    else q.innerHTML = `<div class="ac"><button data-a="tik">Stoot<small>+1 energie</small></button><button data-a="el" style="background:${ELEMENT[el].kleur}" ${a.energie < 2 ? 'disabled' : ''}>${ELEMENT[el].naam}<small>2 energie${x > 1 ? ', sterk' : x < 1 ? ', zwak' : ''}</small></button><button data-a="foc">Laden<small>+2, sterker</small></button><button data-a="oer" class="${g.oer >= 100 ? 'klaar' : ''}" ${g.oer < 100 ? 'disabled' : ''}>Oerkracht<small>${g.oer >= 100 ? 'KLAAR' : Math.round(g.oer) + '%'}</small></button></div>`;
    q.querySelectorAll<HTMLElement>('[data-a]').forEach((b) => (b.onclick = () => this.kies({ soort: b.dataset.a as 'tik' }))); q.querySelectorAll<HTMLElement>('[data-i]').forEach((b) => (b.onclick = () => this.kies({ soort: 'wissel', naar: +b.dataset.i! })));
  }
  keuze(g: Gevecht, moet: boolean): Promise<Keuze> { this.gv = g; this.gevecht(g); return new Promise((r) => { this.kiezer = r; this.knoppen(moet); this.onder!.classList.remove('uit'); }); }
  toonKnoppen(g: Gevecht) { this.gv = g; this.gevecht(g); this.knoppen(false); }
  private zegTekst = '';
  zeg(t: string) { this.zegTekst = t; if (this.zegEl) { this.zegEl.innerHTML = t ? `<span>${t}</span>` : ''; this.zegEl.style.top = this.bovenHoogte - 6 + 'px'; } }
  zweef(t: string, kleur: string, [x, y]: [number, number]) { const d = document.createElement('div'); d.className = 'fl'; d.textContent = t; d.style.cssText = `left:${x + Math.random() * 30 - 15}px;top:${y - 40}px;color:${kleur}`; this.ui.append(d); setTimeout(() => d.remove(), 1100); }
  groot(t: string, kleur = '#ffc933') { const d = document.createElement('div'); d.className = 'groot'; d.textContent = t; d.style.color = kleur; this.ui.append(d); setTimeout(() => d.remove(), 900); }
  async oerkracht(m: Morf) { const d = document.createElement('div'); d.className = 'oer'; d.style.setProperty('--k', ELEMENT[SOORT[m.sp].el].kleur + 'e0'); d.innerHTML = prent(m.sp, m.glans) + `<h2>${KRACHT[SOORT[m.sp].el].u}</h2>`; this.ui.append(d); await new Promise((r) => setTimeout(r, 1150)); d.remove(); }
  /** De timingring. De witte cirkel is het doel; P is perfect, G is goed, M is mis. */
  ring([x, y]: [number, number], ms: number, verdedigen: boolean, truc: number): Promise<Oordeel> {
    return new Promise((r) => { const b = document.createElement('button'); b.className = 'ring vang'; b.setAttribute('aria-label', 'Tik als de ring op de cirkel zit'); b.innerHTML = `<svg style="left:${x}px;top:${y}px"><circle r="38" fill="#0005" stroke="#fff" stroke-width="9"/><circle r="120" fill="none" stroke="${verdedigen ? '#ff6a52' : '#ffc933'}" stroke-width="8"/></svg>`; this.ui.append(b); const c = b.querySelectorAll('circle')[1]!; let t0 = 0, k = 1, klaar = false; b.dataset.k = '1';
      const einde = () => { if (klaar) return; klaar = true; removeEventListener('keydown', toets); b.remove(); const z = Math.abs(120 * k - 38); r(z < 8 ? 'P' : z < 19 ? 'G' : 'M'); }; const toets = (e: KeyboardEvent) => { if (e.code === 'Space' || e.code === 'Enter') { e.preventDefault(); einde(); } }; addEventListener('keydown', toets); b.onpointerdown = (e) => { e.preventDefault(); einde(); };
      const stap = (t: number) => { if (klaar) return; t0 ||= t; let f = ((t - t0) / ms) * 0.78; if (truc === 1) f = f < 0.3 ? f : f < 0.62 ? 0.3 + (f - 0.3) * 0.08 : 0.326 + (f - 0.62) * 1.9; if (truc === 2) f = f * f * 1.3; k = 1 - f; if (k <= 0.09) { k = 9; return einde(); } c.setAttribute('r', String(120 * k)); b.dataset.k = k.toFixed(3); requestAnimationFrame(stap); }; requestAnimationFrame(stap); });
  }
}
