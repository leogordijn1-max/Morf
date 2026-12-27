"""Schemerpop (mompel), naar blender/creatures/mompel/schemerpop_ontwerp.png: een vleermuisje dat in zijn eigen vleugels gewikkeld zit. Hij hipt, en duikt bij schrik en in slaap weg in zijn wikkel.
Hier staan ook de vormen die de schimlijn deelt: oor en vleermuisvleugel."""
from anatomie import *
from vonkkuiken import plak, tussen, beide
# ================= gedeeld: oren en vleugels =================
OOR = [(-.3, -.1), (-.16, .3), (.02, .85), (.03, 1.78), (.34, 1.62), (.74, 1.26), (.98, .78), (.98, .3), (.7, -.12), (.25, -.3)]
def oor(m, x, z, voet, maat=1, om=OOR, botten=('oor1', 'oor2'), buiten='huid', rand='rand', binnen='roze', breed=.13, dik=.05, diep=.2, voorrand=.3):
    """Groot vleermuisoor, getekend voor de linkerkant (u naar buiten). Holle schelp: roze van voren, donker van achteren, met een lichte rand."""
    F = V(voet); om = [(u*maat, v*maat) for u, v in glad2(om, 40)]; top = max(v for u, v in om)
    af0 = lambda u, v, w: V((x*(F.x+u), F.y+w+diep*maat*max(0, 1-((u-.35*maat)/(.6*maat))**2)*.5, F.z+v)); B = [b+z for b in botten]
    plak(m, buiten, B, om, dik, res=.1, af=lambda u, v, w: af0(u, v, w+dik), extra=lambda u, v: -.05+.12*v/top)
    # de rand is een ronde zoom langs de omtrek; onderaan de voorkant, bij de kop, blijft hij weg
    zoom_ = [(u, v) for u, v in krimp(om, breed*maat*.45) if u > .1*maat or v > 1.2*maat]; m.buis(rand, B, [af0(u, v, dik) for u, v in zoom_], [(breed*maat*.55, dik+.05)]*len(zoom_), 8, op=(0, 1, 0), extra=[-.02+.12*v/top for u, v in zoom_])
    # binnenkant: ligt net voor de schelp, dus alleen van voren te zien; de voorste rand (naar de kop) blijft donker
    b = [(u, v) for u, v in krimp(om, breed*maat*1.15)]; b = [(max(u, voorrand*maat+.12*maat*v/top-.1*maat), v) for u, v in b]; plak(m, binnen, B, b, .03, res=.1, af=lambda u, v, w: af0(u, v, w*.6-.03), extra=lambda u, v: -.32 if abs(((v*1.3-u*.5)/maat*2.2) % 1-.5) > .44 else .02+.12*v/top)
    return af0
def glad2(om, n): L = glad([(u, v, 0) for u, v in om+om[:1]], n+1)[:-1]; return [(p.x, p.y) for p in L]
def krimp(om, d):
    """Omtrek naar binnen schuiven."""
    opp = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(om, om[1:]+om[:1])); s = 1 if opp > 0 else -1; U = []
    for i, p in enumerate(om): a, b = om[i-1], om[(i+1) % len(om)]; t = V((b[0]-a[0], b[1]-a[1], 0)); t = t.normalized() if t.length > 1e-6 else V((1, 0, 0)); U.append((p[0]-t.y*d*s, p[1]+t.x*d*s))
    return U
def boogjes(ps, bol=.22, n=5):
    """Geschulpte rand door de punten: tussen twee punten zakt de rand in, naar links van de looprichting."""
    U = []
    for a, b in zip(ps, ps[1:]): dx, dy = b[0]-a[0], b[1]-a[1]; U += [(a[0]+dx*i/n-dy*bol*s_(i/n*math.pi), a[1]+dy*i/n+dx*bol*s_(i/n*math.pi)) for i in range(n)]
    return U+[ps[-1]]
def binnenlijn(R, d, om):
    """Lijn op afstand d binnen de rand R (looprichting: binnen is rechts), met ronde bochten."""
    from vonkkuiken import _binnen
    N = [V((b[1]-a[1], a[0]-b[0], 0)).normalized() for a, b in zip(R, R[1:])]; U = []
    for i, p in enumerate(R):
        a, b = N[max(0, i-1)], N[min(len(N)-1, i)]
        for k in ((0,) if a.dot(b) > .97 else (0, .25, .5, .75, 1)):
            n = a.lerp(b, k); n = n.normalized() if n.length > .05 else a; q = (p[0]+n.x*d, p[1]+n.y*d)
            if _lijn(q, R) > d*.98 and _binnen(q, om) and _lijn(q, om+om[:1]) > .02 and (not U or math.dist(q, U[-1]) > .03): U.append(q)
    return U
def vleermuisvleugel(m, x, z, voet, arm, punten, romp, bol=.22, vlies='vlies', zoom='zoom', botkleur='huid', gaten=(), dikte_=(.17, .15, .13, .05), ribben=True, zoomdik=.08, y=0, armextra=.05, n=3, pols=2, strak=False, rib='vlies', naar=None):
    """arm: schouder, pols, buitenbocht, punt; punten: vliespunten van buiten naar binnen; romp: waar het vlies aan het lijf zit. Alles (u, v) vanaf voet, linkerkant. strak: gladde zoom, en ribben als gebogen lijnen van de pols naar de vliespunten (of naar de eindpunten in 'naar')."""
    F = V(voet); af = lambda u, v, w: V((x*(F.x+u), F.y+y+w, F.z+v)); B = [f'vleugel{i}{z}' for i in range(1, n+1)]; A = [(p.x, p.y) for p in glad([(*p, 0) for p in arm], 16)]
    rand = boogjes([arm[-1], *punten, *romp[:1]], -bol, 8 if strak else 5); om = A+rand[1:]+list(romp[1:]); pols = V((*arm[pols], 0)); rib_ = rib; rib = [(pols, V((*p, 0))) for p in punten]
    def kleur(u, v): return zoom if min(_lijn((u, v), rand), 9) < zoomdik else vlies
    def x_(u, v):
        if strak: d = _lijn((u, v), rand); return .1 if d < zoomdik*1.05 else -.95+1.05*max(0, 1-d/1.25)
        d = min(_lijn((u, v), [tuple(a)[:2], tuple(b)[:2]]) for a, b in rib); r = (V((u, v, 0))-pols).length; return -.75 if ribben and d < .055 else -.8+.95*min(1.9, r)/1.9+(.1 if (r*2.4) % 1 > .7 else 0)
    plak(m, kleur, B, om, .035, gaten=gaten, res=.12, extra=x_, af=af, lijnen=[binnenlijn(rand, zoomdik, om)] if strak else ())
    if strak:
        for i, p in enumerate(naar or punten):
            if naar or 0 < i < len(punten)-1 and p[1] < min(punten[i-1][1], punten[i+1][1]): d = V((*p, 0))-pols; q = V((-d.y, d.x, 0))*.05; m.buis(rib_, B, [af(*(pols+d*t+q*4*t*(1-t)).to_2d(), 0) for t in [j/12*(1 if naar else .97) for j in range(13)]], [.066-.0014*j for j in range(13)], 6, op=(0, 1, 0), extra=-.3)
    if botkleur: P = glad([(*p, 0) for p in arm], 16); m.buis(botkleur, B, [af(p.x, p.y, 0) for p in P], [K(i/15, *[(j/(len(dikte_)-1), r) for j, r in enumerate(dikte_)]) for i in range(16)], 10, op=(0, 1, 0), extra=armextra)
    if ribben and botkleur: [m.buis(botkleur, B, [af(a.x+(b.x-a.x)*t, a.y+(b.y-a.y)*t, 0) for t in (0, .5, .97)], [.07, .055, .02], 6, op=(0, 1, 0), extra=-.05) for a, b in rib]
    return af, B
def _lijn(p, L):
    p = V((*p, 0)); r = 9
    for a, b in zip(L, L[1:]): a, b = V((*a, 0)), V((*b, 0)); t = max(0, min(1, (p-a).dot(b-a)/max(1e-9, (b-a).length_squared))); r = min(r, (p-a.lerp(b, t)).length)
    return r
# oren: van opzij kijkt het dichtste oor met de binnenkant naar je toe, het verre oor laat zijn rug zien
OORSTAND = (0, -28, 62, 0, 0, 0, 74, 26)

# ================= de pop =================
ID, NAAM = 'mompel', 'Schemerpop'
FRAME = (104, 124); PXU = 14.2; VOET = 20; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 5.2, 4.0
KLEUR = dict(huid='0b0319 260d41 3a195c 4b2270 6f3593', wikkel='0b0319 1f0a37 331553 4b2270 6f3593', rand='1f0a37 5d2c7f 8440a9 b75fd8 d79af0', roze='2b0826 6a0a58 a01080 c31492 e63ab8', neus='2b0826 a01080 d8409a f05ab8 ff9ad8') | oogkleuren('0b0319', 'f05ab8')
TOON = (.36, .6, .95); HUID = 'huid'; LIJN = DRAADKLEUR = '0b0319'; PLOOI = .28; ZACHT = (); DRAAD = (); DRADEN = []; NAAD = [('rand', ('huid', 'wikkel'))]; GEWICHT = dict(rand=1.25, neus=2)
globals().update(oogset('rond', '3a0a30', 'ffffff', 'f02aa8', 'ff55c4', 'ffb4e6', '0b0319')); OOGMAAT = (6, 7)
OOGPATROON = dict(open=['.NNNN.', 'NDWWDN', 'NDWWBN', 'NDDDBN', 'NBDBCN', 'NBCCBN', '.NNNN.'], half=['......', 'NNNNNN', 'NDWWBN', 'NBDBCN', 'NBCCBN', '.NNNN.', '......'], dicht=['......', '......', 'B....B', 'BB..BB', '.BBBB.', '......', '......'], blij=['......', '.BBBB.', 'BB..BB', 'B....B', '......', '......', '......'], knijp=['BB....', '.BBB..', '...BBB', '...BBB', '.BBB..', 'BB....', '......'])
L = Zwever(midden=(0, .9), borst=(0, 1.6), kop=(-.05, 1.95), kruin=(-.1, 3.2), hop=True, extra=keten('oor.L', [(.42, .05, 2.85), (.75, .05, 3.6), (.55, .05, 4.5)], 'kop') | {'kraag': ((0, 0, 1.6), (0, 0, 2.2), 'lijf')})
BOT, VOETEN = L.BOT, L.VOETEN; tussen(BOT, 'oorvoet', 'oor1'); DRAAIMEE = beide('oorvoet', (0, -28, -38, 0, 0, 0, 74, 26)); NAVEER = veren(BOT, 'oor', 3.4, .45, 7, 1)
STRAAL = [(0, .7), (.08, .9), (.3, 1.08), (.65, 1.24), (1.1, 1.27), (1.6, 1.22), (2.0, 1.2), (2.25, 1.24)]
def straal(z):
    for (a, r), (b, q) in zip(STRAAL, STRAAL[1:]):
        if z <= b: return r+(q-r)*max(0, (z-a)/(b-a))
    return STRAAL[-1][1]
BAAN = [i*math.tau/4 for i in range(4)]
def slag(a0, t): return a0+1.3-t*2.1, 2.14-2.05*t**2.6       # hoek, hoogte: van rechtsboven over de buik naar linksonder
def baan(a, z):
    """Afstand tot de rand van de vleugelbaan die hier ligt: positief op de baan, negatief erboven (in zijn schaduw)."""
    op, boven = 9, -9
    for a0 in BAAN:
        for q in (-math.tau, 0, math.tau):
            t = (a0+1.3-a-q)/2.1
            if 0 <= t <= 1: d = (slag(a0, t)[1]-z)/math.hypot(1, 2.05*2.6*t**1.6/2.1/1.2); op, boven = (min(op, d), boven) if d >= 0 else (op, max(boven, d))
    return op, boven
def huls(a, z, uit=0): r = straal(z)+uit; return V((s_(a)*r, -c_(a)*r*.93, z))
def bouw(m):
    # wikkel: vier brede vleugelbanen die over elkaar vallen. De rand van een baan ligt hoger, met schaduw op de baan eronder
    m.buis('wikkel', 'lijf', [(0, 0, z) for z, r in STRAAL], [(r, r*.93) for z, r in STRAAL], 40, op=(0, 1, 0), extra=0)
    N, R = 84, 44; vs, X = [], []
    for i in range(R+1):
        for j in range(N):
            a, z = j/N*math.tau, i*2.2/R; op, boven = baan(a, z); v = -.1 if op > 1.6 else .2 if op < .3 else .06 if op < .52 else -.62 if op < .64 else -.12
            if boven > -.17: v = -.75
            elif boven > -.27: v = min(v, -.35)
            vs.append(huls(a, z, .02+.1*max(0, 1-op/.5))); X.append(v)
    m.erbij(vs, [[i*N+j, i*N+(j+1) % N, (i+1)*N+(j+1) % N, (i+1)*N+j] for i in range(R) for j in range(N)], 'wikkel', 'lijf', X)
    for a0 in BAAN:
        P = [huls(*slag(a0, i/23), .1) for i in range(24)]; m.buis('rand', 'lijf', P, [.085-.035*max(0, i/23-.6)/.4 for i in range(24)], 8, extra=[.05-.3*max(0, i/23-.6) for i in range(24)])
        for (a, z), (b, y) in (((-.2, .92), (.45, .5)), ((-.32, .6), (.22, .22)), ((.3, .95), (.68, .72))):   # fijne plooien onderaan, dwars op de baan
            P = [huls(a0+a+(b-a)*i/7, z+(y-z)*i/7+.05*s_(i/7*math.pi), .02) for i in range(8)]; m.buis('wikkel', 'lijf', P, [.015+.04*s_(i/7*math.pi) for i in range(8)], 6, extra=-.8)
    P = [huls(i/36*math.tau, 2.2-.2*max(0, c_(i/36*math.tau*2))**2-.04*s_(i/36*math.tau*4), .04) for i in range(37)]; m.buis('rand', ['lijf', 'kraag'], P, [.11]*37, 8, extra=.05)
    for x, z in kant:
        for y, h in ((-.35, 2.24), (.4, 2.24)): pluk(m, 'rand', 'lijf', (x*1.12, y, h), (x*1.5, y*1.05, h+.02), .12, .7, extra=0)
    m.bol('huid', 'lijf', (0, 0, 2.1), (1.12, 1.04, .1), n=24, extra=-.35)
    # kop
    m.lijf([((0, 0, 2.6), (.97, .9, .82)), ((0, -.62, 2.42), (.42, .52, .32)), ((0, -.98, 2.38), (.2, .2, .16))], 'huid', 'kop', lambda p: .1 if p.z > 3.1 else 0, voxel=.05)
    ogen(m, .5, 2.63, .33, .36, draai=.45, uit=-.02); m.bol('neus', 'kop', m.voor(0, 2.4, -.01), (.14, .08, .09), n=10)
    for i in range(5): x = (i-2)*.14; pluk(m, 'huid', 'kop', (x, -.1, 3.3), (x*1.7, -.15+.05*abs(i-2), 3.54-.05*abs(i-2)), .12, .7, extra=.15)
    for x, z in kant:
        oor(m, x, z, (.46, .05, 2.76), 1.02)
        for a, b in (((.55, -.2, 2.85), (.85, -.3, 2.7)), ((.62, -.18, 2.7), (.92, -.25, 2.5))): pluk(m, 'huid', 'kop', zij(x, a), zij(x, b), .13, .7, extra=0)
ANIM = dict(STANDAARD, loop=dict(n=10, fps=13, richtingen=8))
def houding(h, naam, k, n):
    L.beweeg(h, naam, k, n); f = k/n*math.tau; t = k/max(1, n-1)
    if naam == 'rust': q = K(t, (.3, 0), (.36, 1), (.42, 0), (.46, .7), (.54, 0)); h.bij('oor1.L', y=9*q+2*s_(f)); q = K(t, (.68, 0), (.74, 1), (.82, 0)); h.bij('oor1.R', y=-9*q-2*s_(f)); h.schuif('kop', z=.04*s_(2*f))
    elif naam == 'loop': g = s_(f+.6); h.paar('oor1', y=4+4*g, x=-8*g); h.paar('oor2', y=3+4*g); h.bij('kop', x=5*K(k/n, (0, 1), (.14, 1.4), (.34, -1), (.6, -.4), (.84, 1), (1, 1)))      # hurken voor de afzet, kijken waar hij landt; de oren raken elkaar niet meer
    elif naam == 'aanval': g = K(t, (0, 0), (.24, 1), (.5, -1.2), (.7, -.4), (1, 0)); h.paar('oor1', y=14*g, x=18*max(0, g)); h.schuif('kop', z=-.25*max(0, g))
    elif naam == 'geraakt': g = K(t, (0, .3), (.3, 1), (.65, .8), (1, 0)); h.schuif('kop', z=-.42*g, y=.2*g); h.paar('oor1', y=26*g); h.bij('lijf', z=6*s_(4*math.tau*t)*(1-t))
    elif naam == 'winst': h.paar('oor1', y=10*s_(4*f)); h.bij('lijf', z=10*s_(f)); h.schuif('kop', z=.08)
    elif naam == 'slaap': a = (1-c_(f))/2; h.schuif('kop', z=-.36+.03*a, y=.2); h.bij('kop', x=-10); h.paar('oor1', y=34-2*a); h.paar('oor2', y=22)
