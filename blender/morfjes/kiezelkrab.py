"""Kiezelkrab, naar blender/creatures/kiezelkrab/kiezelkrab_ontwerp.png: vrolijk heremietkrabje onder een grote kiezel. Hier staan ook de vormen voor de hele aardelijn: keien, koepel, schaar, krabpoot en amberkristal."""
from anatomie import *

# ================= vormen voor de aardelijn =================
def _h(a, b, c, k): q = s_(a*127.1+b*311.7+c*74.7+k*53.3)*43758.5453; return q-math.floor(q)
def cel(p, schaal, zaad=0):
    """Keienpatroon: (afstand tot de voeg, willekeurig getal van deze kei)."""
    x, y, z = (q*schaal for q in p); X, Y, Z = math.floor(x), math.floor(y), math.floor(z); a = b = 9.; w = 0
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for k in (-1, 0, 1):
                A, B, C = X+i, Y+j, Z+k; d = (A+_h(A, B, C, zaad)-x)**2+(B+_h(A, B, C, zaad+1)-y)**2+(C+_h(A, B, C, zaad+2)-z)**2
                if d < a: a, b, w = d, a, _h(A, B, C, zaad+3)
                elif d < b: b = d
    return b**.5-a**.5, w
def keien(schaal, zaad=0, voeg=.13, sterk=.34, basis=0):
    """extra-functie: elke kei een eigen toon, met een donkere voeg."""
    def f(p): e, w = cel(p, schaal, zaad); return basis+sterk*(w-.45)-(.4 if e < voeg else 0)
    return f
def koepel(m, mat, bot, punt, n=120, r=40, extra=0, onder='diep', lip=.82):
    """Schaal over het lijf. punt(t, a): t 0 = top, 1 = rand; a = hoek (0 = links, -pi/2 = voor)."""
    G = [[V(punt(i/r, j/n*math.tau)) for j in range(n)] for i in range(r+1)]; R = G[-1]; C = sum(R, V())/n; q = lambda i, j: i*n+j % n
    m.erbij([p for g in G for p in g], [[q(i, j), q(i, j+1), q(i+1, j+1), q(i+1, j)] for i in range(r) for j in range(n)], mat, bot, extra)
    I = [R, [C+(p-C)*lip+V((0, 0, .1)) for p in R], [C+(p-C)*.05+V((0, 0, .25)) for p in R]]; m.erbij([p for g in I for p in g], [[q(i, j), q(i+1, j), q(i+1, j+1), q(i, j+1)] for i in range(2) for j in range(n)], onder, bot, -.1)
def duimbot(P, T, r):
    P, T = V(P), V(T); d = T-P; i = V((-.72, 0, .7)); i = (i-d*(i.dot(d)/d.length_squared)).normalized(); return (tuple(P+d*.25+i*r*.3), tuple(P+d*.95+i*r*.6), 'schaar.L')
def schaar(m, mat, top, x, z, P, T, r, extra=0, plat=.8, duim=1, n=16):
    """Schaar van pols P naar punt T (links gemeten); de duim zit aan de binnenkant op een eigen bot."""
    P, T = V(P), V(T); d = T-P; i = V((-.72, 0, .7)); i = (i-d*(i.dot(d)/d.length_squared)).normalized(); w = d.cross(i).normalized(); Z = lambda p: zij(x, p); op = zij(x, w); N = 13
    A = glad([P, P+d*.24-i*r*.32, P+d*.55-i*r*.42, P+d*.82-i*r*.22, T+i*r*.22], N); R = [.42, .72, .94, 1.02, 1.03, .98, .88, .74, .6, .47, .34, .2, .05]
    m.buis([mat]*(8*n)+[top]*(4*n)+[mat, top], 'schaar'+z, [Z(p) for p in A], [(r*q, r*q*plat) for q in R], n, op=op, extra=[e-.16 if k < 1 else e+.05 for k, e in enumerate([extra]*N)])
    B = glad([P+d*.3+i*r*.42, P+d*.52+i*r*.86*duim, P+d*.76+i*r*.95*duim, P+d*.99+i*r*.5*duim], 9); R = [.3, .4, .42, .38, .33, .27, .2, .12, .03]; m.buis([mat]*(5*n)+[top]*(3*n)+[mat, top], 'duim'+z, [Z(p) for p in B], [(r*q*1.05, r*q*plat) for q in R], n, op=op, extra=extra+.06)
def knipas(P, T): d = (V(T)-V(P)).normalized(); i = V((-.72, 0, .7)); return d.cross(i-d*i.dot(d)).normalized()
def knip(h, g, w, z=None): q = w*g; (h.paar if z is None else h.draai)('duim'+(z or ''), *q)      # g positief = open, w = knipas(P, T)
def krabpoot(m, mat, top, i, x, z, G, r, ringen=2, extra=0):
    """Geringde poot die uitloopt in een punt; G: heup, knie, voet links."""
    N = 15; P = [zij(x, p) for p in glad([*G[:2], V(G[1]).lerp(V(G[2]), .55)+V((.06, 0, .06)), (G[2][0], G[2][1], .0)], N)]; ring = [int(N*(k+1)/(ringen+1.6)) for k in range(ringen+1)]
    R = [r*(1-.12*q/(N-1)) if q < N*.55 else r*max(.1, 1-((q-N*.5)/(N*.52))**1.5) for q in range(N)]; R = [q*(1.16 if k in ring else .9 if k-1 in ring else 1) for k, q in enumerate(R)]; E = [extra+(.12 if k in ring else -.32 if k-1 in ring else 0) for k in range(N)]
    m.buis([mat]*(10*9)+[top]*(10*(N-10))+[mat, top], [f'dij{i}{z}', f'scheen{i}{z}', f'voet{i}{z}'], P, R, 10, op=(0, 1, 0), extra=E)
def kristal(m, bot, a, b, r, mats=('amber', 'amberl', 'amberd')):
    """Zeskantig amber met lichte en donkere vlakken."""
    a, b = V(a), V(b); R = [r*.8, r, r*.95, .015]; P = [a, a.lerp(b, .3), a.lerp(b, .66), b]; v = [mats[q] for q in (0, 2, 0, 1, 1, 0)]; m.buis(v*3+[mats[0]]*2, bot, P, R, 6, op=(0, 1, .2), extra=-.16)

def kiezels(M, straal, aantal=46, zaad=1, r=(.2, .4)):
    """Ronde kiezels, verspreid over een koepel om M: geeft f(p) -> (0 in het hart .. 1 op de rand .. >1 ernaast, eigen toon van deze kiezel)."""
    L = []
    for i in range(aantal):
        z = 1-1.25*(i+.5)/aantal; a = i*2.39996+zaad+.5*_h(i, zaad, 1, 2); q = (1-z*z)**.5; w = _h(i, zaad, 3, 4); d = V((c_(a)*q, s_(a)*q, z)).normalized(); u = d.cross(V((0, 0, 1))+V((.01, 0, 0))).normalized(); L.append((d, u, d.cross(u), r[0]+(r[1]-r[0])*_h(i, zaad, 5, 6), w))
    def f(p):
        d = (V(p)-V(M)).normalized(); b, w = 9., 0
        for D, u, v, g, t in L:
            if d.dot(D) > .4:
                e = ((d.dot(u)/g*.82)**2+(d.dot(v)/g*1.2)**2)**.5
                if e < b: b, w = e, t
        return b, w
    return f

ID, NAAM = 'kiezelkrab', 'Kiezelkrab'
FRAME = (84, 76); PXU = 11.5; VOET = 16; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 4.2, 4.4
KLEUR = dict(huid='200617 6f202b a33130 c13f31 e45835', schaar='200617 854146 c13f31 e45835 f79154', wit='320c1e a85f55 d5916f f1b582 fccc96', steen='200617 944c4b b06858 d5916f e1a076', steenl='200617 b06858 d5916f f1b582 fccc96', diep='14030f 200617 320c1e 4c1729 6f202b', mond='200617 200617 200617 320c1e 320c1e') | oogkleuren('14030f', 'f6a20b')
TOON = (.42, .72, .97); HUID = 'huid'; LIJN = DRAADKLEUR = '200617'; PLOOI = .28; ZACHT = ('wit',); DRAAD = (); DRADEN = []; NAAD = [('steen', ('huid', 'wit', 'schaar')), ('steenl', ('huid', 'wit')), ('schaar', ('huid', 'wit'))]; GEWICHT = dict(wit=1.1)
globals().update(oogset('rond', '14030f', 'ffffff', '14030f', 'f6a20b', 'fbc94a'))
LOOPDRAAI = 55                                            # krabben lopen schuin
OOGMAAT = (7, 7); OOGPATROON = dict(open=['..NNN..', '.NBBBN.', 'NBWDDBN', 'NBDDDBN', 'NBDDDBN', '.NBBBN.', '..NNN..'], half=['.......', '.......', 'NNNNNNN', 'NBDDDBN', 'NBDDDBN', '.NBBBN.', '..NNN..'], dicht=['.......', '.......', '.......', 'N.....N', 'NN...NN', '.NNNNN.', '.......'], blij=['.......', '.......', '.NNNNN.', 'NN...NN', 'N.....N', '.......', '.......'], knijp=['.......', 'NN.....', '..NNN..', '....NNN', '..NNN..', 'NN.....', '.......'])
SNUIT = dict(delen=('mond',), onder='wit', breed=5, kleur=dict(H='a85f55', N='4c1729', R='a83a48', P='ee6f78')); SNUITPATROON = dict(open=['N...N', '.NNN.'], groot=['NNNNN', 'NRPRN', '.NNN.'], dicht=['.....', '.NNN.'])
P, T, SR = (.98, -1.2, 1.02), (.52, -1.95, .12), .43
L = Kruiper(midden=(.2, 1.0), kop=(-.6, 1.15), kruin=(-1.1, 1.9), poten=[((.75, -.35, .95), (1.4, -.4, 1.05), (1.5, -.5, .1)), ((.85, .3, .9), (1.65, .4, 1.0), (1.95, .55, .1)), ((.75, .95, .85), (1.4, 1.3, .95), (1.62, 1.6, .1))], schaar=[(.75, -.6, .95), (1.02, -.95, 1.05), P, T], aanval='schaar', pas=1.3, til=.34, zij=55, intrek=.35, slaapschaar=20, extra={'schelp': ((0, .2, 1.6), (0, .2, 2.6), 'lijf'), 'duim.L': duimbot(P, T, SR)})
KN = knipas(P, T); BOT, VOETEN = L.BOT, L.VOETEN; NAVEER = {}
def bouw(m):
    m.lijf([((0, .2, 1.0), (1.1, 1.2, .55)), ((0, 1.25, .75), (.6, .5, .42))], lambda p: 'schaar' if p.y > .9 and (p.z*4.2) % 1 < .5 else 'huid', 'lijf', voxel=.08)
    m.buis('schaar', 'lijf', [(0, 1.3, 1.0), (0, 1.62, .7), (0, 1.55, .22)], [.4, .3, .04], 10, extra=[.1, -.05, -.1])
    M = (0, .2, 1.3); G = kiezels(M, 1.7, 40, 1, (.12, .235))
    def punt(t, a):
        um = math.radians(74); u = t*um; g = s_(u)/s_(um); h = (c_(u)-c_(um))/(1-c_(um)); c, s = c_(a), s_(a); zr = 1.3-.6*s if s > 0 else 1.3+.86*(-s)**2.2   # loopt naar onderen breed uit, met een boog boven het gezicht
        q = V((1.98*c*g, .28+.22*h+(1.74 if s > 0 else 1.78)*s*g, zr+(3.12-zr)*h**.92)); e, w = G(q); q += (q-V(M)).normalized()*.09*max(0, 1-e**3); return q-V((0, 0, .06*(t > .97)))
    def toon(p): e, w = G(p); return -.2+.13*(p.z-2.2)+((.06+.2*w-.06*e) if e < 1 else -.22 if e < 1.22 else .16*(cel(p, 1.7, 3)[1]-.5))
    koepel(m, lambda p: 'steenl' if (q := G(p))[0] < 1 and q[1] > .15 else 'steen', 'schelp', punt, extra=toon)
    for x, y, z, r in ((1.12, -.5, 2.2, .2), (-1.05, -.1, 2.32, .24), (1.5, .5, 1.85, .24), (.5, 1.5, 1.85, .24)): m.bol('steenl', 'schelp', (x, y, z), r, n=10, extra=.05)
    m.lijf([((0, -.92, 1.32), (1.12, .78, .72)), ((0, -1.3, 1.1), (.72, .42, .36))], lambda p: 'wit' if p.y < -1.1 and p.z < 1.3+.1*min(1, abs(p.x)*2)-.25*max(0, abs(p.x)-.6) and abs(p.x) < .9 else 'huid', 'kop', voxel=.06)
    ogen(m, .52, 1.6, .34, .35, draai=.6, uit=0); m.ankers['snuit'] = m.voor(0, 1.3); m.bol('mond', 'kop', m.voor(0, 1.2), (.12, .03, .03), n=8)
    for x, z in kant:
        for i, g in enumerate(L.poten_, 1): krabpoot(m, 'schaar', 'schaar', i, x, z, g, .22, 1, -.06)
        m.buis('schaar', ['boven'+z, 'onder'+z], [zij(x, p) for p in ((.7, -.5, .95), (.95, -.85, 1.05), (1.0, -1.15, 1.05))], [.2, .24, .24], 10, extra=[-.2, -.05, -.2]); schaar(m, 'schaar', 'schaar', x, z, P, T, SR, .06)
ANIM = dict(STANDAARD)
def houding(h, naam, k, n):
    L.beweeg(h, naam, k, n); f = k/n*math.tau; t = k/max(1, n-1); u = k/n; a = (1-c_(2*f))/2
    if naam == 'rust': h.bij('schelp', y=1.6*s_(f)); h.schuif('schelp', z=.035*a); knip(h, 16*max(0, s_(3*f)) if .55 < u < .95 else 0, KN)
    elif naam == 'loop': h.bij('schelp', y=-4*s_(f-.6), x=2.5*s_(2*f)); h.schuif('schelp', z=.04*s_(2*f+.8)); knip(h, 6+6*s_(2*f), KN)      # de zware kiezel schommelt mee
    elif naam == 'aanval': knip(h, K(t, (0, 0), (.3, 34), (.5, 38), (.62, -6), (.8, 0)), KN); h.bij('schelp', x=K(t, (0, 0), (.25, 7), (.6, -8), (.75, 4), (1, 0)))
    elif naam == 'geraakt': g = K(t, (0, .4), (.25, 1), (.6, .8), (1, 0)); h.schuif('schelp', z=-.42*g, y=-.1*g); h.bij('schelp', x=7*g, y=K(t, (0, 0), (.3, 7), (.55, -5), (1, 0))); h.schuif('kop', y=.62*g, z=-.12*g)   # schiet in zijn schelp
    elif naam == 'winst': h.bij('schelp', y=6*s_(2*f), x=-3); L.scharen(h, x=-46, z=-42, onder=14); knip(h, 14+20*s_(6*f), KN); h.bij('boven.L', x=-16*s_(2*f)); h.bij('boven.R', x=16*s_(2*f))   # zwaait met allebei de scharen
    elif naam == 'slaap': b = (1-c_(f))/2; h.schuif('schelp', z=-.4+.05*b, y=-.12); h.bij('schelp', x=8, y=1.2*s_(f)); h.schuif('kop', y=.85, z=-.15)
