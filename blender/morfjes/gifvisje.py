"""Gifvisje (gifvisje), naar blender/creatures/gifvisje/gifvisje_ontwerp.png: een rond donderkopje met grote ogen en een blad van een staart vol lichtgevende vlekken.
Zweeft en zwemt met zijn staart. De stippen, tenen en paddenstoelen hieronder gebruiken Neonkikker en Sporenkoning ook."""
from anatomie import *
from werkplaats import ruis
from vonkkuiken import tussen
import random
ID, NAAM = 'gifvisje', 'Gifvisje'
FRAME = (88, 72); PXU = 11.6; VOET = 18; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 4.0, 5.4
GIF = dict(paars='07050b 2c0b3d 4c1460 651e78 76268a', roze='07050b 981e7f e01b7c fd2189 fd3f97', buik='07050b a4717e d59e8e f5cfa8 fbdcb6', geel='1b2a0a 63850b a3c307 ddf20c f4ff7a')
KLEUR = GIF | dict(paars='1e092d 341052 4c1c6d 5e2580 743098', rand='1e092d 5e257d 7f3b9b 9d4cc8 c07ae6', neus='1e092d 1e092d 341052 4a1077 5e2580', mond='1e092d a83058 d9486e ee7090 f7a0b0') | oogkleuren('140d17', 'cae60e')
TOON = (.42, .72, .97); HUID = 'paars'; LIJN = DRAADKLEUR = '1e092d'; PLOOI = .28; ZACHT = ('buik',); DRAAD = (); DRADEN = []; NAAD = [('rand', ('paars',))]; GEWICHT = dict(roze=1.25, geel=1.35, mond=1.2)
globals().update(oogset('rond', '140d17', 'ffffff', '140d17', '88a00b', 'cae60e'))
OOGPATROON = dict(OOGPATROON, open=['..NNN..', '.NWWNN.', 'NNWWNNN', 'NNNNNCN', 'NBNNCCN', '.NCCCN.', '..NNN..'], half=['.......', '.......', 'NNNNNNN', 'NNNNNCN', 'NBNNCCN', '.NCCCN.', '..NNN..']); OOGMAAT = (7, 7)
SNUIT = dict(delen=('mond', 'neus'), onder='buik', breed=11, kleur=dict(H='7f3b9b', N='341052', R='c03a62', P='ee7090'))
SNUITPATROON = dict(open=['N.........N', 'NNNNNNNNNNN', '.NRRRRRRRN.', '..NPPPPPN..', '...NNNNN...'], groot=['N.........N', 'NNNNNNNNNNN', '.NRRRRRRRN.', '.NRPPPPPRN.', '..NPPPPPN..', '...NNNNN...'], dicht=['...........', 'N.........N', '.NN.....NN.', '...NNNNN...'])

# ================= vormen voor de hele giflijn =================
def stippen(L):
    """Vlekken op de huid: L = lijst (punt, straal) of (punt, (x, y, z)-straal). Geeft een functie die zegt of een punt in een vlek ligt."""
    Q = [(V(p), r if isinstance(r, tuple) else (r,)*3) for p, r in L]
    return lambda p: any(sum(((p[i]-c[i])/r[i])**2 for i in range(3)) < 1 for c, r in Q)
def vlek(m, mat, bot, L, dik=.35, extra=.1):
    """Losse platte vlekken die net boven de huid liggen: (punt, richting naar buiten, breed, hoog)."""
    for p, n, b, h in L:
        n = V(n).normalized(); w = V((0, 0, 1)); w = w-n*w.dot(n); w = (w if w.length > .1 else V((0, 1, 0))).normalized(); u = w.cross(n); D = Matrix((u, n, w)).transposed(); m.bol(mat, bot, p, (b, min(b, h)*dik, h), D, 14, extra)
def teen(m, bot, a, b, r=.12, mat='geel', bol=1.5):
    """Dunne teen met een bolle zuignap op de grond."""
    a, b = V(a), V(b); b.z = r*.95; m.buis('paars', bot, [a, a.lerp(b, .55), b], [r*1.05, r*.8, r*.75], 8, extra=.05); m.bol(mat, bot, b, (r*bol, r*bol, r*1.05), n=12, extra=.1)
def paddenstoel(m, bot, voet_, top, r, hoog, zaad=0, vlekken=4, steel=.26, kant_=0):
    """Kleine paddenstoel: gele steel, roze hoed, lichtende lamellen eronder."""
    a, b = V(voet_), V(top); d = (b-a).normalized(); N = 14; m.buis(['paars']*8+['geel']*18, bot, [a-d*.1, a.lerp(b, .35), a.lerp(b, .8), b], [r*steel*1.7, r*steel, r*steel, r*steel*1.8], 8, extra=-.05)
    u = d.orthogonal().normalized(); w = d.cross(u); vs = []; ex = []; R = [(0, .16), (.72, .1), (1, 0), (1.03, .1), (.95, .3), (.72, .62), (.4, .88), (0, 1)]
    for q, z in R: vs += [b+(u*c_(i/N*math.tau)+w*s_(i/N*math.tau))*q*r+d*(z*hoog) for i in range(N)]; ex += [(-.25 if q == 0 else -.05 if z < .2 and q < .8 else .06)]*N
    f, M = [], []
    for j in range(len(R)-1):
        for i in range(N): f.append([j*N+i, j*N+(i+1) % N, (j+1)*N+(i+1) % N, (j+1)*N+i]); M.append('geel' if j == 0 else 'roze')
    m.erbij(vs, f, M, bot, ex); RR = random.Random(zaad)
    for i in range(vlekken): h = i*2.4+zaad; q = .25 if i == 0 else .62; z = .93 if i == 0 else .66; o = u*c_(h)*q+w*s_(h)*q; vlek(m, 'geel', bot, [(b+o*r+d*z*hoog*.97, o*hoog+d*(.9 if i == 0 else .5), r*.2, r*.17)])

STAART = [(0, 1.0, 1.05), (0, 1.55, 1.15), (0, 2.15, 1.5), (0, 2.8, 1.95), (0, 3.3, 2.3)]
L = Zwever(midden=(.6, .9), borst=(-.1, .95), kop=(-.1, 1.0), kruin=(-.5, 2.0), staart=STAART, zweef=.55, zwaar=0, aanval='stoot')
BOT, VOETEN = L.BOT, L.VOETEN; NAVEER = veren(BOT, 'staart', 3, .3, 26, 2); tussen(BOT, 'staartas', 'staart1'); tussen(BOT, 'staartkantel', 'staartas')
BOT['staartkantel'], BOT['staartas'] = ((0, 1.5, 1.1), (0, 1.5, 1.4), 'lijf'), ((0, 1.5, 1.1), (0, 1.5, 1.4), 'staartkantel')   # draaipunt iets naar achteren: omlaag begint de staart dan midden op de rug
KT = (-18, 0, 0, 12, 100, 12, 0, 0); DRAAIMEE = {'staartkantel': tuple((90, a, .78 if a > 90 else 1) for a in KT), 'staartas': (-90, -90, -90, -118, -90, -62, -90, -90)}   # samen: staart omhoog (min) of omlaag (plus) per richting; recht van achteren hangt hij breed naar beneden

def bouw(m):
    ST = [((0, -.35, 1.95), (.36, .42, .3)), ((0, .75, 1.75), (.2, .24, .3))]+[(zij(x, p), r) for x in (1, -1) for p, r in (((1.02, -.92, .76), .21), ((1.26, -.55, .6), .12), ((1.28, .2, 1.05), .26), ((.8, .55, 1.6), .27), ((.78, 1.05, 1.0), .2), ((.42, 1.25, 1.42), .14), ((1.32, -.3, 1.0), .1))]; st = stippen(ST)
    def huid(p):
        if st(p): return 'roze'
        return 'buik' if p.z < 1.1-.12*p.x*p.x-.22*max(0, p.y+.7) and p.y < .95 else 'paars'
    m.lijf([((0, -.3, .98), (1.34, 1.18, .94)), ((0, -.55, .78), (1.2, 1.0, .76)), ((0, .5, 1.05), (1.0, .85, .72)), ((0, 1.05, 1.08), (.42, .7, .4))], huid, lambda p: 'kop' if p.y < .15 else ({'kop': max(0, 1-(p.y-.15)/.5), 'lijf': min(1, (p.y-.15)/.5)} if p.y < .9 else {'lijf': .5, 'staart1': .5} if p.y > 1.2 else 'lijf'), lambda p: .06+.12*max(0, p.z-1.5), voxel=.05, glad=8)
    ogen(m, .72, 1.34, .36, .42, .45, uit=-.06)
    for k_ in (1, -1): D = Matrix.Rotation(k_*.45, 3, 'Z'); m.bol('paars', 'kop', m.voor(k_*.72, 1.34)+D@V((k_*.03, .2, .05)), (.44, .2, .47), D, 18, .05)   # ooglid: van achteren zie je geen ogen
    m.ankers['snuit'] = m.voor(0, .98)
    m.bol('mond', 'kop', m.voor(0, .84, -.03), (.34, .08, .22), n=14, extra=-.05); m.buis('neus', 'kop', [m.voor(x, .99+.14*abs(x), .01) for x in (-.42, -.21, 0, .21, .42)], [.03, .04, .04, .04, .03], 6)
    # staartblad: verticaal in het midden, met een V-doorsnede zodat je hem ook van voren en achteren breed ziet
    ka = [f'staart{i}' for i in range(1, 5)]; N = 52; P = glad(STAART, N); vs, f, M, ex = [], [], [], []; C = [-1+i/12 for i in range(25)]; nq = len(C); BR = [K(i/(N-1), (0, .32), (.42, .8), (.68, .66), (1, .03)) for i in range(N)]
    VL = [(u, q*x, a, b) for x in (1, -1) for u, q, a, b in ((.27, .5, .05, .2), (.42, .7, .062, .17), (.46, .27, .045, .12), (.6, .62, .066, .2), (.66, .22, .04, .12), (.79, .48, .05, .24))]
    for k_ in (1, -1):
        for i, p in enumerate(P):
            t = (P[min(N-1, i+1)]-P[max(0, i-1)]).normalized(); w = V((0, -t.z, t.y)); b = BR[i]
            for q in C: vs.append(p+V((q*b*.84, 0, 0))-w*((.66*abs(q)**1.4)*b*1.75-.3*b)+w*k_*.045); ex.append(.04+.1*(1-abs(q))*(k_ > 0))
    gg = lambda k, i, j: k*N*nq+i*nq+j; in_ = lambda u, q: any(((u-a)/c)**2+((q-b)/d)**2 < 1 for a, b, c, d in VL)
    for k_ in (0, 1):
        for i in range(N-1):
            for j in range(nq-1): f.append([gg(k_, i, j), gg(k_, i, j+1), gg(k_, i+1, j+1), gg(k_, i+1, j)]); M.append('geel' if in_((i+.5)/(N-1), (C[j]+C[j+1])/2) else 'rand' if i > N*.9 or j in (0, nq-2) and i > 5 else 'paars')
    for i in range(N-1):
        for j in (0, nq-1): f.append([gg(0, i, j), gg(0, i+1, j), gg(1, i+1, j), gg(1, i, j)]); M.append('rand')
    for i in (0, N-1):
        for j in range(nq-1): f.append([gg(0, i, j), gg(1, i, j), gg(1, i, j+1), gg(0, i, j+1)]); M.append('rand')
    m.erbij(vs, f, M, ka, ex); m.buis('rand', ka, [p+V((0, 0, .3*BR[i+3])) for i, p in enumerate(P[3:])], [.08*(1-i/(N-3))+.03 for i in range(N-3)], 8, extra=.05)
ANIM = dict(STANDAARD, loop=dict(n=8, fps=10, richtingen=8))
def houding(h, naam, k, n):
    L.beweeg(h, naam, k, n); f = k/n*math.tau; t = k/max(1, n-1)
    if naam == 'rust': [h.bij(b, z=-3*(1+.3*i)*s_(f-.7*i)) for i, b in enumerate(schakels(BOT, 'staart'))]; deinen(h, BOT, 'staart', k, n, 4, 'x', 1, .8, 1); h.bij('lijf', z=3*s_(f+2)); h.snuit = 'open'
    elif naam == 'loop': h.bij('lijf', z=-5*s_(f), x=-8); h.bij('kop', z=4.5*s_(f)); [h.draai(b, z=(5, 9, 13, 15)[i]*s_(f-.75*i)) for i, b in enumerate(schakels(BOT, 'staart'))]      # de golf groeit naar de staartpunt, de kop blijft recht
    elif naam == 'aanval': a = K(t, (.3, 0), (.6, 1), (.85, 0)); h.maat('lijf', 1-.1*a, 1+.16*a, 1-.08*a)
    elif naam == 'geraakt': a = K(t, (0, .7), (.2, 1), (.6, 0)); h.maat('lijf', 1+.1*a, 1-.12*a, 1+.08*a)      # blaast zich even op
    elif naam == 'winst': h.bij('lijf', z=16*s_(2*f), y=8*s_(f))
    elif naam == 'slaap': h.bij('staart1', x=-6); h.bij('staart2', x=-14, z=16); h.bij('staart3', x=-14, z=22); h.bij('kop', x=-10)
