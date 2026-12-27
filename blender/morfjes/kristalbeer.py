"""Kristalbeer (kristalbeer), naar blender/creatures/kristalbeer/kristalbeer_ontwerp.png: zware ijsbeer met een hoge schoft en een kam van kristallen die opzwelt als hij kwaad wordt."""
from vriesbeer import *
ID, NAAM = 'kristalbeer', 'Kristalbeer'
FRAME = (144, 120); PXU = 16.6; VOET = 22; HOOGTE, BREEDTE = 4.8, 5.8; OPZIJ = .1
KLEUR = dict(vacht='040d2f 518eb6 9ccbd9 d6eeea f3fcf6', schaduw='040d2f 0c2b66 265a91 518eb6 88c1d2', oor='040d2f 265a91 3876ab 60a6c6 88c1d2', neus='040d2f 040d2f 0c2040 2a3f66 6c7d98', wenk='040d2f 040d2f 0c2b66 0c2b66 265a91', mond='040d2f 0c2b66 0c2b66 265a91 3876ab', klauw='0c2b66 518eb6 aed9de f0fbf3 ffffff') | IJS | oogkleuren('040d2f', '0bcafb')
NAAD = NAAD+[('klauw', ('vacht',))]; TOON = (.44, .76, .98); LIJN = DRAADKLEUR = '040d2f'; ZACHT = ('vacht', 'schaduw', 'klauw'); PLOOI = .28; GEWICHT = dict(neus=2, wenk=1.8, schaduw=1.15, oor=1.2, ijs=1.2, ijsl=1.4, ijsd=1.1)
globals().update(oogset('streng', '040d2f', 'ffffff', '0448c6', '0bcafb', '73eefc'))
SNUIT = dict(delen=('neus', 'mond'), onder='vacht', breed=7, kleur=dict(H='6c7d98', N='040d2f', R='0c2b66', P='3876ab', W='ffffff'))
SNUITPATROON = dict(open=['.HNNNN.', '..NNN..', '...N...', '.NN.NN.'], groot=['.HNNNN.', '..NNN..', '.NNNNN.', '.WPPPW.', '.NPPPN.', '..NNN..'], dicht=['.HNNNN.', '..NNN..', '...N...', '.NNNNN.'])
class Beer(Viervoeter):
    stand = 1                                             # passend bij het ontwerp: links voor staat naar achteren, rechts voor naar voren
    def poten(s, h, voor=((0, 0, 0),)*2, achter=((0, 0, 0),)*2, pv=(0, 0), pa=(0, 0)): v = lambda P, D: tuple(tuple(V(q)+V((0, d*s.stand, 0))) for q, d in zip(P, D)); Viervoeter.poten(s, h, v(voor, (.35, -.4)), v(achter, (.42, -.42)), pv, pa)
L = Beer(borst=(-.75, 2.0), heup=(1.2, 1.85), nek=(-1.0, 2.15), kop=(-1.45, 2.2), kruin=(-1.75, 2.95), voor=[(.88, -.75, 1.75), (1.04, -.6, 1.0), (1.04, -.85, .3), (1.04, -1.35, .14)], achter=[(.92, 1.2, 1.7), (1.25, .75, 1.05), (1.34, 1.45, .3), (1.34, .95, .14)], buik=.95, gang='stap', zwaar=.7, aanval='ram', winst='steiger', kin=1.05,
         extra=keten('oor.L', [(.52, -1.35, 2.75), (.68, -1.3, 3.15)], 'kop') | {'kam1': ((0, -.2, 2.8), (0, .3, 3.6), 'borst'), 'kam2': ((0, 1.6, 2.3), (0, 2.1, 2.6), 'heup'), 'schoft.L': ((.8, -.5, 1.9), (.8, -.5, 2.6), 'borst')})
BOT, VOETEN = L.BOT, L.VOETEN; NAVEER = veren(BOT, 'oor', 3.6, .4, 12, 1)

def bouw(m):
    E = tint(2.7, .06, .34)
    m.lijf([((0, -.55, 1.95), (1.0, .85, .88)), ((0, -.25, 2.3), (.85, .75, .68)), ((0, .4, 1.95), (.92, 1.0, .78)), ((0, 1.25, 1.85), (.95, .85, .78))], lambda p: 'schaduw' if p.z < 1.62 or p.y < -.95 and p.z < 2.0 or -.35 < p.y < .5 and p.z < 1.9 else 'vacht', ['heup', 'borst'], E)
    m.lijf([((0, -1.0, 2.2), (.85, .6, .75))], 'vacht', ['nek', 'borst'], E)
    # manen in lagen, donkere buikvacht, broekplukken achter
    for c, r, a, l, w, v, t, u, zd in (((0, -.95, 2.35), (.95, .55), 6, .8, .42, 178, 362, .5, 1), ((0, -.8, 1.95), (.95, .6), 7, .75, .4, 178, 362, .25, 2), ((0, -.45, 2.72), (.85, .6), 7, .9, .46, 120, 420, 1.3, 3), ((0, .3, 2.55), (.78, .6), 7, .6, .32, 0, 180, .9, 4), ((0, 1.3, 2.2), (.75, .75), 7, .65, .34, 0, 180, .55, 5), ((0, 1.35, 1.75), (.8, .75), 7, .7, .32, 20, 160, .25, 6)): krans(m, 'vacht', ['borst', 'nek'] if v > 100 else ['borst', 'heup'], c, r, a, l, w, v, t, u, .13, zd)
    krans(m, 'schaduw', ['borst', 'nek'], (0, -.95, 2.2), (.98, .62), 8, .8, .32, 193, 377, .62, 0, 11); krans(m, 'schaduw', 'borst', (0, -.4, 2.6), (.98, .72), 9, .78, .33, 146, 446, 1.1, 0, 12)      # donkere laag die tussen de kraagpunten door komt
    krans(m, 'schaduw', 'borst', (0, -.75, 1.6), (.62, .55), 7, .6, .27, 190, 350, .1, 0, 7); krans(m, 'schaduw', 'lijf', (0, .35, 1.4), (.6, .7), 8, .35, .22, 0, 360, .1, 0, 8)
    pels(m, 'vacht', 'heup', (0, 1.75, 2.2), (0, 2.12, .95), .42, .5, (0, 1, .2), extra=.14)
    # kristalkam: hoog op de schoft, aflopend naar de zijkanten en de heup
    for a, b, r in (((0, -.35, 2.8), (0, .32, 3.8), .32), ((0, .2, 2.7), (0, 1.15, 3.78), .42), ((0, .85, 2.5), (0, 1.75, 3.22), .34)): kristal(m, 'kam1', a, b, r, 6, .45)
    for x, z in kant:
        for a, b, r in (((.5, -.25, 2.75), (.85, .35, 3.42), .27), ((.75, .25, 2.5), (1.3, 1.05, 2.85), .33), ((1.0, -.35, 2.35), (1.6, -.05, 2.75), .24)): kristal(m, 'kam1', zij(x, a), zij(x, b), r, 6, .45)
        kristal(m, 'kam2', (x*.55, 1.45, 2.35), (x*.8, 2.15, 2.6), .25)
    kristal(m, 'kam2', (0, 1.6, 2.4), (0, 2.35, 2.72), .28)
    # kop: brede snuit, zware wangen; laag en diep in de kraag
    begin = len(m.v)
    m.lijf([((0, -1.72, 2.4), (.62, .6, .55)), ((.35, -1.65, 2.2), (.42, .5, .42)), ((-.35, -1.65, 2.2), (.42, .5, .42)), ((0, -2.3, 2.1), (.33, .5, .28))], 'vacht', 'kop', lambda p: .16+.05*ruis(p, 3)-.35*max(0, 2.2-p.z), voxel=.045, glad=8)
    for x, z in kant:
        for a, b, r in (((.6, -1.7, 2.35), (.98, -1.45, 2.3), .18), ((.6, -1.65, 2.12), (.95, -1.4, 1.95), .2), ((.42, -1.7, 1.95), (.62, -1.5, 1.62), .2)): pels(m, 'vacht', 'kop', zij(x, a), zij(x, b), r, .7, (x*.3, -1, .2), extra=.12)
        O = V((x*.6, -1.72, 2.92)); D = Matrix.Rotation(x*.75, 3, 'Z'); m.bol('vacht', 'oor1'+z, O, (.28, .2, .29), D, 16, .16); m.bol('oor', 'oor1'+z, O+D@V((0, -.15, -.03)), (.17, .09, .18), D, 12, -.1)
    ogen(m, .3, 2.45, .17, .11, .45, scheef=18); m.ankers['snuit'] = m.voor(0, 2.22); m.bol('neus', 'kop', m.voor(0, 2.18, -.02), (.16, .12, .12), n=12)
    for x in (1, -1): m.buis('mond', 'kop', [m.voor(0, 1.98, .01), m.voor(x*.16, 1.95, .01), (x*.31, -2.25, 1.98), (x*.34, -2.0, 2.02)], [.025]*4, 6)
    for x in (1, -1): m.buis('wenk', 'kop', [m.voor(x*.1, 2.46, .03), m.voor(x*.28, 2.58, .04), m.voor(x*.46, 2.68, .02)], [.06, .08, .03], 6)
    C, naar = V((0, -1.6, 2.4)), lambda p: C+V((0, -.06, -.3))+(p-C)*.94
    for i in range(begin, len(m.v)): m.v[i] = naar(m.v[i])
    m.ankers['snuit'] = naar(m.ankers['snuit'])
    for x, z in kant:
        vb, ab = ['boven'+z, 'onder'+z, 'voorpoot'+z], ['dij'+z, 'scheen'+z, 'achterpoot'+z]
        m.bol('vacht', 'schoft'+z, (x*.86, -.58, 1.95), (.52, .64, .72), n=20, extra=tint(2.2, .16, .3)); [pels(m, 'vacht', 'schoft'+z, zij(x, a), zij(x, b), .34, .5, (x, 0, .3), extra=.12) for a, b in (((1.05, -.75, 2.35), (1.5, -.6, 1.75)), ((1.05, -.35, 2.3), (1.45, .0, 1.7)))]; poot(m, lambda p, x=x: 'schaduw' if x*p.x < .84 and p.z > .3 else 'vacht', vb, [zij(x, p) for p in ((.9, -.65, 1.7), (1.05, -.65, 1.0), (1.04, -.85, .25))], [(.5, .55), .47, .43], extra=lambda p, x=x: .12-.2*max(0, 1-p.z/1.6)-.5*max(0, .95-x*p.x), n=18); voet(m, 'vacht', 'voorpoot'+z, (x*1.04, -1.0), (.5, .52, .27), 4, 'klauw', .27, .06)
        m.bol('vacht', 'dij'+z, (x*.88, 1.2, 1.65), (.52, .72, .75), n=20, extra=tint(2.0, .14, .32)); poot(m, lambda p, x=x: 'schaduw' if x*p.x < 1.0 and p.z > .3 else 'vacht', ab, [zij(x, p) for p in ((.95, 1.2, 1.5), (1.24, 1.1, .95), (1.34, 1.42, .25))], [(.5, .66), (.46, .5), .42], extra=lambda p, x=x: .08-.15*max(0, 1-p.z/1.4)-.45*max(0, 1.05-x*p.x), n=18); voet(m, 'vacht', 'achterpoot'+z, (x*1.34, 1.22), (.46, .52, .26), 4, 'klauw', .27, .04)
        krans(m, 'vacht', vb, (x*1.05, -.5, 1.1), (.42, .4), 4, .4, .2, 20 if x > 0 else 70, 110 if x > 0 else 160, .5, .1, 9)
        ruit(m, vb, (x*1.3, -1.02, 1.2), (x*.6, -.85, .1), .2, .44, .13, scheef=-x*28); ruit(m, vb, (x*1.46, -.84, 1.42), (x*.8, -.6, .1), .12, .32, .11, scheef=-x*40)
        ruit(m, ab, (x*1.42, 1.5, 1.8), (x, .35, .1), .2, .4, .12, scheef=x*18); ruit(m, ab, (x*1.6, 1.62, 1.28), (x, .4, 0), .2, .47, .12, scheef=-x*8)
ANIM = dict(STANDAARD, loop=dict(n=12, fps=11, richtingen=8))
def houding(h, naam, k, n):
    f = k/n*math.tau; t = k/max(1, n-1); u = k/n; L.stand = dict(loop=0, slaap=.3).get(naam, 1); L.beweeg(h, naam, k, n); g = lambda a, b=None: (h.maat('kam1', *(a,)*3), h.maat('kam2', *(b or a,)*3))
    if naam == 'rust': a = (1-c_(2*f))/2; g(1+.03*a); h.bij('oor1.L', y=K(u, (.3, 0), (.36, 14), (.42, 0))); h.bij('oor1.R', y=-K(u, (.7, 0), (.76, 14), (.84, 0)))
    elif naam == 'loop': [(h.schuif('schoft'+z, z=.17*q, y=.1*c_(f+w)), h.draai('schoft'+z, x=7*c_(f+w))) for z, w in (('.L', 0), ('.R', math.pi)) for q in (-c_(f+w-.2),)]; h.bij('kam1', y=5*s_(f-.6)); h.bij('kam2', y=-4*s_(f-1.2)); h.bij('nek', z=3*s_(f), x=2.5*s_(2*f)); [h.bij('oor1'+z, x=6*s_(2*f)) for x, z in kant]
    elif naam == 'aanval': g(1+.22*K(t, (.05, 0), (.35, 1), (.7, .9), (1, 0))); h.bij('kam1', x=K(t, (0, 0), (.3, -8), (.6, 14), (1, 0))); [h.bij('oor1'+z, x=K(t, (0, 0), (.3, 34), (.75, 26), (1, 0))) for x, z in kant]
    elif naam == 'geraakt': a = K(t, (0, .6), (.2, 1), (.6, .5), (1, 0)); g(1-.12*a); h.bij('kam1', y=5*s_(5*math.tau*t)*(1-t)); [h.bij('oor1'+z, x=30*a) for x, z in kant]
    elif naam == 'winst': g(1.06+.09*s_(2*f)); [h.bij('oor1'+z, y=x*8*s_(4*f)) for x, z in kant]
    elif naam == 'slaap': g(.93+.03*(1-c_(f))/2); [h.bij('oor1'+z, x=20) for x, z in kant]
