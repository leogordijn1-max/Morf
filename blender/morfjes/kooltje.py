"""Sintelwelp (kooltje), naar blender/creatures/kooltje/sintelwelp_ontwerp.png: een vossenwelp met reuzenoren en een vlam aan zijn staart.
Hij zit in rust en loopt op vier poten; de vlam, de staart en de oren deinen vanzelf na."""
import math
from mathutils import Matrix, Vector as V
from werkplaats import ruis, spiegel
ID, NAAM = 'kooltje', 'Sintelwelp'
FRAME = (120, 104); PXU = 14.4; VOET = 17; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 4.7, 5.2; PRENTMAAT = (65, 77); OPZIJ = .2
KLEUR = dict(vacht='1e0323 300d31 4b1f47 602652 85407c', poot='1e0323 300d31 4b1f47 602652 85407c', oor='1e0323 2f0b30 3f173e 55214c 7a3a78', rand='1e0323 6d3a8c 8d50a8 a563bd c98be0', rood='1e0323 b0222e d92f35 f43c3b ff6a50', wit='43132c de8673 f0ad86 fedcab fff2cf', merk='4a1414 e5411b fd7111 fec421 ffe25a',
             vlam='c81e1c e8301e fc6420 fec828 fff06a', neus='1e0323 1e0323 2e1023 3a1530 6b3a5a', lijn='1e0323 1e0323 1e0323 1e0323 1e0323', roze='481020 a83a48 c9485a ee6f78 ffa0a0', oogl='1e0323 1e0323 2a0820 34102a 4a1a3a', irisl='8a3a08 e08a10 f4a814 fdc31c ffe060', pupill='1e0323 1e0323 2e0a18 3f0d0f 6a2010', glansl='fff6d0 fff6d0 fff6d0 fff6d0 ffffff')
KLEUR |= {k[:-1]+'r': KLEUR[k] for k in ('oogl', 'irisl', 'pupill', 'glansl')}
TOON = (.4, .72, .97); HUID = 'vacht'; LIJN = DRAADKLEUR = '1e0323'; PLOOI = .28; ZACHT = ('wit', 'vlam'); DRAAD = (); DRADEN = []; GLOED = ('vlam',); NAAD = [('poot', ('vacht',))]; GEWICHT = dict(merk=1.7, neus=2, lijn=1.8, roze=1.5, rand=1.25, vlam=1.3, rood=1.1)
OOGDELEN = {k: ('oog'+e, 'iris'+e, 'pupil'+e, 'glans'+e) for k, e in (('L', 'l'), ('R', 'r'))}; OOGMAAT = (7, 6); OOGKLEUR = '1e0323 fff6d0 4a1210 e8920f fdc81e b07ad0'
OOGPATROON = dict(open=['.NNNNN.', 'NCWDDCN', 'NCDDDCN', 'NCDDDCN', 'NBCDCBN', '.NNNNN.'], half=['.......', 'NNNNNNN', 'NCDDDCN', 'NBCDCBN', '.NNNNN.', '.......'], dicht=['.......', '.......', 'L.....L', 'LL...LL', '.LLLLL.', '.......'], blij=['.......', '.LLLLL.', 'LL...LL', 'L.....L', '.......', '.......'], knijp=['LL.....', '..LL...', '....LL.', '....LL.', '..LL...', 'LL.....'])
SNUIT = dict(delen=('lijn', 'neus', 'roze'), onder='wit', breed=7, kleur=dict(H='6b3a5a', N='1e0323', R='a83a48', P='ee6f78'))
SNUITPATROON = dict(open=['..NNN..', '...N...', '.N.N.N.', '..N.N..'], groot=['..NNN..', '...N...', '.NNNNN.', '..RPR..', '..PPP..'], dicht=['..NNN..', '...N...', '..N.N..'])
SPINE = ['heup', 'borst', 'nek', 'kop']
BOT = spiegel({'wortel': ((0, 0, 0), (0, 0, .5), None), 'heup': ((0, .8, .6), (0, .35, .95), 'wortel'), 'borst': ((0, .35, .95), (0, -.15, 1.45), 'heup'), 'nek': ((0, -.1, 1.5), (0, -.08, 1.95), 'borst'), 'kop': ((0, -.08, 1.95), (0, -.05, 3.3), 'nek'),
    'oor.L': ((.52, -.02, 2.95), (.82, .32, 3.8), 'kop'), 'oortip.L': ((.82, .32, 3.8), (.97, .62, 4.62), 'oor.L'), 'oog.L': ((.44, -.7, 2.33), (.5, -1, 2.33), 'kop'), 'kaak': ((0, -.8, 1.95), (0, -1.1, 1.9), 'kop'),
    'dij.L': ((.48, .82, .72), (.6, .1, .85), 'heup'), 'scheen.L': ((.6, .1, .85), (.64, .16, .16), 'dij.L'), 'achterpoot.L': ((.64, .16, .16), (.64, -.2, .12), 'scheen.L'),
    'boven.L': ((.32, -.3, 1.22), (.32, -.18, .68), 'borst'), 'onder.L': ((.32, -.18, .68), (.29, -.42, .15), 'boven.L'), 'voorpoot.L': ((.29, -.42, .15), (.29, -.75, .12), 'onder.L'),
    'staart1': ((.1, 1.12, .34), (.75, 1.5, .3), 'heup'), 'staart2': ((.75, 1.5, .3), (1.3, 1.62, .62), 'staart1'), 'staart3': ((1.3, 1.62, .62), (1.5, 1.62, 1.2), 'staart2'), 'vlam': ((1.5, 1.62, 1.2), (1.5, 1.62, 1.75), 'staart3'), 'vlamtip': ((1.5, 1.62, 1.75), (1.5, 1.62, 2.45), 'vlam')})
NAVEER = {'oor.L': (4.5, .45, 16), 'oor.R': (4.5, .45, 16), 'oortip.L': (3.4, .3, 24), 'oortip.R': (3.4, .3, 24), 'staart2': (2.6, .4, 26), 'staart3': (2.3, .35, 30), 'vlam': (2.6, .4, 20), 'vlamtip': (2.3, .35, 26)}

def bouw(m):
    def huid(p):
        j = ruis(p, 5)*.09; x = abs(p.x)
        if p.z > 1.72 and p.z < 2.24-.12*max(0, 1-x/.3)*0+j*.6 and p.y < -.05+.25*(x > .6): return 'wit'
        return 'wit' if .85+1.25*x+j*2 < p.z < 1.8 and p.y < -.1 else 'vacht'
    m.lijf([((0, -.05, 2.62), (.86, .78, .8)), ((0, -.62, 2.05), (.46, .5, .3)), ((.42, -.3, 2.08), (.52, .5, .36)), ((-.42, -.3, 2.08), (.52, .5, .36)), ((0, -.02, 1.7), (.5, .44, .42)), ((0, -.1, 1.3), (.6, .5, .5)), ((0, .3, .95), (.64, .58, .55)), ((0, .74, .62), (.7, .58, .55))], huid, SPINE, lambda p: .1*ruis(p, 1.6)+.12*max(0, p.z-2.9)-.12*max(0, 1-p.z/.9), voxel=.05, glad=8)
    for x, z in ((1, '.L'), (-1, '.R')):
        # wangharen en borstplukjes
        for a, b, r in (((.7, -.38, 2.12), (1.18, -.24, 2.24), .23), ((.68, -.36, 1.98), (1.12, -.22, 1.95), .23), ((.56, -.4, 1.88), (.95, -.25, 1.7), .2)): a, b = (V((x*q[0], q[1], q[2])) for q in (a, b)); m.buis('wit', 'kop', [a, a.lerp(b, .5), b], [r, r*.72, .02], 8, plat=.7)
        for a, b in (((.26, -.42, 1.66), (.52, -.5, 1.42)), ((.14, -.5, 1.5), (.28, -.62, 1.12))): a, b = (V((x*q[0], q[1], q[2])) for q in (a, b)); m.buis('wit', 'borst', [a, a.lerp(b, .5), b], [.18, .13, .02], 8, plat=.6)
        # oor: grote schelp met paarse rand, rood van binnen en een lichte pluk
        A = [V((x*q[0], q[1], q[2])) for q in ((.5, -.02, 2.75), (.68, .1, 3.1), (.82, .26, 3.55), (.9, .4, 3.95), (.95, .52, 4.3), (.97, .62, 4.62))]; B = [.42, .58, .6, .47, .28, .05]; nr = V((x*.62, -.78, .2)).normalized()
        def oorkleur(p, A=A, B=B, nr=nr, x=x):
            t = min(range(5), key=lambda i: abs((A[i].z+A[i+1].z)/2-p.z)); f = max(0, min(1, (p.z-A[t].z)/(A[t+1].z-A[t].z))); c = A[t].lerp(A[t+1], f); b = B[t]*(1-f)+B[t+1]*f; u = (p-c).length/max(b, .05)
            if u > .8 and p.z > 3.02: return 'rand'
            return 'rood' if (p-c).dot(nr) < -.01 and p.z < 3.5 and x*(p.x-c.x) > .1 and abs(p.z-3.15-.5*x*(p.x-c.x)) < .13 else 'oor'
        m.buis(oorkleur, lambda p, z=z: ['oor'+z, 'oortip'+z], A, [(b, .13 if i < 5 else .03) for i, b in enumerate(B)], 22, op=nr)
        m.buis('rood', lambda p, z=z: ['oor'+z, 'oortip'+z], [q+nr*.1-V((0, 0, .06)) for q in A[:5]], [(.2, .07), (.38, .07), (.38, .07), (.26, .06), (.06, .03)], 16, op=nr); m.buis('wit', 'oor'+z, [q+nr*.16-V((x*.05, 0, .08)) for q in A[:4]], [(.12, .05), (.27, .06), (.25, .05), (.05, .02)], 12, op=nr, extra=.1)
        # oog, van buiten naar binnen: rand, iris, pupil, glans
        o = 'oog'+z; e = 'l' if x > 0 else 'r'; D = Matrix.Rotation(x*.42, 3, 'Z'); C = m.voor(x*.45, 2.37, .02)
        for n, u, w in (('oog', (0, 0, 0), (.27, .1, .23)), ('iris', (0, -.05, 0), (.21, .08, .18)), ('pupil', (0, -.09, .01), (.09, .05, .13)), ('glans', (-.05, -.13, .07), (.045, .03, .045))): m.bol(n+e, o, C+D@V(u), w, D, 14)
        # poten: dij met rode strepen, slanke voorpoot, crèmekleurige voetjes
        streep = lambda p, x=x: 'rood' if x*p.x > .62 and (.94 < p.z+.55*abs(p.y-.42) < 1.14 or (.62 < p.z+.5*abs(p.y-.55) < .8 and p.y > .2)) else 'poot'
        m.bol(streep, 'dij'+z, (x*.56, .52, .68), (.34, .56, .52), Matrix.Rotation(-.12, 3, 'X'), 36, extra=lambda p: .06); m.buis('poot', lambda p, z=z: ['dij'+z, 'scheen'+z], [(x*.6, .2, .82), (x*.63, .2, .5), (x*.64, .18, .16)], [.24, .19, .17], 12, op=(0, 1, 0)); m.bol('wit', 'achterpoot'+z, (x*.64, -.02, .13), (.2, .32, .14), n=14, extra=.12)
        kous = lambda p: 'rood' if p.z < .52+.1*math.sin(p.x*26) and p.z > .3+.08*math.sin(p.x*26+1) else 'poot'
        m.buis(kous, lambda p, z=z: ['boven'+z, 'onder'+z], [V((x*.32, -.28, 1.25)), V((x*.33, -.24, .95)), V((x*.32, -.2, .7)), V((x*.31, -.3, .42)), V((x*.29, -.42, .16))], [.24, .22, .18, .165, .16], 14, op=(0, 1, 0)); m.bol('wit', 'voorpoot'+z, (x*.29, -.54, .13), (.19, .28, .14), n=14, extra=.12)
    # voorhoofdsteken, snuit
    C = m.voor(0, 2.86, .0); T = Matrix.Rotation(-.42, 3, 'X'); m.bol('merk', 'kop', C-V((0, .03, 0)), (.25, .12, .4), T, 4, extra=.2); m.bol('rood', 'kop', C-V((0, .1, 0)), (.09, .08, .17), T, 4)
    m.ankers['snuit'] = m.voor(0, 2.2); m.bol('neus', 'kop', m.voor(0, 2.13, .0), (.13, .1, .08), n=12, extra=.1); C = m.voor(0, 1.93, -.02)
    m.buis('lijn', 'kop', [m.voor(q, 1.96+.35*abs(q), .01) for q in (-.2, -.1, 0, .1, .2)], [.028]*5, 6); m.bol('roze', 'kaak', C+V((0, .04, -.02)), (.12, .06, .06), n=10)
    # staart en vlam: buitenrand rood, hart geel (zie GLOED), met twee losse tongen
    S = [V(q) for q in ((.05, 1.0, .4), (.4, 1.35, .28), (.78, 1.5, .3), (1.08, 1.6, .42), (1.32, 1.62, .66), (1.45, 1.62, .92), (1.5, 1.62, 1.28))]; m.buis('vacht', lambda p: ['heup', 'staart1', 'staart2', 'staart3'] if p.x < 1.4 else {'staart3': 1}, S, [.2, .17, .15, .14, .13, .115, .09], 12, extra=.08)
    warm = lambda p: -.68-.38*max(0, p.z-1.55)+.35*max(0, 1.5-p.z); L = lambda *q: [V((1.5+a, 1.62, b)) for a, b in q]
    vuur = lambda p: {'vlam': 1-t, 'vlamtip': t} if (t := max(0, min(1, (p.z-1.55)/.45))) else 'vlam'
    m.buis('vlam', vuur, L((0, 1.18), (0, 1.28), (0, 1.46), (-.01, 1.68), (-.04, 1.9), (-.04, 2.12), (.03, 2.32), (.12, 2.5)), [.1, .3, .43, .44, .36, .24, .13, .02], 18, op=(0, 1, 0), extra=warm)
    for a in (.4, 2.6, 4.7): q = V((math.cos(a), math.sin(a), 0)); m.buis('vlam', vuur, [V((1.5, 1.62, 1.5))+q*.25, V((1.5, 1.62, 1.78))+q*.38, V((1.5, 1.62, 2.08))+q*.4], [.2, .16, .02], 10, op=(0, 1, 0), extra=lambda p: warm(p)-.1)

ANIM = dict(rust=dict(n=16, fps=7, richtingen=8), loop=dict(n=8, fps=12, richtingen=8), aanval=dict(n=9, fps=16, eenmalig=True), geraakt=dict(n=7, fps=13, eenmalig=True), winst=dict(n=12, fps=13), slaap=dict(n=8, fps=4))
PRENT = [0, 1, 2, 13, 14, 15]; KEER = (1, 2, 3)
acht = lambda a, b, c, d, e: (a, e, d, c, b, c, d, e)      # voor, achter, schuin achter, opzij, schuin voor; naar rechts is het spiegelbeeld
DRAAIMEE = {'staart1': acht((-14, 0, .88), (8, 0, .88), (105, 0, .88), (30, 0, .85), (0, 0, .88)), 'oor.R': acht(0, 0, 0, 0, 36)}   # staart altijd naast het lijf, het verste oor toont schuin zijn schelp
VOETEN = [v+z for v in ('voorpoot', 'achterpoot') for z in ('.L', '.R')]
s, c = math.sin, math.cos
VP, AP = (.29, -.42, .15), (.64, .16, .16)                # voeten in zit
def poten(h, voor, achter, pv=(0, 0), pa=(0, 0)):         # per kant (links, rechts) een verschuiving (x, y, z) van de voet
    for i, (x, z) in enumerate(((1, '.L'), (-1, '.R'))):
        a, b = voor[i], achter[i]; h.been('boven'+z, 'onder'+z, 'voorpoot'+z, (x*(VP[0]+a[0]), VP[1]+a[1], VP[2]+a[2]), (0, .9, .2), pv[i]); h.been('dij'+z, 'scheen'+z, 'achterpoot'+z, (x*(AP[0]+b[0]), AP[1]+b[1], AP[2]+b[2]), (0, -1, .5), pa[i])
def vuur(h, k, n, groot=1, los=False):                    # flakkeren: gehele aantallen slagen, zodat de lus sluit
    f = k/n*math.tau; a, b, e = (3, 4, 5) if n > 8 else (1, 2, 1)
    h.draai('vlam', y=7*s(a*f)+4*s(b*f+1)); h.maat('vlam', groot*(1+.07*s(b*f)), groot*(1+.07*c(a*f)), groot*(1+.1*s(a*f+2))); h.draai('vlamtip', y=17*s(b*f+.6)+9*s(e*f), x=9*c(a*f)); h.maat('vlamtip', 1-.08*s(b*f), 1, 1+.2*s(b*f+1.3)+.1*c(e*f))
def sta(h, hoog=0, helling=25, y=0): h.schuif('heup', y=y, z=.5+hoog); h.draai('heup', x=helling)
O = (0, 0, 0)
def houding(h, naam, k, n):
    f = k/n*math.tau; d, p = h.draai, h.paar; T = lambda *r: r[k]
    if naam == 'rust':                                    # zit, ademt, draait zijn oren los van elkaar en kwispelt traag met de vlam
        a = (1-c(2*f))/2; kijk = T(0, 0, 0, 0, 12, 22, 24, 24, 16, 4, 0, -10, -20, -20, -8, 0); h.maat('borst', 1+.03*a, 1+.03*a, 1+.012*a); d('kop', z=kijk, y=T(0, 0, 0, 0, 2, 6, 8, 8, 4, 0, 0, -3, -6, -5, -1, 0), x=-1.5*a); h.schuif('kop', z=.03*a)
        d('oor.L', z=T(0, 0, 0, 18, 26, 8, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0), y=T(0, 0, 0, 6, 8, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)); d('oor.R', z=-T(0, 0, 0, 0, 0, 0, 0, 0, 0, 16, 26, 20, 4, 14, 2, 0), y=-T(0, 0, 0, 0, 0, 0, 0, 0, 0, 6, 9, 6, 0, 4, 0, 0))
        d('staart1', z=4*s(f), y=-3*s(f)); d('staart2', y=-6*s(f-.7)); d('staart3', y=-8*s(f-1.3)); vuur(h, k, n); poten(h, (O, O), (O, O)); h.ogen = {2: 'dicht', 9: 'half', 10: 'dicht'}.get(k, 'open')
    elif naam == 'loop':                                  # lichte draf: schuine paren poten tegelijk, vlam waait naar achteren
        sta(h, .1+.05*c(2*f), 27+3*s(2*f)); d('heup', x=27+3*s(2*f), z=4*s(f)); d('borst', z=-8*s(f)); h.wereld('nek', x=6); h.wereld('kop', x=4+3*s(2*f+.8), z=2*s(f)); p('oor', x=-10-5*s(2*f)); h.wereld('staart1', x=-4+5*s(f), z=4*s(f)); d('staart2', x=-6+5*s(f-.8), z=4*s(f-.8)); d('staart3', x=-8+6*s(f-1.6)); vuur(h, k, n); d('vlam', x=-10+7*s(f-2.2), y=7*s(f-2)); d('vlamtip', x=-12+10*s(f-3), y=12*s(2*f-1))
        def stap(g): q = (g/math.tau) % 1; return (0, -.5+q/.48, 0) if q < .48 else (0, .5-(r := (q-.48)/.52)*r*(3-2*r), .32*s(r*math.pi))
        V1, V2 = stap(f), stap(f+math.pi); m = lambda q, y: (q[0], q[1]+y, q[2]); w = lambda q: 28*(q[2] > .05)
        poten(h, (m(V1, -.16), m(V2, -.16)), (m(V2, .72), m(V1, .72)), (w(V1), w(V2)), (w(V2), w(V1)))
    elif naam == 'aanval':                                # sluipt laag, springt, vlam laait op en zwiept mee over hem heen
        lucht = T(0, 0, 0, .7, 1.15, .75, 0, 0, 0); y = T(0, .25, .4, -.35, -.95, -1.15, -.9, -.4, 0); h.schuif('wortel', y=y); h.zweef = lucht; hl = T(22, 40, 46, -2, 14, 34, 34, 20, 0); h.schuif('heup', z=T(.3, .32, .34, .5, .5, .5, .4, .3, 0)); d('heup', x=hl); h.wereld('nek', x=T(4, 10, 10, 0, 10, 14, 8, 2, 0)); h.wereld('kop', x=T(0, 6, 8, -6, 2, 8, 4, 0, 0)); p('oor', x=T(-6, -24, -30, -34, -30, -18, 4, 0, 0))
        G = T(1, 1.1, 1.15, 1.35, 1.6, 1.55, 1.3, 1.1, 1); vuur(h, k, n, G); h.wereld('staart1', x=T(0, 10, 16, -20, 12, 40, 12, 2, 0)); d('staart2', x=T(0, 0, 0, -10, 15, 30, 8, 0, 0)); d('staart3', x=T(0, -10, -14, -20, 20, 30, 10, 0, 0))
        v = T((0, -.1, 0), (0, -.35, 0), (0, -.4, 0), (0, -.55, .5), (0, -.85, .35), (0, -.7, .05), (0, -.45, 0), (0, -.15, 0), O); a = T((0, .4, 0), (0, .5, 0), (0, .5, 0), (0, 1.1, .1), (0, 1.15, .45), (0, .7, .4), (0, .4, 0), (0, .2, 0), O); q = T(0, 0, 0, -20, -25, 10, 0, 0, 0); r = T(0, 0, 0, 60, 70, 30, 0, 0, 0); poten(h, (v, v), (a, a), (q, q), (r, r))
        h.ogen = T('open', 'half', 'half', 'open', 'open', 'open', 'open', 'open', 'open'); h.snuit = T('open', 'dicht', 'dicht', 'groot', 'groot', 'groot', 'groot', 'open', 'open')
    elif naam == 'geraakt':                               # duikt weg met platte oren; de vlam dooft bijna en laait weer op
        h.schuif('wortel', y=T(.25, .5, .45, .3, .15, .05, 0)); h.zweef = T(.1, .12, 0, 0, 0, 0, 0); d('heup', x=T(-8, -13, -6, 6, 4, 0, 0)); d('nek', x=T(-8, -14, 2, 14, 8, 2, 0)); d('kop', x=T(-14, -18, 6, 14, 8, 2, 0), y=T(8, 14, -12, 10, -5, 0, 0), z=T(8, 14, -10, 6, 0, 0, 0)); d('oor.L', x=T(-20, -44, -46, -36, -20, -6, 0), y=T(6, 26, 30, 20, 10, 0, 0)); d('oor.R', x=T(-20, -44, -46, -36, -20, -6, 0), y=-T(6, 26, 30, 20, 10, 0, 0))
        vuur(h, k, n, T(.8, .5, .42, .5, .7, 1.12, 1)); d('staart1', z=T(-6, -14, -10, 0, 0, 0, 0)); q = T((0, -.1, .12), (.05, -.2, .25), (0, -.1, .05), O, O, O, O); poten(h, (q, q), (O, O)); h.ogen = T('knijp', 'knijp', 'knijp', 'knijp', 'half', 'open', 'open'); h.snuit = T('groot', 'groot', 'groot', 'dicht', 'dicht', 'dicht', 'open')
    elif naam == 'winst':                                 # twee sprongen met een hele draai, vlam als een fakkel
        h.zweef = T(0, .3, .8, 1.0, .8, .3, 0, .18, .3, .15, 0, 0); d('wortel', z=T(0, 0, -50, -130, -230, -320, -360, -360, -360, -360, -360, -360)); q = T(.93, 1.05, 1.04, 1, 1, 1.05, .92, 1.04, 1, 1.04, .92, .98); h.schuif('heup', z=T(-.05, .2, .25, .25, .25, .2, -.05, .15, .2, .15, -.05, 0)); d('heup', x=T(4, 0, 2, 4, 4, 2, 6, -6, -8, -6, 4, 0)); h.maat('borst', 1, 1, q); d('kop', x=T(6, -6, -8, -8, -6, 0, 8, -8, -12, -8, 4, 0)); p('oor', x=T(0, 10, 6, 0, -6, -10, 0, 8, 4, -6, 0, 0))
        vuur(h, k, n, T(1.1, 1.25, 1.4, 1.5, 1.45, 1.35, 1.2, 1.3, 1.45, 1.35, 1.2, 1.1)); u = T(O, (0, -.1, .25), (.05, -.2, .45), (.05, -.25, .5), (.05, -.2, .45), (0, -.1, .25), O, (.05, -.25, .5), (.1, -.3, .75), (.05, -.25, .5), O, O); a = T(O, (0, .15, .1), (0, .3, .2), (0, .35, .25), (0, .3, .2), (0, .1, .1), O, (0, .1, .1), (0, .15, .15), (0, .1, .1), O, O); poten(h, (u, u), (a, a)); h.ogen = 'blij'; h.snuit = 'groot'
    elif naam == 'slaap':                                 # opgerold: kin op de pootjes, staart om zich heen, vlam klein als een nachtlampje
        a = (1-c(f))/2; d('wortel', z=-34); d('heup', x=26, z=8); h.schuif('heup', z=-.12); d('borst', x=30, z=-10); h.wereld('nek', x=62, z=0); h.wereld('kop', x=10-1.5*a, y=-8, z=34); h.schuif('kop', y=-.05, z=-.12+.03*a); h.maat('heup', 1+.035*a, 1, 1+.03*a); p('oor', x=-34-2*a, y=8)
        h.wereld('staart1', z=-62, x=-4); d('staart2', z=-46, x=0); d('staart3', z=-20, x=34); vuur(h, k, n, .62+.05*a); poten(h, ((.02, -.32, -.02),)*2, ((.1, -.02, 0),)*2); h.ogen = 'dicht'; h.snuit = 'dicht'
