"""Staalkever, naar blender/creatures/staalkever/staalkever_ontwerp.png: vliegend hert van staal en koper. De twee grote kaken draaien per kijkrichting naar de camera, zodat hun sikkelvorm altijd leest."""
from anatomie import *
from klinklarf import schaal, schild, nagel, hoorn, oogvorm
ID, NAAM = 'staalkever', 'Staalkever'
FRAME = (144, 116); PXU = 17.2; VOET = 22; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 4.4, 5.8
KLEUR = dict(huid='07040f 0a041e 1a0f3e 302359 473765', staal='07040f 7a6d8e 9c93aa bcb7c4 ebe8ea', staald='07040f 302359 473765 5c4d79 9c93aa', koper='250c16 79230d a43e10 de721d f5b065', kaak='07040f 5c4d79 9c93aa bcb7c4 ebe8ea', diep='020104 07040f 0a041e 10072f 1a0f3e', gloed='491115 c45a1a f9ab2c ffc84a ffe9a0') | oogkleuren('250c16', 'f9ab2c')
TOON = (.42, .72, .97); HUID = 'huid'; LIJN = DRAADKLEUR = '07040f'; PLOOI = .28; ZACHT = (); DRAAD = (); DRADEN = []; NAAD = [('kaak', ('huid', 'staal', 'staald', 'koper')), ('staal', ('huid', 'staald'))]; GEWICHT = dict(koper=1.3)
globals().update(oogset('streng', '250c16', 'ffffff', '79230d', 'f08a1a', 'ffd04a'))
globals().update(oogvorm(5, 4, open=['BB...', 'BCCB.', 'BCWCB', '.BBBB'], half=['.....', 'NNNN.', 'BCCCB', '.NBBN'], dicht=['.....', '.....', 'BNNNB', '.BBB.'], blij=['.....', '.BBB.', 'BN.NB', '.....'], knijp=['BB...', '.BBB.', '.BBB.', 'BB...']))
L = Kruiper(midden=(.4, 1.35), kop=(-1.2, 1.55), kruin=(-2.0, 1.75), poten=[((.85, -.85, 1.2), (1.15, -1.25, 1.12), (1.38, -1.75, .1)), ((1.15, .2, 1.2), (1.85, .2, 1.15), (2.4, .15, .1)), ((1.05, 1.3, 1.15), (1.6, 1.75, 1.1), (2.05, 2.35, .1))], pas=.95, til=.36, aanval='ram', zwaar=.35, intrek=.25, extra={'hoorn.L': ((.52, -1.72, 1.95), (.95, -1.72, 3.3), 'kop'), 'dek.L': ((.1, -.3, 2.6), (.6, 1.6, 2.6), 'lijf')})
BOT, VOETEN = L.BOT, L.VOETEN; NAVEER = {}; PAS = round(L.pas/L.duty*PXU/58, 3)   # de spitse poten hebben geen voetvlak om te meten
HK = (0, -30, -72, 40, 0, -40, 72, 30); KL = (0, 5, 15, 0, 0, 0, 15, 5); DRAAIMEE = {'hoorn.L': [(a, k) for a, k in zip(HK, KL)], 'hoorn.R': [(a, -k) for a, k in zip(HK, KL)]}   # opzij wijken de kaken uiteen
def stalenpoot(m, i, x, z, G, r):
    a, b, c = (V(q) for q in G); P = [zij(x, p) for p in (a, a.lerp(b, .3), a.lerp(b, .62), a.lerp(b, .95), b.lerp(c, .18), b.lerp(c, .3), b.lerp(c, .42), b.lerp(c, .5), b.lerp(c, .7), V((c.x, c.y, 0)))]; q = 12
    m.buis(['staald']*q+['koper']*2*q+['staal']*2*q+['koper']*2*q+['kaak']*2*q+['koper', 'kaak'], [f'dij{i}{z}', f'scheen{i}{z}', f'voet{i}{z}'], P, [r*1.1, r*1.45, r*1.45, r*1.0, r*1.0, r*1.3, r*1.3, r*1.05, r*.8, .02], q, op=(0, 1, 0), extra=[-.1, .1, .05, .0, 0, .1, .05, .1, .05, 0])
def bouw(m):
    m.lijf([((0, .5, 1.45), (1.5, 1.75, .62)), ((0, -.9, 1.5), (.95, .7, .5)), ((0, 1.7, 1.25), (.9, .75, .5))], lambda p: 'staald' if p.y > 1.2 and (p.z*3.2) % 1 < .6 else 'huid', 'lijf', voxel=.085); m.buis('huid', 'lijf', [(0, .1, 1.1), (0, .15, .75), (0, .2, .4)], [.5, .3, .03], 10); m.buis('staald', 'lijf', [(0, 1.7, 1.1), (0, 1.9, .75), (0, 1.95, .42)], [.55, .32, .03], 10)
    def onder(t, a): u = t*math.pi/2; c, s = c_(a), s_(a); return (1.88*c*s_(u)**.8, .82+1.68*s*s_(u)**.8, 1.48+.55*max(0, -s)+(2.5-1.48-.55*max(0, -s))*c_(u)**.8)
    N0 = len(m.v); schaal(m, 'staald', 'koper', 'lijf', onder, rim=.9)
    for x, z in kant:                                     # twee dekschilden die apart open kunnen
        def dek(t, a, x=x):
            u = t*math.pi/2; c, s = c_(a), s_(a); zr = 1.9+.62*max(0, -s)**2-.12*max(0, s); X = 1.76*c*s_(u)**.78; p = V((X, .85+(1.58 if s > 0 else 1.38)*s*s_(u)**.78, zr+(3.08-zr)*c_(u)**.75)); return V((x*max(.012, x*p.x), p.y, p.z))
        schaal(m, 'staal', 'koper', 'dek'+z, dek, rim=.88, naad=lambda p: abs(p.x) < .13, extra=lambda p: .03)
        for t, a in ((.5, 80), (.72, 20), (.72, -45), (.7, 55), (.78, 100)): a = math.radians(a); p = V(dek(t, a if x > 0 else math.pi-a)); nagel(m, 'dek'+z, p+V((0, 0, .03)), .1)
    def hals(t, a): u = t*math.pi/2; c, s = c_(a), s_(a); zr = 1.72+.25*max(0, -s); return (1.32*c*s_(u)**.75, -.78+.78*s*s_(u)**.8, zr+(2.52-zr)*c_(u)**.8)
    schaal(m, 'staal', 'koper', 'lijf', hals, rim=.86, naad=lambda p: abs(p.x) < .1 and p.z > 1.9)
    for i in range(N0, len(m.v)): v = m.v[i]; g = 1+.1*max(0, min(1, (2.4-v.z)/.9)); m.v[i] = V((v.x*g, .5+(v.y-.5)*g, 1.45+(v.z-1.45)*.72))   # de camera kijkt van boven: platter en breder, dan steken de kaken boven het schild uit
    # kop: donker met een stalen voorhoofd en een koperen snavel
    def hoofd(p):
        if p.y > -1.25: return 'huid'
        v = p.z-(1.32+.75*abs(p.x)); return 'huid' if v < 0 else 'koper' if v < .19 else 'staal' if p.z > 1.6 and abs(p.x) < .17 else 'huid'
    m.lijf([((0, -1.55, 1.62), (.78, .55, .44)), ((0, -1.92, 1.48), (.42, .42, .32)), ((0, -2.1, 1.3), (.2, .22, .22))], hoofd, 'kop', lambda p: .05, voxel=.05, glad=8)
    ogen(m, .55, 1.73, .25, .21, draai=.6, uit=.02, scheef=8)
    for x, z in kant:
        m.buis('koper', ['kop'], [(x*.42, -1.66, 1.8), (x*.55, -1.72, 1.98), (x*.62, -1.72, 2.1)], [.2, .22, .16], 12, extra=.06); m.bol('koper', 'kop', (x*.78, -1.4, 1.72), (.12, .2, .2), n=12)
        hoorn(m, 'kaak', 'hoorn'+z, x, [(.55, -1.72, 1.98), (1.02, -1.72, 2.4), (1.26, -1.72, 3.0), (1.04, -1.72, 3.6), (.46, -1.72, 3.95)], [.2, .31, .3, .2, .02], ((.16, .34), (.42, .4), (.62, .32)), .4, extra=.03, binnen='staald')
        for i, g in enumerate(L.poten_, 1): stalenpoot(m, i, x, z, g, .165)
ANIM = dict(STANDAARD)
def houding(h, naam, k, n):
    L.beweeg(h, naam, k, n); f = k/n*math.tau; t = k/max(1, n-1); u = k/n; a = (1-c_(2*f))/2; kaak = lambda g: h.paar('hoorn', y=g); dek = lambda g: h.paar('dek', y=-.55*g, x=.5*g, z=.5*g)
    if naam == 'rust': kaak(2*a-9*max(0, s_(3*f))*(.5 < u < .95)); dek(1.5*a)
    elif naam == 'loop': kaak(2*s_(2*f)); h.bij('kop', y=2*s_(f))
    elif naam == 'aanval': kaak(K(t, (0, 0), (.28, 17), (.48, 19), (.6, -17), (.75, -13), (1, 0))); dek(K(t, (0, 0), (.3, 16), (.6, 4), (1, 0))); h.bij('kop', x=K(t, (0, 0), (.3, -6), (.62, 14), (.82, -5), (1, 0)))   # kaken open, stoten, dichtklappen
    elif naam == 'geraakt': g = K(t, (0, .5), (.25, 1), (.6, .5), (1, 0)); kaak(-10*g); dek(9*s_(5*math.pi*t)*(1-t)); h.bij('lijf', y=6*s_(3*math.pi*t)*(1-t))
    elif naam == 'winst': kaak(9*s_(4*f)); dek(16+7*s_(8*f)); h.bij('kop', x=-6)                                     # schilden open en zoemen
    elif naam == 'slaap': b = (1-c_(f))/2; kaak(-12); dek(1.5*b); h.schuif('kop', y=.22, z=-.02)
