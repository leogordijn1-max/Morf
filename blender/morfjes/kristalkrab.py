"""Kristalkrab, naar blender/creatures/kristalkrab/kristalkrab_ontwerp.png: boze krab met een geode vol amber op zijn rug. De holte draait per kijkrichting naar de camera, zodat het amber altijd te zien is, ook van achteren."""
from anatomie import *
from kiezelkrab import cel, keien, koepel, schaar, duimbot, knip, knipas, krabpoot, kristal
ID, NAAM = 'kristalkrab', 'Kristalkrab'
FRAME = (140, 124); PXU = 17.7; VOET = 22; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 4.7, 5.2
KLEUR = dict(huid='190911 581a28 7f272b ab3b31 d95837', schaar='190911 7f272b ab3b31 d95837 ef8952', wit='260b15 95312f d58a62 f0a874 fbcb94', rots='190911 581a28 95312f c14735 d95837', rotsl='190911 7f272b c14735 e36d44 ef8952', rand='3d1220 c97a50 f0a874 fbcb94 f6e3c5', hol='190911 3d1220 4a1624 6d2119 903114', diep='0d050c 190911 260b15 3d1220 4a1624', amber='903114 de7a08 fcaa0d fdc52a ffe26a', amberl='903114 fcaa0d fdc52a ffdf5a fff0a8', amberd='903114 b85306 de7a08 f39a0b fcaa0d', punt='260b15 95312f d58a62 f0a874 fbcb94') | oogkleuren('0d050c', 'fcaa0d')
TOON = (.42, .72, .97); HUID = 'huid'; LIJN = DRAADKLEUR = '190911'; PLOOI = .28; ZACHT = ('wit', 'rand', 'amber', 'amberl', 'amberd'); DRAAD = (); DRADEN = []; NAAD = [('rots', ('huid', 'wit', 'schaar')), ('rotsl', ('huid', 'wit')), ('schaar', ('huid', 'wit')), ('rand', ('hol',))]; GEWICHT = dict(rand=1.3, amber=1.2, amberl=1.4)
globals().update(oogset('streng', '0d050c', 'ffffff', '0d050c', 'fcaa0d', 'ffd84a')); OOGPATROON = dict(OOGPATROON, open=['NNN...', 'CCCNN.', 'CCDDCC', '.CCCC.'], half=['......', 'NNNNN.', 'NBDDBN', '.NNNN.'])
P, T, SR = (1.2, -1.15, 1.4), (.62, -2.0, .14), .54; AS = (0, .55)                 # draaias van de geode
L = Kruiper(midden=(.3, 1.3), kop=(-.6, 1.4), kruin=(-1.2, 2.25), poten=[((.95, -.2, 1.2), (1.62, -.3, 1.5), (1.95, -.5, .1)), ((1.05, .45, 1.2), (1.98, .6, 1.52), (2.45, .8, .1)), ((.95, 1.1, 1.15), (1.65, 1.5, 1.42), (2.0, 1.85, .1))], schaar=[(.8, -.7, 1.25), (1.2, -1.0, 1.5), P, T], aanval='schaar', zwaar=.3, pas=1.38, til=.38, intrek=.3, slaapschaar=22, extra={'schelp': ((0, .4, 1.7), (0, .4, 2.7), 'lijf'), 'geode': ((0, AS[1], 2.3), (0, AS[1], 3.4), 'schelp'), 'duim.L': duimbot(P, T, SR)})
KN = knipas(P, T); BOT, VOETEN = L.BOT, L.VOETEN; NAVEER = {}
DRAAIMEE = dict(geode=(0, -14, -42, -128, 180, 128, 42, 14))
def ring(a):                                              # rand van de holte: hoog driehoekje dat naar voren leunt
    c, s = c_(a), s_(a); h = (s+1)/2; w = 1.26*(1-.68*h**1.9); g = .05*s_(5*a+1)+.04*s_(9*a); return V((c*w*(1+g), AS[1]-.98+1.55*h, 2.62+1.38*h+g*.8))
def bouw(m):
    m.lijf([((0, .4, 1.3), (1.2, 1.25, .62)), ((0, 1.5, 1.05), (.72, .6, .5))], lambda p: 'schaar' if p.y > 1.0 and (p.z*4+abs(p.x)*.6) % 1 < .55 else 'huid', 'lijf', voxel=.075)
    N0 = len(m.v); kei = lambda p, k=keien(1.55, 5, .1, .26, 0): k(p)-.1+.2*(p.z-2.35); soort = lambda p: 'rotsl' if cel(p, 1.55, 5)[1] > .72 else 'rots'
    def punt(t, a):
        u = t*math.pi/2; c, s = c_(a), s_(a); zr = 1.72-.5*s-.05*c_(3*a) if s > 0 else 1.72+.36*(-s)**2.4-.05*c_(3*a); q = V((1.74*c*s_(u)**.8, .4+(1.78 if s > 0 else 1.72)*s*s_(u)**.8, zr+(2.38-zr+.2*max(0, s))*c_(u)**.7)); e, w = cel(q, 1.55, 5); return q+(q-V((0, .4, 1.6))).normalized()*.1*min(1, e/.25)*(.3+w)
    koepel(m, soort, 'schelp', punt, extra=kei)
    # geode: rotskegel om de as, met lichte rand, donkere holte en amber
    n = 108; A = [j/n*math.tau for j in range(n)]; voetr = [V((1.5*c_(a), AS[1]+1.42*s_(a), 2.15)) for a in A]; R = [ring(a) for a in A]; M = V((0, AS[1]-.2, 3.2)); rij = []
    for i in range(21):
        t = i/20; g = []
        for v, r in zip(voetr, R): q = v.lerp(r+(r-M).normalized()*.13, t); q += V((q.x, q.y-AS[1], .15)).normalized()*.26*s_(t*math.pi); e, w = cel(q, 1.55, 8); g.append(q+(q-M).normalized()*.09*min(1, e/.25)*(.3+w)*(t < 1))
        rij.append(g)
    q = lambda i, j: i*n+j % n; m.erbij([p for g in rij for p in g], [[q(i, j), q(i, j+1), q(i+1, j+1), q(i+1, j)] for i in range(20) for j in range(n)], lambda p: 'rotsl' if cel(p, 1.55, 8)[1] > .72 else 'rots', 'geode', lambda p, k=keien(1.55, 8, .1, .26, 0): k(p)-.08+.12*(p.z-2.7))
    m.buis('rand', 'geode', [ring(a) for a in A]+[ring(0)], [.125+.03*s_(7*a) for a in A]+[.125], 8, op=(0, -.7, .7), extra=.12)
    B = V((0, AS[1]-.05, 2.62)); hol = [R, [r.lerp(B, .35)+V((0, .3, -.05)) for r in R], [r.lerp(B, .58)+V((0, .36, -.05)) for r in R], [r.lerp(B, .8)+V((0, .35, -.05)) for r in R], [B+V((0, .35, -.05))]*n]
    m.erbij([p for g in hol for p in g], [[q(i, j), q(i+1, j), q(i+1, j+1), q(i, j+1)] for i in range(4) for j in range(n)], 'hol', 'geode', lambda p: .16*s_(p.x*13)+.95*max(0, 1-(p-V((0, .75, 2.62))).length/1.15)-.12)   # het amber zet de holte in een warme gloed
    for a, b, r in (((0, .28, 2.55), (.02, .1, 3.78), .2), ((-.3, .2, 2.5), (-.6, 0, 3.32), .17), ((.3, .2, 2.5), (.58, 0, 3.24), .17), ((-.12, -.02, 2.5), (-.22, -.2, 3.0), .13), ((.14, -.02, 2.5), (.24, -.2, 2.95), .12), ((-.55, .02, 2.5), (-.82, -.15, 2.84), .11), ((.55, .02, 2.5), (.82, -.15, 2.82), .11)): kristal(m, 'geode', a, b, r)
    for i in range(N0, len(m.v)): v = m.v[i]; g = 1+.2*max(0, min(1, (2.7-v.z)/1.1)); m.v[i] = V((v.x*g, .4+(v.y-.4)*(g if v.y > .4 else 1), 1.45+(v.z-1.45)*.82))   # de camera kijkt van boven: lager en onderaan breder, dan klopt het beeld met de tekening
    # kop: brede boze krabbenkop
    m.lijf([((0, -.75, 1.68), (1.0, .72, .58)), ((0, -1.12, 1.42), (.74, .42, .34))], lambda p: 'wit' if p.y < -1.0 and p.z < 1.6-.2*abs(p.x)+.1*(abs(p.x) > .3) and abs(p.x) < .8 else 'huid', 'kop', lambda p: .06, voxel=.055, glad=9)
    ogen(m, .5, 1.74, .28, .23, draai=.5, uit=0, scheef=14)
    for x, z in kant:
        m.buis('schaar', 'kop', [(x*.12, -1.46, 1.88), (x*.42, -1.44, 2.02), (x*.82, -1.2, 2.24), (x*1.05, -.9, 2.3)], [(.09, .1), (.14, .14), (.15, .14), (.04, .04)], 10, extra=.12)
        for y, zz in ((-1.36, 2.02), (-1.38, 1.9)): m.bol('schaar', 'kop', (x*.12, y, zz), .06, n=8, extra=.2)
        for i, g in enumerate(L.poten_, 1): krabpoot(m, 'schaar', 'schaar', i, x, z, g, .215, 3, -.02)
        for q_, (p, r) in enumerate((((.82, -.62, 1.3), .27), ((1.05, -.82, 1.42), .28), ((1.2, -1.02, 1.46), .27))): m.bol('schaar', 'boven'+z if q_ < 2 else 'onder'+z, zij(x, p), r, n=12, extra=-.02)
        schaar(m, 'schaar', 'punt', x, z, P, T, SR, .0)
        for p, r in (((1.28, -1.78, 1.1), .13), ((1.4, -1.55, 1.0), .1)): m.bol('rotsl', 'schaar'+z, zij(x, p), (r, r*.5, r), n=8, extra=.1)
ANIM = dict(STANDAARD)
def houding(h, naam, k, n):
    L.beweeg(h, naam, k, n); f = k/n*math.tau; t = k/max(1, n-1); u = k/n; a = (1-c_(2*f))/2
    if naam == 'rust': h.bij('schelp', y=1.1*s_(f)); h.schuif('schelp', z=.03*a); knip(h, 5+12*max(0, s_(2*f+.6)), KN)
    elif naam == 'loop':                                  # elke poot zet zich apart neer: een golf van achter naar voren, links en rechts een halve slag verschoven
        L.poten(h, lambda i, x: (0, *stap(u+(2-i)/3+.5*(x < 0), L.pas, L.til, .64)[1:])); h.draai('lijf', y=1.2*s_(f), z=1.5*c_(f)); h.bij('schelp', y=-1.2*s_(f)); knip(h, 8+6*s_(2*f), KN)   # de geode blijft recht
    elif naam == 'aanval': knip(h, K(t, (0, 4), (.3, 34), (.52, 36), (.6, -8), (.8, 0)), KN); h.bij('schelp', x=K(t, (0, 0), (.25, 6), (.6, -7), (.75, 3), (1, 0)))
    elif naam == 'geraakt': g = K(t, (0, .4), (.25, 1), (.6, .7), (1, 0)); h.schuif('schelp', z=-.25*g); h.bij('schelp', x=5*g, y=K(t, (0, 0), (.3, 6), (.55, -5), (1, 0))); knip(h, 18*g, KN)
    elif naam == 'winst': h.bij('schelp', y=4*s_(2*f), x=-3); L.scharen(h, x=-44, z=-40, onder=16); h.bij('boven.L', x=-8*s_(2*f)); h.bij('boven.R', x=8*s_(2*f)); knip(h, 16+20*s_(6*f), KN)
    elif naam == 'slaap': b = (1-c_(f))/2; h.schuif('schelp', z=-.3+.05*b); h.bij('schelp', x=6); h.schuif('kop', y=.42, z=-.12)
