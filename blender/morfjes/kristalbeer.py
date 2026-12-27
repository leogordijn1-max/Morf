"""Kristalbeer (kristalbeer), naar blender/creatures/kristalbeer/kristalbeer_ontwerp.png: zware ijsbeer met een hoge schoft en een kam van kristallen die opzwelt als hij kwaad wordt."""
from vriesbeer import *
ID, NAAM = 'kristalbeer', 'Kristalbeer'
FRAME = (144, 120); PXU = 16.6; VOET = 22; HOOGTE, BREEDTE = 4.8, 5.8; OPZIJ = .1
KLEUR = dict(vacht='040d2f 518eb6 9ccbd9 d6eeea f3fcf6', schaduw='040d2f 0c2b66 265a91 518eb6 88c1d2', oor='040d2f 265a91 3876ab 60a6c6 88c1d2', neus='040d2f 040d2f 0c2040 2a3f66 6c7d98', mond='040d2f 0c2b66 0c2b66 265a91 3876ab', klauw='0c2b66 518eb6 aed9de f0fbf3 ffffff') | IJS | oogkleuren('040d2f', '0bcafb')
NAAD = NAAD+[('klauw', ('vacht',))]; LIJN = DRAADKLEUR = '040d2f'; ZACHT = ('vacht', 'schaduw', 'klauw'); PLOOI = .28; GEWICHT = dict(neus=2, oor=1.2, ijs=1.2, ijsl=1.4, ijsd=1.1)
globals().update(oogset('streng', '040d2f', 'ffffff', '0448c6', '0bcafb', '73eefc'))
SNUIT = dict(delen=('neus', 'mond'), onder='vacht', breed=7, kleur=dict(H='6c7d98', N='040d2f', R='0c2b66', P='3876ab', W='ffffff'))
SNUITPATROON = dict(open=['.HNNNN.', '..NNN..', '...N...', '.NN.NN.'], groot=['.HNNNN.', '..NNN..', '.NNNNN.', '.WPPPW.', '.NPPPN.', '..NNN..'], dicht=['.HNNNN.', '..NNN..', '...N...', '.NNNNN.'])
class Beer(Viervoeter):
    stand = 1                                             # passend bij het ontwerp: links voor staat naar achteren, rechts voor naar voren
    def poten(s, h, voor=((0, 0, 0),)*2, achter=((0, 0, 0),)*2, pv=(0, 0), pa=(0, 0)): v = lambda P, D: tuple(tuple(V(q)+V((0, d*s.stand, 0))) for q, d in zip(P, D)); Viervoeter.poten(s, h, v(voor, (.35, -.4)), v(achter, (.42, -.42)), pv, pa)
L = Beer(borst=(-.75, 2.0), heup=(1.2, 1.85), nek=(-1.0, 2.15), kop=(-1.45, 2.2), kruin=(-1.75, 2.95), voor=[(.88, -.75, 1.75), (1.04, -.6, 1.0), (1.04, -.85, .3), (1.04, -1.35, .14)], achter=[(.92, 1.2, 1.7), (1.25, .75, 1.05), (1.34, 1.45, .3), (1.34, .95, .14)], buik=.95, gang='stap', zwaar=.7, aanval='ram', winst='steiger', kin=.75,
         extra=keten('oor.L', [(.52, -1.35, 2.75), (.68, -1.3, 3.15)], 'kop') | {'kam1': ((0, -.2, 2.8), (0, .3, 3.6), 'borst'), 'kam2': ((0, 1.6, 2.3), (0, 2.1, 2.6), 'heup')})
BOT, VOETEN = L.BOT, L.VOETEN; NAVEER = veren(BOT, 'oor', 3.6, .4, 12, 1)

def bouw(m):
    E = tint(2.5, .13, .3)
    m.lijf([((0, -.55, 1.95), (1.0, .85, .88)), ((0, -.25, 2.3), (.85, .75, .68)), ((0, .4, 1.95), (.92, 1.0, .78)), ((0, 1.25, 1.85), (.95, .85, .78))], lambda p: 'schaduw' if p.z < 1.42 else 'vacht', ['heup', 'borst'], E)
    m.lijf([((0, -1.0, 2.2), (.85, .6, .75))], 'vacht', ['nek', 'borst'], E)
    # manen in lagen, donkere buikvacht, broekplukken achter
    for c, r, a, l, w, v, t, u, zd in (((0, -.95, 2.35), (.95, .55), 9, .62, .3, 178, 362, .35, 1), ((0, -.8, 2.0), (.98, .6), 9, .65, .32, 178, 362, .25, 2), ((0, -.35, 2.65), (.85, .6), 9, .6, .32, 120, 420, .9, 3), ((0, .3, 2.55), (.78, .6), 7, .6, .32, 0, 180, .9, 4), ((0, 1.3, 2.2), (.75, .75), 7, .65, .34, 0, 180, .55, 5), ((0, 1.35, 1.75), (.8, .75), 7, .7, .32, 20, 160, .25, 6)): krans(m, 'vacht', ['borst', 'nek'] if v > 100 else ['borst', 'heup'], c, r, a, l, w, v, t, u, .13, zd)
    krans(m, 'schaduw', 'borst', (0, -.75, 1.6), (.62, .55), 7, .6, .27, 190, 350, .1, 0, 7); krans(m, 'schaduw', 'lijf', (0, .35, 1.4), (.6, .7), 8, .35, .22, 0, 360, .1, 0, 8)
    pels(m, 'vacht', 'heup', (0, 1.75, 2.2), (0, 2.12, .95), .42, .5, (0, 1, .2), extra=.14)
    # kristalkam: hoog op de schoft, aflopend naar de zijkanten en de heup
    for a, b, r in (((0, -.45, 2.85), (0, .05, 3.85), .28), ((0, .05, 2.75), (0, 1.05, 3.85), .36), ((0, .6, 2.55), (0, 1.6, 3.25), .3)): kristal(m, 'kam1', a, b, r, 6, .45)
    for x, z in kant:
        for a, b, r in (((.42, -.1, 2.8), (.68, .55, 3.5), .24), ((.7, .15, 2.6), (1.15, 1.0, 3.05), .27), ((.42, .75, 2.5), (.62, 1.4, 2.9), .2), ((.92, -.25, 2.45), (1.4, .1, 2.8), .16)): kristal(m, 'kam1', zij(x, a), zij(x, b), r, 6, .45)
        kristal(m, 'kam2', (x*.3, 1.45, 2.4), (x*.45, 1.95, 2.8), .17); kristal(m, 'kam2', (x*.68, 1.6, 2.2), (x*.9, 2.2, 2.4), .19)
    kristal(m, 'kam2', (0, 1.6, 2.4), (0, 2.22, 2.72), .22)
    # kop: brede snuit, zware wangen
    m.lijf([((0, -1.72, 2.4), (.62, .6, .55)), ((.35, -1.65, 2.2), (.42, .5, .42)), ((-.35, -1.65, 2.2), (.42, .5, .42)), ((0, -2.3, 2.1), (.33, .5, .28))], 'vacht', 'kop', lambda p: .16+.05*ruis(p, 3)-.35*max(0, 2.2-p.z), voxel=.045, glad=8)
    for x, z in kant:
        for a, b, r in (((.6, -1.7, 2.35), (.98, -1.45, 2.3), .18), ((.6, -1.65, 2.12), (.95, -1.4, 1.95), .2), ((.42, -1.7, 1.95), (.62, -1.5, 1.62), .2)): pels(m, 'vacht', 'kop', zij(x, a), zij(x, b), r, .7, (x*.3, -1, .2), extra=.12)
        O = V((x*.62, -1.4, 2.88)); D = Matrix.Rotation(x*.75, 3, 'Z'); m.bol('vacht', 'oor1'+z, O, (.28, .2, .29), D, 16, .16); m.bol('oor', 'oor1'+z, O+D@V((0, -.15, -.03)), (.17, .09, .18), D, 12, -.1)
    ogen(m, .3, 2.45, .17, .11, .45, scheef=18); m.ankers['snuit'] = m.voor(0, 2.22); m.bol('neus', 'kop', m.voor(0, 2.18, -.02), (.16, .12, .12), n=12)
    for x in (1, -1): m.buis('mond', 'kop', [m.voor(0, 1.98, .01), m.voor(x*.16, 1.95, .01), (x*.31, -2.25, 1.98), (x*.34, -2.0, 2.02)], [.025]*4, 6)
    for x, z in kant:
        vb, ab = ['boven'+z, 'onder'+z, 'voorpoot'+z], ['dij'+z, 'scheen'+z, 'achterpoot'+z]
        m.bol('vacht', 'boven'+z, (x*.88, -.65, 1.85), (.46, .6, .66), n=20, extra=tint(2.2, .16, .3)); poot(m, 'vacht', vb, [zij(x, p) for p in ((.9, -.65, 1.7), (1.05, -.65, 1.0), (1.04, -.85, .25))], [(.5, .55), .47, .43], extra=tint(1.6, .14, .2), n=18); voet(m, 'vacht', 'voorpoot'+z, (x*1.04, -1.0), (.5, .52, .27), 4, 'klauw', .27, .06)
        m.bol('vacht', 'dij'+z, (x*.88, 1.2, 1.65), (.52, .72, .75), n=20, extra=tint(2.0, .14, .32)); poot(m, 'vacht', ab, [zij(x, p) for p in ((.95, 1.2, 1.5), (1.24, 1.1, .95), (1.34, 1.42, .25))], [(.5, .66), (.46, .5), .42], extra=tint(1.4, .08, .15), n=18); voet(m, 'vacht', 'achterpoot'+z, (x*1.34, 1.22), (.46, .52, .26), 4, 'klauw', .27, .04)
        krans(m, 'vacht', vb, (x*1.05, -.5, 1.1), (.42, .4), 4, .4, .2, 20 if x > 0 else 70, 110 if x > 0 else 160, .5, .1, 9)
        ruit(m, vb, (x*1.3, -1.02, 1.2), (x*.6, -.85, .1), .2, .44, .13, scheef=-x*28); ruit(m, vb, (x*1.46, -.84, 1.42), (x*.8, -.6, .1), .12, .32, .11, scheef=-x*40)
        ruit(m, ab, (x*1.42, 1.5, 1.8), (x, .35, .1), .2, .4, .12, scheef=x*18); ruit(m, ab, (x*1.6, 1.62, 1.28), (x, .4, 0), .2, .47, .12, scheef=-x*8)
ANIM = dict(STANDAARD, loop=dict(n=12, fps=11, richtingen=8))
def houding(h, naam, k, n):
    f = k/n*math.tau; t = k/max(1, n-1); u = k/n; L.stand = dict(loop=0, slaap=.3).get(naam, 1); L.beweeg(h, naam, k, n); g = lambda a, b=None: (h.maat('kam1', *(a,)*3), h.maat('kam2', *(b or a,)*3))
    if naam == 'rust': a = (1-c_(2*f))/2; g(1+.03*a); h.bij('oor1.L', y=K(u, (.3, 0), (.36, 14), (.42, 0))); h.bij('oor1.R', y=-K(u, (.7, 0), (.76, 14), (.84, 0)))
    elif naam == 'loop': h.bij('kam1', y=2*s_(f-.5)); h.bij('nek', z=3*s_(f)); [h.bij('oor1'+z, x=6*s_(2*f)) for x, z in kant]
    elif naam == 'aanval': g(1+.22*K(t, (.05, 0), (.35, 1), (.7, .9), (1, 0))); h.bij('kam1', x=K(t, (0, 0), (.3, -8), (.6, 14), (1, 0))); [h.bij('oor1'+z, x=K(t, (0, 0), (.3, 34), (.75, 26), (1, 0))) for x, z in kant]
    elif naam == 'geraakt': a = K(t, (0, .6), (.2, 1), (.6, .5), (1, 0)); g(1-.12*a); h.bij('kam1', y=5*s_(5*math.tau*t)*(1-t)); [h.bij('oor1'+z, x=30*a) for x, z in kant]
    elif naam == 'winst': g(1.06+.09*s_(2*f)); [h.bij('oor1'+z, y=x*8*s_(4*f)) for x, z in kant]
    elif naam == 'slaap': g(.93+.03*(1-c_(f))/2); [h.bij('oor1'+z, x=20) for x, z in kant]
