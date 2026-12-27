"""Wolklam (wolklam), naar blender/creatures/wolklam/wolklam_ontwerp.png: een lammetje van wolkenwol met flaporen, een bolle staart en groene windspiralen.
De vormen voor de hele windlijn staan hier: wol, spiralen op de huid, hoeven en ramshoorns. Windram en Bergkoning gebruiken ze ook."""
from anatomie import *
from werkplaats import ruis
from vriesbeer import pels, krans
from mathutils.bvhtree import BVHTree
import random
ID, NAAM = 'wolklam', 'Wolklam'
FRAME = (92, 92); PXU = 12; VOET = 16; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 4.4, 4.4; KEER = (1, 2, 3); DRAAIMEE = {'kuif': (0, 16, 44, 0, 0, 0, 44, 16)}   # opzij blijft de spiraal op het voorhoofd te zien
WIND = dict(vacht='141425 94888d d0bcae f8ebd6 fef8ea', mint='141425 58b392 6cc4a0 7dd3ac a4e6bc', hoef='141425 3f8f74 63b797 85d6ac a9ebc4', oorbin='141425 7d6f78 a8928f c9b0a6 d5c1b5')
KLEUR = WIND | dict(oor=WIND['vacht'], hoorn='141425 94806f c4a88e e2cdb2 f3e4cd', neus='141425 141425 2a2a3c 3f404c 706975', mond='141425 a84858 d65f70 f08a92 f7b0b2') | oogkleuren('141425', '35b98a')
TOON = (.47, .78, 1.03); HUID = 'vacht'; LIJN = DRAADKLEUR = '141425'; PLOOI = .3; ZACHT = ('vacht',); DRAAD = (); DRADEN = []; NAAD = [('hoorn', ('vacht', 'oor')), ('oor', ('vacht',))]; GEWICHT = dict(neus=2, mint=1.5, hoef=1.2, hoorn=1.2)
globals().update(oogset('rond', '141425', 'ffffff', '0f5a4c', '1f9a72', '6fe0ae'))
OOGPATROON = dict(OOGPATROON, open=['.NNNN.', 'NWWDDN', 'NWDDDN', 'NDDDBN', 'NBBCCN', '.NCCN.'], half=['......', 'NNNNNN', 'NWDDDN', 'NBBCCN', '.NCCN.', '......'])
SNUIT = dict(delen=('neus', 'mond'), onder='vacht', breed=7, kleur=dict(H='706975', N='141425', R='d65f70', P='f08a92'))
SNUITPATROON = dict(open=['...N...', '.......', 'N.....N', '.NNNNN.', '..RRR..', '..PPP..'], groot=['...N...', 'N.....N', '.NNNNN.', '.NRRRN.', '..RPR..', '..PPP..'], dicht=['...N...', '.......', '.N...N.', '..NNN..'])

# ================= vormen voor de hele windlijn =================
def knobbels(C, R, n, r, zaad=1, weg=None):
    """Bolletjes verdeeld over een ellipsoide (midden C, straal R): de krullen van wol. weg(richting) = True slaat er een over."""
    Q = random.Random(zaad); L = []
    for i in range(n):
        z = 1-2*(i+.5)/n; a = i*2.39996+zaad; q = (1-z*z)**.5; d = V((q*c_(a), q*s_(a), z))
        if not (weg and weg(d)): L.append((V(C)+V((d.x*R[0], d.y*R[1], d.z*R[2])), r*(.88+.26*Q.random())))
    return L
def wol(m, kern, K_, bot, licht=.14, hoog=1.2, val=.3, vouw=.42, mat='vacht'):
    """Een wolk: bollen uit K_ versmolten met de kern; in de naden tussen twee krullen valt schaduw."""
    def e(p): D = sorted((p-c).length/r for c, r in K_)[:2]; return licht-vouw*max(0, 1-(D[1]-D[0])/.13)*(D[0] > .72)-val*max(0, 1-p.z/hoog)
    m.lijf(kern+[(tuple(c), (r,)*3) for c, r in K_], mat, bot, e, voxel=.05, glad=3)
def huid(m, v0=0, f0=0):
    """Alles wat sinds (v0, f0) gemaakt is wordt de huid waar spiralen en lijnen op vallen."""
    m.boom = BVHTree.FromPolygons(m.v[v0:], [[i-v0 for i in f] for f in m.f[f0:]])
stand = lambda m: (len(m.v), len(m.f))
def streep(m, bot, P, uit, breed=.08, n=16, mat='mint', punt=True, extra=.05):
    """Geschilderde lijn: de punten vallen langs -uit op de huid."""
    n_ = V(uit).normalized(); H = []
    for p in (glad(P, n) if len(P) < n else P):
        h = m.boom.ray_cast(V(p)+n_*1.1, -n_, 2.2)[0]
        if h: H.append(h)
    if len(H) > 3: N = len(H); m.buis(mat, bot, H, [(max(.03, breed*min(1, .45+4*min(i, N-1-i)/N)) if punt else breed, .045) for i in range(N)], 8, op=tuple(n_), extra=extra)
def spiraal(m, bot, c, uit, r, slagen=1.6, breed=.08, begin=90, om=1, uitloop=None, mat='mint'):
    """Windspiraal op de huid rond c, van buiten naar binnen. uitloop: punten (u, w) vóór het begin, voor een zwierige staart."""
    n = V(uit).normalized(); w = V((0, 0, 1)); w = (w-n*w.dot(n)).normalized(); u = w.cross(n); N = int(18*slagen)+6; P = []
    for i in range(N): q = i/(N-1); a = math.radians(begin+om*360*slagen*q); P.append(V(c)+(u*c_(a)+w*s_(a))*r*(1-.9*q))
    if uitloop: P = glad([V(c)+u*a+w*b for a, b in uitloop]+[P[0]], 10)[:-1]+P
    streep(m, bot, P, uit, breed, 6, mat)
def kijkers(m, *a, **k):
    """ogen(), maar licht genoeg om bij dichte ogen als gewone vacht te lezen."""
    n = len(m.x); ogen(m, *a, **k); m.x[n:] = [1.0]*(len(m.x)-n)
def hoef(m, bot, x, y, r=.2, h=.24, mat='hoef'):
    """Gespleten hoef."""
    for i in (-1, 1): m.bol(mat, bot, (x+i*r*.5, y, h*.5), (r*.56, r*1.02, h*.62), n=14, extra=.05)
def hoornpad(C, d, r0, r1, a0, a1, uit, N=60, macht=1.0):
    """Punten van een ramshoorn: spiraal in het staande vlak langs d, die langzaam opzij (uit) wegdraait."""
    C, d, uit = V(C), V(d).normalized(), V(uit); L = []
    for i in range(N): q = i/(N-1); a = math.radians(a0+(a1-a0)*q); r = r0+(r1-r0)*q**macht; L.append(C+d*c_(a)*r+V((0, 0, 1))*s_(a)*r+uit*q)
    return L
def ramshoorn(m, bot, P, r0, r1, stap=6, mat='hoorn', donker='hoornd', n=16, macht=1.6):
    """Dikke hoorn langs P met ringen: elke 'stap' punten een groef."""
    N = len(P); R = [(r1+(r0-r1)*(1-(i/(N-1))**macht))*(1+.09*s_((i % stap)/stap*math.pi))*(1 if i < N-3 else (N-1-i)/3*.8+.1) for i in range(N)]
    M = [donker if i % stap == 0 and 0 < i < N-4 else mat for i in range(N-1) for _ in range(n)]+[mat]*2; m.buis(M, bot, P, R, n, extra=.04)

L = Viervoeter(borst=(-.55, 1.45), heup=(.7, 1.4), nek=(-.65, 1.85), kop=(-.8, 2.15), kruin=(-.8, 3.9), voor=[(.5, -.75, 1.25), (.5, -.62, .75), (.5, -.8, .28), (.5, -1.02, .1)], achter=[(.55, .8, 1.2), (.58, .6, .78), (.56, .9, .3), (.56, .68, .1)], buik=.62, stap=.6, til=.24, kin=.72,
               extra=keten('oor.L', [(.8, -.66, 2.95), (1.15, -.45, 2.48), (1.5, 0, 2.3), (1.76, .42, 2.7)], 'kop') | {'staart': ((0, 1.1, 1.75), (0, 1.7, 1.95), 'heup'), 'kuif': ((0, -.9, 3.0), (0, -1.0, 3.9), 'kop'), 'wolk': ((0, -.1, 2.9), (0, .2, 3.6), 'kop')})
BOT, VOETEN = L.BOT, L.VOETEN; NAVEER = veren(BOT, 'oor', 3.0, .32, 11, 1) | dict(staart=(3.4, .3, 11), kuif=(3.6, .3, 7), wolk=(3.0, .3, 6))

def bouw(m):
    rug = ['heup', 'borst']
    # poten eerst: ze steken onder de wol uit
    for x, z in kant:
        for B, G, y in ((['boven'+z, 'onder'+z, 'voorpoot'+z], ((.5, -.75, 1.1), (.5, -.72, .7), (.5, -.85, .2)), -.9), (['dij'+z, 'scheen'+z, 'achterpoot'+z], ((.55, .8, 1.1), (.57, .72, .7), (.56, .85, .2)), .8)):
            poot(m, 'vacht', B, [zij(x, p) for p in G], [.32, .27, .25], extra=lambda p: .1-.3*max(0, p.z-.55)); hoef(m, B[2], x*G[2][0], y, .26, .27)
    # lijf van wol
    s = stand(m); wol(m, [((0, -.05, 1.4), (.92, 1.2, .56))], knobbels((0, -.05, 1.42), (.82, 1.12, .42), 19, .5, 2), rug, .15, 1.25, .42); huid(m, *s)
    for x, z in kant:
        spiraal(m, rug, (x*1.1, .72, 1.42), (x, .28, .12), .5, 1.4, .1, 200, x); spiraal(m, rug, (x*.88, -.92, 1.34), (x, -1.0, .1), .38, 1.2, .095, 60, -x)
    # borstbef: krullen onder de kin
    wol(m, [((0, -1.0, 1.75), (.6, .4, .3))], [(V((x, y, z)), r) for x, y, z, r in ((0, -1.28, 1.5, .34), (.42, -1.18, 1.68, .32), (-.42, -1.18, 1.68, .32), (.75, -.85, 1.88, .28), (-.75, -.85, 1.88, .28), (0, -1.05, 1.95, .35))], ['borst', 'nek'], .12, 1.5, .3)
    # staart
    s = stand(m); wol(m, [((0, 1.55, 1.95), .4)], knobbels((0, 1.55, 1.95), (.3, .3, .3), 8, .32, 4), 'staart', .16, 1.6, .3); huid(m, *s); spiraal(m, 'staart', (0, 1.95, 2.0), (0, 1, .15), .28, 1.2, .07, 180); [spiraal(m, 'staart', (x*.45, 1.55, 2.05), (x, 0, .2), .28, .7, .07, 200, -1) for x in (1, -1)]
    # gezicht
    m.lijf([((0, -1.0, 2.65), (.88, .86, .72)), ((.42, -1.2, 2.38), (.46, .5, .38)), ((-.42, -1.2, 2.38), (.46, .5, .38)), ((0, -1.68, 2.36), (.4, .36, .28))], 'vacht', 'kop', lambda p: .2-.45*max(0, 2.3-p.z), voxel=.05, glad=8)
    kijkers(m, .5, 2.68, .27, .34, .4); m.ankers['snuit'] = m.voor(0, 2.54); m.bol('neus', 'kop', m.voor(0, 2.5, -.02), (.11, .08, .08), n=10); m.bol('mond', 'kop', m.voor(0, 2.2, -.03), (.19, .08, .13), n=12)
    # wolken op de kop
    kap = knobbels((0, -.28, 3.18), (.98, .92, .44), 15, .52, 3, lambda d: d.y < -.35 and d.z < .25 or d.z < -.75)+[(V((x*.8, .15, 2.72)), .44) for x in (1, -1)]+[(V((x*.34, .5, 2.55)), .42) for x in (1, -1)]
    s = stand(m); wol(m, [((0, -.2, 3.15), (.95, .9, .6))], kap, 'wolk', .16, 2.9, 1.0); huid(m, *s); spiraal(m, 'wolk', (0, .85, 3.2), (0, 1, .25), .4, 1.3, .095, 20, 1)
    s = stand(m); wol(m, [((-.04, -1.12, 3.45), (.52, .42, .46))], [(V((-.04, -1.12, 3.45)), .5), (V((.42, -1.1, 3.28)), .3), (V((-.48, -1.1, 3.25)), .28)], 'kuif', .18, 3.2, .8, .3); huid(m, *s); spiraal(m, 'kuif', (-.05, -1.5, 3.5), (0, -1, .28), .47, 1.4, .1, 250, 1)
    for x, z in kant:
        # knobbelhoorntjes en flaporen met een omgekrulde punt
        m.bol('hoorn', 'kop', (x*1.04, -.98, 3.2), (.23, .22, .25), n=14, extra=.08)
        P = [zij(x, p) for p in ((.76, -.68, 3.0), (1.06, -.55, 2.58), (1.34, -.2, 2.3), (1.62, .2, 2.36), (1.76, .42, 2.74))]; lok(m, 'oor', [f'oor{i}{z}' for i in (1, 2, 3)], P, .46, .42, .5, .5, (x*.6, -.45, .65), 16, 16, extra=[.16-.012*i for i in range(16)], punt=.09)
        lok(m, 'oorbin', [f'oor{i}{z}' for i in (1, 2, 3)], [p+V((-x*.02, -.13, -.1)) for p in P[1:4]], .2, .4, .5, .4, (x*.35, -.55, .75), 10, 10)
ANIM = dict(STANDAARD)
def houding(h, naam, k, n):
    L.beweeg(h, naam, k, n); f = k/n*math.tau; t = k/max(1, n-1); u = k/n; oor = lambda a, b=0: [(h.bij('oor1'+z, y=-x*a), h.bij('oor2'+z, y=-x*(b or a*.6))) for x, z in kant]; pof = lambda q: [h.maat(b, 1+q, 1+q, 1+q) for b in ('kuif', 'wolk')]
    if naam == 'rust': pof(.025*(1-c_(2*f))/2); h.bij('staart', z=12*s_(4*f)*(.4 < u < .75)); h.bij('oor1.L', y=-K(u, (.2, 0), (.27, 16), (.36, 0)))
    elif naam == 'loop': oor(7*s_(2*f-.6)+3); h.bij('staart', z=11*s_(f-.8), x=5*s_(2*f-1)); h.zweef *= 2.4; h.bij('kop', x=3*s_(2*f-.5)); pof(.025*s_(2*f-.9))   # lichte huppel: tussen twee afzetten is hij los
    elif naam == 'aanval': oor(K(t, (0, 0), (.25, -10), (.5, 42), (.7, 12), (1, 0))); pof(.1*K(t, (0, 0), (.24, 1), (.5, -.3), (.7, .8), (1, 0)))
    elif naam == 'geraakt': q = K(t, (0, .5), (.2, 1), (.7, .2), (1, 0)); oor(24*q); pof(.14*q); h.maat('borst', 1+.09*q, 1, 1+.07*q)                 # de wol schiet uit
    elif naam == 'winst': oor(24*s_(2*f+.4)+8); h.bij('staart', z=22*s_(4*f)); pof(.05*s_(2*f))
    elif naam == 'slaap': oor(-10, -6); pof(.045*(1-c_(f))/2); h.bij('staart', x=14)
