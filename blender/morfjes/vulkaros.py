"""Vulkaros (vulkaros), naar blender/creatures/vulkaros/vulkaros_ontwerp.png: majestueuze vos met lavahorens, pantser, vlammenmanen en een waaier van vijf vuurstaarten.
Manen en waaier golven als vuur; bij de aanval steigert hij, klapt de waaier open en komt hij met zijn voorpoten neer."""
from anatomie import *
from werkplaats import ruis
ID, NAAM = 'vulkaros', 'Vulkaros'
FRAME = (168, 152); PXU = 18.9; VOET = 24; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 4.9, 5.7; OPZIJ = .25
KLEUR = dict(vacht='190518 1f0a20 2e1230 43203f 5a3160', pantser='190518 381434 582659 74407c 91549a', rand='190518 663067 7d4388 91549a b884c0', hoorn='09010a 1c0819 2c0f29 43203f 66386a', rood='190518 68042a a50f30 d41930 f04a2c', wit='4a1a2a cc8a80 e9b498 f8daaf fff2d8',
             manen='68042a bd0e33 f0381f fd7918 fed421', staart='4a0421 8c0730 d9202e fc641c fed421', lava='68042a de2117 fc571d fda317 fed421', merk='5a1410 e5601b fd9a17 fec92e fff08a', roze='4a1a2a a83a4c cc6d69 e19a8f f6c0b0', neus='190518 190518 2e1023 3a1530 6b3a5a') | oogkleuren('190518', 'fdc31c')
TOON = (.4, .72, .97); HUID = 'vacht'; LIJN = DRAADKLEUR = '190518'; PLOOI = .28; ZACHT = ('wit', 'manen', 'staart', 'lava'); DRAAD = (); DRADEN = []; GLOED = ('manen', 'staart', 'lava'); NAAD = [('pantser', ('vacht', 'manen', 'rood')), ('hoorn', ('manen', 'rood'))]; GEWICHT = dict(neus=2, merk=1.7, lava=1.5, rand=1.2, wit=1.1)
globals().update(oogset('vos', '190518', 'fff6d0', '4a1210', 'e8920f', 'fdc81e', 'fdb868'))
SNUIT = dict(delen=('neus',), onder='wit', breed=5, kleur=dict(H='6b3a5a', N='190518', R='a83a48', P='ee6f78')); SNUITPATROON = dict(open=['.NNN.', '..N..', 'NN.NN'], groot=['.NNN.', '..N..', 'NNNNN', '.RPR.'], dicht=['.NNN.', '..N..', '.N.N.'])
# vijf staarten (wortel, midden, krul) en de lokken van de manen
TOP = [(0, .45, 1.75), (0, .85, 1.95), (0, 1.02, 2.5), (0, 1.0, 3.1), (0, 1.12, 3.62), (0, 1.5, 3.98), (0, 1.88, 4.28), (0, 1.62, 4.55)]
MID = [(.1, .45, 1.95), (.4, .7, 2.12), (.85, 1.1, 2.36), (1.28, 1.6, 2.6), (1.58, 2.1, 2.78), (1.7, 2.42, 3.08), (1.52, 2.32, 3.4), (1.2, 1.95, 3.42)]
LAAG = [(.1, .45, 1.8), (.4, .8, 1.88), (.85, 1.3, 1.98), (1.25, 1.85, 1.98), (1.5, 2.3, 1.82), (1.48, 2.48, 1.5), (1.25, 2.25, 1.2), (1.0, 1.88, 1.2)]
ZIJ = [(.1, .5, 1.95), (.38, .75, 2.4), (.78, 1.1, 2.75), (1.15, 1.45, 2.95), (1.45, 1.75, 3.12), (1.6, 1.9, 3.4), (1.42, 1.8, 3.66), (1.12, 1.6, 3.62)]   # derde krul per kant, alleen van voren te zien
MV = [(.32, -1.75, 3.0), (.62, -1.95, 2.65), (.74, -2.0, 2.25), (.52, -2.2, 1.95), (.3, -2.36, 2.1)]          # voor, langs de kraag
MZ = [[(.42, -1.5, 3.1), (.82, -1.35, 2.72), (.98, -1.15, 2.35), (1.24, -.95, 2.18), (1.36, -.88, 2.44)], [(.35, -1.45, 3.35), (.76, -1.15, 3.15), (.98, -.85, 2.85), (1.26, -.65, 2.78), (1.34, -.65, 3.06)]]
MA = [[(.2, -1.35, 3.5), (.45, -.85, 3.3), (.58, -.45, 3.12), (.64, -.18, 3.28), (.6, -.38, 3.52)], [(.25, -1.15, 3.0), (.48, -.55, 2.65), (.54, -.18, 2.3), (.6, .08, 2.36), (.6, -.02, 2.62)]]
HOORN = [(.24, -1.85, 3.7), (.5, -1.55, 3.9), (.78, -1.12, 4.1), (.84, -.86, 4.38), (.66, -.95, 4.62), (.32, -1.28, 4.76)]
class Trots(Viervoeter):
    """Licht verspringende stand, zodat je opzij en schuin alle vier de poten ziet. stand 0..1."""
    stand = 1
    def poten(s, h, voor=((0, 0, 0),)*2, achter=((0, 0, 0),)*2, pv=(0, 0), pa=(0, 0)): v = lambda L, D: tuple(tuple(V(q)+V((0, d*s.stand, 0))) for q, d in zip(L, D)); Viervoeter.poten(s, h, v(voor, (.12, -.28)), v(achter, (.25, -.5)), pv, pa)
G = (0, 2, 4, 5, 7); q_ = lambda L: [L[i] for i in G]
L = Trots(borst=(-1.2, 1.85), heup=(.35, 1.75), nek=(-1.25, 2.3), kop=(-1.7, 3.05), kruin=(-1.8, 3.9), voor=[(.52, -1.3, 1.8), (.55, -1.08, 1.12), (.55, -1.48, .28), (.55, -1.85, .12)], achter=[(.5, .25, 1.7), (.62, -.12, 1.15), (.72, .66, .72), (.72, .55, .1)], buik=1.2, zwaar=.4, aanval='stamp', winst='brul', kin=1.2,
          extra=keten('top', q_(TOP), 'heup') | keten('mid.L', q_(MID), 'heup') | keten('laag.L', q_(LAAG), 'heup') | keten('zij.L', q_(ZIJ), 'heup') | keten('mv.L', MV[::2], 'nek') | keten('mz.L', MZ[1][::2], 'nek') | keten('ma.L', MA[0][::2], 'nek') | keten('kwast', [(0, 1.0, 1.35), (0, 1.45, 1.12), (0, 1.9, 1.05)], 'heup') | keten('oor.L', [(.42, -1.72, 3.5), (.84, -1.48, 3.86)], 'kop') | {'hoorn.L': ((.24, -1.85, 3.7), (.5, -1.55, 3.9), 'kop')})
BOT, VOETEN = L.BOT, L.VOETEN; NAVEER = {}
# per kijkrichting: de staarten waaieren achter hem uit in plaats van over zijn lijf of naar de kijker toe; van voren blijft de hoogste staart achter de manen, zodat de horens vrij staan. Het verste hoorn draait mee tot je de haak ziet
KEER = (1, 2, 3); acht = lambda a, b, c, d, e: (a, e, d, c, b, c, d, e)   # voor, achter, schuin achter, opzij, schuin voor; naar rechts is het spiegelbeeld
DRAAIMEE = {'top1': acht((0, 0, .9, (0, 0, -1.1)), 0, 0, 0, 0), 'zij1.L': acht((-4, 4, 1, (.1, 0, -.75)), *[(0, 0, .02)]*4), 'zij1.R': acht((4, -4, 1, (-.1, 0, -.75)), *[(0, 0, .02)]*4), 'mid1.L': acht((-7, 20, .92, (0, 0, -.75)), 0, 50, 12, 0), 'mid1.R': acht((7, -20, .92, (0, 0, -.75)), 0, 0, -22, -45), 'laag1.L': acht((-8, 22, .95, (0, 0, -.6)), 0, 48, 12, 0), 'laag1.R': acht((8, -22, .95, (0, 0, -.6)), 0, 0, -22, -45),
            'hoorn.L': acht(0, 0, 0, 0, 0), 'hoorn.R': acht(0, 0, 0, (0, 0, 1, (0, .22, -.36)), 34)}
for q, hz, hk in (('top', 2.6, 10), ('mid', 2.6, 10), ('laag', 2.6, 10), ('mv', 3, 10), ('mz', 3, 12), ('zij', 2.6, 8), ('ma', 3, 12), ('kwast', 2.8, 14)): NAVEER |= veren(BOT, q, hz=hz, hoek=hk)

def staart(m, S, bot, op, breed, dik=.8):
    """Reusachtige vuurstaart: donkerrood aan de wortel, oranje, en een geel hart naar de krul toe, met strepen die meedraaien."""
    N = 28; P = glad(S, N); R = [breed*K(i/(N-1), (0, .25), (.4, 1), (.6, .95), (.78, .5), (.9, .2), (1, .04)) for i in range(N)]; w = V(op).normalized()
    def warm(p): i = min(range(N), key=lambda i: (P[i]-p).length_squared); u = i/(N-1); d = p-P[i]; t = (P[min(N-1, i+1)]-P[max(0, i-1)]).normalized(); a = math.atan2(d.dot(w), d.dot(w.cross(t))); return K(u, (0, -1.45), (.3, -1.0), (.52, -.6), (.75, -.4), (1, -.75))+.2*s_(3*a+4*u)*min(1, 4*(1-u))
    m.buis('staart', bot, P, [(r, max(.02, r*dik)) for r in R], 24, op=op, extra=warm)
    for i, kz, l in ((11, 1, .6), (15, 1, .62), (19, 1, .5), (14, -1, .5)):
        t = (P[i+1]-P[i-1]).normalized(); d = P[i]-(P[i-4]+P[i+4])/2; d = (d-w*d.dot(w)-t*d.dot(t)).normalized()*kz; a = P[i]+d*R[i]*.6; e = -.5-.01*i; lok(m, 'staart', bot, [a, a+d*l*.2+t*l*.45, a+d*l*.34+t*l*1.0], R[i]*.55, .7, .25, .9, op, 9, 9, [e-.06*q for q in range(9)])
def krullok(m, S, bot, breed, op, heet=-.55):
    P = glad(S, 18); m.buis('manen', bot, P, [(r := breed*K(i/17, (0, .7), (.35, 1), (.62, .55), (.82, .24), (1, .05)), max(.02, r*.75)) for i in range(18)], 14, op=op, extra=[heet-.75*(1-i/17)**1.3+.15*i/17-(.2 if i > 16 else 0) for i in range(18)])
def scheur(m, bot, ps, r=.05, extra=-.62): m.buis('lava', bot, ps, [r*(.5 if i in (0, len(ps)-1) else 1.1) for i in range(len(ps))], 7, extra=extra)
def bouw(m):
    m.lijf([((0, -1.3, 1.85), (.62, .62, .62)), ((0, -.5, 1.75), (.5, .75, .46)), ((0, .28, 1.7), (.56, .58, .5)), ((0, -1.45, 2.4), (.48, .5, .6))], lambda p: 'rood' if p.z < 1.45+.08*s_(p.y*13) and -1 < p.y < .1 or p.z > 2.3 else 'vacht', ['heup', 'borst', 'nek'], lambda p: .12*ruis(p))
    for x, z in kant:
        for y in (-.8, -.35): pluk(m, 'vacht', 'lijf', (x*.22, y, 1.45), (x*.24, y+.18, 1.05), .17, .6, (x, 0, 0))
    # kraag: grote crème borstvacht in lagen
    kr = ['borst', 'nek']; m.lijf([((0, -1.9, 2.75), (.36, .42, .45)), ((0, -2.05, 2.25), (.46, .5, .5)), ((0, -1.9, 1.8), (.36, .4, .42))], 'wit', kr, lambda p: .1*ruis(p, 3)-.05)
    for a, b, r in (((.24, -2.2, 2.45), (.46, -2.5, 1.75), .24), ((.2, -2.05, 1.85), (.27, -2.3, 1.3), .2)):
        for x, z in kant: pluk(m, 'wit', kr, zij(x, a), zij(x, b), r, .6, (x*.3, -1, .2), extra=-.05, zak=0)
    for a, b, r in (((0, -2.3, 2.7), (0, -2.76, 2.1), .3), ((0, -2.2, 2.05), (0, -2.4, 1.12), .3)): pluk(m, 'wit', kr, a, b, r, .6, (0, -1, .2), extra=.02, zak=0)
    # kop
    def huid(p):
        x = abs(p.x); j = .04*ruis(p, 5)
        if p.z < 3.2+.35*max(0, x-.12)+j and p.y < -1.75: return 'wit'
        return 'pantser' if p.z > 3.56-.12*(x > .3)+j else 'rood'
    m.lijf([((0, -1.92, 3.4), (.5, .5, .42)), ((0, -2.1, 3.24), (.4, .42, .3)), ((0, -2.42, 3.17), (.22, .4, .18)), ((0, -2.66, 3.14), (.15, .18, .13)), ((.24, -1.98, 3.2), (.3, .36, .24)), ((-.24, -1.98, 3.2), (.3, .36, .24))], huid, 'kop', lambda p: .08, voxel=.04, glad=7)
    ogen(m, .26, 3.37, .21, .14, .5, scheef=22); m.ankers['snuit'] = m.voor(0, 3.2); m.bol('neus', 'kop', m.voor(0, 3.19), (.1, .08, .075), n=12, extra=.1)
    m.bol('merk', 'kop', m.voor(0, 3.66)-V((0, .02, -.06)), (.18, .12, .36), Matrix.Rotation(-.35, 3, 'X'), 4, extra=-.2)
    for x, z in kant:
        Z = lambda *q: [zij(x, p) for p in q]; nr = V((x*.55, -.8, .2))
        for a, b, r in (((.08, -2.36, 3.52), (.66, -1.85, 3.66), .15), ((.12, -2.22, 3.68), (.42, -1.55, 4.06), .16)): plaat(m, 'pantser', 'kop', zij(x, a), zij(x, b), r, .4, nr, 'rand')
        for mt, a, b, r in (('rood', (.36, -2.0, 3.36), (.82, -1.7, 3.42), .15), ('rood', (.36, -1.95, 3.2), (.78, -1.65, 3.18), .15), ('wit', (.3, -2.1, 3.14), (.62, -1.85, 3.1), .12)): pluk(m, mt, 'kop', zij(x, a), zij(x, b), r, .6, (0, -.6, 1), extra=.05)
        O = Z((.4, -1.74, 3.46), (.54, -1.67, 3.6), (.7, -1.58, 3.73), (.88, -1.46, 3.9)); m.buis('rood', 'oor1'+z, O, [(.17, .08), (.21, .08), (.15, .07), (.02, .02)], 14, op=nr); m.buis('roze', 'oor1'+z, [q+nr*.09 for q in O[:3]]+[O[3].lerp(O[2], .4)+nr*.07], [(.1, .04), (.14, .04), (.09, .04), (.02, .02)], 12, op=nr, extra=.15)
        # horens met lavascheuren en een binnentak
        P = glad(Z(*HOORN), 16); R = [K(i/15, (0, .21), (.45, .23), (.75, .14), (1, .02)) for i in range(16)]; m.buis('hoorn', 'hoorn'+z, P, R, 14); lok(m, 'hoorn', 'hoorn'+z, Z((.55, -1.45, 3.98), (.36, -1.42, 4.16), (.24, -1.44, 4.32), (.16, -1.5, 4.48)), .12, .9, .2, .9)
        for w in (V((x*.35, -.85, .35)), V((x*.95, .15, .25)), V((-x*.2, .9, .3))): w.normalize(); scheur(m, 'hoorn'+z, [P[i]+w*R[i]*.93+V((0, 0, .055*(-1)**j)) for j, i in enumerate((1, 3, 5, 7, 9, 11))], .045)
        # manen
        krullok(m, Z(*MV), ['mv1'+z, 'mv2'+z], .25, (x*.5, -1, .1), -.4)
        for S in MZ: krullok(m, Z(*S), ['mz1'+z, 'mz2'+z], .29, (x*.4, -.8, .5))
        for S in MA: krullok(m, Z(*S), ['ma1'+z, 'ma2'+z], .32, (x, .1, .3))
        # pantser op schouder en heup, met gouden ruiten
        sb, hb = {'borst': .55, 'boven'+z: .45}, {'heup': .6, 'dij'+z: .4}; u = (x, -.15, .25)
        for a, b, r in (((.72, -1.6, 1.8), (.92, -1.55, 1.05), .33), ((.74, -1.8, 1.72), (1.08, -.95, 1.42), .26), ((.72, -1.88, 2.02), (1.18, -.62, 2.2), .32), ((.62, -1.75, 2.28), (1.1, -.8, 2.62), .3)): plaat(m, 'pantser', sb, zij(x, a), zij(x, b), r, .3, u, 'rand')
        for a, b, r in (((.62, -.05, 1.5), (.9, 1.08, .74), .32), ((.62, -.4, 1.82), (.88, .92, 1.28), .32), ((.5, -.55, 2.05), (.76, .72, 1.76), .27)): plaat(m, 'pantser', hb, zij(x, a), zij(x, b), r, .3, (x, 0, .35), 'rand')
        for b, c in ((sb, (.93, -1.56, 1.62)), (hb, (.88, .02, 1.66))): m.bol('merk', b, zij(x, c), (.1, .19, .27), n=4, extra=-.25)
        # poten
        poot(m, 'vacht', ['boven'+z, 'onder'+z, 'voorpoot'+z], Z(*L.voor[:3], (.55, -1.55, .12)), [.4, .29, .22, .21], n=18, extra=.05); voet(m, 'vacht', 'voorpoot'+z, (x*.55, -1.66), (.28, .3, .17), 3, 'wit', .34)
        poot(m, 'vacht', ['dij'+z, 'scheen'+z, 'achterpoot'+z], Z(*L.achter[:3], (.72, .6, .12)), [(.42, .55), (.33, .4), .21, .2], n=18, extra=.05); voet(m, 'vacht', 'achterpoot'+z, (x*.72, .46), (.27, .3, .16), 3, 'wit', .34)
        vb, ab = ['boven'+z, 'onder'+z, 'voorpoot'+z], ['scheen'+z, 'achterpoot'+z]
        scheur(m, vb, Z((.42, -1.36, 1.12), (.52, -1.44, .92), (.6, -1.52, .72), (.5, -1.62, .52), (.6, -1.72, .3))); scheur(m, vb, Z((.72, -1.38, 1.1), (.62, -1.46, .88), (.56, -1.5, .74))); scheur(m, vb, Z((.83, -1.2, 1.1), (.8, -1.32, .84), (.79, -1.26, .64), (.78, -1.48, .4)))
        scheur(m, ab, Z((.95, .16, 1.0), (.97, .4, .84), (.94, .5, .66), (.93, .68, .44), (.92, .56, .24))); scheur(m, ab, Z((.96, .62, .94), (.94, .66, .74), (.93, .62, .56))); scheur(m, ab, Z((.66, .9, .72), (.78, .85, .54), (.7, .82, .3)))
        ka = lambda n: [n+'%d%s' % (i, z) for i in (1, 2, 3, 4)]; staart(m, Z(*LAAG), ka('laag'), (x*.75, -.75, .4), .5); staart(m, Z(*MID), ka('mid'), (x*.7, -.8, .35), .5); staart(m, Z(*ZIJ), ka('zij'), (x*.6, -.8, .4), .46)
    krullok(m, [(0, -1.4, 3.72), (0, -.85, 3.4), (0, -.5, 2.85), (0, -.3, 2.35), (0, -.12, 2.1)], ['nek', 'ma1.L', 'ma1.R'], .44, (0, 1, .4)); m.lijf([((0, -1.32, 2.95), (.55, .48, .6)), ((0, -1.1, 2.5), (.62, .5, .45))], 'manen', 'nek', -1.0)
    staart(m, TOP, ['top%d' % i for i in (1, 2, 3, 4)], (.05, 1, -.4), .68, .75); lok(m, 'rood', ['kwast1', 'kwast2'], [(0, .95, 1.45), (0, 1.35, 1.15), (0, 1.65, 1.05), (0, 1.95, 1.05)], .26, .4, .3, .7, (1, 0, 0), extra=-.4)
ANIM = STANDAARD | dict(rust=dict(n=13, fps=6, richtingen=8))   # hoogstens 13: een bredere strook past niet in een render (16384 px)
def waaier(h, k, n, groot=1, op=0, wild=1, slagen=1):
    """Manen en staartwaaier golven als vuur, elke staart op zijn eigen moment. op: 0 = rust, 1 = helemaal opengeklapt, negatief = dicht."""
    f = k/n*math.tau
    for x, z in kant: h.bij('mid1'+z, x=15*op, y=x*4*op, z=-x*7*op); h.bij('laag1'+z, x=-7*op, z=-x*13*op); [h.maat(q+z, groot, groot, groot) for q in ('mid1', 'laag1')]
    h.bij('top1', x=9*op); h.maat('top1', groot, groot, groot)
    for q, b in (('top', 0), ('mid.L', 1.3), ('mid.R', 2.2), ('laag.L', 2.9), ('laag.R', 4), ('zij.L', .6), ('zij.R', 1.6)): deinen(h, BOT, q, k, n, 4.5*wild*(.5 if q == 'top' else 1), 'x', slagen, .9, b); deinen(h, BOT, q, k, n, 4*wild, 'y', slagen, .9, b+1.4)
    for q, b in (('mv', 0), ('mz', .9), ('ma', 1.9)):
        for x, z in kant: deinen(h, BOT, q+z, k, n, 5*wild, 'y', slagen, 1, b+.6*x); deinen(h, BOT, q+z, k, n, 4*wild, 'x', slagen, 1, b+1.2)
    deinen(h, BOT, 'kwast', k, n, 5*wild, 'z', slagen)
def houding(h, naam, k, n):
    f = k/n*math.tau; t = k/max(1, n-1); u = k/n; L.stand = dict(rust=1, aanval=K(t, (0, 1), (.3, 0), (.8, 0), (1, 1)), geraakt=1, winst=1).get(naam, 0); L.beweeg(h, naam, k, n); oor = lambda x=0, y=0: [h.bij('oor1'+z, x=x, y=q*y) for q, z in kant]
    if naam == 'rust': waaier(h, k, n); h.bij('oor1.L', z=K(u, (.15, 0), (.22, 16), (.3, 0))); h.bij('oor1.R', z=-K(u, (.6, 0), (.68, 16), (.78, 0)))
    elif naam == 'loop': waaier(h, k, n, 1, -.1, .8); [h.bij(q+z, x=-9) for q in ('mv1', 'mz1', 'ma1') for x, z in kant]; oor(-10)
    elif naam == 'aanval': waaier(h, k, n, K(t, (0, 1), (.2, .94), (.5, 1.14), (.75, 1.12), (1, 1)), K(t, (0, 0), (.2, -.7), (.46, 1.2), (.72, 1.35), (1, 0)), K(t, (0, 1), (.3, .4), (.8, .4), (1, 1))); oor(K(t, (0, 0), (.25, -24), (.7, -18), (1, 0))); til = K(t, (.18, 0), (.46, 22), (.56, 21), (.68, 0)); [h.bij(q, x=til) for q in ('laag1.L', 'laag1.R', 'mid1.L', 'mid1.R', 'kwast1')]; h.bij('nek', x=K(t, (.18, 0), (.42, -12), (.66, 12), (1, 0)))
    elif naam == 'geraakt': waaier(h, k, n, K(t, (0, .95), (.25, .82), (.6, .85), (1, 1)), K(t, (0, -.2), (.25, -.9), (.6, -.6), (1, 0)), .8); oor(K(t, (0, -15), (.2, -30), (.6, -20), (1, 0)))
    elif naam == 'winst': r = K(u, (0, 0), (.15, -.5), (.35, 1), (.7, 1), (.9, 0)); waaier(h, k, n, 1+.13*max(0, r), r, 1.3, 2); h.bij('kop', x=13*max(0, r)); h.bij('nek', x=6*max(0, r)); h.bij('kwast1', x=12*max(0, r))
    elif naam == 'slaap': waaier(h, k, n, .8, -.9, .5); oor(-14); h.bij('kwast1', x=42); [h.bij('laag1'+z, x=34) for x, z in kant]; [h.bij('mid1'+z, x=-6) for x, z in kant]; h.bij('top1', x=-34)
