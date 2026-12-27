"""Nachtkeizerin (kosmosvlinder), naar blender/creatures/kosmosvlinder/nachtkeizerin_ontwerp.png: een grote nachtvlinder met de sterrenhemel op haar vleugels, een zwevende maan boven haar kop en linten met sterren als staart."""
from sterrups import *
from mompel import _lijn, boogjes
ID, NAAM = 'kosmosvlinder', 'Nachtkeizerin'
FRAME = (184, 168); PXU = 18.3; VOET = 26; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 5.2, 6.4; LOS = 260
KLEUR = dict(huid='150433 2e0965 3f0f83 5319aa 7d3ae2', nacht='150433 1c0644 270858 2e0965 3f0f83', ring='150433 5319aa 6a2ac6 7d3ae2 9151f1', nevel='2e0965 7d3ae2 9151f1 a86df1 be90f7', lila='2b0f52 8a4fc6 a86df1 be90f7 e2bfed', vacht='2b0f52 7a4fb0 a078d0 c49ae8 e2bfed', kraag='441e52 9a76c0 c9a6e2 e8cff2 fff4f6', snoet='441e52 d8b4dc f4e2ee fff6f4 ffffff', goud='521821 c1694d f39b4e fbb962 fce9a9', licht='883e44 f39b4e fbb962 fcd17e fff4c8', lint='150433 5319aa 6a2ac6 8d50ea be90f7', krul='5319aa 9a6cf0 b794fa d3bcff efe6ff', neus='441e52 663484 8e5a90 b288b6 dcb9cc') | oogkleuren('2b0f38', 'fbb962')
TOON = (.36, .62, .95); HUID = 'snoet'; LIJN = DRAADKLEUR = '150433'; PLOOI = .17; ZACHT = ('vacht',); DRAAD = (); DRADEN = []; NAAD = [('snoet', ('kraag',)), ('kraag', ('huid', 'nacht', 'ring')), ('lint', ('nacht', 'ring', 'goud'))]; GEWICHT = dict(licht=1.9, goud=1.25, neus=2); SNUIT = None
globals().update(oogset('rond', '2b0f38', 'fff4c8', '883e44', 'f39b4e', 'fcd17e'))
OOGMAAT = (5, 5); OOGPATROON = dict(open=['.NNN.', 'NWCCN', 'NCNDN', 'NCDCN', '.NNN.'], half=['.....', '.....', 'NNNNN', 'NCDCN', '.NNN.'], dicht=['.....', '.....', 'N...N', '.NNN.', '.....'], blij=['.....', '..NN.', '.N..N', 'N....', '.....'], knijp=['.....', 'NN...', '..NN.', 'NN...', '.....'])
SCH = (.36, .62, 2.75); VS = (0, -4, (98, 14, 1.2, (0, -.2, .1)), (16, 0), 0, (-8, 0), (82, 5, 1.36, (0, -.25, .22)), (28, -3, 1.08))   # opzij is de dichtste vleugel groter, zoals in het ontwerp
def lijn3(P): return [(a, .48, b) for a, b in P]
LA = [(.3, 2.15), (.42, 1.3), (.74, .98), (1.2, 1.2), (1.8, 1.42), (2.42, 1.36), (2.56, 1.08), (2.32, .86)]; LB = [(.42, 2.0), (.62, 1.35), (.95, .92), (1.35, .76), (1.78, .9), (2.06, .68), (1.86, .42)]
L = Zwever(midden=(.1, 2.3), borst=(0, 2.7), kop=(-.05, 2.9), kruin=(-.15, 3.6), vleugel=[SCH, (1.3, .25, 3.35), (2.1, .25, 3.8), (2.86, .25, 3.95)], zweef=.35, slagen=2, uitslag=17, vouw=0, slaaphoek=16,
           extra={'onderv.L': (SCH, (1.6, .3, 1.75), 'vleugel1.L'), 'achterlijf': ((0, .12, 2.45), (0, .1, 1.55), 'lijf'), 'hanger': ((0, .08, 1.52), (0, .08, 1.0), 'achterlijf'), 'maan': ((0, -.12, 4.02), (0, -.12, 4.4), 'lijf')}
           | keten('spriet.L', [(.14, -.15, 3.46), (.6, -.15, 3.68), (.93, -.15, 4.1), (.84, -.15, 4.68)], 'kop') | keten('linta.L', lijn3([LA[0], LA[2], LA[4], LA[7]]), 'lijf') | keten('lintb.L', lijn3([LB[0], LB[2], LB[4], LB[6]]), 'lijf'))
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
BOT, VOETEN = L.BOT, L.VOETEN; [tussen(BOT, a, b) for a, b in (('schouder', 'vleugel1'), ('sprietvoet', 'spriet1'), ('voeta', 'linta1'), ('voetb', 'lintb1'))]
DRAAIMEE = beide('schouder', VS) | beide('sprietvoet', (0, -10, (112, 4), 10, 0, -10, (66, 20), 20)) | beide('voeta', (0, -8, (92, -2, .001), 16, 0, -8, (90, -2, 1.16), 26)) | beide('voetb', (0, -8, (92, -14, .001), 16, 0, -8, (90, -13, 1.12), 26)) | beide('onderv', (0, 0, (0, -8), 0, 0, 0, (0, -14, .86), 0)) | {'maan': CAMERA, 'achterlijf': (0, 0, -48, 0, 0, 0, 48, 0)}
NAVEER = veren(BOT, 'spriet', 3.2, .35, 14, 2) | veren(BOT, 'onderv', 4, .5, 12, 1) | {'onderv.L': (3.6, .5, 12), 'onderv.R': (3.6, .5, 12), 'hanger': (2.4, .25, 30)} | veren(BOT, 'linta', 2.4, .4, 18, 1) | veren(BOT, 'lintb', 2.2, .4, 18, 1)
def bouw(m):
    m.buis('huid', ['lijf', 'achterlijf'], [(0, .1, 2.75), (0, .1, 2.4), (0, .11, 2.1), (0, .1, 1.8), (0, .09, 1.55), (0, .08, 1.44)], [.3, .35, .35, .27, .13, .03], 20)
    for y, s in ((-1, 1), (1, 1)):                          # maanfasen op het achterlijf
        for z, r, d in ((2.18, .13, .34), (1.93, .1, .33), (1.72, .07, .24)): m.bol('licht', 'achterlijf', (0, .1+y*d, z), (r, .05, r), n=14, extra=.1)
    ster(m, 'goud', 'hanger', (0, .08, 1.24), .19, dik=.09, binnen=.3, lang=1.35); ster(m, 'goud', 'hanger', (0, .08, 1.24), .19, dik=.09, binnen=.3, lang=1.35, n=(1, 0, 0))
    # kraag van lange witte plukken, dan de kop
    for z0, z1, r0, r1, n, d in ((2.98, 2.72, .28, .94, 11, .19), (2.88, 2.36, .24, .7, 8, .2)):
        for i in range(n): a = (i+.5)/n*math.tau; u = V((s_(a), -c_(a), 0)); v = max(0, c_(a)); w = .1*(i % 2); pluk(m, 'kraag', ['lijf', 'kop'], V((0, 0, z0))+u*r0, V((0, .02, z1-.02*v-w))+u*(r1-.26*v-w), d, .5, op=u+V((0, 0, .8)), extra=.12 if i % 2 else -.12, zak=-.06)   # losse veren die uitwaaieren
    m.bol('vacht', ['lijf', 'kop'], (0, .02, 2.84), (.34, .32, .26), n=20, extra=-.2); lok(m, 'goud', 'lijf', [(0, -.56, 2.74), (0, -.64, 2.62), (0, -.58, 2.42)], .1, .6, .35, .7, op=(0, -1, 0), extra=.05)
    m.lijf([((0, -.12, 3.24), (.5, .46, .4)), ((0, -.4, 3.12), (.23, .32, .18)), ((0, -.62, 3.05), (.11, .16, .1))], lambda p: 'snoet' if p.y < -.26 and p.z < 3.24+.6*abs(p.x)-1.3*max(0, abs(p.x)-.26) else 'vacht', 'kop', .06, voxel=.035)
    ogen(m, .26, 3.23, .15, .16, draai=.6, uit=-.01, scheef=6); m.bol('neus', 'kop', m.voor(0, 3.06), (.065, .05, .05), n=8)
    for i in range(5): x = (i-2)*.12; pluk(m, 'vacht', 'kop', (x, -.2, 3.46), (x*1.9, .14, 3.62-.05*abs(i-2)), .1, .7, extra=.1)
    for a in (-1, 0, 1): pluk(m, 'vacht', 'kop', (a*.2, .15, 3.3), (a*.34, .46, 2.98), .18, .6, op=(0, 1, 0), extra=0)
    af = lambda u, v, w: V((u, -.12+w, 4.02+v)); plak(m, 'licht', 'maan', sikkel(.3, 90, .36), .07, res=.08, af=af, extra=-.02)
    for x, z in kant:
        for a, b in (((.38, -.15, 3.14), (.68, .02, 3.18)), ((.36, -.1, 3.0), (.64, .05, 2.92))): pluk(m, 'vacht', 'kop', zij(x, a), zij(x, b), .12, .6, extra=.05)
        # veervormige voelsprieten met een gouden schacht
        P = glad([(.14, -.15, 3.44), (.46, -.15, 3.58), (.8, -.15, 3.86), (.98, -.15, 4.25), (.84, -.15, 4.7)], 21); S = [f'spriet{i}{z}' for i in (1, 2, 3)]; [m.buis('goud', S, [zij(x, p+V((0, y, 0))) for p in P], [.075-.0028*i for i in range(21)], 8, extra=.05) for y in (-.05, .05)]
        for i in range(3, 20):                             # dichte veer: in het midden breed, smal naar de punt
            d = (P[i+1]-P[i-1]).normalized(); q = V((d.z, 0, -d.x)); l = .04+.15*s_(((i-2)/18.5)**.8*math.pi); [m.buis('lila', S, [zij(x, P[i]), zij(x, P[i]+q*e*l*.6+d*l*.45), zij(x, P[i]+q*e*l+d*l*1.1)], [.045, .036, .012], 6, extra=.1-.25*(i % 2)) for e in (1, -1)]
        # vleugels: gouden zoom, paarse ring, nachthemel met maan, nevel en sterren
        def vleugel(kant_, schulp, bot, y, zoom, ring, extra_mat, kaal=False, rond=()):
            R = boogjes(schulp[:2], -.2, 8)[:-1]+boogjes(schulp[1:], .24, 8) if kaal else boogjes(schulp, .24, 8); voor = [(p.x, p.y) for p in glad([(*p, 0) for p in kant_], 14)]; om = voor+R[1:]; G = R[8:] if kaal else voor[9:]+R[1:]   # G: waar de gouden zoom loopt
            def kleur(u, v):
                q = extra_mat(u, v); return 'goud' if _lijn((u, v), G) < zoom else q if q else 'ring' if _lijn((u, v), R) < ring else 'nacht'
            def x_(u, v): d = _lijn((u, v), R); return .1 if d < zoom else .05 if d < ring else .1*s_(6*u-4*v)
            af = lambda u, v, w: V((x*(SCH[0]+u), SCH[1]+y+w, SCH[2]+v)); plak(m, kleur, bot, om, .035, res=.1, extra=x_, af=af, lijnen=[binnenlijn(G, zoom, om), binnenlijn(R, ring, om), *rond])
            m.buis('lila', bot, [af(*p, 0) for p in voor[:10 if not kaal else 14]], [.05]*(10 if not kaal else 14), 6, op=(0, 1, 0), extra=.05)
        A = lambda u, v, y=0: zij(x, (SCH[0]+u, SCH[1]+y, SCH[2]+v)); VB = [f'vleugel{i}{z}' for i in (1, 2, 3)]
        NV = [(1.0+.62*c_(i/20*math.tau), .16+.36*s_(i/20*math.tau)) for i in range(21)]
        def nevel(u, v): q = V(((u-1.0)/.62, (v-.16)/.36, 0)); r = q.length; return 'ring' if r < 1 else None
        vleugel([(.0, .02), (.44, .55), (.96, 1.04), (1.5, 1.34), (2.0, 1.46), (2.52, 1.2)], [(2.52, 1.2), (2.24, .76), (2.12, .34), (1.86, -.06), (1.48, -.4), (1.0, -.38), (.5, -.16), (.0, -.08)], VB, 0, .15, .36, nevel, rond=[NV])
        vleugel([(-.02, -.05), (.5, -.2), (1.1, -.4), (1.5, -.64), (1.74, -1.2)], [(1.74, -1.2), (1.2, -1.02), (.8, -1.34), (.4, -1.3), (.12, -.86), (-.04, -.4)], 'onderv'+z, .1, .13, .33, lambda u, v: None, kaal=True)
        for c, r, op, b, y in (((1.42, .8), .29, 20, VB, 0), ((.68, -.62), .25, 100, 'onderv'+z, .1)): plak(m, 'licht', b, [(c[0]+a, c[1]+e) for a, e in sikkel(r, op, .45)], .075, res=.09, af=lambda u, v, w, y=y: V((x*(SCH[0]+u), SCH[1]+y+w, SCH[2]+v)), extra=.08)
        K_ = [A(1.0+.46*(1-.86*i/29)*c_(.6+i/29*9.2), .16+.27*(1-.86*i/29)*s_(.6+i/29*9.2)) for i in range(30)]; m.buis('krul', VB, [A(.3, .1), A(.62, .4), A(1.0, .5)]+K_, [(.03, .08), (.045, .08), (.055, .08)]+[(.06-.0006*i, .08) for i in range(30)], 8, op=(0, 1, 0), extra=[.0]*3+[.012*i for i in range(30)])   # lichte nevelkrul
        for u, v, r in ((.92, .68, .11), (1.86, 1.0, .1), (1.72, .5, .09), (1.2, 1.08, .07), (.6, .42, .06)): ster(m, 'licht', VB, A(u, v), r, dik=.085, binnen=.32, extra=.15)
        for u, v in ((.36, -.42), (.98, -.6)): ster(m, 'licht', 'onderv'+z, A(u, v, .1), .08, dik=.085, binnen=.35, extra=.15)
        # linten met een ster aan het eind
        for naam, T, r, e, rs in (('linta', LA, .085, (2.28, .66), .2), ('lintb', LB, .135, (1.84, .14), .26)):
            B = [f'{naam}{i}{z}' for i in (1, 2, 3)]; y = .48 if naam == 'linta' else .4; Q = glad([(a, y, b) for a, b in T], 24); D = [r*(.55+.45*s_(min(1, i/12)*math.pi/2))*(.72+.38*s_(i*.62+1.2))*(1 if i < 20 else .75-.15*(i-20)) for i in range(24)]
            m.buis('lint', B, [zij(x, p) for p in Q], [(d, .045) for d in D], 10, op=(0, 1, 0), extra=[.12*s_(i*.9) for i in range(24)]); m.buis('lila', B, [zij(x, p+V((0, 0, .55*D[i]))) for i, p in enumerate(Q)], [(d*.28, .055) for d in D], 6, op=(0, 1, 0))
            for i in (8, 13, 18): ster(m, 'licht', B, zij(x, Q[i]), .06, dik=.07, binnen=.4, extra=.2)
            ster(m, 'goud', B[-1], zij(x, (e[0], y, e[1])), rs, dik=.1, binnen=.3, lang=1.15, extra=.05)
ANIM = dict(STANDAARD, rust=dict(n=16, fps=9, richtingen=8), loop=dict(n=10, fps=11, richtingen=8), aanval=dict(n=12, fps=15, eenmalig=True))
def houding(h, naam, k, n):
    L.beweeg(h, naam, k, n); f = k/n*math.tau; t = k/max(1, n-1); u = k/n
    def golf(g, sl=1):                                      # de linten golven na elkaar, links en rechts gespiegeld
        for q, (a, fa) in (('linta', (1, 0)), ('lintb', (.8, 1.3))): [h.paar(f'{q}{i}', y=g*a*(.6+.3*i)*s_(sl*f-.9*i-fa)) for i in (1, 2, 3)]
    if naam == 'rust': golf(7); h.schuif('maan', z=.07*s_(f+1)); h.bij('maan', y=9*s_(f)); h.paar('spriet1', y=4*s_(2*f)); h.bij('achterlijf', x=4*s_(2*f))
    elif naam == 'loop': golf(10); h.bij('achterlijf', x=14+5*s_(2*f)); h.schuif('maan', y=.14, z=.06*s_(2*f)); h.paar('spriet1', x=-10); h.paar('spriet2', y=5*s_(2*f))
    elif naam == 'aanval': g = K(t, (0, 0), (.26, 1), (.58, -1), (1, 0)); golf(12, 2); h.paar('linta1', y=-14*max(0, -g)); h.bij('achterlijf', x=-26*max(0, -g)); h.bij('lijf', x=-14*max(0, -g)); q = K(t, (0, 1), (.28, 1.3), (.56, 1.5), (.75, 1.25), (1, 1)); h.maat('maan', q, 1, q); h.schuif('maan', y=K(t, (.28, 0), (.56, .35), (1, 0)), z=K(t, (0, 0), (.28, .3), (.56, .5), (.75, .4), (1, 0))); h.bij('maan', y=360*K(t, (.2, 0), (.7, 1)))   # de maan zwelt op en slaat mee
    elif naam == 'geraakt': g = K(t, (0, .6), (.2, 1), (.6, .4), (1, 0)); golf(9*g, 2); h.paar('spriet1', y=18*g); h.schuif('maan', y=-.1*g, z=.22*g); h.bij('maan', y=40*s_(2*math.tau*t)*(1-t)); h.bij('achterlijf', x=20*g)
    elif naam == 'winst': golf(13, 2); h.bij('maan', y=360*u); h.schuif('maan', z=.12+.1*s_(2*f)); h.maat('maan', 1.2, 1, 1.2); h.paar('spriet1', y=7*s_(4*f)); h.bij('lijf', z=10*s_(f))
    elif naam == 'slaap': b = (1-c_(f))/2; h.paar('linta1', y=-18-2*b); h.paar('lintb1', y=-38); h.paar('lintb2', y=-8); h.bij('maan', y=-28); h.schuif('maan', z=-.12+.06*b, x=.1); h.paar('spriet1', y=7); h.paar('spriet2', y=5); h.bij('achterlijf', x=-34); h.bij('onderv.L', y=-12); h.bij('onderv.R', y=12)
