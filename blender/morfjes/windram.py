"""Windram (windram), naar blender/creatures/windram/windram_ontwerp.png: een slanke ram met grote groene krulhoorns, een lange bef en windkrullen die om hem heen waaien.
De losse windkrullen zijn plat en draaien met de camera mee (DRAAIMEE), zodat ze uit elke richting als krul te lezen zijn."""
from wolklam import *
from anatomie import CAMERA
ID, NAAM = 'windram', 'Windram'
FRAME = (152, 128); PXU = 15.8; VOET = 24; HOOGTE, BREEDTE = 5.0, 5.4; LOS = 900
KLEUR = dict(vacht='040611 868386 beb3aa f6ead6 fdf6e6', mint='040611 34ad8c 48bd96 58cb9f 80e1b2', hoef='040611 053841 065f5e 148172 34ad8c', oorbin='040611 8f5f62 c08684 dda3a0 e8bab4', hoorn='040611 065f5e 1c8f79 3cb790 80e1b2', hoornd='040611 053841 053841 065f5e 148172', wind='148172 34ad8c 58cb9f 80e1b2 a5f2c6', neus='040611 040611 3a2a34 5a4048 868386', mond='040611 3a2a34 5a4048 5a4048 5a4048') | oogkleuren('040611', '34ad8c')
LIJN = DRAADKLEUR = '040611'; ZACHT = ('vacht', 'lok1', 'lok2', 'staart'); NAAD = [(a, ('vacht', 'lok1', 'lok2')) for a in ('hoorn', 'hoornd')]+[('lok1', ('vacht', 'lok2')), ('lok2', ('vacht',))]; GEWICHT = dict(neus=1.8, mint=1.6, wind=1.4, hoornd=1.35, oorbin=1.2); KEER = (); DRAAIMEE = {'wind'+q: CAMERA for q in 'ABCDE'} | {'staartas': (-62, 0, 0, 0, 0, 0, 0, 0)}   # recht van voren zwaait de staart opzij, zoals in het ontwerp
globals().update(oogset('vos', '040611', 'ffffff', '065f5e', '34ad8c', 'a5f2c6'))
OOGMAAT = (7, 6); OOGPATROON = dict(open=['NN.....', 'NNNNN..', 'NWWDBNN', 'NWDDBCN', '.NBBCN.', '..NNN..'], half=['.......', 'NNNN...', 'NNNNNNN', 'NBDDBCN', '.NNNNN.', '.......'], dicht=['.......', '.......', 'L.....L', 'LL...LL', '.LLLLL.', '.......'], blij=['.......', '.LLLLL.', 'LL...LL', 'L.....L', '.......', '.......'], knijp=['LL.....', '..LLL..', '....LLL', '....LLL', '..LLL..', 'LL.....'])
SNUIT = dict(delen=('neus', 'mond'), onder='vacht', breed=5, kleur=dict(H='868386', N='1c1822', R='9a5a62', P='c08684')); SNUITPATROON = dict(open=['NN.NN', '.NNN.', '..N..', '.N.N.'], groot=['NN.NN', '.NNN.', '..N..', '.NNN.', '.NRN.', '..P..'], dicht=['NN.NN', '.NNN.', '..N..', '.NNN.'])
WINDEN = dict(A=((1.35, 3.75), (1.95, 3.95), (2.35, 3.7), (2.25, 3.3), (1.9, 3.25)), B=((-1.1, 2.15), (-1.75, 2.25), (-2.2, 2.55), (-2.0, 2.95), (-1.55, 2.9)), C=((-1.0, 1.05), (-1.55, .98), (-1.95, 1.2), (-1.8, 1.5), (-1.5, 1.48)), D=((1.35, .95), (1.95, 1.05), (2.3, 1.35), (2.1, 1.62), (1.75, 1.55)), E=((-.55, .42), (-.1, .52), (.2, .78), (.5, .72), (.48, .45)))
L = Viervoeter(borst=(-.75, 1.95), heup=(.85, 1.9), nek=(-.95, 2.3), kop=(-1.2, 2.95), kruin=(-1.3, 4.0), voor=[(.42, -.8, 1.75), (.6, -.72, 1.05), (.74, -1.05, .36), (.76, -1.28, .12)], achter=[(.42, .95, 1.75), (.6, .75, 1.12), (.76, 1.32, .42), (.78, 1.12, .12)], buik=1.2, stap=1.0, til=.4, kin=1.0, aanval='ram', winst='steiger',
               extra=keten('oor.L', [(.48, -1.2, 3.42), (.95, -1.0, 3.5)], 'kop') | {'staartas': ((0, .3, 2.0), (0, .3, 2.4), 'heup')} | keten('staart', [(0, 1.2, 2.1), (0, 1.6, 2.3), (0, 2.0, 2.5)], 'staartas') | keten('bef', [(0, -1.35, 2.75), (0, -1.65, 2.1), (0, -1.6, 1.4)], 'borst') | {'kuif': ((0, -1.3, 3.85), (0, -1.5, 4.3), 'kop'), 'nekhaar': ((0, -.75, 3.1), (0, -.1, 2.6), 'nek')} | {'wind'+q: ((0, 0, P[2][1]), (0, 0, P[2][1]+.3), 'wortel') for q, P in WINDEN.items()})
BOT, VOETEN = L.BOT, L.VOETEN; NAVEER = veren(BOT, 'oor', 3.6, .3, 18, 1) | veren(BOT, 'staart', 2.8, .34, 10, 1) | veren(BOT, 'bef', 2.2, .32, 9, 1) | dict(nekhaar=(2.4, .3, 14), kuif=(3.5, .3, 12))

def bef(m, bot, c, straal, lokken, zw=9, mats=('lok1', 'lok2'), extra=.1):
    """Golvende bef: lange lokken over een ovaal om c. lokken: (hoek boven, hoek onder, z boven, z onder, dikte), hoeken in graden vanaf recht vooruit; de punt wipt naar buiten."""
    for i, (a0, a1, z0, z1, r) in enumerate(lokken):
        P = []; k_ = 1 if a1 > 0 else -1
        for q in range(12): v = q/11; a = math.radians(a0+(a1-a0)*v+zw*s_(v*7.5)*min(1, 2*v)*k_+k_*70*max(0, v-.75)**1.5); f = 1+.16*s_(v*math.pi)-.25*max(0, v-.5)+.02*(i % 3); P.append((c[0]+s_(a)*straal[0]*f, c[1]-c_(a)*straal[1]*f, z0+(z1-z0)*v))
        am = math.radians((a0+a1)/2); lok(m, mats[i % 2], bot, glad(P, 26), r, .62, .42, .6, (s_(am), -c_(am), .1), 26, 12, extra=[extra-.05*(i % 2)-.2*(q < 3)+.05*s_(q/25*math.pi) for q in range(26)])
def been(m, B, G, R, x):
    """Rank been met een hoef, een pluim boven de hoef en een windteken."""
    s = stand(m); poot(m, 'vacht', B, [zij(x, p) for p in G], R, extra=lambda p: .12-.22*max(0, p.z-1.3)*(p.y > 0), n=16); e = zij(x, G[-1]); hoef(m, B[2], e.x, e.y-.1, .24, .34)
    for a in (-60, 20, 90, 160): q = math.radians(a); d = V((c_(q), s_(q), 0)); pels(m, 'vacht', B[2], e+d*.13+V((0, 0, .3)), e+d*.3+V((0, 0, .1)), .13, .6, tuple(d), extra=.12)
    huid(m, *s); return e   # let op: hierna is het been de huid
def bouw(m):
    rug = ['heup', 'borst']; s = stand(m)
    m.lijf([((0, -.75, 1.95), (.62, .75, .62)), ((0, .1, 1.92), (.52, .85, .46)), ((0, .85, 1.9), (.62, .62, .56)), ((.32, .92, 1.7), (.34, .5, .52)), ((-.32, .92, 1.7), (.34, .5, .52)), ((.36, -.8, 1.7), (.3, .42, .48)), ((-.36, -.8, 1.7), (.3, .42, .48)), ((0, -.95, 2.55), (.46, .5, .6))], 'vacht', rug, lambda p: .14-.4*max(0, 1.75-p.z)*(abs(p.x) < .45), voxel=.05, glad=8); romp = m.boom
    for x, z in kant:
        m.boom = romp                                     # anders valt de tekening van rechts op het linkerbeen
        spiraal(m, rug, (x*.62, 1.0, 1.95), (x, .25, .1), .42, 1.3, .1, 150, x)
        streep(m, rug, [zij(x, p) for p in ((.3, -.3, 2.5), (.45, -.08, 2.27), (.5, .2, 2.17), (.48, .45, 2.22), (.4, .66, 2.38))], (x, 0, .7), .11); streep(m, rug, [zij(x, p) for p in ((.45, -.35, 2.3), (.58, -.4, 2.0), (.62, -.7, 1.86), (.62, -1.0, 1.72), (.6, -.98, 1.55))], (x, 0, .25), .11); streep(m, rug, [zij(x, p) for p in ((.6, .75, 1.55), (.6, 1.02, 1.5), (.55, 1.2, 1.6))], (x, .2, 0), .07)
        e = been(m, ['boven'+z, 'onder'+z, 'voorpoot'+z], ((.4, -.8, 1.7), (.58, -.8, 1.1), (.74, -1.08, .3)), [(.33, .4), .23, .17], x); spiraal(m, ['onder'+z], (x*.68, -1.0, .72), (x*.55, -1, 0), .17, 1.1, .07, 200, x)
        pels(m, 'vacht', 'boven'+z, zij(x, (.55, -.64, 1.4)), zij(x, (.6, -.36, 1.2)), .15, .6, (0, 1, .2), extra=.1)
        e = been(m, ['dij'+z, 'scheen'+z, 'achterpoot'+z], ((.4, .92, 1.7), (.58, .85, 1.12), (.74, 1.24, .62), (.76, 1.3, .3)), [(.36, .5), (.27, .33), .18, .165], x); spiraal(m, ['scheen'+z], (x*.74, 1.25, .72), (x, .55, 0), .16, 1.1, .07, 200, -x)
    for i in range(7): pels(m, 'vacht', rug, (s_(i*2.1)*.22, -.55+i*.2, 1.6), (s_(i*2.1)*.3, -.45+i*.2, 1.42), .15, .6, (0, 1, 0), extra=-.25)
    # staart: wolkje met een krul en een zwierige punt
    st = ['staart1', 'staart2']; s = stand(m); wol(m, [((0, 1.72, 2.35), (.4, .42, .42))], knobbels((0, 1.72, 2.35), (.32, .34, .34), 12, .32, 5), st, .16, 2.0, .3, mat='staart'); huid(m, *s)
    for x in (1, -1): spiraal(m, st, (x*.55, 1.75, 2.3), (x, .1, .05), .37, 1.35, .095, 150, 1, mat='oorbinw')
    spiraal(m, st, (0, 2.3, 2.35), (0, 1, .1), .37, 1.35, .095, 150, 1, mat='oorbinw'); lok(m, 'staart', 'staart2', [(0, 2.0, 2.1), (.05, 2.35, 2.12), (.1, 2.55, 2.35), (.1, 2.48, 2.6)], .2, .8, .3, .8, (1, 0, 0), extra=.12)
    # kop: smal, met een lange snuit
    m.lijf([((0, -1.42, 3.4), (.56, .52, .54)), ((0, -1.72, 3.22), (.4, .5, .38)), ((0, -2.05, 3.06), (.23, .26, .21))], 'vacht', 'kop', lambda p: .2-.5*max(0, 3.05-p.z), voxel=.045, glad=7); s_kop = m.boom
    kijkers(m, .36, 3.42, .25, .22, .7, uit=-.02, scheef=12); m.ankers['snuit'] = m.voor(0, 3.17); m.bol('neus', 'kop', m.voor(0, 3.12, -.02), (.12, .07, .08), n=10); m.boom = s_kop; spiraal(m, 'kop', (0, -1.75, 3.72), (0, -.8, .6), .19, 1.1, .06, 60, 1)
    # bef en manen: lagen lange plukken
    B = ['bef1', 'bef2']
    m.bol('vacht', 'bef1', (0, -1.1, 2.4), (.64, .58, .8), n=16, extra=-.4)                                                  # schaduw achter de lokken
    bef(m, B, (0, -1.0, 0), (.78, .74), [(-100, -84, 3.0, 1.9, .2), (100, 84, 3.0, 1.9, .2), (-74, -56, 3.02, 1.62, .21), (74, 56, 3.02, 1.62, .21), (-48, -32, 3.0, 1.45, .21), (48, 32, 3.0, 1.45, .21), (0, 5, 2.95, 1.2, .24)])
    bef(m, ['nek', 'bef1'], (0, -1.06, 0), (.78, .76), [(-88, -98, 3.12, 2.5, .15), (88, 98, 3.12, 2.5, .15), (-26, -28, 3.08, 2.1, .15), (26, 24, 3.08, 1.95, .15), (-58, -64, 3.12, 2.3, .15), (58, 64, 3.12, 2.3, .15)], 7, extra=.16)
    for x, z in kant:
        for a, b, c, r in (((.4, -1.05, 3.15), (.85, -.85, 2.85), (1.02, -.7, 3.0), .17), ((.42, -.95, 2.95), (.82, -.6, 2.55), (1.0, -.35, 2.65), .18), ((.3, -.75, 3.2), (.55, -.1, 2.95), (.62, .35, 3.08), .19), ((.22, -.7, 3.0), (.4, 0, 2.62), (.42, .45, 2.72), .2)): lok(m, 'vacht', ['nek', 'nekhaar'], [zij(x, p) for p in (a, b, c)], r, .6, .35, .8, (0, 0, 1), extra=.12)
    for x in (-.2, 0, .2): lok(m, 'vacht', 'nekhaar', [(x, -.85, 3.6), (x*1.6, -.35, 3.1), (x*1.8, -.12, 2.5)], .24, .55, .4, .8, (0, 1, .3), extra=.12)
    for x, a, l in ((0, -.05, .42), (.16, .1, .34), (-.16, .1, .34), (.05, .3, .4)): pels(m, 'vacht', 'kuif', (x, -1.45+a, 3.78), (x*1.9, -1.55+a*1.6, 3.8+l), .15, .6, (0, -1, .2), extra=.16)
    for x, z in kant:
        P = [zij(x, p) for p in ((.42, -1.25, 3.42), (.72, -1.2, 3.44), (1.02, -1.12, 3.5))]; lok(m, 'vacht', 'oor1'+z, P, .2, .45, .5, .5, (0, -.4, 1), extra=.12); lok(m, 'oorbin', 'oor1'+z, [p+V((0, -.1, -.01)) for p in P[:2]]+[P[2]+V((-x*.06, -.06, 0))], .12, .4, .5, .5, (0, -.4, 1))
        ramshoorn(m, 'kop', [zij(x, p) for p in hoornpad((.78, -.78, 3.72), (.74, .67, 0), .66, .24, 158, -285, (.14, -.16, -.04), 73)], .34, .09)
    for q, P in WINDEN.items(): lok(m, 'wind', 'wind'+q, [(a, 0, b) for a, b in P], .13 if q in 'AB' else .11, .5, .6, .15, (0, 1, 0), 18, 10, extra=.12)
KLEUR['staart'] = KLEUR['lok1'] = KLEUR['lok2'] = KLEUR['vacht']; NAAD += [('staart', ('vacht',))]; KLEUR['oorbinw'] = '040611 9a9796 b2aba5 b2aba5 c4b9b1'
ANIM = dict(STANDAARD)
def houding(h, naam, k, n):
    L.beweeg(h, naam, k, n); f = k/n*math.tau; t = k/max(1, n-1); g = 1; dx, dz = lambda i: .1*s_(f+i*1.3), lambda i: .09*c_(f+i*1.7)
    if naam == 'rust': deinen(h, BOT, 'bef', k, n, 2.5, 'x', 1); deinen(h, BOT, 'staart', k, n, 5, 'z', 2); h.bij('oor1.R', y=K(k/n, (.55, 0), (.62, 18), (.7, 0)))
    elif naam == 'loop': deinen(h, BOT, 'bef', k, n, 3.5, 'x', 2); deinen(h, BOT, 'staart', k, n, 4, 'x', 2); h.bij('nekhaar', x=-4+4*s_(2*f-.8)); h.draai('nek', x=2+1.2*s_(2*f+1)); h.wereld('kop', x=.8*s_(2*f+.4)); dx = lambda i: .22*s_(f+i*1.3); dz = lambda i: .14*c_(2*f+i*1.7)
    elif naam == 'aanval':                                # de wind trekt eerst naar hem toe en blaast bij de stoot uit elkaar
        a = K(t, (0, 0), (.3, -.28), (.6, .16), (1, 0)); dx = lambda i: a*(1, -1, -1, 1, .3)[i]; dz = lambda i: a*.3; g = K(t, (0, 1), (.3, .75), (.6, 1.25), (1, 1)); h.bij('nekhaar', x=-K(t, (.3, 0), (.6, 22), (1, 0)))
    elif naam == 'geraakt': a = K(t, (0, .5), (.2, 1), (1, 0)); g = 1-.45*a; h.bij('nekhaar', x=-16*a); dx = lambda i: .15*a*(1, -1, -1, 1, 0)[i]
    elif naam == 'winst': g = 1.12+.15*s_(2*f); dz = lambda i: .22*s_(f+i*1.3); deinen(h, BOT, 'staart', k, n, 12, 'z', 2)
    elif naam == 'slaap': g = .6+.08*s_(f); dz = lambda i: (-.8, -.6, -.15, -.2, -.05)[i]+.05*s_(f+i); dx = lambda i: 0; h.bij('staart1', x=20); h.bij('bef1', x=-50)
    for i, q in enumerate('ABCDE'): h.schuif('wind'+q, x=dx(i), z=dz(i)); h.maat('wind'+q, g, 1, g)
