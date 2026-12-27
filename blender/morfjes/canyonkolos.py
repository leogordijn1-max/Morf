"""Canyonkolos, naar blender/creatures/canyonkolos/canyonkolos_ontwerp.png: reuzenkrab met een heel canyonlandschap op zijn rug. Links een grote knipschaar, rechts een rotshamer; hij verzet zich langzaam en slaat zwaar."""
from anatomie import *
from kiezelkrab import cel, duimbot, knip, knipas, krabpoot, kristal, _h
ID, NAAM = 'canyonkolos', 'Canyonkolos'
FRAME = (168, 136); PXU = 18.6; VOET = 24; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 4.9, 6.6
KLEUR = dict(huid='220b17 441823 722731 a43e3a d05442', schaar='220b17 722731 a43e3a d05442 f68f40', wit='33111e 915d4a d58862 fac785 fddea2', wand='220b17 561f29 812d34 a43e3a ba493d', laag='220b17 722731 ba493d d05442 e46e42', top='441823 ba6a4e f3ac68 fac785 fddea2', plat='33111e 812d34 ba6a4e d58862 f3ac68', diep='0d0309 220b17 33111e 441823 561f29', amber='73462e de6c07 faac0f fdc52a ffe26a', amberl='73462e faac0f fdc52a ffdf5a fff0a8', amberd='73462e b85306 de6c07 f39a0b faac0f', mos='220b17 3a2a1c 534028 6d5a30 8a743c', punt='220b17 a43e3a e46e42 f68f40 f3ac68') | oogkleuren('0d0309', 'faac0f')
TOON = (.42, .72, .97); HUID = 'huid'; LIJN = DRAADKLEUR = '220b17'; PLOOI = .3; ZACHT = ('wit', 'top', 'amber', 'amberl', 'amberd'); DRAAD = (); DRADEN = []; NAAD = [('wand', ('huid', 'wit', 'schaar')), ('laag', ('huid', 'wit', 'schaar')), ('schaar', ('huid', 'wit'))]; GEWICHT = dict(top=1.25, amber=1.2, amberl=1.4, diep=1.1)
globals().update(oogset('streng', '0d0309', 'ffffff', '0d0309', 'faac0f', 'ffd84a'))
OOGMAAT = (6, 4); LOOPDRAAI = 55                             # loopt schuin, zoals een krab
P, T, SR = (1.72, -.95, 1.36), (.6, -2.02, .5), .72
hamer = {'boven.R': ((-1.1, -.8, 1.35), (-1.6, -1.05, 1.15), 'lijf'), 'onder.R': ((-1.6, -1.05, 1.15), (-1.88, -1.2, 1.28), 'boven.R'), 'schaar.R': ((-1.88, -1.2, 1.28), (-2.6, -1.3, 1.95), 'onder.R')}
L = Kruiper(midden=(.3, 1.3), kop=(-.8, 1.35), kruin=(-1.4, 2.1), poten=[((1.0, -.35, 1.1), (1.62, -.55, 1.36), (1.9, -.85, .1)), ((1.2, .25, 1.15), (2.1, .25, 1.42), (2.68, .3, .1)), ((1.15, .85, 1.15), (2.05, 1.2, 1.4), (2.6, 1.55, .1)), ((.9, 1.4, 1.1), (1.5, 2.05, 1.32), (1.95, 2.6, .1))], schaar=[(1.05, -.6, 1.35), (1.45, -.85, 1.45), P, T], aanval='schaar', zwaar=.85, pas=1.0, til=.34, zij=55, duty=.6, intrek=.25, slaapschaar=22, extra=hamer | {'schelp': ((0, .3, 1.7), (0, .3, 2.7), 'lijf'), 'duim.L': duimbot(P, T, SR)})
KN = knipas(P, T); BOT, VOETEN = L.BOT, L.VOETEN; NAVEER = {}
def terras(m, bot, c, rx, ry, z0, z1, zaad, kolom=17, golf=.07, uit=.1, tilt=0, rok=0, n=102):
    """Canyonwand: verticale kolommen, gekleurde lagen en een licht plateau. tilt: hoe ver de voorrand hoger ligt."""
    cx, cy = c; Z = lambda a: z1-tilt*s_(a)+golf*(s_(3*a+zaad)+.7*s_(5*a+2.3*zaad)); W = [(0, 0), (.7, 0), (.97, .0), (1.035, -.03), (1.03, -.12), (.965, -.17)]+[(.965+uit*q**1.4, q) for q in (.25, .45, .62, .8, 1)]; vs, ex = [], []
    for i, (r, d) in enumerate(W):
        for j in range(n):
            a = j/n*math.tau; q = a/math.tau*kolom; k = math.floor(q); w = _h(k, zaad, 1, 2); b = abs(q-k-.5)*2; g = 1+(.05*(w-.5)-.045*b**4)*(i > 1); zz = Z(a)+.05*(w-.5)*(i > 1); zo = z0-rok*s_(a)+rok*.35*max(0, -s_(a))**6; z = zz+d if i < 6 else zz-.17+(zo-zz+.17)*d
            vs.append(V((cx+rx*r*g*c_(a), cy+ry*r*g*s_(a), z))); ex.append(.1 if i < 5 else .2*(w-.5)-.42*(b > .8)-.06*(i > 8))
    N = len(W); q = lambda i, j: i*n+j % n; mat = ['plat', 'plat', 'top', 'top']+['wand', 'laag', 'wand', 'wand', 'laag', 'wand']; f = [[q(i, j), q(i, j+1), q(i+1, j+1), q(i+1, j)] for i in range(N-1) for j in range(n)]; m.erbij(vs, f, [mat[i] for i in range(N-1) for j in range(n)], bot, ex)
def bouw(m):
    m.lijf([((0, .35, 1.25), (1.4, 1.5, .6)), ((0, 1.75, 1.05), (.8, .5, .45)), ((0, -.6, 1.2), (.9, .6, .5))], lambda p: 'huid' if (p.z*3.6+abs(p.x)*.3) % 1 < .8 else 'diep', 'lijf', voxel=.085)
    N0 = len(m.v); terras(m, 'schelp', (.08, .45), 1.86, 1.86, 1.56, 2.3, 1, 19, .07, .13, .12, .36); m.bol('diep', 'schelp', (.08, .6, 1.85), (1.7, 1.6, .28), n=28)
    terras(m, 'schelp', (.05, .42), 1.52, 1.55, 2.1, 2.85, 2, 15, .09, .06, .02); terras(m, 'schelp', (.02, .5), 1.1, 1.14, 2.75, 3.35, 4, 11, .08, .06)
    terras(m, 'schelp', (0, .55), .74, .78, 3.25, 3.72, 7, 7, .09, .06); terras(m, 'schelp', (.52, .85), .3, .3, 3.2, 3.8, 3, 5, .02, .05, n=30); terras(m, 'schelp', (-.55, .6), .3, .3, 3.2, 3.74, 5, 5, .02, .05, n=30); terras(m, 'schelp', (-1.52, .3), .2, .2, 2.0, 2.72, 6, 4, .02, .05, n=24)
    for x, y, a in ((1.18, .32, 0), (-1.14, .5, math.pi)):   # torentje met een donkere poort, links en rechts
        terras(m, 'schelp', (x*.86, y), .42, .5, 2.65, 3.42, 9, 7, .02, .05, n=42); D = V((c_(a), -.25, 0)).normalized(); B = V((x*.86, y, 0))+D*.4
        m.bol('diep', 'schelp', B+V((0, 0, 3.04)), (.13, .2, .2), Matrix.Rotation(math.atan2(D.y, D.x), 3, 'Z'), 16); m.bol('diep', 'schelp', B+V((0, 0, 2.9)), (.13, .2, .16), Matrix.Rotation(math.atan2(D.y, D.x), 3, 'Z'), 12)
    for a, b, r in (((0, .5, 3.65), (.1, .45, 4.42), .23), ((-.3, .42, 3.65), (-.46, .36, 4.14), .14), ((.24, .3, 3.62), (.38, .18, 3.98), .13), ((-1.25, .1, 2.75), (-1.36, 0, 3.36), .16), ((-1.18, -.25, 2.75), (-1.3, -.4, 3.02), .1), ((-.66, -1.35, 2.2), (-.7, -1.5, 2.68), .14), ((1.0, -1.1, 2.15), (1.08, -1.28, 2.52), .13), ((1.62, -.1, 2.15), (1.78, -.14, 2.66), .14), ((.92, -.55, 2.8), (.96, -.65, 3.12), .1), ((1.5, 1.05, 2.15), (1.66, 1.15, 2.62), .15), ((-1.5, 1.0, 2.15), (-1.66, 1.1, 2.58), .14), ((-.5, 1.75, 2.2), (-.54, 1.95, 2.62), .14), ((.55, 1.45, 2.8), (.6, 1.6, 3.14), .12), ((0, 2.15, 2.1), (0, 2.3, 2.42), .1)): kristal(m, 'schelp', a, b, r)
    for x, y, z in ((-.95, -.95, 2.28), (1.3, -.75, 2.28), (-.7, -.5, 2.9), (.5, -.75, 2.9), (1.45, .65, 2.3), (-1.4, .7, 2.3), (.9, 1.35, 2.3), (-.9, 1.5, 2.3), (-.2, 1.65, 2.9)): bos(m, 'mos', 'schelp', (x, y, z), (.16, .14, .05), 4, .11, int(10*x+99))
    for i in range(N0, len(m.v)): v = m.v[i]; g = 1+.14*max(0, min(1, (2.8-v.z)/1.1)); m.v[i] = V((v.x*g, .45+(v.y-.45)*(g if v.y > .45 else 1), 1.6+(v.z-1.6)*.86))   # de camera kijkt van boven: lager en onderaan breder, dan klopt het beeld met de tekening
    # kop: zware wenkbrauwen, brede bek met tanden
    def hoofd(p): return 'wit' if p.y < -1.2 and p.z < 1.62-.12*abs(p.x) and abs(p.x) < .52-.18*max(0, 1.3-p.z) else 'huid'
    m.lijf([((0, -1.0, 1.66), (.95, .68, .5)), ((0, -1.32, 1.3), (.62, .5, .48)), ((0, -1.35, 1.05), (.44, .4, .3))], hoofd, 'kop', lambda p: -.02-.3*(p.y < -1.2 and p.z < 1.34 and ((p.z*4.4) % 1 < .16 or ((p.x+.18*(int(p.z*4.4) % 2))*2.8) % 1 < .12)), voxel=.05, glad=8)
    ogen(m, .37, 1.8, .25, .16, draai=.35, uit=-.01, scheef=16)
    for i in range(6): x = (i-2.5)*.165; m.bol('wit', 'kop', m.voor(x, 1.52, .03), (.082, .07, .12), n=10, extra=.18)
    for i in range(5): x = (i-2)*.165; m.bol('diep', 'kop', m.voor(x, 1.4, -.02), (.05, .05, .035), n=8)
    for x in (1, -1): m.buis('schaar', 'kop', [(x*.05, -1.72, 1.93), (x*.36, -1.72, 2.02), (x*.72, -1.5, 2.14), (x*1.0, -1.1, 2.14)], [(.1, .12), (.13, .13), (.14, .13), (.05, .05)], 10, extra=.05); m.buis('huid', 'kop', [(x*.5, -1.52, 1.62), (x*.78, -1.32, 1.5), (x*.72, -1.2, 1.2)], [.1, .16, .06], 10, extra=.12)
    for x, z in kant:
        for i, g in enumerate(L.poten_, 1): krabpoot(m, 'schaar', 'punt', i, x, z, g, .25, 2, -.04)
    for p, r in (((1.1, -.62, 1.35), .36), ((1.35, -.8, 1.45), .4)): m.bol('schaar', 'boven.L', p, r, n=14, extra=-.08)
    # knipschaar: hoekige handpalm met twee kromme kaken die open naar voren en binnen wijzen; de binnenkant is licht
    Q = lambda p: tuple(V((1.88, -1.36, .86))+(V(p)-V((1.76, -1.4, .9)))*.87)
    m.lijf([(Q(p), tuple(.87*a for a in b)) for p, b in (((1.76, -1.32, 1.1), (.56, .55, .62)), ((1.72, -1.6, .8), (.48, .42, .48)), ((1.72, -1.6, 1.3), (.42, .42, .4)))], 'schaar', 'schaar.L', lambda p: -.04-(.26 if cel(p, 2.1, 6)[0] < .06 else 0), voxel=.06, glad=5); HART = V(Q((1.2, -2.1, .92)))
    for b, G in (('duim.L', [(1.74, -1.5, 1.42), (1.4, -2.0, 1.66), (1.0, -2.42, 1.42), (.82, -2.56, .98)]), ('schaar.L', [(1.74, -1.5, .62), (1.42, -1.95, .26), (1.02, -2.38, .24), (.8, -2.56, .62)])):
        A = glad([Q(p) for p in G], 13); m.buis(lambda p, A=A: 'wit' if min(range(13), key=lambda i: (A[i]-p).length) > 8 or (p-HART).length < min((a-HART).length for a in A)+.03 and (p-A[2]).length > .45 else 'schaar', b, A, [.35, .37, .37, .36, .34, .32, .3, .27, .23, .19, .15, .09, .03], 14, extra=.04)
    for a, b, r in (((2.05, -1.55, 1.05), (2.36, -1.86, 1.3), .14), ((2.0, -1.72, .72), (2.22, -2.02, .8), .11), ((2.12, -1.25, 1.3), (2.44, -1.42, 1.58), .12)): kristal(m, 'schaar.L', a, b, r)
    # rotshamer
    for p, r, b in (((-1.15, -.8, 1.35), .28, 'boven.R'), ((-1.4, -.95, 1.22), .27, 'boven.R'), ((-1.66, -1.08, 1.18), .27, 'onder.R')): m.bol('schaar', b, p, r, n=12, extra=-.1)
    d = V((-.72, -.1, .66)).normalized(); C = V((-2.42, -1.3, 1.8)); u = V((0, -1, 0)); w = d.cross(u)
    def steen(p): q = (p-C).dot(w); return 'top' if abs(q-.02) < .12 or .24 < q < .31 else 'laag' if q < -.4 or q > .42 else 'wand'
    N = 13; A = [(-.66, .56), (-.62, .7), (-.3, .74), (.0, .72), (.3, .75), (.62, .72), (.68, .58)]
    n0 = len(m.v); m.buis(steen, 'schaar.R', glad([C+d*q for q, r in A], 25), [r for q in range(25) for r in [A[min(6, q//4)][1]+(A[min(6, q//4+1)][1]-A[min(6, q//4)][1])*(q % 4)/4]], 40, plat=.86, op=u, extra=lambda p: .1-(.26 if cel(p, 1.5, 2)[0] < .07 else 0))
    for i in range(n0, len(m.v)):                         # rond wordt blok: hoeken naar buiten, met ruwe breukranden
        v = m.v[i]-C; a, b, c = v.dot(d), v.dot(u)/.86, v.dot(w); r = (a*0+b*b+c*c)**.5 or 1; g = .93/((abs(b)/r)**7+(abs(c)/r)**7)**(1/7)*(1+.035*s_(a*11+3*math.atan2(c, b))); m.v[i] = C+d*a+u*(b*g*.86)+w*(c*g)
    for i in range(4): q = (i-1.5)*.17; a = V((-1.9, -1.42, 1.28))+w*q; m.buis('schaar', 'schaar.R', [a-d*.16+V((0, .15, 0)), a+V((0, -.18, 0)), a+d*.24+V((0, -.08, 0))], [.1, .13, .08], 8, extra=.08)
    m.bol('schaar', 'schaar.R', (-1.9, -1.2, 1.26), (.32, .3, .32), n=14, extra=-.05)
ANIM = dict(STANDAARD, loop=dict(n=10, fps=9, richtingen=8), aanval=dict(n=12, fps=14, eenmalig=True), winst=dict(n=12, fps=9))
def houding(h, naam, k, n):
    L.beweeg(h, naam, k, n); f = k/n*math.tau; t = k/max(1, n-1); u = k/n; a = (1-c_(2*f))/2; d = h.draai; kn = lambda g: knip(h, g, KN, '.L')
    if naam == 'rust': h.schuif('schelp', z=.035*a); h.bij('schelp', y=.6*s_(f)); kn(4+9*max(0, s_(2*f+.5))); d('boven.R', x=-3*a, y=-2*a); d('schaar.R', y=3*s_(f))
    elif naam == 'loop': h.bij('schelp', y=-1.8*s_(f-.5), x=1*s_(2*f)); kn(6+4*s_(2*f)); h.bij('schaar.R', y=5*s_(f-.8))
    elif naam == 'aanval':                                # knippen met links, dan de hamer erbovenop
        kn(K(t, (0, 4), (.25, 30), (.4, 34), (.5, -6), (.8, 0))); d('boven.R', x=K(t, (0, 0), (.27, -66), (.45, -76), (.6, 18), (.78, 12), (1, 0)), y=K(t, (0, 0), (.27, 44), (.45, 52), (.6, -10), (1, 0)), z=K(t, (0, 0), (.4, -10), (.6, 34), (.78, 28), (1, 0))); d('onder.R', x=K(t, (0, 0), (.3, -26), (.45, -32), (.6, 6), (1, 0))); d('schaar.R', x=K(t, (0, 0), (.3, -18), (.45, -22), (.6, 34), (.78, 26), (1, 0)))
        h.bij('schelp', x=K(t, (0, 0), (.3, 3), (.68, -4), (.8, 2), (1, 0))); h.bij('lijf', x=K(t, (0, 0), (.27, -5), (.45, -6), (.62, 6), (.8, 4), (1, 0)), y=K(t, (0, 0), (.27, -6), (.45, -7), (.62, 5), (1, 0)))   # zakt eerst zwaar achterover onder de hamer
    elif naam == 'geraakt': g = K(t, (0, .4), (.25, 1), (.6, .7), (1, 0)); h.schuif('schelp', z=-.16*g); h.bij('schelp', x=3*g, y=K(t, (0, 0), (.3, 4), (.55, -3), (1, 0))); kn(16*g)
    elif naam == 'winst':                                 # hamer hoog en daveren
        g = .5+.5*s_(2*f-1); d('boven.R', x=-52-18*g, y=16); d('onder.R', x=-20); d('schaar.R', x=-6+10*s_(4*f)); d('boven.L', x=-34-6*s_(2*f), z=34); d('onder.L', x=-14); kn(14+18*s_(6*f)); h.bij('schelp', y=2.5*s_(2*f), x=-2)
    elif naam == 'slaap': b = (1-c_(f))/2; h.schuif('schelp', z=-.2+.05*b); h.schuif('kop', y=.36, z=-.1); d('boven.R', x=4, y=-6, z=8); d('schaar.R', x=0, y=-30)
