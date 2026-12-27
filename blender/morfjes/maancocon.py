"""Maancocon, naar blender/creatures/maancocon/maancocon_ontwerp.png: een zwevende cocon van nachtzijde met gouden banden, kleine vleugels en geen gezicht. De sikkelmaan en de ster op zijn buik ademen en flitsen."""
from sterrups import *
from mompel import _lijn
ID, NAAM = 'maancocon', 'Maancocon'
FRAME = (136, 144); PXU = 18.2; VOET = 24; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 5.2, 4.8
KLEUR = dict(zijde='190637 2c0c61 3f1784 52239f 773dd1', goud='42194a b45b5c e8893c fbb855 fcd678', maan='6a2a3a d87849 f7a94c fcc862 fff0c0', vleugel='220950 5d29af 773dd1 8f5cf0 b48af0', zoom='2c0c61 a177f2 c19fed e0ccf2 f4e8fb', gloor='642e5c d5a59a f3cfae fbe1b3 fff4dc', stip='2c0c61 a97cb6 c19fed e0ccf2 ffffff', flits='90444d fcd678 ffe9a0 fff6d0 ffffff') | oogkleuren('190637', 'fcd678')
TOON = (.4, .66, .95); HUID = 'zijde'; LIJN = DRAADKLEUR = '190637'; PLOOI = .3; ZACHT = (); DRAAD = (); DRADEN = []; NAAD = [('goud', ('zijde',)), ('maan', ('zijde', 'goud'))]; GEWICHT = dict(goud=1.35, maan=1.6, stip=2.2, flits=1.5, gloor=1.2); SNUIT = None
globals().update(oogset('rond', '190637', 'ffffff', '2c0c61', 'fbb855', 'fcd678'))      # geen gezicht: de ogen worden nooit gemodelleerd en dus nooit gestempeld
SCH = (.92, .12, 2.55)
L = Zwever(midden=(0, 2.4), borst=(0, 3.4), kop=(0, 4.2), kruin=(0, 4.78), vleugel=[SCH, (1.5, .12, 2.95), (2.1, .12, 3.35)], zweef=.4, slagen=4, uitslag=20, vouw=0, slaaphoek=-22, aanval='stoot',
           extra={'onder': ((0, 0, 1.9), (0, 0, .3), 'lijf'), 'maan': ((0, -1.0, 3.35), (0, -1.0, 3.8), 'lijf'), 'ster': ((0, -1.02, 1.98), (0, -1.02, 2.4), 'lijf'), 'flits': ((0, -1.0, 1.98), (0, -1.0, 2.4), 'lijf'), 'onderv.L': (SCH, (1.5, .12, 1.8), 'vleugel1.L')})
BOT, VOETEN = L.BOT, L.VOETEN; tussen(BOT, 'schouder', 'vleugel1'); DRAAIMEE = beide('schouder', (0, -14, (106, -12), (16, 0), 0, (-10, 0), (74, -8), (26, 0))); NAVEER = {'onder': (2.4, .35, 7)} | veren(BOT, 'onderv', 4, .4, 14, 1)
PROF = [(.26, .06), (.5, .24), (.85, .55), (1.3, .84), (1.9, 1.02), (2.5, 1.07), (3.05, 1.0), (3.5, .8), (3.9, .5), (4.2, .24), (4.4, .07)]
def straal(z): P = glad([(a, b, 0) for a, b in PROF], 60) if not hasattr(straal, 'P') else straal.P; straal.P = P; return max(.03, next((a.y+(b.y-a.y)*(z-a.x)/max(1e-6, b.x-a.x) for a, b in zip(P, P[1:]) if z <= b.x), .06))
def huls(a, z, uit=0): r = straal(z)+uit; return V((s_(a)*r, -c_(a)*r, z))
def zacht(p): g = K(p.z, (.5, 1), (2.3, 0)); return {'onder': g, 'lijf': 1-g} if 0 < g < 1 else {'onder' if g else 'lijf': 1}
def bouw(m):
    N, Q = 72, 44; plooi = lambda a, z: s_(7*a+1.5*z+.5*s_(2*z)); vs, ex = [], []
    for i in range(Q+1):
        for j in range(N): z = .26+4.14*i/Q; a = j/N*math.tau; w = plooi(a, z); vs.append(huls(a, z, .05*w*min(1, straal(z)*1.5))); ex.append(.16*w-.04)
    m.erbij(vs, [[i*N+j, i*N+(j+1) % N, (i+1)*N+(j+1) % N, (i+1)*N+j] for i in range(Q) for j in range(N)], 'zijde', zacht, ex)
    band = lambda P, r=.1: m.buis('goud', zacht, [huls(q.x, q.y, .06) for q in glad([(a, z, 0) for a, z in P], 26)], [(r, r*.6)]*26, 8, op=(0, 0, 1), extra=.05)
    def lint(P, x, r=.085):                                # band plat op de huls
        pts = glad([(x*a, z, 0) for a, z in P], 28); m.buis('goud', zacht, [huls(q.x, q.y, .06) for q in pts], [r]*28, 8, extra=.04)
    pi = math.pi
    for x in (1, -1):
        # banden lopen in vloeiende bogen naast elkaar en komen onder de vleugel samen, zonder ruitpatroon
        lint([(.4, 3.42), (.95, 3.2), (1.35, 2.85), (1.6, 2.6)], x); lint([(0, 3.02), (.3, 2.66), (.85, 2.42), (1.35, 2.1), (1.8, 1.6), (2.4, 1.25), (pi, 1.05)], x)
        lint([(1.3, 2.13), (1.1, 1.78), (.65, 1.45), (.25, 1.3), (0, 1.06)], x); lint([(.62, 1.44), (1.05, 1.3), (1.5, .98), (2.0, .66), (2.6, .46)], x)
        lint([(pi, 4.05), (2.8, 3.62), (2.2, 3.2), (1.6, 2.6)], x); lint([(pi, 3.3), (2.8, 2.86), (2.25, 2.55), (1.7, 2.35)], x); lint([(pi, 2.5), (2.85, 2.1), (2.4, 1.75), (1.95, 1.47)], x); lint([(0, 4.3), (.45, 3.85), (.42, 3.55)], x, .05)
    lint([(0, 1.06), (0, .7), (0, .36)], 1); lint([(pi, 1.06), (pi, .7), (pi, .36)], 1); lint([(pi, 4.05), (pi, 4.2), (pi, 4.36)], 1)
    m.buis('goud', 'onder', [(0, 0, .46), (0, 0, .34), (0, 0, .24), (0, 0, .14), (0, 0, .0)], [.1, .19, .17, .09, .02], 14, extra=.05)
    m.bol('goud', 'kop', (0, 0, 4.36), .1, n=10)
    for g in ((0, -1, 0), (1, 0, 0)): ster(m, 'maan', 'kop', (0, 0, 4.55), .27, n=g, dik=.1, binnen=.36)
    # blikvangers: sikkel en ster, met een flits die normaal in de cocon verborgen zit
    plak(m, 'maan', 'maan', sikkel(.52, 90, .5), .09, res=.12, af=lambda u, v, w: huls(u*1.02, 3.36+v, .1+w)+V((0, -.02, 0)), extra=lambda u, v: -.1+.2*(v > -.3))
    ster(m, 'maan', 'ster', (0, -1.16, 1.98), .5, dik=.14, binnen=.3, lang=1.12, extra=-.04); ster(m, 'flits', 'flits', (0, -1.13, 1.98), .74, dik=.06, binnen=.16, draai=0); ster(m, 'flits', 'flits', (0, -1.12, 1.98), .46, dik=.05, binnen=.2, draai=math.pi/4)
    import random; R = random.Random(4)
    for a, z in ((.5, 3.0), (-.62, 2.95), (.42, 1.5), (-.5, 1.62), (.72, 2.1), (-.75, 2.2), (0, 2.62), (1.3, 3.3), (-1.3, 3.2), (1.5, 1.95), (-1.5, 1.9), (2.0, 3.5), (-2.0, 3.55), (2.6, 2.9), (-2.6, 2.95), (pi, 2.25), (2.75, 2.1), (-2.75, 2.1), (1.95, 2.55), (-1.95, 2.5), (pi, 3.6), (1.0, 1.2), (-1.0, 1.25), (pi, 1.55)): q = huls(a, z, .06); ster(m, 'stip', zacht(q) if False else 'lijf' if z > 1.6 else zacht(q), q, .085+.03*R.random(), n=(s_(a), -c_(a), 0), dik=.03, binnen=.4, extra=.1)
    for x, z in kant:
        af = lambda u, v, w: V((x*(SCH[0]+u), SCH[1]+w, SCH[2]+v))
        def vleugel(om, hart, bot, y):
            om = [(p.x, p.y) for p in glad([(*p, 0) for p in om+om[:1]], 33)[:-1]]; dicht = om+om[:1]
            def kleur(u, v): return 'gloor' if _lijn((u, v), hart) < .075 else 'zoom' if _lijn((u, v), dicht) < .075 else 'vleugel'
            plak(m, kleur, bot, om, .035, res=.045, extra=lambda u, v: .22*s_(9*(v-.6*u))+.02, af=lambda u, v, w: af(u, v, w+y))
        vleugel([(-.05, -.06), (.28, .4), (.72, .7), (1.24, .84), (1.18, .42), (.92, .06), (.5, -.14)], [(.1, .02), (.4, .22), (.66, .42)], ['vleugel1'+z, 'vleugel2'+z], 0); vleugel([(.0, -.05), (.42, -.14), (.68, -.42), (.68, -.9), (.42, -.72), (.16, -.4)], [(.18, -.2), (.42, -.45)], 'onderv'+z, .07)
ANIM = dict(STANDAARD)
def houding(h, naam, k, n):
    L.beweeg(h, naam, k, n); f = k/n*math.tau; t = k/max(1, n-1); u = k/n
    def licht(a, b=1, fl=0): h.maat('maan', a, 1, a); h.maat('ster', b, 1, b); q = max(.05, fl); h.maat('flits', q, max(.05, min(1, q*1.5)), q); h.schuif('flits', y=.5*(1-min(1, 2.5*q)))   # klein = weggestopt in de cocon
    if naam == 'rust': licht(1+.07*s_(f), 1+.12*s_(2*f), K(u, (.36, 0), (.46, 1), (.52, .9), (.64, 0))); h.bij('maan', y=7*s_(f)); h.bij('onder', y=5*s_(f), x=4*c_(f))
    elif naam == 'loop': h.zweef = L.zweef+.045*L.H*s_(f); licht(1+.05*s_(2*f), 1+.1*s_(2*f)); h.bij('onder', x=2+4*s_(f-1), y=5*s_(f-.8)); h.bij('lijf', z=7*s_(f)); h.bij('maan', y=9*s_(f-.6))      # het lijf dobbert een keer per lus, de vleugeltjes slaan twee keer
    elif naam == 'aanval': h.bij('lijf', z=-360*K(t, (.2, 0), (.62, 1))); licht(1, K(t, (0, 1), (.24, .8), (.62, 1.2), (1, 1)), K(t, (0, 0), (.14, .7), (.26, .1), (.52, 0), (.66, 1.25), (.84, .4), (1, 0))); h.bij('onder', x=-10*K(t, (.2, 0), (.6, 1), (1, 0)))   # draait als een tol en flitst bij de klap
    elif naam == 'geraakt': g = K(t, (0, .6), (.2, 1), (.6, .4), (1, 0)); licht(1-.25*g, 1-.4*g); h.bij('maan', y=24*s_(5*math.tau*t/2)*(1-t)); h.bij('onder', y=11*s_(2*math.tau*t)*(1-t))
    elif naam == 'winst': w = max(0, s_(2*f)); licht(1.06+.08*s_(4*f), 1.1, .5+.55*w); h.bij('lijf', z=22*s_(f)); h.bij('onder', y=12*s_(2*f)); h.bij('maan', y=12*s_(2*f))
    elif naam == 'slaap': b = (1-c_(f))/2; h.draai('lijf', x=4, y=74); h.draai('vleugel1.L', y=-88); h.draai('vleugel1.R', y=22+3*b); licht(.94+.05*b, .72+.12*b); h.bij('onder', y=2*b)      # ligt op zijn zij
