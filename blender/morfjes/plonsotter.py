"""Koraalrob (plonsotter), naar blender/creatures/plonsotter: slanke zeehond met parel, dubbele oorvinnen, golfstrepen en een gevorkte staart."""
from anatomie import *
from werkplaats import ruis
ID, NAAM = 'plonsotter', 'Koraalrob'
FRAME = (136, 104); PXU = 14.6; VOET = 20; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 4.1, 5.8
KEER = (1, 2, 5)
HOEKEN = (0, 42, 80, 138, 180, 222, 280, 318)             # schuin staat iets verder opzij dan standaard: zo zie je de lange hals, het lijf en de staart; de kop kijkt wat terug
KLEUR = dict(vel='060340 06308c 0a4cb2 0f65cc 3f92e2', wit='241b68 98a6cc c3c9dc eeede5 ffffff', streep='073a9a a9c4ea dfe9f4 f4f6f2 ffffff', vin='08085d 0560b4 05a4dc 0be6ee 8ff8f2', zoom='08085d a6efed d2f7f0 f2fffc ffffff', parel='2a2468 a9a2d6 d6d0f0 f6f2ff ffffff', snor='060340 060340 060340 060340 060340', neus='060340 060340 0a0a50 13084f 403f81') | oogkleuren('060340', '0b6fd8')
TOON = (.4, .72, .97); HUID = 'vel'; LIJN = DRAADKLEUR = '060340'; PLOOI = .3; ZACHT = ('wit', 'streep', 'zoom'); DRAAD = ('snor',); NAAD = [('parel', ('vel', 'wit'))]; GEWICHT = dict(neus=2, streep=1.7, zoom=1.2, parel=1.3)
globals().update(oogset('rond', '060340', 'ffffff', '0a1a70', '0b6fd8', '4cf4e5'))
SNUIT = dict(delen=('neus',), onder='wit', breed=5, kleur=dict(H='403f81', N='060340', R='a83a48', P='ee6f78')); SNUITPATROON = dict(open=['.NNN.', '..N..', 'NN.NN'], groot=['.NNN.', '..N..', 'NNNNN', '.RPR.'], dicht=['.NNN.', '..N..', '.N.N.'])
OOR = [(.42, -1.25, 3.25), (.84, -.68, 3.2), (1.26, -.05, 3.1)]
L = Rob(romp=(-.3, 1.0), borst=(-1.1, 1.3), kop=(-1.55, 2.85), kruin=(-1.6, 3.9), heup=(.8, .9), staart=(1.6, 1.05), eind=(2.03, 1.75), vin=((.85, -.7, 1.6), (1.05, -.72, .95), (1.15, -.85, .35)), slaapkop=.8,
    extra=keten('oor.L', OOR, 'kop') | {'voet.L': ((1.15, -.85, .35), (1.5, -1.0, .05), 'vintip.L'), 'waaier': ((0, 2.03, 1.75), (0, 2.03, 2.9), 'staarteind'), 'rug': ((0, .1, 1.6), (0, .6, 2.3), 'romp')})
BOT = L.BOT; VOETEN = ['voet.L', 'voet.R']; NAVEER = veren(BOT, 'oor', 2.8, .4, 11, 1) | dict(rug=(3, .3, 12), waaier=(2.6, .4, 18))
def zijden(voor, schuin, opzij, schuinachter, achter): return (voor, schuin, opzij, schuinachter, achter, schuinachter, opzij, schuin)   # rechts is gespiegeld (KEER), dus dezelfde stand
# de staartvork ligt in een vlak en draait zijn open kant naar de camera; van voren staat hij op zijn kant achter het lijf. De verste voorvin staat een stap vooruit, zoals in de tekening
DRAAIMEE = dict(waaier=zijden((66, 24, .72), (48, 34, .9), (80, 34, .95), (42, 26, .9), (0, 0, .85)), kop=zijden(0, 12, 0, 0, 0)) | {'oor1.R': zijden(0, 38, 0, 0, 0),   # het verste oor draait open, anders staat het als een hoorn op zijn kant
    
    'vin.L': zijden((0, 0), (0, 0, 1, (0, .12, 0)), (0, 0, 1, (0, .2, 0)), (0, 0, 1, (0, -.3, 0)), (42, 0)), 'vin.R': zijden((0, 0), (0, -12, .96, (0, -.25, 0)), (0, -28, .88, (0, -.6, 0)), (0, 0, 1, (0, .1, 0)), (-42, 0))}
DRADEN = [('kop', (x*.3, -2.2, 3.14+dz), (x*(1.0-l*.12), -2.42, 3.1+dz*4)) for x in (1, -1) for dz, l in ((.03, 0), (-.08, 1))]
# golfstrepen in zijaanzicht (y, z), overgenomen uit de tekening
KOPSTREEP = [(-1.98, 3.55), (-1.65, 3.68), (-1.34, 3.5), (-1.14, 3.1)]
STREPEN = [([(-1.0, 2.62), (-1.14, 2.36), (-1.36, 2.14), (-1.42, 1.84), (-1.33, 1.5)], .06), ([(-1.12, 1.3), (-1.2, 1.7), (-1.03, 2.03), (-.78, 2.1), (-.52, 1.96)], .07),
           ([(-.42, 1.92), (-.14, 1.68), (.1, 1.33), (.5, 1.08)], .06), ([(.36, 1.48), (.65, 1.18), (1.05, 1.02), (1.55, 1.08), (1.88, 1.4), (2.0, 1.75)], .065)]
LIJFBOT = ['romp', 'borst', 'heup', 'staart', 'staarteind']

def streep(m, bot, lijn, r, n=16):                        # strakke streep op de huid van het laatst gemaakte lijf, links en rechts
    for x, _ in kant:
        P = []
        for q in glad([(0, *p) for p in lijn], n):
            p = m.boom.ray_cast(V((x*20, q.y, q.z)), V((-x, 0, 0)))[0]
            if p: P.append(p)
        if len(P) > 3: m.buis('streep', bot, P, [max(.025, r*s_(math.pi*(i+.6)/(len(P)+.2))**.5) for i in range(len(P))], 6)
def golfvin(m, bot, wortel, punten, bocht, dik, van=-.5, tot=.4, flair=1, arm=0, rib=.07, ribvan=.35, seg=8, boord=.1):
    """Vin met een vloeiend golvende rand. punten: de punten van de rand; bocht per vak: + hol tussen twee punten (vleermuis), - bol (tenen). arm: deel vanaf de wortel in de kleur van het lijf."""
    N = (len(punten)-1)*seg+1; A, B = glad(wortel, N), glad(punten, N); T = sorted({0, arm, arm+(1-arm)*.17, arm+(1-arm)*.34, arm+(1-arm)*.51, arm+(1-arm)*.68, 1-boord, 1}|({arm*.35, arm*.7} if arm else set())); n = len(T); vs, ex, f, M = [], [], [], []
    def punt(i, t):
        i = max(0, min(N-1, i)); g = s_(i % seg/seg*math.pi); q = t*(1-bocht[min(len(bocht)-1, i//seg)]*g*t*t); a, b = A[i], B[i]; h = q**flair; return V((a.x+(b.x-a.x)*h, a.y+(b.y-a.y)*h, a.z+(b.z-a.z)*q))
    def normaal(i, t): w = (punt(i+1, t)-punt(i-1, t)).cross(punt(i, min(1, t+.05))-punt(i, max(0, t-.05))); return w.normalized() if w.length > 1e-7 else V((1, 0, 0))
    D = lambda t: dik[0]+(dik[1]-dik[0])*t
    for k in (1, -1):
        for i in range(N):
            for t in T: vs.append(punt(i, t)+normaal(i, max(.06, t))*k*D(t)); g = i % seg; ex.append(0 if t < arm else van+(tot-van)*(t-arm)/(1-arm)-(.13 if g in (1, 2) else 0))
    q = lambda k, i, j: k*N*n+i*n+j
    for k in (0, 1):
        for i in range(N-1):
            for j in range(n-1): f.append([q(k, i, j), q(k, i+1, j), q(k, i+1, j+1), q(k, i, j+1)][::1 if k else -1]); M.append('zoom' if j == n-2 else 'vel' if T[j] < arm-1e-6 else 'vin')
    for i in range(N-1): f += [[q(0, i, n-1), q(0, i+1, n-1), q(1, i+1, n-1), q(1, i, n-1)], [q(0, i, 0), q(1, i, 0), q(1, i+1, 0), q(0, i+1, 0)]]; M += ['zoom', 'vel' if arm else 'vin']
    for i in (0, N-1):
        for j in range(n-1): f.append([q(0, i, j), q(0, i, j+1), q(1, i, j+1), q(1, i, j)]); M.append('zoom' if T[j] >= ribvan else 'vel' if T[j] < arm-1e-6 else 'vin')
    m.erbij(vs, f, M, bot, ex)
    if rib:
        for c in range(1, len(punten)-1): m.buis('zoom', bot, [punt(c*seg, t) for t in (ribvan, (1+ribvan*2)/3, (2+ribvan)/3, .98)], [D(ribvan)*.6, max(rib, D(.6)+.03), max(rib, D(.8)+.03), rib], 6)
    return lambda i, t: (punt(i, t), normaal(i, t)*D(t))
def vork(m, x):                                           # een helft van de staartvork: vol blad met een spitse, naar buiten zwaaiende punt
    z0 = 1.62; I = [(0, .1), (.0, .5), (.04, .8), (.32, 1.22), (.8, 1.44), (1.42, 1.5)]; U = [(.2, .0), (.27, .3), (.64, .42), (1.0, .64), (1.1, 1.0), (1.42, 1.5)]; n = 18; A, B = [glad([(x*u, 2.03, z0+v) for u, v in q], n) for q in (I, U)]; S = (0, .09, .3, .5, .7, .91, 1); vs, ex, f, M = [], [], [], []; w = len(S)
    for k in (1, -1):
        for i in range(n):
            for s in S: p = A[i].lerp(B[i], s); vs.append(p+V((0, k*(.03+.09*s_(s*math.pi)*(1-.6*i/n)), 0))); ex.append(K(i/n, (0, -.65), (.3, -.45), (.62, -.05), (1, .1))-.12*(s == .32))
    q = lambda k, i, j: k*n*w+i*w+j
    for k in (0, 1):
        for i in range(n-1):
            for j in range(w-1): f.append([q(k, i, j), q(k, i+1, j), q(k, i+1, j+1), q(k, i, j+1)][::(1 if k else -1)*int(x)]); M.append('zoom' if j in (0, w-2) and i > 4 else 'vel' if i < 3 else 'vin')
    for j in (0, w-1):
        for i in range(n-1): f.append([q(0, i, j), q(1, i, j), q(1, i+1, j), q(0, i+1, j)]); M.append('zoom' if i > 4 else 'vel')
    m.erbij(vs, f, M, 'waaier', ex); m.buis('zoom', 'waaier', [A[i].lerp(B[i], .5) for i in range(6, 14)], [(.035, .15)]*8, 6, op=(0, 1, 0))
def vinbot(z):                                            # onderaan plat op de grond, bovenaan vast aan de borst
    def g(p): v = 1-K(p.z, (.18, 0), (.62, 1)); a = K(p.z, (.7, 0), (1.25, 1)); b = K(p.z, (1.35, 0), (1.85, .8)); return {k: q for k, q in (('voet'+z, v), ('vintip'+z, (1-v)*(1-a)), ('vin'+z, (1-v)*a*(1-b)), ('borst', (1-v)*a*b)) if q > .001}
    return g

def bouw(m):
    def romp(p):                                          # witte bef en buik, blauwe rug
        x = abs(p.x)
        if p.y < -.95-.35*max(0, min(1, (p.z-1.5)/.7)) and x < K((p.z-.4)/2.6, (0, .7), (.35, .52), (.7, .42), (1, .46)): return 'wit'
        return 'wit' if p.z < K((p.y+1.6)/3.7, (0, .95), (.2, .62), (.62, .72), (.82, .84), (1, 1.5)) and p.y < 1.85 else 'vel'
    def kop(p): return 'wit' if p.z < 3.5+.1*abs(p.x)-1.3*max(0, .13-abs(p.x)) and p.y < -1.6-.25*max(0, p.z-3.1) else 'vel'
    toon = lambda p: .02*ruis(p, 2)-.02-.14*max(0, 1-p.z)
    m.lijf([((0, -1.52, 2.95), (.48, .5, .45)), ((0, -1.36, 2.5), (.5, .52, .5)), ((0, -1.3, 2.05), (.64, .74, .55)), ((0, -1.06, 1.6), (.86, 1.0, .68)), ((0, -.5, 1.18), (1.0, 1.0, .84)), ((0, .2, .98), (.92, .95, .72)), ((0, .9, .84), (.72, .8, .56)), ((0, 1.42, .9), (.5, .56, .46)), ((0, 1.82, 1.18), (.34, .37, .42)), ((0, 2.02, 1.65), (.21, .2, .45))], romp, LIJFBOT, toon)
    for l, r in STREPEN: streep(m, LIJFBOT, l, r)
    for x, _ in kant: m.buis('streep', LIJFBOT, [m.boom.ray_cast(V((x*a, 20, z)), V((0, -1, 0)))[0] for a, z in ((.03, 2.95), (.16, 2.75), (.27, 2.5), (.3, 2.25))], [.05, .06, .055, .03], 6)
    m.lijf([((0, -1.6, 3.38), (.56, .57, .54)), ((0, -1.4, 3.2), (.5, .48, .5)), ((0, -2.1, 3.19), (.35, .42, .26))], kop, 'kop', toon, voxel=.05, glad=8)
    streep(m, 'kop', KOPSTREEP, .06); m.buis('streep', 'kop', [m.boom.ray_cast(V((0, 20, z)), V((0, -1, 0)))[0] for z in (3.84, 3.65, 3.4, 3.15, 2.95)], [.03, .06, .065, .065, .06], 6)
    ogen(m, .34, 3.42, .18, .2, .5); m.ankers['snuit'] = m.voor(0, 3.33); m.bol('neus', 'kop', m.voor(0, 3.3), (.13, .09, .08), n=12)
    m.buis('neus', 'kop', [m.voor(q, 3.13-.05*s_(abs(q)/.24*math.pi), .01) for q in (-.24, -.16, -.08, 0, .08, .16, .24)], [.03]*7, 6)
    m.bol('parel', 'kop', (0, -1.88, 3.9), .25, n=20)
    for b, p, q in DRADEN: m.buis('snor', b, [p, V(p).lerp(V(q), .5)+V((0, 0, .04)), q], [.025, .02, .012], 5)
    for x, z in kant:
        Z = lambda *q: [zij(x, p) for p in q]; O = ['oor1'+z, 'oor2'+z]
        # dubbele oorvin: groot naar achteren, klein erboven
        golfvin(m, O, Z((.4, -1.4, 3.66), (.5, -1.28, 3.3), (.42, -1.16, 2.8)), Z((1.36, .08, 3.55), (1.18, 0, 2.9), (.68, -.52, 2.5)), (.36, .3), (.06, .03), -.5, .35, ribvan=.3)
        golfvin(m, 'oor1'+z, Z((.28, -1.45, 3.88), (.42, -1.3, 3.62)), Z((.92, -.4, 4.06), (.88, -.5, 3.62)), (.3,), (.05, .03), -.45, .35, rib=0, boord=.14)
        # voorvin: schouder in de kleur van het lijf, die uitwaaiert tot tenen op de grond
        s = golfvin(m, vinbot(z), Z((.56, -1.05, 1.5), (.8, -.74, 1.86), (.7, -.3, 1.5)), Z((.72, -1.62, .05), (1.3, -1.42, .05), (1.8, -.86, .05), (2.14, .02, .07), (2.16, .95, .17)), (-.015,)*4, (.18, .05), -.5, .16, 1.9, .42, .05, .55, boord=.04)
        P = []
        for j in range(12): a = j*.62+2.2; r = 1-j*.075; p, w = s(int(round(18+6.5*r*c_(a))), .31+.12*r*s_(a)); P.append(p+w*(1 if w.x*x > 0 else -1))
        m.buis('streep', vinbot(z), P, [.06]*12, 6)
        # rugvin: twee bladen in een V, zodat je hem ook van achteren ziet
        golfvin(m, 'rug', [(0, -.1, 1.76), (0, .35, 1.52), (0, .85, 1.34), (0, 1.25, 1.26)], Z((.02, -.08, 1.84), (.16, .86, 2.08), (.25, 1.26, 1.78), (.22, 1.56, 1.52)), (-.35, .34, .34), (.05, .03), -.45, .35, ribvan=.35, boord=.08)
        vork(m, x)

ANIM = STANDAARD
def oren(h, k, n, graden, slagen=1, begin=0):             # oorvinnen deinen gespiegeld
    f = k/n*math.tau
    for i in (1, 2):
        g = graden*i*.7*s_(slagen*f-.8*i+begin)
        for x, z in kant: h.bij(f'oor{i}{z}', z=x*g, y=-x*g*.5)
def vinnen(h, y=0, z=0, plat=0):                          # zet beide voorvinnen plat op een vaste plek op de grond
    for x, q in kant: h.been('vin'+q, 'vintip'+q, 'voet'+q, (x*1.15, -.85+y, .35+z), (x*.4, 1, 0), plat)
def loop(h, k, n):
    """Zeeleeuwengang: vinnen zetten zich samen schrap en duwen (vijf frames), dan een korte sprong waarin ze naar voren reiken. De golf loopt van borst via heup naar staart."""
    f = k/n*math.tau; g = lambda na: c_(f-4.3-na); d = h.draai                                     # borst het hoogst vlak voor de sprong
    d('romp', x=-5*g(0)); d('borst', x=-7*g(.35)); d('kop', x=10.5*g(.2)); d('heup', x=2+5*g(1.3)); d('staart', x=7*g(2.1)); d('staarteind', x=9*g(2.8)-6); h.bij('waaier', x=12*g(3.5)-5); h.bij('rug', x=6*g(1.2))
    q = k/n*8; y = -.62+.31*q if q <= 4 else K((q-4)/4, (0, .62), (.8, -.68), (1, -.62)); z = .4*max(0, s_((q-4)/4*math.pi)) if q > 4 else 0
    h.zweef = .2*max(0, s_((q-4)/4*math.pi)) if q > 4 else 0; vinnen(h, y, z, 15*z/.4*c_((q-4)/4*math.pi) if q > 4 else 0)
def houding(h, naam, k, n):
    f = k/n*math.tau; t = k/max(1, n-1)
    if naam == 'loop': loop(h, k, n); oren(h, k, n, 8, 1, -1); return
    L.beweeg(h, naam, k, n)
    if naam == 'rust': vinnen(h); oren(h, k, n, 8, 2); h.bij('waaier', z=8*s_(f-2), x=5*s_(2*f-2)); h.bij('rug', y=4*s_(2*f-1))
    elif naam == 'aanval':                                # oren plat in de duik, daarna wijd open
        o = K(t, (0, 0), (.22, -14), (.45, 26), (.62, -24), (.82, 8), (1, 0)); [h.bij('oor1'+z, z=x*o) for x, z in kant]; h.bij('waaier', x=K(t, (0, 0), (.24, -14), (.46, 22), (.66, -26), (1, 0)))
    elif naam == 'geraakt': o = K(t, (0, -20), (.2, -30), (.5, 12), (.75, -6), (1, 0)); a = K(t, (0, 8), (.18, 18), (.45, 0), (1, 0)); [(h.bij('oor1'+z, z=x*o, y=x*o*.5), h.bij('voet'+z, x=a)) for x, z in kant]   # de vinnen blijven plat liggen als hij achterover kantelt
    elif naam == 'winst': [h.bij('voet'+z, x=30*max(0, h.zweef), y=x*12*max(0, h.zweef)) for x, z in kant]; oren(h, k, n, 16, 4); h.bij('waaier', z=18*s_(2*f), x=8*s_(4*f))
    elif naam == 'slaap': oren(h, k, n, 4, 1); [h.bij('oor1'+z, y=x*22) for x, z in kant]; h.draai('heup', z=-14); h.draai('staart', z=-24); h.wereld('staarteind', x=-50, z=-75); h.bij('waaier', z=70+5*s_(f))
