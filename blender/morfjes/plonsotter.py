"""Koraalrob (plonsotter), naar blender/creatures/plonsotter: slanke zeehond met parel, dubbele oorvinnen, golfstrepen en een gevorkte staart."""
from anatomie import *
from werkplaats import ruis
ID, NAAM = 'plonsotter', 'Koraalrob'
FRAME = (136, 104); PXU = 14.6; VOET = 20; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 4.1, 5.8
KEER = (1, 2, 5)                                          # de staartvork staat schuin: zo zie je hem in elke richting open
KLEUR = dict(vel='060340 06308c 0a4cb2 0f65cc 3f92e2', wit='241b68 98a6cc c3c9dc eeede5 ffffff', streep='073a9a a9c4ea dfe9f4 f4f6f2 ffffff', vin='08085d 0560b4 05a4dc 0be6ee 8ff8f2', zoom='08085d a6efed d2f7f0 f2fffc ffffff', parel='2a2468 a9a2d6 d6d0f0 f6f2ff ffffff', snor='060340 060340 060340 060340 060340', neus='060340 060340 0a0a50 13084f 403f81') | oogkleuren('060340', '0b6fd8')
TOON = (.4, .72, .97); HUID = 'vel'; LIJN = DRAADKLEUR = '060340'; PLOOI = .3; ZACHT = ('wit', 'streep', 'zoom'); DRAAD = ('snor',); NAAD = [('parel', ('vel', 'wit'))]; GEWICHT = dict(neus=2, streep=1.7, zoom=1.2, parel=1.3)
globals().update(oogset('rond', '060340', 'ffffff', '0a1a70', '0b6fd8', '4cf4e5'))
SNUIT = dict(delen=('neus',), onder='wit', breed=5, kleur=dict(H='403f81', N='060340', R='a83a48', P='ee6f78')); SNUITPATROON = dict(open=['.NNN.', '..N..', 'NN.NN'], groot=['.NNN.', '..N..', 'NNNNN', '.RPR.'], dicht=['.NNN.', '..N..', '.N.N.'])
OOR = [(.42, -1.3, 3.3), (.86, -.68, 3.3), (1.3, -.05, 3.25)]
L = Rob(romp=(-.3, 1.0), borst=(-1.2, 1.3), kop=(-1.62, 2.85), kruin=(-1.65, 3.9), heup=(.8, .92), staart=(1.65, 1.1), eind=(2.1, 1.95), vin=((.8, -.75, 1.7), (1.1, -.85, .8), (1.3, -.9, .1)), slaapkop=.8,
    extra=keten('oor.L', OOR, 'kop') | {'waaier': ((0, 2.1, 1.95), (0, 2.3, 2.9), 'staarteind'), 'rug': ((0, .1, 1.6), (0, .6, 2.3), 'romp')})
BOT, VOETEN = L.BOT, L.VOETEN; NAVEER = veren(BOT, 'oor', 2.6, .3, 26, 1) | dict(rug=(3, .3, 16), waaier=(2.3, .3, 26))
DRADEN = [('kop', (x*.3, -2.2, 3.14+dz), (x*(1.0-l*.12), -2.42, 3.1+dz*4)) for x in (1, -1) for dz, l in ((.03, 0), (-.08, 1))]
# golfstrepen in zijaanzicht (y, z); het zijn grove banen van twee pixels
STREPEN = [glad([(0, *q) for q in l], 14) for l in (
    [(-1.75, 3.72), (-1.35, 3.62), (-1.14, 3.2), (-1.12, 2.7), (-1.3, 2.35)],
    [(-1.6, 1.5), (-1.5, 1.95), (-1.15, 2.22), (-.75, 2.0), (-.45, 1.7)],
    [(-.4, 1.8), (.1, 1.32), (.7, 1.06), (1.3, 1.04), (1.74, 1.3), (1.98, 1.75)],
    [(-.58+(.3-.045*i)*c_(i*.8+.6), 1.28+(.3-.045*i)*s_(i*.8+.6)) for i in range(6)])]
def bij_streep(p, w=.062):
    q = V((0, p.y, p.z))
    for l in STREPEN:
        for a, b in zip(l, l[1:]):
            t = max(0, min(1, (q-a).dot(b-a)/max(1e-6, (b-a).length_squared)))
            if (q-a.lerp(b, t)).length < w: return True
    return False
def ribben(m, bot, wortel, rand, n, r=.07, van=.3):       # witte ribben over een vin
    A, B = glad(wortel, n*4+1), glad(rand, n*4+1)
    for j in range(1, n): a, b = A[j*4], B[j*4]; m.buis('zoom', bot, [a.lerp(b, t) for t in (van, .6, .98)], [.03, r, r*.9], 6)

def bouw(m):
    def romp(p):                                          # witte bef en buik, blauwe rug
        x = abs(p.x); j = .05*ruis(p, 2)
        if p.y < -1.0-.5*max(0, min(1, (p.z-1.6)/.7)) and x < K((p.z-.4)/2.6, (0, .75), (.35, .5), (.7, .36), (1, .42))+j: return 'wit'
        if p.z < K((p.y+1.6)/3.7, (0, .95), (.2, .62), (.62, .66), (.82, .9), (1, 1.5))+j and p.y < 1.75: return 'wit'
        return 'streep' if x > .26 and bij_streep(p) else 'vel'
    def kop(p):
        x = abs(p.x)
        if p.z < 3.52+.1*x-1.3*max(0, .13-x) and p.y < -1.62-.25*max(0, p.z-3.1): return 'wit'
        return 'streep' if x > .22 and bij_streep(p, .055) else 'vel'
    toon = lambda p: .06*ruis(p, 2)+.1*(p.z > 1.8)-.12*max(0, 1-p.z)
    m.lijf([((0, -1.62, 2.85), (.5, .5, .5)), ((0, -1.6, 2.4), (.55, .55, .55)), ((0, -1.42, 1.95), (.74, .72, .62)), ((0, -1.12, 1.5), (.98, .95, .82)), ((0, -.5, 1.12), (1.14, .95, .84)), ((0, .25, .96), (1.02, .9, .7)), ((0, .95, .86), (.74, .75, .56)), ((0, 1.5, .96), (.48, .5, .42)), ((0, 1.92, 1.28), (.31, .32, .4)), ((0, 2.1, 1.8), (.2, .19, .45)),
            ((.78, -.72, 1.3), (.42, .55, .62)), ((-.78, -.72, 1.3), (.42, .55, .62)), ((1.0, -.75, 1.05), (.22, .4, .36)), ((-1.0, -.75, 1.05), (.22, .4, .36))], romp, ['romp', 'borst', 'heup', 'staart', 'staarteind'], toon)
    m.lijf([((0, -1.62, 3.4), (.57, .58, .55)), ((0, -1.4, 3.2), (.5, .5, .5)), ((0, -2.08, 3.2), (.36, .42, .27))], kop, 'kop', toon, voxel=.05, glad=8)
    ogen(m, .34, 3.42, .18, .2, .5); m.ankers['snuit'] = m.voor(0, 3.33); m.bol('neus', 'kop', m.voor(0, 3.3), (.13, .09, .08), n=12)
    m.buis('neus', 'kop', [m.voor(q, 3.13-.05*s_(abs(q)/.24*math.pi), .01) for q in (-.24, -.16, -.08, 0, .08, .16, .24)], [.03]*7, 6)
    m.bol('parel', 'kop', (0, -1.9, 3.9), .25, n=20)
    for b, p, q in DRADEN: m.buis('snor', b, [p, V(p).lerp(V(q), .5)+V((0, 0, .04)), q], [.025, .02, .012], 5)
    for x, z in kant:
        # dubbele oorvin: groot naar achteren, klein erboven
        W, R = [zij(x, p) for p in ((.4, -1.38, 3.62), (.5, -1.3, 3.35), (.42, -1.32, 3.0))], [zij(x, p) for p in ((1.2, -.05, 3.7), (1.34, .02, 3.36), (1.14, -.16, 2.92), (.74, -.62, 2.55))]
        vlies(m, 'vin', ['oor1'+z, 'oor2'+z], W, R, 2, .05, .3, 'zoom', 9, 0, -.26); ribben(m, ['oor1'+z, 'oor2'+z], W, R, 2, .06)
        vlies(m, 'vin', 'oor1'+z, [zij(x, p) for p in ((.3, -1.5, 3.86), (.42, -1.35, 3.62))], [zij(x, p) for p in ((.88, -.62, 4.02), (.98, -.5, 3.78), (.9, -.55, 3.5))], 1, .05, .35, 'zoom', 6, 0, -.28)
        # voorvin: waaier vanuit de schouder tot op de grond
        W, R = [zij(x, p) for p in ((.72, -1.16, 1.12), (1.1, -.78, 1.3), (1.04, -.3, 1.12))], [zij(x, p) for p in ((.42, -2.1, .12), (1.0, -1.7, .05), (1.58, -.8, .05), (1.76, .42, .1))]
        vlies(m, 'vin', ['vin'+z, 'vintip'+z], W, R, 4, .09, .08, 'zoom', 10, 0, -.4); ribben(m, ['vin'+z, 'vintip'+z], W, R, 4, .085, .25)
        # rugvin: twee bladen in een V, zodat je hem ook van achteren ziet
        vlies(m, 'vin', 'rug', [(0, -.6, 1.95), (0, .1, 1.62), (0, .95, 1.2)], [(x*.12, -.15, 2.3), (x*.3, .5, 2.42), (x*.27, .95, 1.98), (x*.15, 1.28, 1.52)], 3, .05, .28, 'zoom', 7, 0, -.34)
    # staartvork: twee bladen, een schuin naar links achter en een schuin naar rechts voor
    op = (.69, -.72, 0)
    for P, r in (([(0, 2.1, 1.7), (.1, 2.25, 2.25), (.45, 2.68, 2.8), (1.1, 3.42, 3.02)], .42), ([(0, 2.1, 1.7), (-.25, 1.85, 2.25), (-.5, 1.54, 2.85), (-.1, 1.98, 3.5)], .4)):
        lok(m, 'zoom', 'waaier', P, r+.06, .12, .55, .35, op, 16, 16, .1); lok(m, 'vin', 'waaier', P, r, .3, .55, .4, op, 16, 16, [-.4+.75*i/15 for i in range(16)]); G = glad(P, 16)
        for k in (1, -1): m.buis('zoom', 'waaier', [q+V(op)*k*r*.3 for q in G[4:13]], [.03]*9, 6)

ANIM = STANDAARD
def oren(h, k, n, graden, slagen=1, begin=0):             # oorvinnen deinen gespiegeld
    f = k/n*math.tau
    for i in (1, 2):
        g = graden*i*.7*s_(slagen*f-.8*i+begin)
        for x, z in kant: h.bij(f'oor{i}{z}', z=x*g, y=-x*g*.5)
def houding(h, naam, k, n):
    L.beweeg(h, naam, k, n); f = k/n*math.tau; t = k/max(1, n-1)
    if naam == 'rust': oren(h, k, n, 8, 2); h.bij('waaier', z=10*s_(f-2), x=5*s_(2*f-2)); h.bij('rug', y=4*s_(2*f-1))
    elif naam == 'loop': oren(h, k, n, 12, 1, -1); h.bij('waaier', x=-14*s_(f-3.5), z=6*s_(f-3)); h.bij('rug', x=6*s_(f-2))
    elif naam == 'aanval':                                # oren plat in de duik, daarna wijd open
        o = K(t, (0, 0), (.22, -14), (.45, 26), (.62, -24), (.82, 8), (1, 0)); [h.bij('oor1'+z, z=x*o) for x, z in kant]; h.bij('waaier', x=K(t, (0, 0), (.24, -14), (.46, 22), (.66, -26), (1, 0)))
    elif naam == 'geraakt': o = K(t, (0, -20), (.2, -30), (.5, 12), (.75, -6), (1, 0)); [h.bij('oor1'+z, z=x*o, y=x*o*.5) for x, z in kant]
    elif naam == 'winst': oren(h, k, n, 16, 4); h.bij('waaier', z=18*s_(2*f), x=8*s_(4*f))
    elif naam == 'slaap': oren(h, k, n, 4, 1); [h.bij('oor1'+z, y=x*22) for x, z in kant]; h.draai('heup', z=-14); h.draai('staart', z=-24); h.wereld('staarteind', x=-50, z=-75); h.bij('waaier', z=5*s_(f))
