"""Parelpup (drupsel), naar blender/creatures/drupsel/parelpup_ontwerp.png: een jonge zeehond met een parel op zijn kop."""
import math
from mathutils import Matrix, Vector as V
from werkplaats import ruis, spiegel
ID, NAAM = 'drupsel', 'Parelpup'
FRAME = (96, 72); PXU = 9.4; VOET = 14; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 4.2, 5.8
# lijn, donker, midden, licht, hoogste licht
PRENTMAAT = (64, 48)
KLEUR = dict(blauw='010b49 1c5cce 2e85f0 62befd c4f1ff', vin='010b49 1c5cce 2c82f2 46ccfd d8fdff', wit='1d2a6b acb6d3 d8d8e0 f8f3e9 ffffff', parel='3a2a6e b3a5e4 dcc6f2 f9ecfe ffffff', wenk='acb6d3 d8d8e0 f8f3e9 f8f3e9 ffffff', neus='010b49 010d54 022e83 0b3a94 7fb0f0', roze='481654 be5484 cb608f fa93ab fdb4c5',
             lijn='010b49 010b49 010b49 010b49 010b49', snor='010b49 010b49 010b49 010b49 010b49', oogl='010b49 011a62 01206e 0a3a94 1b62c4', irisl='012276 0b62c0 1590dc 35c4f6 9deeff', glansl='ffffff ffffff ffffff ffffff ffffff')
KLEUR |= {k[:-1]+'r': KLEUR[k] for k in ('oogl', 'irisl', 'glansl')}
TOON = (.42, .73, .99); HUID = 'blauw'; LIJN = '010b49'; DRAADKLEUR = '010b49'; PLOOI = .3; ZACHT = ('wit',); DRAAD = ('snor',); NAAD = [('vin', ('blauw', 'wit'))]; GEWICHT = dict(wenk=2.2, neus=2, roze=1.5, lijn=1.9, parel=1.2)
OOGDELEN = dict(L=('oogl', 'irisl', 'glansl'), R=('oogr', 'irisr', 'glansr')); OOGMAAT = (7, 8); OOGKLEUR = '010b49 ffffff 01206e 1590dc 46d8fd'
SNUIT = dict(delen=('lijn', 'neus', 'roze'), onder='wit', breed=9, kleur=dict(H='7fb0f0', N='010b49', R='be5484', P='fa93ab'))
SNUITPATROON = dict(open=['...HNN...', '...NNN...', '.N..N..N.', '.NNNNNNN.', '.NRRRRRN.', '..NPPPN..', '...NNN...'], groot=['...HNN...', '...NNN...', '.N..N..N.', '.NNNNNNN.', '.NRRRRRN.', '.NPPPPPN.', '..NPPPN..', '...NNN...'], dicht=['...HNN...', '...NNN...', '.N..N..N.', '..NN.NN..'])   # brede open lach
SPINE = ['heup', 'romp', 'borst', 'kop']
BOT = spiegel({'wortel': ((0, 0, 0), (0, 0, .6), None), 'romp': ((0, .7, .85), (0, -.5, .95), 'wortel'), 'borst': ((0, -.5, .95), (0, -.6, 1.8), 'romp'), 'kop': ((0, -.6, 1.85), (0, -.5, 3.6), 'borst'), 'heup': ((0, .7, .85), (0, 1.7, .55), 'wortel'), 'staart': ((0, 1.7, .55), (0, 2.1, .4), 'heup'),
    'parel': ((0, -.9, 3.6), (0, -.95, 4.1), 'kop'), 'kaak': ((0, -1.3, 2.3), (0, -1.85, 2.15), 'kop'), 'oog.L': ((.72, -1.4, 2.8), (.8, -1.75, 2.8), 'kop'), 'achtervin.L': ((.15, 2.0, .4), (.95, 3.0, .2), 'staart'), 'vin.L': ((.95, -.65, 1.0), (1.55, -.2, .45), 'borst'), 'vintip.L': ((1.55, -.2, .45), (2.1, .45, .12), 'vin.L')})
SNOR = [(x, dz, l) for x in (1, -1) for dz, l in ((.16, 0), (-.08, 1), (-.32, 2))]
DRAAIMEE = {'oog.L': (0,)*6+((46, 0, 1, (.3, .44, 0)), 0), 'oog.R': (0, 0, (-46, 0, 1, (-.3, .44, 0)))+(0,)*5}   # opzij schuift het oog mee naar de wang, zodat je het hele ronde oog ziet
DRADEN = [('kop', (x*1.0, -1.42, 2.33+dz), (x*1.62, -1.45, 2.4+dz*1.9)) for x, dz, l in SNOR]

def bouw(m):
    def huid(p):                                          # wit: onderkant van het gezicht, borst en buik
        j = ruis(p, 2.2)*.07; x = abs(p.x)
        if p.z > 1.72: return 'wit' if ((p.y+1.55)/1.08)**2+((p.z-2.08)/.62)**2 < 1+j and p.z < 2.5+.34*max(0, 1-x/.34)-.12*max(0, x-.5)+j else 'blauw'
        return 'wit' if (p.y < -.75+j and x < .62+.22*min(1, p.z/1.1)+j) or (p.z < .22+j and x < .8) else 'blauw'
    def tint(p):                                          # golvende vlekken en glansplekken uit het ontwerp
        g = lambda c, r: math.exp(-((V(p)-V(c)).length/r)**2)
        return .2*ruis(p, 1.4)+.05*ruis(p, 4)+.24*g((.62, -.5, 3.7), .32)+.24*g((.2, 1.0, 1.85), .38)-.16*max(0, 1-p.z/1.3)-.12*max(0, p.y+.1)*(p.z > 1.9)
    m.lijf([((0, -.5, 2.72), (1.36, 1.27, 1.14)), ((0, -1.1, 2.3), (.72, .72, .55)), ((.5, -.8, 2.18), (.8, .74, .54)), ((-.5, -.8, 2.18), (.8, .74, .54)), ((0, -.5, 1.5), (1.14, .98, .85)), ((0, -.45, .88), (1.36, 1.02, .88)), ((0, .35, .9), (1.24, 1.05, .9)), ((0, 1.1, .74), (.95, .9, .72)), ((0, 1.75, .5), (.55, .5, .42))], huid, SPINE, tint)
    for x, z in ((1, '.L'), (-1, '.R')):
        # voorvin: smal bij de schouder, breed en plat aan het eind, donker met lichte punt en teenribbels
        def rand(p, x=x): u = abs(p.x); return -.3+.38*max(0, min(1, (u-1.5)/.55))+.1*max(0, min(1, (u-1.6)/.3))*math.sin(11*(p.y-.5*u))+.08*ruis(p, 3)
        P = [V((x*q[0], q[1], q[2])) for q in ((.85, -.62, 1.2), (1.12, -.6, 1.0), (1.4, -.48, .8), (1.7, -.26, .6), (1.98, .04, .46), (2.2, .32, .36), (2.3, .45, .33))]
        m.buis('vin', lambda p, z=z: ['vin'+z, 'vintip'+z], P, [(.38, .24), (.56, .27), (.72, .23), (.84, .18), (.84, .15), (.66, .12), (.3, .06)], 20, op=(x*.4, -.6, .75), extra=rand)
        Q = [V((x*q[0], q[1], q[2])) for q in ((.1, 1.88, .46), (.45, 2.2, .42), (.85, 2.5, .36), (1.2, 2.74, .32), (1.4, 2.88, .3))]
        m.buis('vin', 'achtervin'+z, Q, [(.24, .24), (.48, .27), (.66, .25), (.62, .2), (.24, .1)], 18, op=(0, .1, 1), extra=lambda p: -.14+.3*max(0, min(1, (abs(p.x)-.75)/.45)))
        # oog: bol met iris onderin en twee glansjes, daarboven een licht wenkbrauwtje
        o = 'oog'+z; e = 'l' if x > 0 else 'r'; D = Matrix.Rotation(x*.5, 3, 'Z'); C = m.voor(x*.71, 2.82, -.05)
        for n, u, w in (('oog', (0, 0, 0), (.37, .15, .42)), ('iris', (0, -.06, -.13), (.27, .125, .24)), ('glans', (-.09, -.13, .15), (.12, .05, .13)), ('glans', (.12, -.14, -.22), (.055, .04, .055))): m.bol(n+e, o, C+D@V(u), w, D, 16)
        m.bol('wenk', 'kop', m.voor(x*.58, 3.42, -.03), (.21, .1, .12), D, 12, .2)
        m.buis('lijn', 'kop', [m.voor(x*q, 2.42-.11*math.sin(q/.42*math.pi), .01) for q in (0, .1, .21, .32, .42)], [.045]*5, 6)
    m.bol('neus', 'kop', m.voor(0, 2.63, 0), (.2, .14, .14), n=14, extra=.15); m.buis('lijn', 'kop', [m.voor(0, 2.54, .02), m.voor(0, 2.4, .02)], [.045, .045], 6)
    m.ankers['snuit'] = m.voor(0, 2.72)
    C = m.voor(0, 2.17, -.03); m.bol('lijn', 'kaak', C, (.31, .13, .23), n=14); m.bol('roze', 'kaak', C-V((0, .06, .03)), (.23, .11, .16), n=14, extra=.1)
    m.bol('parel', 'parel', (0, -.98, 3.78), .38, n=24)
    for b, p, q in DRADEN: m.buis('snor', b, [p, V(p).lerp(V(q), .5)+V((0, 0, -.03)), q], [.03, .025, .012], 5)

ANIM = dict(rust=dict(n=16, fps=6, richtingen=8), loop=dict(n=8, fps=11, richtingen=8), aanval=dict(n=8, fps=15, eenmalig=True), geraakt=dict(n=6, fps=13, eenmalig=True), winst=dict(n=10, fps=12), slaap=dict(n=8, fps=4, gespiegeld=True))
PRENT = [0, 1, 14, 14, 15, 0]                             # frames uit rust voor het portretje in de menu's
S, C = math.sin, math.cos
def tussen(rij, k): return rij[k]
def houding(h, naam, k, n):
    f = k/n*math.tau; d, p = h.draai, h.paar
    if naam == 'rust':                                    # ademen, knipperen, nieuwsgierig links en rechts kijken
        a = (1-C(2*f))/2; kijk = [0, 0, 0, 10, 22, 24, 24, 16, 0, -14, -22, -24, -24, -12, 0, 0][k]; scheef = [0, 0, 0, 0, 3, 7, 7, 3, 0, 0, -3, -7, -7, -2, 0, 0][k]
        h.maat('borst', 1+.022*a, 1+.022*a, 1+.012*a); d('borst', x=-1.5*a); d('kop', x=1.5*a-(3 if abs(kijk) > 20 else 0), y=scheef, z=kijk); h.schuif('kop', z=.05*a); d('parel', y=-scheef*.5); p('vin', y=1.5*a); d('heup', z=3*S(f)); p('achtervin', y=-7*max(0, S(2*f-1))); h.ogen = {2: 'dicht', 8: 'dicht', 9: 'half'}.get(k, 'open')
    elif naam == 'loop':                                  # voorvinnen reiken en trekken, daarna golft het lijf erachteraan
        s, c = S(f), C(f); d('romp', x=-6*S(f)+1); d('borst', x=-7*S(f-.5)); d('kop', x=10*S(f-.35)+1, z=3*S(f)); h.schuif('kop', z=.1*S(f-.9)); d('heup', x=-8*S(f-1.7)+4); d('staart', x=-13*S(f-2.3)+4); p('achtervin', x=-16*S(f-2.9), z=9*S(f-2.6))
        h.schuif('wortel', y=-.13*S(f+.7)); p('vin', x=6*s, y=-18*max(0, s)-7, z=-14-32*c); p('vintip', y=-18*max(0, S(f-.5))-2, z=-9*C(f-.6)); h.maat('wortel', 1-.03*c, 1+.06*c, 1-.03*c); d('parel', x=8*S(f-1.4)); h.zweef = .13*max(0, S(f-.4)); h.ogen = 'open'
    elif naam == 'aanval':                                # inkruipen, afzetten, gestrekt duiken, op de buik landen
        T = tussen; h.schuif('wortel', y=T([.3, .5, -.15, -.75, -1.0, -.8, -.4, 0], k)); h.zweef = T([0, 0, .8, 1.45, .7, 0, 0, 0], k); d('romp', x=T([6, 9, -20, -6, 12, 4, -2, 0], k)); d('borst', x=T([10, 15, 14, 30, 30, 14, 2, 0], k)); d('kop', x=T([-8, -12, 6, 10, 6, -6, -4, 0], k)); d('heup', x=T([-8, -12, 14, 10, -12, -4, 0, 0], k)); d('staart', x=T([-14, -22, 22, 8, -26, -10, 0, 0], k)); p('achtervin', x=T([-8, -12, 24, 6, -30, -12, 0, 0], k))
        p('vin', y=T([4, 6, -30, -14, 4, 2, 0, 0], k), z=T([-10, -18, 24, 40, 34, 4, 0, 0], k)); p('vintip', y=T([0, 0, -18, -6, 4, 0, 0, 0], k), z=T([0, 0, 16, 24, 16, 0, 0, 0], k)); q = T([.92, .84, 1.16, 1.22, 1.12, .9, .98, 1], k); h.maat('wortel', 1/q**.5, q, 1/q**.5 if q > 1 else .93); h.maat('kaak', T([.7, .5, 1.2, 1.35, 1.35, 1.1, 1, 1], k), 1, T([.5, .3, 1.3, 1.5, 1.5, 1.1, 1, 1], k)); d('parel', x=T([4, 8, -14, -8, 14, 8, 0, 0], k)); h.ogen = T(['half', 'half', 'open', 'open', 'open', 'knijp', 'open', 'open'], k); h.snuit = T(['dicht', 'dicht', 'groot', 'groot', 'groot', 'open', 'open', 'open'], k)
    elif naam == 'geraakt':                               # schok naar achteren, ogen dicht, natrillen
        T = tussen; h.schuif('wortel', y=T([.35, .7, .6, .4, .2, 0], k)); d('romp', x=T([-10, -17, -12, -4, 2, 0], k)); d('borst', x=T([-8, -13, -8, 2, 3, 0], k)); d('kop', x=T([-14, -20, -4, 8, 5, 0], k), y=T([6, 12, -9, 6, -3, 0], k), z=T([8, 14, -6, 4, 0, 0], k)); d('heup', x=T([10, 14, 8, 2, 0, 0], k)); d('staart', x=T([16, 26, 10, -4, 0, 0], k)); p('achtervin', x=T([10, 20, 6, 0, 0, 0], k))
        p('vin', y=T([-22, -34, -18, -6, 0, 0], k), z=T([-24, -36, -20, -8, 0, 0], k)); p('vintip', y=T([-12, -20, -8, 0, 0, 0], k)); d('parel', x=T([-10, 14, -10, 6, -3, 0], k)); h.maat('wortel', 1, T([.92, .9, .96, 1.02, 1, 1], k), T([1.05, 1.06, 1, .97, 1, 1], k)); h.maat('kaak', T([1.1, 1.2, .8, .6, .8, 1], k), 1, T([.9, 1, .5, .3, .7, 1], k)); h.ogen = T(['knijp', 'knijp', 'knijp', 'knijp', 'half', 'open'], k); h.snuit = T(['groot', 'groot', 'dicht', 'dicht', 'dicht', 'open'], k); h.zweef = T([.12, .18, 0, 0, 0, 0], k)
    elif naam == 'winst':                                 # inveren, hoog opspringen met klappende vinnen, landen en nog een hupje
        T = tussen; h.zweef = T([0, .45, .95, 1.1, .85, .3, 0, .22, .25, 0], k); q = T([.86, 1.1, 1.06, 1, 1.02, 1.08, .84, 1.03, 1.0, .92], k); h.maat('wortel', 1/q**.5, 1/q**.5, q); d('romp', x=T([2, -14, -18, -16, -14, -8, 2, -5, -5, 0], k)); d('borst', x=T([4, -6, -8, -8, -6, -2, 5, -2, -2, 0], k)); d('kop', x=T([4, 6, 8, 9, 8, 4, 2, 2, 2, 2], k), y=T([0, 4, 8, 6, 2, 0, 0, -6, -6, 0], k)); d('heup', x=T([-2, 14, 20, 18, 12, 6, -4, 4, 4, 0], k)); d('staart', x=T([0, 14, 20, 16, 4, -6, -6, 4, 4, 0], k))
        p('achtervin', x=T([0, 8, -14, 10, -14, 0, 0, 6, -6, 0], k)); p('vin', y=T([6, -30, -52, -34, -54, -28, 6, -18, -22, 0], k), z=T([0, -10, -16, -10, -16, -8, 0, -6, -6, 0], k)); p('vintip', y=T([0, -14, -26, 8, -26, 6, 0, -8, -4, 0], k)); d('parel', x=T([0, 10, 4, -6, -10, -8, 10, 0, -4, 0], k)); h.maat('kaak', 1.12, 1, 1.2); h.ogen = 'blij'; h.snuit = 'groot'
    elif naam == 'slaap':                                 # opgekruld: kop laag op de vinnen, staart ernaast, heel rustig ademen
        a = (1-C(f))/2; h.draai('wortel', z=52); d('borst', x=52, z=-30); h.wereld('kop', x=-19-1.5*a, y=6, z=-44); h.schuif('kop', y=-1.2+.04*a, z=-.5+.02*a); d('heup', z=62); d('staart', z=62); p('achtervin', z=-24)
        p('vin', x=-50, y=-14, z=-38); p('vintip', z=-20); h.maat('vin.L', .8, .8, .8); h.maat('vin.R', .7, .7, .7); h.maat('romp', 1+.035*a, 1, .96+.06*a); h.maat('heup', 1+.03*a, 1, 1+.05*a); h.maat('kaak', .1, .1, .1); h.ogen = 'dicht'; h.snuit = 'dicht'
