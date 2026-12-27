"""Sporenkoning (sporenkoning), naar blender/creatures/sporenkoning/sporenkoning_ontwerp.png: een zware pad met een reuzenpaddenstoel, kleine paddenstoelen en gifblazen op zijn rug.
De hoed deint na, de blazen zwellen en om hem heen zweven sporen (losse bollen, dus LOS)."""
from gifvisje import *
from anatomie import CAMERA
ID, NAAM = 'sporenkoning', 'Sporenkoning'
FRAME = (152, 152); PXU = 19.6; VOET = 24; HOOGTE, BREEDTE = 5.2, 5.6; LOS = 480
KLEUR = GIF | dict(paars='07020c 2b0c38 4c0f5c 5e156f 7a2a8c', paarsb='07020c 2b0c38 4c0f5c 5e156f 7a2a8c', roze='07020c 8e0b66 c70e76 fc1c7f fd3f94', buik='3a0c1e a46f71 d2998a fdd8a0 ffe6bd', lamel='07020c 07020c 1b2408 3c491a 63850b', hoed='07020c 7a0a5a ac0b6f dc1278 f4207f', blaas='1b2a0a 63850b a3c307 ddf20c f8ff9a', spoor='3c6a14 88a00b c4dc10 ddf20c f8ff9a', neus='07020c 07020c 1b0e21 2b0c38 5e156f', glim='a3c307 f8ff9a ffffff ffffff ffffff') | oogkleuren('07020c', 'ddf20c')
LIJN = DRAADKLEUR = '07020c'; PLOOI = .3; NAAD = [('geel', ('paars', 'paarsb', 'roze')), ('paarsb', ('paars', 'buik')), ('blaas', ('paars', 'roze', 'paarsb'))]; GEWICHT = dict(roze=1.15, geel=1.25, neus=1.5, glim=1.6, spoor=1.3)
globals().update(oogset('streng', '07020c', 'f8ff9a', '07020c', 'a3c307', 'ddf20c')); SNUIT = dict()
OOGMAAT = (9, 7); OOGPATROON = dict(open=['NNN......', 'NCCNNN...', 'NCCCCNNN.', 'NCCCNNCNN', '.NCCNNCBN', '..NCCCBN.', '...NNNN..'], half=['.........', '.........', 'NNNNN....', 'NCCCNNNN.', '.NCCNNCNN', '..NCCCBN.', '...NNNN..'],
    dicht=['.........', '.........', '.........', 'N.......N', 'NN.....NN', '.NNNNNNN.', '.........'], blij=['.........', '.NNNNNNN.', 'NN.....NN', 'N.......N', '.........', '.........', '.........'], knijp=['NN.......', '.NNN.....', '...NNN...', '.....NNN.', '...NNN...', '.NNN.....', 'NN.......'])
DRAAIMEE = dict(hoed=CAMERA, zwerm=CAMERA)
SY = .25                                                  # hier staat de steel
SPOOR = [((1.5, SY, 3.95), .17), ((-1.55, SY, 3.9), .17), ((1.0, SY, 4.5), .1), ((-.95, SY, 4.5), .09), ((2.1, SY, 3.45), .08), ((-2.1, SY, 3.4), .08), ((2.25, SY, 2.6), .16), ((-2.2, SY, 2.55), .16)]
ZWAM = [((.95, -.35, 1.7), (1.35, -.5, 2.42), .4), ((.85, .85, 1.7), (1.2, 1.1, 2.4), .42), ((1.35, .5, 1.5), (1.9, .6, 1.95), .3), ((.45, 1.6, 1.3), (.6, 2.05, 1.75), .28)]
L = Viervoeter(borst=(-.5, 1.3), heup=(.95, 1.1), nek=(-.7, 1.5), kop=(-1.1, 1.65), kruin=(-1.6, 2.6), voor=[(1.15, -.75, 1.35), (1.62, -.5, .85), (1.5, -1.1, .28), (1.5, -1.65, .12)], achter=[(1.15, 1.05, 1.1), (1.75, .5, 1.15), (1.65, 1.05, .28), (1.65, .5, .12)], buik=.2, gang='hop', zwaar=.85, aanval='stamp', winst='brul', kin=1.35,
               extra={'zwerm': ((0, SY, 0), (0, SY, .5), 'wortel'), 'steel': ((0, SY, 1.6), (0, SY, 2.6), 'lijf'), 'hoed': ((0, SY, 2.6), (0, SY, 4.3), 'steel'), 'keel': ((0, -1.3, 1.1), (0, -2.0, 1.1), 'borst'), 'blaas.L': ((1.25, .1, 2.0), (1.6, .15, 1.5), 'lijf'), 'staart': ((0, 1.6, .5), (0, 2.4, .15), 'heup')}
               | {f'zwam{"ABCD"[i]}.L': (a, b, 'lijf') for i, (a, b, r) in enumerate(ZWAM)} | {f'spoor{"ABCDEFGH"[i]}': (p, (p[0], p[1], p[2]+.2), 'zwerm') for i, (p, r) in enumerate(SPOOR)})
BOT, VOETEN = L.BOT, L.VOETEN; NAVEER = dict(steel=(2.4, .35, 6), hoed=(2.0, .3, 9)) | {f'zwam{q}.{z}': (3+.3*i, .3, 14) for i, q in enumerate('ABCD') for z in 'LR'}

def spat(m, bot, C, L, mat='roze'):
    """Ronde vlekken op de laatst gemaakte huid: vanuit punt C in richting d; b, h: breedte en hoogte."""
    for d, b, h in L:
        p, n, *_ = m.boom.ray_cast(V(C)+V(d).normalized()*4, -V(d).normalized())
        if p: vlek(m, mat, bot, [(p, n, b, h)], .16, .06)
HOED = [(.4, 1.45, 0), (.36, 1.9, 0), (.5, 2.2, 0), (.95, 2.5, .3), (1.5, 2.74, .75), (1.88, 2.86, 1), (1.99, 2.86, 1), (2.06, 3.0, 1), (1.98, 3.2, .95), (1.72, 3.48, .8), (1.34, 3.82, .5), (.94, 4.16, .3), (.58, 4.42, .12), (.28, 4.56, 0), (0, 4.6, 0)]
# de hoed draait met de kijkrichting mee en welft aan de kant van de camera omhoog: zo zie je in elke richting de lichtende lamellen
boog = lambda a: .74*max(0, -s_(a))**1.5-.34*abs(c_(a))**2+.06*s_(5*a+.6)
def hoed(m):
    N = 72; vs, f, M, ex = [], [], [], []; C = V((0, SY, 0)); punt = lambda a, r, z, g: C+V((c_(a)*r, s_(a)*r*.97, z+boog(a)*g))
    for j, (r, z, g) in enumerate(HOED):
        for i in range(N): vs.append(punt(i/N*math.tau, r, z, g)); ex.append(.1 if j < 5 else -.14 if j < 7 else -.03)
    for j in range(len(HOED)-1):
        for i in range(N):
            f.append([j*N+i, j*N+(i+1) % N, (j+1)*N+(i+1) % N, (j+1)*N+i])
            M.append('paars' if j == 0 else ('geel' if i % 4 < 3 else 'lamel') if j < 3 else ('geel' if i % 4 in (0, 1) else 'lamel') if j == 3 else ('geel' if i % 4 == 0 else 'lamel') if j == 4 else 'hoed')
    m.erbij(vs, f, M, lambda p: {'hoed': max(0, min(1, (p.z-1.9)/.5)), 'steel': 1-max(0, min(1, (p.z-1.9)/.5))}, ex)
    def huid(a, r):                                       # punt en richting op de bovenkant
        for (r1, z1, g1), (r0, z0, g0) in zip(HOED[8:], HOED[7:]):
            if r1 <= r <= r0: q = (r-r1)/(r0-r1); return punt(a, r, z1+(z0-z1)*q, g1+(g0-g1)*q)
    for a, r, b, h in ((-90, .5, .36, .28), (-90, 1.35, .2, .16), (-128, 1.42, .4, .33), (-55, 1.5, .4, .32), (-90, 1.88, .15, .1), (-158, 1.5, .2, .18), (-22, 1.45, .19, .17), (-150, 1.86, .3, .24), (-28, 1.87, .3, .22), (-108, 1.86, .14, .1), (-70, 1.87, .13, .09), (-125, .85, .15, .12), (-50, .9, .16, .13), (0, 1.8, .3, .25), (180, 1.8, .3, .25), (30, 1.3, .35, .3), (90, 1.4, .4, .3), (150, 1.3, .35, .3)):
        a = math.radians(a); e = .03; p = huid(a, r); n = (huid(a+e, r)-huid(a-e, r)).cross(huid(a, max(.02, r-e))-huid(a, min(2.04, r+e))); vlek(m, 'geel', 'hoed', [(p, n if n.z > 0 else -n, b, h)], .16, .02)
def bouw(m):
    rug = ['heup', 'borst']; E = lambda p: .03+.05*ruis(p, 3)-.14*max(0, .7-p.z)
    m.lijf([((0, .75, 1.0), (1.4, 1.25, .98)), ((0, -.3, 1.25), (1.35, 1.05, .98)), ((0, .3, 1.55), (1.05, .95, .75)), ((0, 1.5, .55), (.8, .75, .5))], 'paars', rug, E)
    spat(m, rug, (0, .6, 1.0), [((0, .55, 1), .3, .22), ((0, 1, .38), .34, .25), ((0, 1, -.12), .28, .17)]+[(zij(x, d), b, h) for x in (1, -1) for d, b, h in (((.55, 1, .75), .2, .17), ((.62, 1, .2), .2, .19), ((.42, 1, .02), .1, .1), ((.75, 1, -.2), .13, .11), ((1, .45, .75), .17, .15), ((1, .15, .35), .15, .14), ((.5, .3, 1), .14, .14), ((1, -.55, .9), .17, .17))])
    lok(m, 'paars', ['staart', 'heup'], [(0, 1.5, .6), (0, 1.9, .42), (0, 2.25, .24)], .42, .7, .2, .9); vlek(m, 'roze', 'staart', [((x*.2, 1.95, .62), (x*.5, .3, 1), .13, .12) for x in (1, -1)], .2)
    # keel en buik: grote crème zak
    m.lijf([((0, -1.4, 1.02), (1.16, .86, .96)), ((0, -1.32, 1.5), (1.14, .8, .6))], 'buik', lambda p: {'keel': .75, 'borst': .25}, lambda p: .05-.12*max(0, .6-p.z), voxel=.06); spat(m, 'keel', (0, -1.4, 1.1), [(zij(x, d), b, h) for x in (1, -1) for d, b, h in (((.72, -1, -.02), .17, .17), ((.38, -1, -.12), .08, .08), ((.52, -1, -.42), .1, .1), ((1, -.55, -.35), .13, .12))])
    # kop: plat en breed, met een lange norse mond
    mond = lambda x: 2.1-.42*min(1.4, abs(x))**2
    def hoofd(p): return 'buik' if p.z < mond(p.x) and p.y < -1.0 else 'paars'
    m.lijf([((0, -1.45, 2.05), (1.3, .95, .52)), ((0, -1.85, 1.98), (.98, .78, .4)), ((.62, -1.55, 2.38), (.42, .48, .34)), ((-.62, -1.55, 2.38), (.42, .48, .34)), ((0, -1.6, 1.72), (1.12, .84, .28))], hoofd, 'kop', lambda p: .05, voxel=.05, glad=6)
    for x in (1, -1): m.bol('neus', 'kop', m.voor(x*.14, 2.2), (.05, .05, .04), n=8)
    ogen(m, .6, 2.32, .33, .24, .4, uit=.0, scheef=14); m.buis('neus', 'kop', [m.voor(x*.1, mond(x*.1)+.02, -.0) for x in range(-10, 11)], [.03]+[.05]*19+[.03], 6)
    spat(m, 'kop', (0, -1.4, 2.1), [((0, -.75, 1), .2, .16)]+[(zij(x, d), b, h) for x in (1, -1) for d, b, h in (((1, -.45, .05), .17, .14), ((1, .1, .3), .16, .14), ((.35, .2, 1), .2, .17), ((.9, -.75, -.02), .09, .08))])
    for x, z in kant:
        Z = lambda *q: [zij(x, p) for p in q]; m.buis('roze', 'kop', glad(Z((.2, -2.26, 2.42), (.6, -2.08, 2.66), (1.0, -1.7, 2.78)), 7), [.05, .09, .11, .12, .11, .09, .04], 9, extra=.04)
        # poten met spieren, stippen en gele tenen
        va, ac = ['boven'+z, 'onder'+z, 'voorpoot'+z], ['dij'+z, 'scheen'+z, 'achterpoot'+z]
        m.lijf([(zij(x, (1.32, -.8, 1.12)), (.56, .62, .58)), (zij(x, (1.48, -.95, .72)), (.46, .52, .46)), (zij(x, (1.5, -1.1, .38)), (.36, .42, .3))], 'paarsb', va, E, voxel=.06, glad=6); spat(m, va[:2], zij(x, (1.4, -.8, .95)), [(zij(x, d), b, h) for d, b, h in (((.45, -1, .75), .2, .17), ((1, -.4, .3), .24, .2), ((.3, -1, -.1), .1, .1), ((1, .75, .2), .13, .12), ((1, -.9, -.5), .1, .09))]); voet(m, 'paarsb', va[2], (x*1.5, -1.3), (.5, .42, .2), 0)
        m.lijf([(zij(x, (1.35, .95, .92)), (.58, .72, .66)), (zij(x, (1.6, .5, .75)), (.38, .5, .48))], 'paarsb', ac[0], E, voxel=.06, glad=6); spat(m, ac[0], zij(x, (1.4, .85, .9)), [(zij(x, d), b, h) for d, b, h in (((1, -.1, .35), .32, .27), ((1, 1.1, .5), .14, .12), ((.35, .1, 1), .17, .17), ((1, -1.1, .1), .11, .1), ((.6, 1, -.2), .22, .18), ((1, .3, -.55), .11, .09))]); poot(m, 'paarsb', ac[1:], Z((1.65, .7, .6), (1.66, .85, .4), (1.65, .85, .22)), [.36, .3, .26]); voet(m, 'paarsb', ac[2], (x*1.65, .62), (.46, .5, .19), 0)
        for b, cx, cy, n_ in ((va[2], 1.5, -1.62, 4), (ac[2], 1.65, .2, 3)):
            for i in range(n_): q = (i-(n_-1)/2)/((n_-1)/2); m.bol('geel', b, (x*cx+q*.44, cy+.16*q*q, .15), (.135, .2, .145), n=12, extra=.06)
        # gifblazen en kleine paddenstoelen
        m.bol('blaas', 'blaas'+z, (x*1.6, .1, 1.62), (.42, .42, .42), n=20, extra=lambda p: .02+.35*(p.z-1.6)*-1*(p.z > 1.8)); lok(m, 'paars', 'blaas'+z, Z((1.52, .1, 1.95), (1.42, .12, 2.12), (1.5, .1, 2.35)), .2, 1, .2, 1); m.bol('paars', 'blaas'+z, (x*1.58, .1, 1.93), (.3, .3, .14), n=14)
        for a, b, c, r in ((.18, -.36, 1.78, .08), (-.08, -.4, 1.7, .05), (.38, -.1, 1.74, .07)): m.bol('glim', 'blaas'+z, (x*(1.6+a), .1+b, c), (r, r, r), n=8)
        m.bol('blaas', 'zwamD'+z, (x*.85, 1.72, 1.08), .3, n=16, extra=.02); m.bol('glim', 'zwamD'+z, (x*.9, 1.98, 1.2), .06, n=8)
        for i, (a, b, r) in enumerate(ZWAM): paddenstoel(m, 'zwam'+'ABCD'[i]+z, zij(x, a), zij(x, b), r, r*.72, i, 2 if i < 2 else 1)
        for a, b in (((.25, SY-.3, 1.9), (.7, -.35, 1.75)), ((.25, SY+.3, 1.9), (.7, 1.1, 1.65)), ((.35, SY, 1.9), (.95, SY, 1.8))): lok(m, 'paars', ['lijf', 'steel'], [zij(x, a), (V(zij(x, a))+V(zij(x, b)))/2+V((0, 0, .02)), zij(x, b)], .2, .8, .2, 1)
    hoed(m)
    for i, (p, r) in enumerate(SPOOR): m.bol('spoor', 'spoor'+'ABCDEFGH'[i], p, r, n=12, extra=.02)
ANIM = dict(STANDAARD, loop=dict(n=12, fps=10, richtingen=8), aanval=dict(n=11, fps=14, eenmalig=True), winst=dict(n=12, fps=9))
def zit(h, u):
    """De buik ligt al bijna op de grond: minder diep zakken dan de gewone sprong, en daarna de poten opnieuw neerzetten."""
    G = L.L; q = K(u, (0, -.8), (.14, -1), (.3, .55), (.48, 1), (.68, .35), (.8, -.35), (1, -.8)); r = max(0, q); h.schuif('lijf', z=.03*G*min(0, q)); h.draai('lijf', x=K(u, (0, 0), (.14, 2), (.32, -11), (.5, -3), (.7, 7), (.85, 2), (1, 0)))
    v = (0, G*K(u, (0, 0), (.14, .06), (.34, .2), (.55, -.2), (.74, -.25), (1, 0)), .2*G*r); a = (0, G*K(u, (0, 0), (.14, 0), (.34, .5), (.52, .4), (.76, -.05), (1, 0)), .11*G*r); L.poten(h, (v, v), (a, a), (15*r,)*2, (K(u, (.14, 0), (.34, 45), (.6, 20), (.78, 0)),)*2)
def houding(h, naam, k, n):
    L.beweeg(h, naam, k, n); f = k/n*math.tau; t = k/max(1, n-1); u = k/n; a = (1-c_(2*f))/2; blaas = lambda q: [h.maat('blaas'+z, 1+q, 1+q, 1+q) for x, z in kant]; keel = lambda q: h.maat('keel', 1+q, 1+q, 1+.6*q); wijd, op, g = 0, 0, 1
    if naam == 'rust': blaas(.07*a); keel(.035*a); h.bij('hoed', x=1.6*s_(2*f), y=1.6*s_(f))
    elif naam == 'loop': q = K(u, (0, -.7), (.14, -1), (.32, .4), (.5, 1), (.7, .3), (.86, -.6), (1, -.7)); w = K(u, (0, 1), (.1, .9), (.26, -.2), (.42, -1), (.6, -.4), (.8, .3), (.92, 1), (1, 1)); blaas(-.07*q); keel(-.05*q); h.zweef *= .65; h.bij('steel', x=2.5*w); h.bij('hoed', x=3.5*w); h.schuif('hoed', z=.1-.1*w); zit(h, u)      # lage zware sprong: na de landing zakt de hoed later door dan het lijf
    elif naam == 'aanval':                                # blazen zwellen op en bij de klap spuiten de sporen naar buiten
        q = K(t, (0, 0), (.45, 1), (.62, .9), (.72, -.35), (1, 0)); blaas(.28*q); keel(.1*q); h.bij('hoed', x=K(t, (0, 0), (.45, -6), (.7, 12), (.85, -4), (1, 0))); wijd = K(t, (0, 0), (.45, -.2), (.7, .16), (.85, .2), (1, 0)); g = K(t, (0, 1), (.45, .7), (.72, 1.7), (1, 1))
    elif naam == 'geraakt': q = K(t, (0, .6), (.2, 1), (1, 0)); blaas(-.2*q); h.bij('kop', x=14*q); h.bij('steel', x=-6*q); h.bij('hoed', y=7*s_(4*math.tau*t)*(1-t), x=-5*q); wijd = .08*q
    elif naam == 'winst': q = K(u, (0, 0), (.15, -.4), (.35, 1), (.7, 1), (.9, 0)); blaas(.22*max(0, q)); h.bij('kop', x=20*max(0, q)); keel(.13*max(0, q)); h.bij('hoed', y=5*s_(2*f)); op = .15*max(0, q); g = 1+.35*max(0, q)
    elif naam == 'slaap': blaas(-.1+.05*(1-c_(f))/2); h.bij('hoed', x=5); h.bij('steel', x=2); g = .6; op = -.5; wijd = -.1
    for i, (p, r) in enumerate(SPOOR): b = 'spoor'+'ABCDEFGH'[i]; h.schuif(b, x=p[0]*wijd+.06*s_(f+i), y=p[1]*wijd, z=op+.1*s_(f+i*1.7)); h.maat(b, g, g, g)
