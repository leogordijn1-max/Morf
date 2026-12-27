"""Windram (windram), naar blender/creatures/windram/windram_ontwerp.png: een slanke ram met grote groene krulhoorns, een lange bef en windkrullen die om hem heen waaien.
De losse windkrullen zijn plat en draaien met de camera mee (DRAAIMEE), zodat ze uit elke richting als krul te lezen zijn."""
from wolklam import *
from anatomie import CAMERA
ID, NAAM = 'windram', 'Windram'
FRAME = (152, 128); PXU = 15.8; VOET = 24; HOOGTE, BREEDTE = 5.0, 5.4; LOS = 900
KLEUR = dict(vacht='040611 868386 beb3aa f6ead6 fdf6e6', mint='040611 34ad8c 48bd96 58cb9f 80e1b2', hoef='040611 053841 065f5e 148172 34ad8c', oorbin='040611 8f5f62 c08684 dda3a0 e8bab4', hoorn='040611 065f5e 1c8f79 3cb790 80e1b2', hoornd='040611 053841 053841 065f5e 148172', wind='148172 34ad8c 58cb9f 80e1b2 a5f2c6', neus='040611 040611 3a2a34 5a4048 868386', mond='040611 3a2a34 5a4048 5a4048 5a4048') | oogkleuren('040611', '34ad8c')
LIJN = DRAADKLEUR = '040611'; NAAD = [('hoorn', ('vacht',)), ('hoornd', ('vacht',))]; GEWICHT = dict(neus=1.8, mint=1.6, wind=1.4, hoornd=1.35, oorbin=1.2); DRAAIMEE = {'wind'+q: CAMERA for q in 'ABCDE'}
globals().update(oogset('vos', '040611', 'ffffff', '065f5e', '34ad8c', 'a5f2c6'))
SNUIT = dict(delen=('neus', 'mond'), onder='vacht', breed=5, kleur=dict(H='868386', N='1c1822', R='9a5a62', P='c08684')); SNUITPATROON = dict(open=['NN.NN', '.NNN.', '..N..', '.N.N.'], groot=['NN.NN', '.NNN.', '..N..', '.NNN.', '.NRN.', '..P..'], dicht=['NN.NN', '.NNN.', '..N..', '.NNN.'])
WINDEN = dict(A=((1.35, 3.75), (1.95, 3.95), (2.35, 3.7), (2.25, 3.3), (1.9, 3.25)), B=((-1.1, 2.15), (-1.75, 2.25), (-2.2, 2.55), (-2.0, 2.95), (-1.55, 2.9)), C=((-1.0, 1.05), (-1.55, .98), (-1.95, 1.2), (-1.8, 1.5), (-1.5, 1.48)), D=((1.35, .95), (1.95, 1.05), (2.3, 1.35), (2.1, 1.62), (1.75, 1.55)), E=((-.55, .42), (-.1, .52), (.2, .78), (.5, .72), (.48, .45)))
L = Viervoeter(borst=(-.75, 1.95), heup=(.85, 1.9), nek=(-.95, 2.3), kop=(-1.2, 2.95), kruin=(-1.3, 4.0), voor=[(.42, -.8, 1.75), (.6, -.72, 1.05), (.74, -1.05, .36), (.76, -1.28, .12)], achter=[(.42, .95, 1.75), (.6, .75, 1.12), (.76, 1.32, .42), (.78, 1.12, .12)], buik=1.2, stap=1.0, til=.4, kin=1.0, aanval='ram', winst='steiger',
               extra=keten('oor.L', [(.48, -1.2, 3.42), (.95, -1.0, 3.5)], 'kop') | keten('staart', [(0, 1.2, 2.1), (0, 1.6, 2.3), (0, 2.0, 2.5)], 'heup') | keten('bef', [(0, -1.35, 2.75), (0, -1.65, 2.1), (0, -1.6, 1.4)], 'borst') | {'kuif': ((0, -1.3, 3.85), (0, -1.5, 4.3), 'kop'), 'nekhaar': ((0, -.75, 3.1), (0, -.1, 2.6), 'nek')} | {'wind'+q: ((0, 0, P[2][1]), (0, 0, P[2][1]+.3), 'wortel') for q, P in WINDEN.items()})
BOT, VOETEN = L.BOT, L.VOETEN; NAVEER = veren(BOT, 'oor', 3.6, .3, 18, 1) | veren(BOT, 'staart', 2.8, .3, 18, 1) | veren(BOT, 'bef', 2.2, .3, 14, 1) | dict(nekhaar=(2.4, .3, 14), kuif=(3.5, .3, 12))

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
        spiraal(m, rug, (x*.62, 1.0, 1.95), (x, .25, .1), .33, 1.35, .08, 150, x)
        streep(m, rug, [zij(x, p) for p in ((.3, -.3, 2.5), (.45, -.08, 2.27), (.5, .2, 2.17), (.48, .45, 2.22), (.4, .66, 2.38))], (x, 0, .7), .085); streep(m, rug, [zij(x, p) for p in ((.45, -.35, 2.3), (.58, -.4, 2.0), (.62, -.7, 1.86), (.62, -1.0, 1.72), (.6, -.98, 1.55))], (x, 0, .25), .085); streep(m, rug, [zij(x, p) for p in ((.6, .75, 1.55), (.6, 1.02, 1.5), (.55, 1.2, 1.6))], (x, .2, 0), .07)
        e = been(m, ['boven'+z, 'onder'+z, 'voorpoot'+z], ((.4, -.8, 1.7), (.58, -.8, 1.1), (.74, -1.08, .3)), [(.33, .4), .23, .17], x); spiraal(m, ['onder'+z], (x*.68, -1.0, .72), (x*.55, -1, 0), .17, 1.1, .07, 200, x)
        pels(m, 'vacht', 'boven'+z, zij(x, (.55, -.64, 1.4)), zij(x, (.6, -.36, 1.2)), .15, .6, (0, 1, .2), extra=.1)
        e = been(m, ['dij'+z, 'scheen'+z, 'achterpoot'+z], ((.4, .92, 1.7), (.58, .85, 1.12), (.74, 1.24, .62), (.76, 1.3, .3)), [(.36, .5), (.27, .33), .18, .165], x); spiraal(m, ['scheen'+z], (x*.74, 1.25, .72), (x, .55, 0), .16, 1.1, .07, 200, -x)
    for i in range(7): pels(m, 'vacht', rug, (s_(i*2.1)*.22, -.55+i*.2, 1.6), (s_(i*2.1)*.3, -.45+i*.2, 1.25), .15, .6, (0, 1, 0), extra=-.25)
    # staart: wolkje met een krul en een zwierige punt
    st = ['staart1', 'staart2']; s = stand(m); wol(m, [((0, 1.72, 2.35), (.4, .42, .42))], knobbels((0, 1.72, 2.35), (.32, .34, .34), 12, .32, 5), st, .16, 2.0, .3, mat='staart'); huid(m, *s)
    for x in (1, -1): spiraal(m, st, (x*.55, 1.75, 2.3), (x, .1, .05), .32, 1.2, .07, 150, 1, mat='oorbinw')
    spiraal(m, st, (0, 2.3, 2.35), (0, 1, .1), .32, 1.2, .07, 150, 1, mat='oorbinw'); lok(m, 'staart', 'staart2', [(0, 2.0, 2.1), (.05, 2.35, 2.12), (.1, 2.55, 2.35), (.1, 2.48, 2.6)], .2, .8, .3, .8, (1, 0, 0), extra=.12)
    # kop: smal, met een lange snuit
    m.lijf([((0, -1.42, 3.4), (.5, .52, .52)), ((0, -1.72, 3.22), (.36, .5, .36)), ((0, -2.05, 3.06), (.23, .26, .21))], 'vacht', 'kop', lambda p: .2-.5*max(0, 3.05-p.z), voxel=.045, glad=7); s_kop = m.boom
    kijkers(m, .35, 3.42, .22, .16, .75, uit=-.02, scheef=14); m.ankers['snuit'] = m.voor(0, 3.17); m.bol('neus', 'kop', m.voor(0, 3.12, -.02), (.12, .07, .08), n=10); m.boom = s_kop; spiraal(m, 'kop', (0, -1.75, 3.72), (0, -.8, .6), .19, 1.1, .06, 60, 1)
    # bef en manen: lagen lange plukken
    B = ['bef1', 'bef2']
    for r, (z, y, bx, by, l, n_, q) in enumerate(((2.0, -1.3, .16, .24, .6, 3, .19), (2.38, -1.22, .4, .42, .72, 5, .21), (2.72, -1.2, .56, .5, .7, 7, .21), (3.02, -1.12, .55, .5, .6, 8, .17))): krans(m, 'vacht', B if r < 3 else ['nek', 'bef1'], (0, y, z), (bx, by), n_, l, q, 195, 345, .18+.05*r, .1+.02*r, r+1)
    lok(m, 'vacht', B, [(0, -1.45, 2.2), (.03, -1.62, 1.75), (0, -1.55, 1.3)], .26, .7, .3, .8, (0, -1, 0), extra=.16)
    for x, z in kant:
        for a, b, c, r in (((.4, -1.05, 3.15), (.85, -.85, 2.85), (1.02, -.7, 3.0), .17), ((.42, -.95, 2.95), (.82, -.6, 2.55), (1.0, -.35, 2.65), .18), ((.3, -.75, 3.2), (.55, -.1, 2.95), (.62, .35, 3.08), .19), ((.22, -.7, 3.0), (.4, 0, 2.62), (.42, .45, 2.72), .2)): lok(m, 'vacht', ['nek', 'nekhaar'], [zij(x, p) for p in (a, b, c)], r, .6, .35, .8, (0, 0, 1), extra=.12)
    for x in (-.2, 0, .2): lok(m, 'vacht', 'nekhaar', [(x, -.85, 3.6), (x*1.6, -.35, 3.1), (x*1.8, -.12, 2.5)], .24, .55, .4, .8, (0, 1, .3), extra=.12)
    for x, a, l in ((0, -.05, .42), (.16, .1, .34), (-.16, .1, .34), (.05, .3, .4)): pels(m, 'vacht', 'kuif', (x, -1.45+a, 3.78), (x*1.9, -1.55+a*1.6, 3.8+l), .15, .6, (0, -1, .2), extra=.16)
    for x, z in kant:
        P = [zij(x, p) for p in ((.42, -1.25, 3.42), (.72, -1.2, 3.44), (1.02, -1.12, 3.5))]; lok(m, 'vacht', 'oor1'+z, P, .2, .45, .5, .5, (0, -.4, 1), extra=.12); lok(m, 'oorbin', 'oor1'+z, [p+V((0, -.1, -.01)) for p in P[:2]]+[P[2]+V((-x*.06, -.06, 0))], .12, .4, .5, .5, (0, -.4, 1))
        ramshoorn(m, 'kop', [zij(x, p) for p in hoornpad((.78, -.78, 3.72), (.74, .67, 0), .62, .36, 158, -205, (.12, -.14, -.06), 61)], .33, .1)
    for q, P in WINDEN.items(): lok(m, 'wind', 'wind'+q, [(a, 0, b) for a, b in P], .13 if q in 'AB' else .11, .5, .6, .15, (0, 1, 0), 18, 10, extra=.12)
KLEUR['staart'] = KLEUR['vacht']; NAAD += [('staart', ('vacht',))]; KLEUR['oorbinw'] = '040611 9a9796 b2aba5 b2aba5 c4b9b1'
ANIM = dict(STANDAARD)
def houding(h, naam, k, n):
    L.beweeg(h, naam, k, n); f = k/n*math.tau; t = k/max(1, n-1); g = 1; dx, dz = lambda i: .1*s_(f+i*1.3), lambda i: .09*c_(f+i*1.7)
    if naam == 'rust': deinen(h, BOT, 'bef', k, n, 2.5, 'x', 1); deinen(h, BOT, 'staart', k, n, 5, 'z', 2); h.bij('oor1.R', y=K(k/n, (.55, 0), (.62, 18), (.7, 0)))
    elif naam == 'loop': deinen(h, BOT, 'bef', k, n, 5, 'x', 2); deinen(h, BOT, 'staart', k, n, 8, 'x', 2); h.bij('nekhaar', x=-6+6*s_(2*f)); dx = lambda i: .22*s_(f+i*1.3); dz = lambda i: .14*c_(2*f+i*1.7)
    elif naam == 'aanval':                                # de wind trekt eerst naar hem toe en blaast bij de stoot uit elkaar
        a = K(t, (0, 0), (.3, -.28), (.6, .16), (1, 0)); dx = lambda i: a*(1, -1, -1, 1, .3)[i]; dz = lambda i: a*.3; g = K(t, (0, 1), (.3, .75), (.6, 1.25), (1, 1)); h.bij('nekhaar', x=-K(t, (.3, 0), (.6, 22), (1, 0)))
    elif naam == 'geraakt': a = K(t, (0, .5), (.2, 1), (1, 0)); g = 1-.45*a; h.bij('nekhaar', x=-16*a); dx = lambda i: .15*a*(1, -1, -1, 1, 0)[i]
    elif naam == 'winst': g = 1.12+.15*s_(2*f); dz = lambda i: .22*s_(f+i*1.3); deinen(h, BOT, 'staart', k, n, 12, 'z', 2)
    elif naam == 'slaap': g = .6+.08*s_(f); dz = lambda i: (-.8, -.6, -.15, -.2, -.05)[i]+.05*s_(f+i); dx = lambda i: 0; h.bij('staart1', x=20); h.bij('bef1', x=-50)
    for i, q in enumerate('ABCDE'): h.schuif('wind'+q, x=dx(i), z=dz(i)); h.maat('wind'+q, g, 1, g)
