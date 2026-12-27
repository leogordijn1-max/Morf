"""Vonkkuiken (vonkkuiken), naar blender/creatures/vonkkuiken/vonkkuiken_ontwerp.png: een bol geel kuiken met een krul op zijn kop en donkerblauwe vleugelpunten.
Hier staan ook de vormen die de vogels en vleermuizen delen: platte vleugels die per kijkrichting naar de camera draaien (plak, veer, tussen, beide), snavel en klauwpoot."""
from anatomie import *
from mathutils.geometry import delaunay_2d_cdt

# ================= gedeeld: platte vormen =================
def _binnen(p, om):
    u, v = p; uit = False
    for (a, b), (c, d) in zip(om, om[1:]+om[:1]):
        if (b > v) != (d > v) and u < (c-a)*(v-b)/(d-b)+a: uit = not uit
    return uit
def _afstand(p, om):
    p = V((*p, 0)); r = 9
    for a, b in zip(om, om[1:]+om[:1]): a, b = V((*a, 0)), V((*b, 0)); t = max(0, min(1, (p-a).dot(b-a)/max(1e-9, (b-a).length_squared))); r = min(r, (p-a.lerp(b, t)).length)
    return r
def plak(m, mat, bot, om, dik=.05, gaten=(), res=.13, extra=0, af=None, lijnen=()):
    """Plaat met een getekende omtrek (u, v), met gaten. mat en extra mogen een functie van (u, v) zijn. af(u, v, w) zet het punt in de ruimte; standaard staat de plaat in het voorvlak. dik is ook de laag: dikker ligt aan beide kanten bovenop. lijnen: open lijnen waarlangs de driehoeken aansluiten, voor een gladde grens tussen twee kleuren."""
    af = af or (lambda u, v, w: V((u, w, v))); randen = []; om = [tuple(p) for p in om]
    for r in (om, *gaten):
        L = []
        for a, b in zip(r, list(r[1:])+[r[0]]): n = max(1, int(math.hypot(b[0]-a[0], b[1]-a[1])/res)); L += [(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n) for i in range(n)]
        randen.append(L)
    P, E = [], []
    for L in randen: k = len(P); P += L; E += [(k+i, k+(i+1) % len(L)) for i in range(len(L))]
    for L in lijnen: k = len(P); P += L; E += [(k+i, k+i+1) for i in range(len(L)-1)]
    us, vs = [p[0] for p in om], [p[1] for p in om]; u = min(us)
    while u < max(us):
        v = min(vs)
        while v < max(vs):
            if _binnen((u, v), om) and all(_afstand((u, v), r) > res*.45 for r in (om, *map(list, gaten), *lijnen)): P.append((u, v))
            v += res
        u += res
    Q, _, F, *_ = delaunay_2d_cdt([V(p).to_2d() for p in P], E, [], 0, 1e-5); mid = lambda f: (sum(Q[i][0] for i in f)/len(f), sum(Q[i][1] for i in f)/len(f)); F = [f for f in F if _binnen(mid(f), om) and not any(_binnen(mid(f), list(g)) for g in gaten)]
    N = len(Q); telt = {}
    for f in F:
        for a, b in zip(f, f[1:]+f[:1]): telt[(a, b)] = 1
    zoom = [(a, b) for a, b in telt if (b, a) not in telt]; M = [mat(*mid(f)) if callable(mat) else mat for f in F]; X = [extra(*q) if callable(extra) else extra for q in Q]
    kleur = {}
    for f, c in zip(F, M):
        for i in f: kleur[i] = c
    m.erbij([af(*q, -dik) for q in Q]+[af(*q, dik) for q in Q], [list(f) for f in F]+[[N+i for i in f[::-1]] for f in F]+[[a, b, N+b, N+a] for a, b in zoom], M+M+[kleur[a] for a, b in zoom], bot, X+X)
def veer(m, bot, a, b, breed, dik, af, blauw='blauw', goud='goud', grens=.6, tand=.22, extra=0, bol=0):
    """Platte, puntige slagpen van a naar b (u, v). Voorbij 'grens' (0..1) goud, met een gekartelde overgang; grens 2 = helemaal blauw."""
    ax, ay = a; dx, dy = b[0]-ax, b[1]-ay; L = math.hypot(dx, dy); dx, dy = dx/L, dy/L; nx, ny = -dy, dx
    q = lambda t, s: (ax+dx*L*t+nx*(s*breed+bol*s_(t*math.pi)), ay+dy*L*t+ny*(s*breed+bol*s_(t*math.pi)))
    om = [q(0, .45), q(0, -.45), q(.25, -.85), q(.5, -1), q(.74, -.78), q(.86, -.5), q(1, 0), q(.84, .42), q(.66, .72), q(.45, .9), q(.2, .75)]
    def ts(u, v): t = ((u-ax)*dx+(v-ay)*dy)/L; return t, ((u-ax)*nx+(v-ay)*ny-bol*s_(max(0, min(1, t))*math.pi))/breed
    def mat(u, v): t, s = ts(u, v); return goud if t > grens+tand*(.6-1.4*min(1, abs(s))) else blauw
    def x(u, v): t, s = ts(u, v); return extra+(-.34 if s < -.5 else .2 if s > .5 else 0)+.06*t
    plak(m, mat, bot, om, dik, res=.11, extra=x, af=af)
def tussen(BOT, naam, kind_):
    """Zet een staand hulpbot voor 'kind_' (en rechts). Daar grijpt DRAAIMEE op aan, zodat een vleugelslag altijd in het vlak van de vleugel blijft."""
    U = {}
    for n, (a, b, p) in BOT.items():
        e = n[-2:] if n[-2:] in ('.L', '.R') else ''
        if n == kind_+e: U[naam+e] = (a, (a[0], a[1], a[2]+.3), p); p = naam+e
        U[n] = (a, b, p)
    BOT.clear(); BOT.update(U)
def omwikkel(m, midden, hoek=0, uit=.12):
    """af voor plak: legt de tekening op de laatst gemaakte huid (m.lijf), rond een staande as door midden, 'uit' erbuiten. hoek 0 = voor, positief = naar links van het Morfje."""
    M = V(midden); r = (M-m.boom.ray_cast(M+V((s_(hoek), -c_(hoek), 0))*9, V((-s_(hoek), c_(hoek), 0)))[0]).length
    def af(u, v, w): h = hoek+u/r; d = V((s_(h), -c_(h), 0)); q = m.boom.ray_cast(M+V((0, 0, v))+d*9, -d)[0]; return (q or M+V((0, 0, v))+d*r)+d*(uit-w)
    return af
def beide(naam, T):
    """DRAAIMEE voor links en rechts uit de acht (hoek, kantel) van links. kantel positief = omlaag."""
    T = [t if isinstance(t, tuple) else (t, 0) for t in T]; return {naam+'.L': tuple(T), naam+'.R': tuple((-T[-i % 8][0], -T[-i % 8][1], *T[-i % 8][2:3], *((-o[0], *o[1:]) for o in T[-i % 8][3:])) for i in range(8))}
KRUL = (0, 148, 100, 42, 0, 138, 80, 32)                  # een krul die naar -x tekent, wijst zo altijd met de neus mee
def snavel(m, bot, wortel, punt, r, mat='snavel', haak=.6, onder='bek'):
    """Snavel van wortel naar punt (y, z): bovenkant met haak, onderkant op een eigen bot."""
    (y0, z0), (y1, z1) = wortel, punt; L = y0-y1
    m.buis(mat, bot, glad([(0, y0, z0), (0, y0-L*.5, z0+(z1-z0)*.3+r*.12), (0, y0-L*.88, z0+(z1-z0)*.6), (0, y1, z1-r*haak)], 10), [(r*q, r*q*.8) for q in (1, .97, .92, .85, .76, .66, .54, .4, .25, .08)], 12, extra=.1)
    if onder: m.buis(mat, onder, [(0, y0, z0-r*.55), (0, y0-L*.4, z0-r*.7), (0, y0-L*.72, z0-r*.75)], [(r*.7, r*.35), (r*.5, r*.28), (r*.12, r*.1)], 10, extra=-.25)
def klauwpoot(m, L, dik=.12, teen=.42, mat='snavel', nagel='nagel', ringen=True, breed=.32):
    """Vogelpoot onder het dijbeen: geschubde loop, drie tenen naar voren en een naar achteren, elk met een nagel."""
    k, e, t = L.been[1:4]
    for x, z in kant:
        K_, E, vb = zij(x, k), zij(x, e), 'voet'+z; g = glad([K_, K_.lerp(E, .5), E, E-V((0, 0, .06))], 14); m.buis(mat, lambda p, z=z: ['scheen'+z, 'voet'+z], g, [dik*(1.12 if ringen and i % 3 == 0 else .95) for i in range(14)], 10, op=(0, 1, 0), extra=[(.1 if i % 3 == 0 else -.12) if ringen else 0 for i in range(14)])
        for h, l in ((-breed*1.9, 1), (0, 1.12), (breed*1.9, 1), (math.pi, .6)):
            u = V((s_(h), -c_(h), 0)); a = V((E.x, E.y, dik*.95)); b = a+u*teen*l; b.z = dik*.8; m.buis(mat, vb, [a+V((0, 0, dik*.5)), a.lerp(b, .55)+V((0, 0, dik*.35)), b], [dik*1.05, dik*.95, dik*.8], 8, extra=.05)
            if nagel: c = b+u*teen*.5; c.z = .02; m.buis(nagel, vb, [b-u*.04, b.lerp(c, .5)+V((0, 0, dik*.35)), c], [dik*.72, dik*.6, .02], 8)

# ================= het kuiken =================
ID, NAAM = 'vonkkuiken', 'Vonkkuiken'
HOEKEN = (0, 32, 85, 138, 180, 222, 275, 328); FRAME = (88, 96); PXU = 13.4; VOET = 18; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 4.9, 4.4
KLEUR = dict(geel='1b071f d08c28 f1b43d fee877 fef3c7', creme='1b071f e2a848 fbd77c fef3c7 fffbe8', blauw='0c020e 1b1038 281a4a 3a2a7a 5546a0', snavel='2f1615 905a20 d88210 f9b106 fbd25a', mond='2f1615 7a2a18 a8401c c85a24 d87038') | oogkleuren('1b071f', 'f9b106')
TOON = (.34, .56, .98); HUID = 'geel'; LIJN = DRAADKLEUR = '1b071f'; PLOOI = .3; ZACHT = ('geel', 'creme'); DRAAD = (); DRADEN = []; NAAD = [('blauw', ('geel',))]; GEWICHT = dict(snavel=1.2, blauw=1.1)
globals().update(oogset('rond', '1b071f', 'ffffff', '1b071f', '5a3a20', 'f9b106')); OOGMAAT = (8, 9); OOGPATROON = dict(open=['..NNNN..', '.NDDDDN.', 'NWWDDDDN', 'WWWDDDDW', 'WWDDDDDW', 'WDDDDWDW', 'WBCCCCBW', '.WBCCBW.', '..NNNN..'], half=['........', '........', '........', 'NNNNNNNN', 'WDDDDDDW', 'WDDDDWDW', 'WBCCCCBW', '.WBCCBW.', '..NNNN..'], dicht=['........', '........', '........', '........', 'N......N', 'NN....NN', '.NNNNNN.', '........', '........'], blij=['........', '........', '........', '.NNNNNN.', 'NN....NN', 'N......N', '........', '........', '........'], knijp=['........', '........', 'NN......', '..NNN...', '....NNN.', '..NNN...', 'NN......', '........', '........'])
L = Tweevoeter(bekken=(.1, .8), borst=(.05, 1.2), nek=(.0, 1.7), kop=(0, 1.95), kruin=(-.05, 3.3), been=[(.5, .08, .8), (.52, .2, .48), (.52, .05, .16), (.52, -.3, .08)], vleugel=[(.9, -.1, 1.75), (1.55, -.1, 1.7), (2.2, -.1, 1.65), (2.9, -.1, 1.6)], pas=.72, til=.36, duty=.38, slaapvleugel=(-6, 0),
               extra=keten('kuif', [(.12, 0, 3.3), (.36, 0, 3.8), (.05, 0, 4.15), (-.35, 0, 3.95)], 'kop') | {'bek': ((0, -.95, 2.4), (0, -1.35, 2.3), 'kop')})
BOT, VOETEN = L.BOT, L.VOETEN; tussen(BOT, 'schouder', 'vleugel1'); tussen(BOT, 'kuifas', 'kuif1')
BOT |= {'zicht'+z: ((x*.56, -.85, 2.62), (x*.56, -.85, 2.9), 'kop') for x, z in kant}; BOT['kuifas'] = ((0, 0, 3.3), (0, 0, 3.6), 'kop')
DRAAIMEE = beide('schouder', ((69, 30), (72, -6), (100, -10), (42, 0), 69, (15, 4), (80, -10), (44, -2))) | {'kuifas': KRUL, 'zicht.L': ((0, 0),)*2+((0, 0, .02),)+((0, 0),)*5, 'zicht.R': ((0, 0),)*6+((0, 0, .02),)+((0, 0),)}   # opzij blijft alleen het oog aan de camerakant over
NAVEER = veren(BOT, 'kuif', 3, .3, 20, 2) | veren(BOT, 'vleugel', 4, .45, 14, 3)
def bouw(m):
    buik = lambda p: 'creme' if p.y < -.55 and p.z > .95 and abs(p.x) < .6-.5*max(0, 1.3-p.z) or p.y > .5 and .75 < p.z < 1.6 and abs(p.x) < .4 else 'geel'
    m.lijf([((0, .12, 1.26), (1.1, .98, .74)), ((0, .08, 1.6), (.94, .84, .6))], buik, ['lijf', 'borst'], lambda p: -.22 if p.z < .75 else 0)
    for i in range(16):                                   # donzige onderrand
        a = i/16*math.tau; u = V((s_(a), -c_(a), 0)); c = V((0, .1, 0)); m_ = 'geel'; pluk(m, m_, 'lijf', c+V((u.x*.92, u.y*.85, .96)), c+V((u.x*.84, u.y*.77, .6)), .22, .6, op=u, extra=-.34 if i % 2 else -.12)
    for rij, (z, n, r, y) in enumerate(((1.72, 5, .26, -.76), (1.42, 4, .27, -.88), (1.14, 3, .24, -.9))):  # slab van crème veertjes
        for i in range(n): x = (i-(n-1)/2)*.27; pluk(m, 'creme', ['borst', 'lijf'], (x, y+.4*x*x, z+.12), (x*1.1, y-.12+.4*x*x, z-.34), r*.85, .5, op=(0, -1, 0), extra=(-.12 if (i+rij) % 2 else .1)-.02*rij)
    for i in range(3): x = (i-1)*.28; pluk(m, 'creme', 'lijf', (x, .98, 1.5), (x*1.1, 1.18, 1.02), .24, .5, op=(0, 1, 0), extra=-.25 if i == 1 else .05)
    m.lijf([((0, 0, 2.5), (1.14, 1.08, .95)), ((0, .03, 2.2), (1.2, 1.12, .55))], 'geel', 'kop', lambda p: .16 if (p-V((-.3, -.6, 3.2))).length < .38 else 0)
    for x, z in kant:                                     # wangveren
        for zz, l, h in ((2.55, .3, .1), (2.28, .36, .35), (2.02, .28, .7)):
            for y in (-.15, .3): pluk(m, 'geel', 'kop', (x*.95, y, zz), (x*(1.05+l), y+.1, zz-.1*h), .24, .6, op=(0, -.3, 1), extra=0)
    for i in range(6): a = math.radians(-70+28*i); pluk(m, 'geel', 'kop', (s_(a)*.95, c_(a)*.95, 2.15), (s_(a)*1.15, c_(a)*1.18, 1.72), .28, .5, op=(s_(a), c_(a), 0), extra=-.04)
    N0 = len(m.v); ogen(m, .56, 2.62, .36, .41, draai=.75, uit=-.08); m.w[N0:] = [{'zicht.L' if p.x > 0 else 'zicht.R': 1} for p in m.v[N0:]]
    m.bol('mond', 'kop', (0, -1.08, 2.25), (.24, .18, .16), n=12); snavel(m, 'kop', (-.95, 2.45), (-1.42, 2.43), .27, haak=.25); m.buis('snavel', 'bek', [(0, -.95, 2.23), (0, -1.17, 2.13), (0, -1.33, 2.15)], [(.2, .1), (.15, .08), (.04, .04)], 10, extra=-.1)
    lok(m, 'geel', ['kuif1', 'kuif2', 'kuif3'], [(-.02, 0, 3.2), (.28, 0, 3.44), (.38, 0, 3.72), (.16, 0, 3.94), (-.18, 0, 3.96), (-.38, 0, 3.8), (-.26, 0, 3.66)], .22, .8, .45, .9, op=(0, 1, 0), n=16, extra=[-.15+.02*i for i in range(16)], punt=.05)
    for x, z in kant:
        af = lambda u, v, w, x=x: V((x*(.9+u), -.1+w, 1.75+v)); B = [f'vleugel{i}{z}' for i in (1, 2, 3)]
        plak(m, 'geel', B, [(-.05, .12), (-.32, .02), (-.46, -.28), (-.34, -.62), (0, -.82), (.4, -.9), (1.0, -.9), (1.65, -.82), (1.4, -.6), (2.0, -.35), (1.7, -.15), (2.02, .25), (1.6, .18), (1.62, .5), (1.1, .3), (.5, .2)], .1, extra=lambda u, v: -.25 if v < -.62 and u > .9 else .1 if v > .02 else 0, af=af)
        plak(m, 'blauw', B, [(-.1, -.3), (.2, -.4), (.4, -.1), (.75, -.25), (.95, .02), (1.66, -.02), (1.35, -.28), (1.72, -.4), (1.25, -.52), (1.4, -.78), (.5, -.86), (.02, -.68)], .13, extra=lambda u, v: .3 if (u*2.2-v*1.2) % 1 > .8 else 0, af=af)
        m.lijf([(zij(x, (.5, .08, .72)), (.26, .26, .24))], 'geel', 'dij'+z, -.2)
    klauwpoot(m, L, .125, .4, nagel=None, ringen=False, breed=.42)
ANIM = dict(STANDAARD)
def houding(h, naam, k, n):
    L.beweeg(h, naam, k, n); f = k/n*math.tau; t = k/max(1, n-1)
    h.bij('bek', x=26 if h.snuit == 'groot' else 0 if h.snuit == 'dicht' else 14)
    if naam == 'slaap': h.bij('bek', x=-14); h.bij('kop', x=-16)
    if naam == 'rust': [h.bij('kuif'+q, y=g*s_(2*f)) for q, g in (('1', 3), ('2', 4))]; g = K(t, (.62, 0), (.68, 1), (.74, .1), (.8, 1), (.88, 0)); vleugels(h, BOT, 26*g); h.schuif('kop', z=.05*s_(2*f))   # klapt even met zijn stompjes
    elif naam == 'loop': vleugels(h, BOT, 2+9*s_(2*f)); h.bij('kuif1', y=8*s_(2*f+1)); h.bij('lijf', y=4*s_(f))   # waggelt van poot op poot
    elif naam == 'aanval': h.bij('kuif1', y=K(t, (0, 0), (.25, 14), (.55, -22), (1, 0)))
    elif naam == 'geraakt': h.bij('kuif1', y=20*s_(3*math.tau*t)*(1-t)); h.maat('kop', 1, 1, K(t, (0, .95), (.2, .9), (.5, 1.04), (1, 1)))
    elif naam == 'winst': h.bij('kuif1', y=12*s_(4*f)); h.bij('bek', x=8*s_(6*f))
    elif naam == 'slaap': h.schuif('kop', z=-.28, y=-.05); h.bij('kuif1', y=-16+2*s_(f)); h.bij('kuif2', y=-10)
