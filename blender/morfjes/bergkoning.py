"""Bergkoning (bergkoning), naar blender/creatures/bergkoning/bergkoning_ontwerp.png: een machtige bergram met reusachtige groene krulhoorns, een kroon, een smaragd op de borst en manen die als wind achter hem aan golven."""
from wolklam import *
ID, NAAM = 'bergkoning', 'Bergkoning'
FRAME = (176, 160); PXU = 18.6; VOET = 26; HOOGTE, BREEDTE = 5.6, 6.0
KLEUR = dict(vacht='061016 858b8d bfb8ac f5ead6 fdf7e6', maan='061016 858b8d c6bfb2 f8edd9 fdf8ea', mint='061016 3da583 4fb58d 69cc9a 93d7ad', tip='061016 3da583 5cc093 7fd3a6 b6e8c0', hoef='061016 074c45 11705a 259671 69cc9a', oorbin='061016 7a5a5c a8807c c49a94 d4b0a8', hoorn='061016 11705a 259671 49b08a 69cc9a', hoornd='061016 074c45 074c45 11705a 259671', steen='061016 11705a 259671 49b08a 93d7ad', steenl='061016 49b08a 69cc9a 93d7ad d8f0dc', steend='061016 074c45 11705a 11705a 259671', neus='061016 061016 303a40 5e6a6e 858b8d', mond='061016 303a40 303a40 5e6a6e 5e6a6e') | oogkleuren('061016', '49b08a')
LIJN = DRAADKLEUR = '061016'; PLOOI = .28; ZACHT = ('vacht', 'maan', 'maan2'); NAAD = [(a, ('vacht', 'maan')) for a in ('hoorn', 'hoornd', 'steen', 'steenl', 'steend')]+[('maan', ('vacht', 'maan2')), ('maan2', ('vacht',))]; KLEUR['maan2'] = KLEUR['maan']; GEWICHT = dict(neus=1.8, mint=1.5, hoornd=1.35, steenl=1.4, steend=1.2, tip=1.1)
globals().update(oogset('streng', '061016', 'ffffff', '11705a', '49b08a', '93d7ad'))
SNUIT = dict(delen=('neus', 'mond'), onder='vacht', breed=7, kleur=dict(H='858b8d', N='1a2228', R='8a5058', P='a8807c')); SNUITPATROON = dict(open=['.NN.NN.', '..NNN..', '...N...', '.NNNNN.'], groot=['.NN.NN.', '..NNN..', '...N...', '.NNNNN.', '.NRRRN.', '..NPN..'], dicht=['.NN.NN.', '..NNN..', '...N...', '.NN.NN.'])
# slierten: naam -> (punten, straal, ouder); ze waaien naar achteren en opzij
SLIERT = {'mana.L': (((.42, -.5, 3.5), (.85, .35, 3.1), (1.25, 1.1, 2.82), (1.6, 1.75, 3.0), (1.78, 2.1, 3.36)), .27, 'borst'), 'manb.L': (((.55, -.55, 2.95), (1.0, .3, 2.4), (1.4, 1.05, 1.95), (1.75, 1.65, 2.06), (1.95, 2.0, 2.4)), .31, 'borst'), 'manc.L': (((.6, -.5, 2.45), (.98, .25, 1.9), (1.3, .95, 1.36), (1.6, 1.45, 1.2), (1.8, 1.8, 1.42)), .26, 'borst'), 'mand.L': (((.6, -1.1, 2.9), (1.0, -.8, 2.5), (1.3, -.5, 2.1), (1.55, -.3, 2.0), (1.7, -.2, 2.2)), .17, 'borst'), 'rug': (((0, -.6, 4.05), (0, .3, 3.55), (0, 1.0, 2.85), (0, 1.55, 2.0), (0, 1.75, 1.3)), .42, 'borst')}
# kleine lokken tussen de grote in: keten, pad, dikte
TUSSEN = (('mana', ((.45, -.45, 3.25), (.9, .3, 2.88), (1.2, .85, 2.62), (1.42, 1.2, 2.72)), .15), ('manb', ((.55, -.5, 2.7), (.95, .2, 2.2), (1.22, .75, 1.78), (1.45, 1.1, 1.8)), .15))
L = Viervoeter(borst=(-.75, 2.35), heup=(.8, 2.2), nek=(-.9, 2.75), kop=(-1.05, 3.45), kruin=(-1.1, 4.6), voor=[(.5, -.8, 2.0), (.55, -.65, 1.25), (.56, -.95, .42), (.56, -1.25, .15)], achter=[(.55, .85, 2.0), (.72, .6, 1.3), (.85, 1.1, .45), (.85, .82, .15)], buik=1.4, gang='stap', zwaar=.8, kin=1.5, aanval='stamp', winst='brul',
               extra={k: v for naam, (P, r, o) in SLIERT.items() for k, v in keten(naam, P, o).items()} | keten('oor.L', [(.35, -1.2, 3.95), (.9, -1.05, 4.05)], 'kop') | keten('bef', [(0, -1.35, 2.95), (0, -1.65, 2.2), (0, -1.5, 1.4)], 'borst') | {'steen': ((0, -1.6, 2.6), (0, -1.75, 2.0), 'borst')})
BOT, VOETEN = L.BOT, L.VOETEN; NAVEER = {k: v for q in ('mana', 'manb', 'manc', 'mand', 'rug') for k, v in veren(BOT, q, 1.7, .3, 3 if q == 'mana' else 7, 2).items()} | veren(BOT, 'bef', 1.9, .3, 12, 1) | veren(BOT, 'oor', 3.4, .3, 14, 1)

def lint(m, b, P, r, krul_=1.5, mat='maan', extra=.1):
    """Eén volle lok: taps, met een S-bocht, die als een golf omkrult aan het eind. Een groene band loopt mee langs de onderkant."""
    G = glad(P, 18); d = (G[-1]-G[-2]).normalized(); as_ = V((d.x, d.y, 0)).normalized().cross(V((0, 0, 1))); G = G[:-1]+krul(G[-1], d, krul_, [45, 60, 85, 105, 85], -as_, 20); n, N = 16, len(G)
    R = [K(i/(N-1), (0, r*.55), (.26, r), (.5, r*.6), (.78, r*.5), (1, .05)) for i in range(N)]; M = []
    for k in range(N-1): g = -1.05+.95*min(1, max(0, (k/N-.12)/.25)); M += ['tip' if c_((i+.5)/n*math.tau) < g-.32 else 'mint' if c_((i+.5)/n*math.tau) < g else mat for i in range(n)]
    m.buis(M+[mat, 'tip'], b, G, [(q, q*.62) for q in R], n, op=tuple(as_), extra=extra)
def sliert(m, naam, P, r, x, z): lint(m, schakels(BOT, naam+z), [zij(x, p) for p in P], r, 5.9*r)
def edelsteen(m, bot, c, uit, b, h, d=.2):
    c, n = V(c), V(uit).normalized(); w = V((0, 0, 1)); w = (w-n*w.dot(n)).normalized(); u = w.cross(n); R = [(0, 1), (1, .08), (0, -1), (-1, .08)]
    q = lambda s, o: [c+u*x*b*s+w*z*h*s+n*o for x, z in R]; m.erbij(q(1.3, -.05)+q(1.22, d*.45)+q(.98, d*.5), [[i, (i+1) % 4, 4+(i+1) % 4, 4+i] for i in range(4)]+[[4+i, 4+(i+1) % 4, 8+(i+1) % 4, 8+i] for i in range(4)]+[[3, 2, 1, 0]], 'steend', bot)
    m.erbij(q(.98, d*.5)+q(.42, d*1.3), [[i, (i+1) % 4, 4+(i+1) % 4, 4+i] for i in range(4)]+[[4, 5, 6, 7]], ['steen', 'steend', 'steen', 'steenl', 'steenl'], bot, .05)
def been(m, B, G, R, x):
    s = stand(m); poot(m, 'vacht', B, [zij(x, p) for p in G], R, extra=lambda p: .1-.2*max(0, p.z-1.6), n=18); e = zij(x, G[-1]); hoef(m, B[2], e.x, e.y-.1, .31, .4)
    for a in range(-90, 270, 60): q = math.radians(a); d = V((c_(q), s_(q), 0)); pels(m, 'vacht', B[2], e+d*.2+V((0, 0, .45)), e+d*.42+V((0, 0, .17)), .19, .6, tuple(d), extra=.12)
    pels(m, 'vacht', B[0], zij(x, G[1])+V((0, .12, .2)), zij(x, G[1])+V((0, .42, .02)), .2, .6, (0, 1, .2), extra=.12); huid(m, *s)
def bouw(m):
    rug = ['heup', 'borst']; s = stand(m)
    m.lijf([((0, -.7, 2.35), (.88, .9, .8)), ((0, .15, 2.25), (.74, .95, .62)), ((0, .8, 2.2), (.82, .68, .7)), ((.45, .85, 1.95), (.42, .58, .62)), ((-.45, .85, 1.95), (.42, .58, .62)), ((.45, -.8, 1.95), (.4, .5, .6)), ((-.45, -.8, 1.95), (.4, .5, .6)), ((0, -.85, 3.05), (.62, .62, .65))], 'vacht', rug, lambda p: .12-.4*max(0, 1.95-p.z)*(abs(p.x) < .6), voxel=.06, glad=8); romp = m.boom
    for x, z in kant:
        m.boom = romp                                     # anders valt de tekening van rechts op het linkerbeen
        spiraal(m, rug, (x*.85, .92, 2.25), (x, .15, .1), .36, 1.35, .09, 120, x, [(-.05, -.55)]); streep(m, rug, [zij(x, p) for p in ((.85, -.55, 2.15), (.85, -.75, 1.98), (.85, -1.05, 1.9))], (x, -.2, 0), .08)
        been(m, ['boven'+z, 'onder'+z, 'voorpoot'+z], ((.5, -.8, 1.95), (.56, -.78, 1.25), (.56, -.95, .4)), [(.44, .5), (.32, .34), .25], x)
        spiraal(m, ['onder'+z], (x*.57, -1.1, .88), (x*.45, -1, 0), .2, 1.15, .08, 210, x); streep(m, ['boven'+z, 'onder'+z], [zij(x, p) for p in ((.42, -1.2, 1.7), (.6, -1.2, 1.5), (.68, -1.15, 1.3))], (x*.4, -1, 0), .08)
        been(m, ['dij'+z, 'scheen'+z, 'achterpoot'+z], ((.55, .85, 1.95), (.75, .8, 1.3), (.84, 1.05, .8), (.85, 1.08, .42)), [(.46, .56), (.38, .42), .27, .24], x); spiraal(m, ['scheen'+z], (x*.95, 1.05, .92), (x, .6, 0), .21, 1.2, .08, 100, -x)
    for i in range(8): pels(m, 'vacht', rug, (s_(i*2.1)*.3, -.6+i*.2, 1.85), (s_(i*2.1)*.38, -.5+i*.2, 1.38), .2, .6, (0, 1, 0), extra=-.25)
    # kop: smal en lang, met een norse blik
    m.lijf([((0, -1.32, 4.0), (.46, .52, .5)), ((0, -1.62, 3.78), (.33, .46, .38)), ((0, -1.92, 3.6), (.24, .25, .22))], 'vacht', 'kop', lambda p: .2-.5*max(0, 3.55-p.z), voxel=.045, glad=7)
    kijkers(m, .31, 4.0, .2, .14, .75, uit=-.02, scheef=16); m.ankers['snuit'] = m.voor(0, 3.72); m.bol('neus', 'kop', m.voor(0, 3.67, -.02), (.13, .08, .09), n=10)
    # bef in lagen
    B = ['bef1', 'bef2']
    for r, (z, y, bx, by, l, n_, q) in enumerate(((2.05, -1.15, .45, .42, .95, 6, .2), (2.5, -1.1, .7, .55, .9, 9, .21), (2.95, -1.05, .72, .6, .85, 9, .21), (3.4, -1.0, .58, .52, .75, 9, .19))): krans(m, 'maan', B if r < 3 else ['nek', 'bef1'], (0, y, z), (bx, by), n_, l, q, 185, 355, .16+.06*r, .1+.02*r, r+1)
    lok(m, 'maan', B, [(0, -1.4, 2.3), (.05, -1.62, 1.8), (-.02, -1.5, 1.1)], .34, .7, .3, .8, (0, -1, 0), extra=.16)
    # smaragd met een groene band die in krullen over de schouders loopt
    edelsteen(m, 'steen', (0, -1.8, 2.42), (0, -1, .1), .3, .45)
    for x, z in kant: lok(m, 'steen', 'borst', [zij(x, p) for p in ((.2, -1.8, 2.45), (.55, -1.68, 2.42), (.92, -1.25, 2.45), (1.02, -1.0, 2.75), (.86, -1.05, 3.1), (.82, -1.0, 3.45))], .12, .8, .45, .7, (0, 0, 1), 20, 10, extra=.05); lok(m, 'steen', 'borst', [zij(x, p) for p in ((.9, -1.28, 2.5), (1.1, -1.12, 2.25), (1.2, -.8, 2.3), (1.14, -.72, 2.52), (1.12, -.9, 2.52))], .11, .8, .3, .9, (0, 0, 1), 16, 10, extra=.05)
    # manen
    for naam, (P, r, o) in SLIERT.items():
        if naam != 'rug': [sliert(m, naam[:-2], P, r, x, z) for x, z in kant]
    for naam, P, r in TUSSEN: [lint(m, schakels(BOT, naam+z)[:3], [zij(x, p) for p in P], r, 5.2*r, 'maan2', .04) for x, z in kant]
    b = schakels(BOT, 'rug')
    lok(m, 'maan2', ['nek']+b, [(0, -.8, 4.0), (0, -.02, 3.5), (0, .85, 2.92), (0, 1.42, 2.3), (0, 1.5, 1.45)], .74, .22, .5, .5, (0, .7, .7), 14, 14, extra=-.5)   # schaduw onder de lokken
    rugy = lambda t: next(a+(b_-a)*(t-t0)/.2 for t0, a, b_ in ((.8, 1.86, 1.9), (.6, 1.72, 1.86), (.4, 1.18, 1.72), (.2, .35, 1.18), (0, -.8, .35)) if t >= t0)
    for i, (x, l) in enumerate(((-.78, .62), (-.47, .86), (-.16, .98), (.16, .8), (.47, 1.0), (.78, .7))):
        P = []
        for q in range(9): t = q/8*l; g = .2*s_(t*8.5-.3)*min(1, t*2.5); P.append((x*min(1.15, .35+1.5*t)+g, rugy(t), 4.25-3.05*t-.12*s_(t*math.pi)))
        lok(m, 'maan2' if i % 2 else 'maan', ['nek']+b, glad(P, 26), .19, .75, .45, .7, (0, .7, .6), 26, 12, extra=.06)
    for x, y in ((.31, 1.62), (-.32, 1.55)): lok(m, 'tip', b, [(x, y-.35, 2.5), (x*1.35, y-.02, 2.0), (x*1.05, y+.05, 1.5)], .1, .5, .4, .6, (0, 1, .3), extra=.05)
    for x, z in kant:
        P = [zij(x, p) for p in ((.32, -1.2, 3.98), (.66, -1.22, 4.02), (.98, -1.2, 4.1))]; lok(m, 'vacht', 'oor1'+z, P, .19, .45, .5, .5, (0, -.4, 1), extra=.12); lok(m, 'oorbin', 'oor1'+z, [p+V((0, -.1, -.01)) for p in P[:2]]+[P[2]+V((-x*.06, -.06, 0))], .11, .4, .5, .5, (0, -.4, 1))
        for a, bb, r in (((.3, -1.1, 3.75), (.72, -.95, 3.45), .17), ((.34, -.95, 3.55), (.8, -.7, 3.15), .19)): pels(m, 'maan', ['kop', 'nek'], zij(x, a), zij(x, bb), r, .6, (0, -.6, .6), extra=.12)
        # hoorns, met bladeren aan de voet en een omgekrulde punt
        H = hoornpad((1.0, -.5, 4.12), (.68, .73, 0), .88, .32, 155, -235, (.32, -.28, -.06), 80, 1.0); d = (H[-1]-H[-2]).normalized(); H = H[:-1]+krul(H[-1], d, .6, [40, 80, 90], tuple(d.cross(V((.75, -.6, .1)))), 14)
        ramshoorn(m, 'kop', [zij(x, p) for p in H], .36, .07, 7)
        for a, bb, br in (((.2, -1.5, 4.36), (.5, -1.72, 4.78), .15), ((.3, -1.45, 4.3), (.82, -1.55, 4.6), .15), ((.26, -1.55, 4.25), (.66, -1.78, 4.35), .12), ((.4, -1.2, 4.6), (.8, -1.15, 5.08), .15)): plaat(m, 'steen', 'kop', zij(x, a), zij(x, bb), br, .3, (0, -1, .5), extra=.08)
    from vriesbeer import kristal
    n0 = len(m.m); KR = dict(ijs='steen', ijsd='steend', ijsl='steenl'); erbij = m.erbij
    m.erbij = lambda vs, fs, mat, bot, extra=0: erbij(vs, fs, [KR[q] for q in mat], bot, extra)
    kristal(m, 'kop', (0, -1.55, 4.28), (0, -1.6, 5.12), .19, 4, .4, .0); del m.erbij
ANIM = dict(STANDAARD, loop=dict(n=12, fps=10, richtingen=8), aanval=dict(n=11, fps=14, eenmalig=True), winst=dict(n=12, fps=9))
def houding(h, naam, k, n):
    L.beweeg(h, naam, k, n); f = k/n*math.tau; t = k/max(1, n-1); u = k/n; Q = ('mana', 'manb', 'manc', 'mand')
    def waai(g, slagen=1, op=0, wijd=0):                  # alle slierten golven na elkaar; op: omhoog, wijd: uit elkaar
        for i, q in enumerate(Q):
            for x, z in kant: deinen(h, BOT, q+z, k, n, g*(.2 if q == 'mana' else 1), 'x', slagen, .8, i*1.1+.4*x); deinen(h, BOT, q+z, k, n, g*.5, 'z', slagen, .8, i*.7); h.bij(q+'1'+z, x=min(op, -2) if q == 'mana' else op, z=-x*wijd)
        deinen(h, BOT, 'rug', k, n, g*.6, 'x', slagen, .7); deinen(h, BOT, 'rug', k, n, g*.6, 'z', slagen, .9)
    if naam == 'rust': waai(3.2); deinen(h, BOT, 'bef', k, n, 1.5, 'x', 1)
    elif naam == 'loop': waai(4, 1, 2); deinen(h, BOT, 'bef', k, n, 3, 'x', 2)
    elif naam == 'aanval': q = K(t, (0, 0), (.46, 1), (.68, -.6), (1, 0)); waai(2.5, 1, 6*q, 10*q); h.maat('steen', *(1+.22*K(t, (0, 0), (.45, 1), (.8, .4), (1, 0)),)*3)
    elif naam == 'geraakt': q = K(t, (0, .5), (.2, 1), (1, 0)); waai(2.5, 1, 3*q, -5*q)
    elif naam == 'winst': q = max(0, K(u, (0, 0), (.15, -.4), (.35, 1), (.7, 1), (.9, 0))); waai(3, 2, 3*q, 9*q); h.bij('kop', x=12*q); h.maat('steen', *(1+.18*q,)*3)
    elif naam == 'slaap': waai(1.5, 1, -9); h.bij('bef1', x=-55)
