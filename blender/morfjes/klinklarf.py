"""Klinklarf, naar blender/creatures/klinklarf/klinklarf_ontwerp.png: ronde larve in gesmede platen met koperen randen en gloeiende oogjes. Een golf loopt van achter naar voren door zijn platen. Hier staan ook de vormen voor de hele metaallijn."""
from anatomie import *

# ================= vormen voor de metaallijn =================
def schaal(m, mat, rand, bot, punt, n=48, r=14, rim=.88, onder='diep', extra=0, lip=.85, naad=None):
    """Gewelfde plaat met koperen rand. punt(t, a): t 0 = top, 1 = rand; a = hoek (-pi/2 = voor). naad(p): waar extra koper loopt."""
    G = [[V(punt(i/r, j/n*math.tau)) for j in range(n)] for i in range(r+1)]; C = sum(G[-1], V())/n; q = lambda i, j: i*n+j % n; f, M = [], []
    for i in range(r):
        for j in range(n): f.append([q(i, j), q(i, j+1), q(i+1, j+1), q(i+1, j)]); p = (G[i][j]+G[i+1][(j+1) % n])/2; M.append(rand if (i+.5)/r > rim or naad and naad(p) else mat(p) if callable(mat) else mat)
    m.erbij([p for g in G for p in g], f, M, bot, extra); I = [G[-1], [C+(p-C)*lip+V((0, 0, .08)) for p in G[-1]], [C+(p-C)*.05+V((0, 0, .15)) for p in G[-1]]]; m.erbij([p for g in I for p in g], [[q(i, j), q(i+1, j), q(i+1, j+1), q(i, j+1)] for i in range(2) for j in range(n)], onder, bot, -.1)
def schild(m, mat, rand, bot, x, pad, breed, op, bol=.35, dik=.05, n=15, strook=1, extra=0, nagels=(), r=.07):
    """Langwerpige gebogen plaat langs pad (links gemeten) met koperen omtrek; breed: halve breedtes; op: buitenkant."""
    P = glad(pad, n); B = [q.x for q in glad([(b, 0, 0) for b in breed], n)]; C = [-1, -.8, -.45, 0, .45, .8, 1]; vs, f, M = [], [], []; k = len(C)
    for s in (1, -1):
        for i, p in enumerate(P):
            t = (P[min(n-1, i+1)]-P[max(0, i-1)]).normalized(); w = V(op); w = (w-t*w.dot(t)).normalized(); u = w.cross(t); b = max(.02, B[i])
            for c in C: vs.append(zij(x, p+u*c*b+w*(bol*b*(1-c*c)-bol*b*.5+s*dik*(1-.5*abs(c)))))
    g = lambda s, i, j: s*n*k+i*k+j
    for s in (0, 1):
        for i in range(n-1):
            for j in range(k-1): f.append([g(s, i, j), g(s, i, j+1), g(s, i+1, j+1), g(s, i+1, j)]); M.append(rand if j in (0, k-2) or i < strook or i > n-2-strook else mat)
    for i in range(n-1):
        for j in (0, k-1): f.append([g(0, i, j), g(0, i+1, j), g(1, i+1, j), g(1, i, j)]); M.append(rand)
    for i in (0, n-1):
        for j in range(k-1): f.append([g(0, i, j), g(1, i, j), g(1, i, j+1), g(0, i, j+1)]); M.append(rand)
    m.erbij(vs, f, M, bot, extra)
    for i, j in nagels: nagel(m, bot, vs[g(0, i, j)], r)      # (plek langs het pad, kolom 0..6)
def nagel(m, bot, p, r=.09): m.bol('koper', bot, p, r, n=10, extra=.12)
def hoorn(m, mat, bot, x, pad, breed, tanden=(), plat=.4, n=18, extra=0, y=0, binnen=None, tand=1):
    """Platte sikkel in het voorvlak. breed: halve breedtes langs het pad; tanden: (plek 0..1, lengte) aan de binnenkant."""
    P = glad(pad, n); B = [max(.015, q.x) for q in glad([(b, 0, 0) for b in breed], n)]; m.buis(mat, bot, [zij(x, p+V((0, y, 0))) for p in P], [(b, max(.015, b*plat)) for b in B], 10, op=(0, 1, 0), extra=extra); M = sum(P, V())/n
    if binnen: I = [p+(V((-(d := (P[min(n-1, i+1)]-P[max(0, i-1)]).normalized()).z, 0, d.x)))*(1 if V((-d.z, 0, d.x)).dot(M-p) > 0 else -1)*B[i]*.55 for i, p in enumerate(P)]; m.buis(binnen, bot, [zij(x, p+V((0, y, 0))) for p in I], [(b*.52, max(.012, b*plat*1.02)) for b in B], 10, op=(0, 1, 0), extra=extra)   # donkere snijkant
    for t, l in tanden:
        i = int(t*(n-1)); d = (P[min(n-1, i+1)]-P[i-1]).normalized(); u = V((-d.z, 0, d.x)); u = u if u.dot(M-P[i]) > 0 else -u; a = P[i]+u*B[i]*.8; m.buis(mat, bot, [zij(x, a), zij(x, a+u*l*.6+d*l*.25), zij(x, a+u*l+d*l*.75)], [(l*.45*tand, l*.2), (l*.28*tand, l*.14), (.015, .015)], 8, op=(0, 1, 0), extra=extra+.08)
def oogvorm(b, h, **p): return dict(OOGMAAT=(b, h), OOGPATROON=p)

ID, NAAM = 'klinklarf', 'Klinklarf'
FRAME = (84, 64); PXU = 12.2; VOET = 14; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 3.4, 4.4
KLEUR = dict(paars='270c3d 4a1868 6a2590 8a3fb0 a866c8', huid='0b0416 12062e 180f48 211b5a 32297a', staal='270c3d 6a557d 948ba8 bdb8c9 f4f1f8', staald='270c3d 5b3568 7e6f93 a79dbb d4cfd9', koper='2c0c1a 822728 ac4732 dc6b38 f4a14c', diep='040207 0b0416 12062e 180f48 211b5a', vacht='270c3d 431654 5b3568 6a557d 7e6f93') | oogkleuren('0b0416', 'f28a1e')
TOON = (.42, .72, .97); HUID = 'huid'; LIJN = DRAADKLEUR = '0b0416'; PLOOI = .26; ZACHT = (); DRAAD = (); DRADEN = []; NAAD = [('koper', ('huid', 'diep'))]; GEWICHT = dict(koper=1.35)
globals().update(oogset('rond', '0b0416', 'ffffff', '7a2410', 'ee7a14', 'ffc23a'))
globals().update(oogvorm(4, 5, open=['.BB.', 'BCCB', 'BCWB', 'BCCB', '.BB.'], half=['....', '....', 'BCCB', 'BCCB', '.BB.'], dicht=['....', '....', 'B..B', '.BB.', '....'], blij=['....', '.CC.', 'C..C', 'C..C', '....'], knijp=['C...', '.CC.', '..CC', '.CC.', 'C...']))
L = Kruiper(midden=(-.1, 1.2), kop=(-.55, 1.25), kruin=(-1.4, 1.7), poten=[((.5, -1.1, 1.05), (.78, -1.2, .6), (.68, -1.25, .12)), ((.65, -.3, 1.05), (.98, -.3, .6), (.9, -.3, .12)), ((.66, .5, 1.05), (1.04, .5, .6), (1.0, .5, .12)), ((.5, 1.1, 1.0), (.82, 1.2, .58), (.76, 1.27, .12))], rug=[(-.5, 1.3), (.25, 1.3), (.95, 1.15), (1.65, .95)], pas=.88, til=.24, aanval='ram', intrek=.22, golf=.1, extra={'staart1': ((0, 1.6, .95), (0, 2.0, .7), 'rug3')})
BOT, VOETEN = L.BOT, L.VOETEN; NAVEER = veren(BOT, 'staart', 4, .3, 18, 1)
HOOG = [(-1.9, 1.5), (-1.5, 2.35), (-.9, 2.68), (-.3, 2.72), (.3, 2.62), (.9, 2.28), (1.35, 1.85), (1.75, 1.3)]; WIJD = [(-1.9, .6), (-1.5, 1.15), (-.9, 1.42), (-.3, 1.46), (.3, 1.4), (.9, 1.2), (1.35, .92), (1.75, .5)]
def lees(T, y): return next((a+(b-a)*(y-p)/(q-p) for (p, a), (q, b) in zip(T, T[1:]) if y <= q), T[-1][1])
def boog(a, w, h):
    """Doorsnede van een plaat: een boog met rechte flanken."""
    s, c = s_(a), c_(a); return math.copysign(abs(s)**.72, s)*w, math.copysign(abs(c)**.86, c)*h
RAND = .115                                              # breedte van de koperen rand om een ringplaat
def gordel(m, bot, y0, y1, hoek, dik=.1, mat='staal', n=40, r=12, voor=False):
    """Ringplaat over de rug, van y0 tot y1, met koper langs de achterrand en onderaan (voor=True: ook langs de voorrand)."""
    H = math.radians(hoek); vs, f, M, ex = [], [], [], []
    for laag in (0, 1):
        for i in range(r+1):
            for j in range(n+1):
                e = RAND/(y1-y0); v = 0 if i == 0 else 1 if i == r else e+(1-2*e)*(i-1)/(r-2); a = -H+2*H*j/n; kort = .22*(abs(a)/H)**6; y = y0+(y1-y0)*(kort*.5+v*(1-kort)); z1 = lees(HOOG, y); w = lees(WIJD, y); d = 0 if laag else dik*(1+.25*(i > r-2)); X, Z = boog(a, w+d, (z1-.3)/2+d); vs.append(V((X, y, (z1+.3)/2+Z))); ex.append(-.02 if i > r-2 else -.1 if i == 0 and voor else -.5 if i < 2 and laag == 0 else -.1*(i < 4)-.34*(abs(a)/H)**2+(.55 if mat == 'staal' and .2 < abs(a) < .8 and 3 < i < 9 else 0))   # donker onder de vorige plaat en onderaan, met een glansvlek bovenop
    g = lambda l, i, j: l*(r+1)*(n+1)+i*(n+1)+j
    for i in range(r):
        for j in range(n): f.append([g(1, i, j), g(1, i, j+1), g(1, i+1, j+1), g(1, i+1, j)]); M.append('koper' if i > r-2 or voor and i < 1 or j < 1 or j > n-2 else 'paars' if i in (r-3, r-2) else mat)
    for i in range(r):
        for j in (0, n): f.append([g(0, i, j), g(1, i, j), g(1, i+1, j), g(0, i+1, j)]); M.append('koper')
    for j in range(n): f += [[g(0, 0, j), g(0, 0, j+1), g(1, 0, j+1), g(1, 0, j)], [g(0, r, j), g(1, r, j), g(1, r, j+1), g(0, r, j+1)]]; M += ['koper' if voor else mat, 'koper']
    m.erbij(vs, f, M, bot, ex)
    for a in (-62, 62): a = math.radians(a); y = y0+(y1-y0)*.55; w, z1 = lees(WIJD, y), lees(HOOG, y); X, Z = boog(a, w+dik, (z1-.3)/2+dik); nagel(m, bot, (X, y, (z1+.3)/2+Z), .1)
def bouw(m):
    R = L.R; m.lijf([((0, y, (lees(HOOG, y)+.3)/2), (lees(WIJD, y)*(.94-.12*(y > 1)), .5-.15*(y > 1), (lees(HOOG, y)-.3)/2*(.94-.12*(y > 1)))) for y in (-.45, .1, .6, 1.0, 1.25)], 'huid', lambda p: R[0] if p.y < .1 else R[1] if p.y < .8 else R[2], voxel=.08)
    # kop: gladde helm met een gewelfde rand boven elk oog
    def rand(x): x = abs(x); return 1.98-.62*((x-.5)/.5)**2*(1 if x > .5 else .55)
    def helm(p): return 'huid' if p.y < -1.0 and p.z < rand(p.x) and abs(p.x) < 1.1 or p.z < .55 else 'staal'
    m.lijf([((0, -.78, 1.46), (1.42, 1.12, 1.1)), ((0, -1.1, 1.1), (1.1, .8, .75))], helm, 'kop', lambda p: (.55 if (p-V((0, -1.0, 2.5))).length < .46 else .02-.3*max(0, 1.7-p.z)) if helm(p) == 'staal' else 0, voxel=.06)
    ogen(m, .5, 1.45, .2, .27, draai=.45, uit=0); m.bol('vacht', 'kop', m.voor(0, 1.12), (.12, .05, .035), n=8)
    for x, z in kant:
        pr = [m.voor(x*q, rand(q)+.05, .02) for q in (.0, .25, .5, .75, .95)]; m.buis('staald', 'kop', pr, [.07]*5, 8, extra=.12)
        for p in ((.95, -1.4, 2.02), (1.33, -.95, 1.35)): nagel(m, 'kop', zij(x, p), .1)
        m.bol('staald', 'kop', (x*.98, -1.32, .78), (.2, .2, .2), n=10); nagel(m, 'kop', (x*1.0, -1.5, .78), .07)
    nagel(m, 'kop', (0, -1.4, 2.24), .11); nagel(m, 'kop', (0, -.9, 2.57), .09)
    gordel(m, R[0], -.46, .56, 134, .1, voor=True); gordel(m, R[1], .46, 1.14, 134, .04); m.bol('staal', R[2], (0, 1.12, 1.22), (1.04, .7, .84), n=30, extra=lambda p: .55 if (p-V((0, 1.5, 1.92))).length < .36 else .02-.35*max(0, 1.45-p.z))
    for p in ((0, 1.56, 1.88), (.62, 1.62, 1.3), (-.62, 1.62, 1.3)): nagel(m, R[2], p, .09)
    for y, b, d in ((.1, R[0], .1), (.8, R[1], .04)): nagel(m, b, (0, y, lees(HOOG, y)+d-.05), .09)
    m.buis('koper', 'staart1', [(0, 1.55, 1.02), (0, 1.8, .92), (0, 1.98, .74), (0, 2.06, .56), (0, 2.08, .48)], [.16, .21, .2, .13, .04], 12, extra=[0, .05, .1, 0, -.1])
    for x, z in kant:
        for i, g in enumerate(L.poten_, 1): m.buis('koper', [f'dij{i}{z}', f'scheen{i}{z}', f'voet{i}{z}'], [zij(x, p) for p in (g[0], g[1], (g[2].x, g[2].y-.02, .28), (g[2].x, g[2].y-.05, .1), (g[2].x, g[2].y-.05, .0))], [.17, .18, .22, .21, .12], 12, extra=[-.2, .05, .1, 0, -.1])
ANIM = dict(STANDAARD)
def houding(h, naam, k, n):
    L.beweeg(h, naam, k, n); f = k/n*math.tau; t = k/max(1, n-1); u = k/n; R = L.R
    if naam == 'rust': h.bij('staart1', z=16*s_(2*f)); [h.maat(b, 1+.018*s_(2*f-i), 1, 1+.018*s_(2*f-i)) for i, b in enumerate(R)]
    elif naam == 'loop': h.bij('staart1', z=20*s_(f)); [h.schuif(b, y=.11*c_(f+i*2.1), z=.06*s_(f+i*2.1)) for i, b in enumerate(R)]; h.bij('kop', x=-3*s_(f))                    # de platen schuiven een voor een in en uit elkaar
    elif naam == 'aanval': g = K(t, (0, 0), (.28, 1), (.55, -.6), (.8, 0)); [h.schuif(b, y=-.09*g) for b in R]; h.bij('staart1', x=30*g)
    elif naam == 'geraakt': g = K(t, (0, .5), (.25, 1), (.6, .8), (1, 0)); [h.schuif(b, y=-.1*g) for b in R[1:]]; h.schuif('kop', y=.3*g, z=-.12*g); h.bij('staart1', y=20*s_(6*f)*(1-t))   # kruipt in elkaar, de platen klikken dicht
    elif naam == 'winst': h.bij('staart1', z=30*s_(4*f)); h.bij('kop', z=7*s_(2*f)); [h.schuif(b, z=.05*s_(4*f+i*2)) for i, b in enumerate(R)]
    elif naam == 'slaap': b = (1-c_(f))/2; [h.schuif(q, y=-.12) for q in R[1:]]; h.schuif('kop', y=.2, z=.02); h.bij('kop', x=-9); h.maat(R[0], 1+.02*b, 1, 1+.03*b)
