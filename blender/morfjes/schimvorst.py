"""Schimvorst (schimvorst), naar blender/creatures/schimvorst/schimvorst_ontwerp.png: een zwevende vleermuisvorst met gouden kroon en borststuk, een gehavende vleugelmantel en paarse rook om zich heen."""
from anatomie import *
from vonkkuiken import plak, tussen, beide
from mompel import oor, vleermuisvleugel, OORSTAND
ID, NAAM = 'schimvorst', 'Schimvorst'
FRAME = (168, 176); PXU = 18.5; VOET = 24; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 6.4, 6.6; LOS = 260; PRENTMAAT = (141, 118)   # ruim genoeg voor de oortips en de cape
KLEUR = dict(huid='090114 1c0730 2d0d46 45206a 6b3a90', kraag='210836 642380 9a48c1 bb7cd4 e2c4ee', manen='160427 33134e 54297a 7440a0 9a62c4', vlies='210527 4e1b6a 7f0f76 931282 b1158d', rib='090114 210835 2a0a40 33134e 3c1758', zoom='4a0c50 b5168d ea37a7 ff4fbc ff9ade', roze='210527 510a5a 7f0f76 b1158d cf2398', goud='4a2430 a06a50 d09a78 f0c498 ffeccc', steen='510a5a cf2398 ea37a7 ff6ac8 ffd8f4', rook='3a1260 64209a 7c2cb8 9240d0 b56cf0', klauw='2d0d46 b37d7c e0b8a4 f4e8e4 ffffff', neus='090114 160427 210836 3b1557 642380') | oogkleuren('160427', 'ff6ac8')
TOON = (.36, .6, .95); HUID = 'huid'; LIJN = DRAADKLEUR = '090114'; PLOOI = .3; ZACHT = ('kraag', 'manen'); DRAAD = (); DRADEN = []; NAAD = [('kraag', ('huid', 'manen')), ('goud', ('huid', 'vlies', 'kraag', 'manen')), ('klauw', ('huid',)), ('huid', ('vlies', 'zoom')), ('manen', ('vlies', 'zoom'))]; GEWICHT = dict(goud=1.35, steen=1.4, klauw=1.4, zoom=1.15)
globals().update(oogset('streng', '160427', 'ffd8f4', 'ea37a7', 'ff6ac8', 'ffd8f4'))
OOGMAAT = (5, 3); OOGPATROON = dict(open=['NN...', 'BCBNN', '.BBBD'], half=['.....', 'NNNNN', '.BBB.'], dicht=['.....', 'CC.CC', '.CCC.'], blij=['.CCC.', 'CC.CC', '.....'], knijp=['NN...', '..NNN', 'NN...'])   # smalle, schuine ogen
SCH = (.5, .25, 3.45)
# rook: (naam, y voor of achter, dikte, punten (x, z) zoals in het ontwerp)
ROOK = [('rook1', .5, .125, [(.05, 1.7), (.15, 1.25), (-.2, .9), (-.3, .5), (.1, .26), (.6, .4), (.95, .34), (.98, .08), (.72, 0), (.62, .14)]),
        ('rook2', -1.5, .115, [(2.15, 2.5), (1.6, 2.45), (1.35, 2.15), (1.6, 1.85), (2.1, 1.65), (2.35, 1.35), (2.15, 1.08), (1.82, 1.14), (1.88, 1.34)]),
        ('rook3', -1.5, .105, [(-1.1, 2.05), (-.75, 1.92), (-.82, 1.62), (-1.3, 1.45), (-1.9, 1.35), (-2.35, 1.08), (-2.18, .8), (-1.86, .86), (-1.93, 1.06)]),
        ('rook4', 1.2, .105, [(1.3, 4.4), (1.65, 4.5), (2.2, 4.45), (2.5, 4.75), (2.2, 5.08), (1.75, 5.02), (1.7, 4.8), (1.93, 4.78)]),
        ('rook5', 1.2, .08, [(-1.3, 4.15), (-1.6, 4.26), (-2.0, 4.2), (-2.2, 4.0), (-2.0, 3.84), (-1.74, 3.92), (-1.84, 4.06)])]
rb = {'rookas': ((0, 0, 1.6), (0, 0, 2.0), 'wortel')}
for q, y, r, P in ROOK: rb |= keten(q+'s', [(P[0][0], y, P[0][1]), (P[len(P)//2][0], y, P[len(P)//2][1]), (P[-1][0], y, P[-1][1])], 'rookas')
L = Zwever(midden=(.05, 1.9), borst=(-.1, 3.0), kop=(-.2, 3.55), kruin=(-.4, 4.5), vleugel=[SCH, (1.3, .25, 3.9), (2.1, .25, 3.7), (2.9, .25, 3.1)], zweef=.25, slagen=1, uitslag=7, zwaar=.6, vouw=0, slaaphoek=-16,
           extra=keten('oor.L', [(.3, 0, 4.2), (.75, 0, 4.7), (.5, 0, 5.4)], 'kop') | {'arm.L': ((.55, -.35, 2.95), (.72, -.8, 2.45), 'lijf'), 'hand.L': ((.72, -.8, 2.45), (.72, -1.2, 2.2), 'arm.L'), 'dij.L': ((.38, .15, 1.6), (.42, 0, .95), 'lijf'), 'hanger.L': ((1.45, .1, 3.8), (1.45, .1, 2.8), 'vleugel1.L'), 'manen1': ((0, .5, 3.6), (0, .8, 2.4), 'lijf')} | rb)
BOT, VOETEN = L.BOT, L.VOETEN; tussen(BOT, 'oorvoet', 'oor1'); tussen(BOT, 'schouder', 'vleugel1')
KEER = (1, 2, 3)   # naar rechts is het spiegelbeeld van naar links, dan staat de rook ook goed
DRAAIMEE = beide('oorvoet', (*OORSTAND[:6], (74, 0, 1.12, (0, -.08, 0)), OORSTAND[7])) | beide('schouder', (0, -14, (100, -8, 1, (0, .1, 0)), (16, 0), 0, (-12, 0), (86, -13, 1.08, (.68, -.02, 0)), 30)) | {'rookas': tuple((a, 0, g) for a, g in zip(CAMERA, (1, 1, .84, 1, 1, 1, .84, 1)))} | {'rook5s1': tuple((0, 0, .001 if i == 6 else 1) for i in range(8)), 'rook3s1': tuple((0, 0, 1, (.75 if i == 6 else 0, 0, 0)) for i in range(8))}
DRAAIMEE = {b: (T[0], T[7], T[6], T[5], *T[4:]) for b, T in DRAAIMEE.items()}
NAVEER = veren(BOT, 'oor', 2.8, .35, 10, 1) | veren(BOT, 'vleugel', 2.4, .5, 10, 2) | {'hanger.L': (2.2, .15, 40), 'hanger.R': (2.2, .15, 40), 'manen1': (2, .4, 14)}
# caperand van buiten naar binnen: (punt, bocht erheen) - met een bocht krult de punt naar buiten; RIB: waar de ribben eindigen, net binnen de lange punten
RAND = [((2.3, -.74), (2.5, -.9)), ((2.2, -.98), None), ((2.08, -.9), None), ((2.5, -1.98), (2.14, -1.66)), ((1.98, -1.76), (2.22, -1.98)), ((1.95, -2.02), None), ((1.82, -1.62), None), ((1.7, -1.72), None), ((1.76, -2.16), (1.65, -2.0)), ((1.5, -1.86), (1.6, -2.1)), ((1.42, -2.0), None), ((1.4, -2.28), None), ((1.54, -3.12), (1.3, -2.9)),
        ((.96, -2.45), (1.1, -3.02)), ((.92, -2.68), None), ((.84, -2.1), (.78, -2.4)), ((.74, -1.86), None), ((.7, -2.22), None), ((.6, -2.16), None), ((.7, -2.94), (.52, -2.7)), ((.24, -2.25), (.36, -2.85)), ((.18, -2.42), None), ((.16, -1.8), (.08, -2.1)), ((.08, -1.62), None), ((.14, -2.1), (.0, -1.95)), ((-.2, -1.5), (-.1, -2.02)), ((-.26, -1.62), None), ((-.26, -1.1), None), ((-.36, -1.42), (-.34, -1.3)), ((-.54, -.95), (-.5, -1.38)), ((-.64, -1.02), None), ((-.66, -.68), None)]
RIB = [(2.02, -1.52), (1.2, -2.62), (.45, -2.5), (-.06, -1.66), (-.42, -1.08)]
def krul(a, R):
    U = []
    for b, c in R: U += [tuple((1-t)**2*a[i]+2*t*(1-t)*c[i]+t*t*b[i] for i in (0, 1)) for t in (.25, .5, .75)] if c else []; U.append(b); a = b
    return U
KROON = [(-.46, .07), (-.47, .3), (-.38, .08), (-.25, .06), (-.22, .28), (-.15, .06), (-.07, .08), (0, .5), (.07, .08), (.15, .06), (.22, .28), (.25, .06), (.38, .08), (.47, .3), (.46, .07), (.38, 0), (.15, -.02), (0, -.07), (-.15, -.02), (-.38, 0)]
def bouw(m):
    m.lijf([((0, .18, 1.75), (.55, .52, .55)), ((0, .04, 2.4), (.6, .56, .65)), ((0, -.16, 3.0), (.92, .62, .48))], 'huid', ['lijf'], lambda p: -.1 if p.z < 1.6 else 0)
    for rij, (z, r, n, l, wijd) in enumerate(((3.0, .74, 10, .6, 1.2), (2.6, .56, 10, .66, 1.35), (2.2, .52, 11, .72, 1.7), (1.85, .48, 9, .62, 1.75))):   # vacht in lagen
        for i in range(n):
            a = (i+.5*(rij % 2))/n*math.tau; u = V((s_(a), -c_(a)*.9, 0)); mid = c_(a) > .55 or c_(a) < -.8 and rij < 3
            pluk(m, 'manen' if mid else 'huid', 'lijf', V((0, .5-.2*z, z+.12))+u*r, V((0, .5-.2*z, z-l+.12*abs(s_(a))))+u*r*wijd*(1+.12*abs(s_(a))), .22, .5, op=u, extra=(.3, -.25)[i % 2])
    for rij, (z0, z1, r0, r1, n) in enumerate(((3.5, 3.2, .42, 1.14, 13), (3.4, 2.68, .4, .92, 11))):   # lila kraag, breed over de schouders
        for i in range(n):
            a = (i+.5*rij)/n*math.tau; u = V((s_(a), -c_(a)*.8, 0)); s = abs(s_(a)); pluk(m, 'kraag', 'lijf', V((0, -.14, z0+.05))+u*r0, V((0, -.14, z1+.12*s*(1-rij)))+u*r1*(.72+.28*s), .25, .5, op=(u.x*.5, u.y*.5, 1), extra=.05 if (i+rij) % 2 else -.24)
    for z, y, n, r in ((3.35, .74, 5, .27), (2.95, .66, 4, .28), (2.5, .74, 3, .28), (2.1, .7, 1, .28)):   # manen over de rug
        for i in range(n): x = (i-(n-1)/2)*.27; pluk(m, 'kraag' if z > 3 else 'manen', ['lijf', 'manen1'], (x, y-.2*abs(x), z+.15), (x*1.1, y+.1-.2*abs(x), z-.55-(max(0, .5-abs(x)) if z > 3 else 0)), r*.85, .45, op=(0, 1, .2), extra=(.08, -.2)[i % 2])
    # smalle wigvormige kop: spitse snuit, strenge wenkbrauwen die naar de neus zakken
    m.lijf([((0, -.3, 4.04), (.41, .45, .37)), ((0, -.56, 3.93), (.25, .42, .24)), ((0, -.88, 3.8), (.15, .36, .135)), ((0, -.36, 3.77), (.3, .42, .25))], 'huid', 'kop', lambda p: .3 if p.y < -.7 and p.z > 3.8 else .02, voxel=.04)
    ogen(m, .19, 4.0, .21, .1, draai=.6, uit=.03, scheef=24); m.bol('neus', 'kop', m.voor(0, 3.84), (.07, .05, .05), n=8)
    for x, z in kant: pluk(m, 'huid', 'kop', zij(x, (.05, -.94, 4.04)), zij(x, (.48, -.44, 4.36)), .08, .6, op=(0, -.6, .8), extra=-.12, zak=0)
    for x, z in kant:
        for a, b, r in (((.3, -.25, 3.98), (.82, .0, 4.14), .115), ((.3, -.2, 3.84), (.88, .05, 3.9), .12), ((.26, -.12, 3.72), (.8, .15, 3.62), .13), ((.3, 0, 4.0), (.6, .55, 3.95), .18), ((.25, 0, 3.8), (.45, .65, 3.65), .19)): pluk(m, 'huid', 'kop', zij(x, a), zij(x, b), r, .65, extra=.08)
    for i in range(4): x = (i-1.5)*.2; pluk(m, 'manen', 'kop', (x, .0, 4.38), (x*1.4, .55, 3.95), .19, .5, op=(0, .7, .7), extra=(.05, -.15)[i % 2])
    # kroon: om het voorhoofd gebogen, zodat hij van opzij ook te zien is; achter een kleine punt
    gk = lambda u, v, w: V((.4*s_(u*2.1), -.24-.44*c_(u*2.1)+w+.6*v, 4.38+v*1.02+.05*abs(u)))      # hoog en iets naar achteren: ogen en snuit blijven vrij
    plak(m, 'goud', 'kop', KROON, .05, res=.07, extra=.05, af=gk); plak(m, 'steen', 'kop', [(0, .27), (.085, .09), (0, -.08), (-.085, .09)], .09, res=.08, extra=.1, af=gk)
    plak(m, 'goud', 'kop', [(-.26, 0), (-.24, .16), (-.08, .1), (0, .42), (.08, .1), (.24, .16), (.26, 0)], .05, res=.08, extra=0, af=lambda u, v, w: V((u*.85, .12-w-.1*v, 4.42+v*.85)))
    # borststuk met edelsteen
    gb = lambda u, v, w: V((u*1.05, -.88+w-.12*v-.3*min(0, v)+.35*u*u, 2.93+v*1.4)); plak(m, 'goud', 'lijf', [(0, .42), (.15, .1), (.42, .06), (.42, -.08), (.16, -.08), (0, -.48), (-.16, -.08), (-.42, -.08), (-.42, .06), (-.15, .1)], .07, res=.09, extra=.05, af=gb); plak(m, 'steen', 'lijf', [(0, .27), (.13, .0), (0, -.27), (-.13, 0)], .13, res=.09, extra=.05, af=gb)
    for x, z in kant:
        for a, b in (((.62, -.1, 3.2), (1.3, .0, 2.82)), ((.66, -.3, 3.1), (1.18, -.35, 2.62)), ((.6, .2, 3.1), (1.12, .35, 2.65))): pluk(m, 'huid', 'lijf', zij(x, a), zij(x, b), .24, .55, extra=.2)      # volle schouders
        for a, b in (((.42, .1, 2.15), (1.02, .1, 1.5)), ((.4, .1, 1.8), (.98, .16, 1.12)), ((.4, -.2, 1.95), (.8, -.42, 1.25)), ((.35, .4, 1.95), (.7, .75, 1.25))): pluk(m, 'huid', 'lijf', zij(x, a), zij(x, b), .22, .55, extra=.25)      # heupvacht waaiert uit
        # oor: holle voorrand als een hoorn, bol vlies met ribben en een geschulpte onderkant
        VR = [(.0, -.1), (.22, .3), (.42, .7), (.44, 1.08), (.26, 1.44), (-.1, 1.78)]; ao = oor(m, x, z, (.28, .02, 4.12), .74, om=VR+[(.42, 1.66), (.9, 1.4), (1.21, .94), (1.33, .42), (1.34, -.02), (1.1, .2), (.88, -.04), (.69, .16), (.46, -.1)], buiten='huid', rand='huid', breed=.07, voorrand=-1)
        OB = ['oor1'+z, 'oor2'+z]; op_ = lambda u, v, w: ao(u*.74, v*.74, w); H_ = [(p.x, p.y) for p in glad([(*p, 0) for p in VR], 14)]; m.buis('huid', OB, [op_(u+.03, v, -.03) for u, v in H_], [.12-.0075*i for i in range(14)], 10, op=(0, 1, 0), extra=[.02+.02*i for i in range(14)])
        for a, b, c in (((.42, .95), (.8, 1.02), (1.17, .92)), ((.36, .6), (.75, .62), (1.24, .36)), ((.28, .4), (.6, .32), (.88, .06))): m.buis('roze', OB, [op_(u, v, -.045) for u, v in (a, b, c)], [.035, .028, .012], 6, op=(0, 1, 0), extra=-.6)
        poot(m, 'huid', ('arm'+z, 'hand'+z), [zij(x, q) for q in ((.66, -.25, 3.05), (.88, -.6, 2.62), (.74, -.98, 2.32))], [.27, .22, .19], .06)
        for a in range(4): u = a/4*math.tau; pluk(m, 'manen', 'arm'+z, zij(x, (.8+.12*s_(u), -.6-.1*c_(u), 2.8)), zij(x, (.86+.26*s_(u), -.68-.22*c_(u), 2.36)), .15, .6, op=(s_(u), -c_(u), 0), extra=-.1)
        m.bol('huid', 'hand'+z, zij(x, (.72, -1.08, 2.28)), (.23, .2, .17), n=14, extra=.12)
        for i in (-1, 0, 1): pluk(m, 'klauw', 'hand'+z, zij(x, (.72+i*.14, -1.2, 2.26)), zij(x, (.72+i*.16, -1.34, 1.9)), .075, .9, op=(0, -1, 0), extra=-.08, zak=0)
        poot(m, 'huid', ('dij'+z,), [zij(x, q) for q in ((.34, .15, 1.65), (.4, -.02, 1.25), (.42, .12, .98))], [(.32, .34), .24, .15])
        for a in range(5): u = a/5*math.tau; pluk(m, 'manen' if a == 0 else 'huid', 'dij'+z, zij(x, (.38+.2*s_(u), .08-.2*c_(u), 1.6)), zij(x, (.4+.26*s_(u), .05-.26*c_(u), 1.12)), .19, .6, op=(s_(u), -c_(u), 0), extra=(-.05, .08)[a % 2])
        m.bol('huid', 'dij'+z, zij(x, (.43, -.02, .95)), (.18, .26, .13), n=14, extra=.1); [pluk(m, 'klauw', 'dij'+z, zij(x, (.43+i*.12, -.22, .98)), zij(x, (.43+i*.14, -.42, .74)), .065, .9, op=(0, -1, 0), extra=-.08, zak=0) for i in (-1, 0, 1)]
        # mantelvleugel: gescheurde rand, gaten en een gouden boog langs de bovenkant
        A = [(-.75, .02), (-.2, -.16), (.35, -.1), (.72, .36), (1.4, .5), (2.0, .3), (2.42, -.18), (2.6, -.6), (2.86, -.96)]
        af, B = vleermuisvleugel(m, x, z, SCH, A, krul(A[-1], RAND), [(-.78, -.5)], bol=0, botkleur=None, zoomdik=.07, pols=3, strak=True, rib='rib', naar=RIB,
                                 gaten=[[(1.86, -.3), (1.98, -.46), (1.94, -.68), (1.78, -.64), (1.72, -.44)], [(1.5, -1.1), (1.62, -1.22), (1.56, -1.42), (1.44, -1.32)], [(2.2, -.2), (2.28, -.28), (2.22, -.42), (2.14, -.32)]])
        P = [(p.x, p.y) for p in glad([(*p, 0) for p in A[:-1]], 16)]; m.buis('goud', B, [af(*p, 0) for p in P], [.05, .06, .07, .085, .09, .09, .1, .1, .09, .085, .08, .075, .07, .06, .05, .02], 8, op=(0, 1, 0), extra=.05)
        m.buis('huid', B, [af(*p, 0) for p in A[-3:]], [.05, .07, .02], 8, op=(0, 1, 0), extra=.15)
        lok(m, 'goud', B[0], [af(*p, 0) for p in ((.66, .24), (.53, .55), (.7, .63))], .1, .9, .3, .8, op=(0, 1, 0), extra=.1)
        for p in ((1.05, .34), (1.5, .32)): lok(m, 'goud', B[1], [af(*q, 0) for q in (p, (p[0]+.1, p[1]-.2), (p[0]-.02, p[1]-.42))], .07, .9, .3, .8, op=(0, 1, 0), extra=.05)
        X = .95; m.buis('goud', 'hanger'+z, [af(X, .34, 0), af(X, .04, 0), af(X, -.25, 0)], [(.045, .1)]*3, 6, op=(0, 1, 0), extra=.05); plak(m, 'steen', 'hanger'+z, [(X, -.2), (X+.13, -.45), (X, -.78), (X-.13, -.45)], .1, res=.1, extra=.05, af=af)
    for q, y, r, P in ROOK: lok(m, 'rook', [q+'s1', q+'s2'], [(a, y, b) for a, b in P], r, .55, .38, .12, op=(0, 1, 0), n=30, extra=[-.12+.16*s_(i/29*math.pi) for i in range(30)], punt=.028)
ANIM = dict(STANDAARD, rust=dict(n=16, fps=8, richtingen=8), winst=dict(n=12, fps=10))
def houding(h, naam, k, n):
    L.beweeg(h, naam, k, n); f = k/n*math.tau; t = k/max(1, n-1); w = dict(rust=1, loop=1.4, aanval=1.6, geraakt=1.5, winst=1.8, slaap=.6)[naam]
    for i, (q, *_) in enumerate(ROOK): h.bij(q+'s1', y=w*6*s_(f+i*1.3)); h.bij(q+'s2', y=w*9*s_(f+i*1.3-.9)); h.schuif(q+'s1', z=.07*w*s_(f+i*2), x=.05*w*c_(f+i*2))
    for z in ('.L', '.R'): h.bij('hanger'+z, y=5*w*s_(f))
    if naam == 'rust': h.bij('kop', x=-9); h.paar('arm', x=-34+3*s_(f)); h.paar('hand', x=22+8*s_(2*f)); h.paar('dij', x=4*s_(f+1)); h.bij('manen1', x=3*s_(f))
    elif naam == 'loop':                                  # kop rustig en rechtop; rook sleept na in eigen tempo
        h.zweef += .08; h.draai('kop', x=-20); [(h.bij(q+'s1', y=5*s_((1+i % 2)*f-i*1.1)), h.bij(q+'s2', y=9*s_((1+i % 2)*f-i*1.1-1.3)), h.schuif(q+'s1', y=.1+.06*s_(f-i), x=.09*c_(f+i*2), z=.1*s_(f+i*2))) for i, (q, *_) in enumerate(ROOK)]
        h.paar('dij', x=16+4*s_(f)); h.bij('manen1', x=10+3*s_(2*f)); h.paar('arm', x=-22+4*s_(2*f)); h.paar('hand', x=14)
    elif naam == 'aanval':                                # spreidt de mantel en slaat met beide klauwen toe
        g = K(t, (0, 0), (.26, -1), (.55, 1.1), (.75, .6), (1, 0)); h.paar('arm', x=-70*max(0, -g)+22*max(0, g), z=0, y=-18*max(0, -g)); h.paar('hand', x=-40*max(0, -g)+30*max(0, g)); vleugels(h, BOT, 14*max(0, -g)); h.paar('dij', x=14*g)
    elif naam == 'geraakt': h.paar('arm', x=-34*(1-t), y=-16*(1-t)); h.paar('dij', x=-14*(1-t)); h.paar('oor1', y=12*(1-t))
    elif naam == 'winst': g = .5-.5*c_(2*f); h.paar('arm', x=-60*g, y=-14*g); h.paar('hand', x=-22*g); vleugels(h, BOT, 10*g)
    elif naam == 'slaap': h.maat('rookas', .6, .6, .6); h.schuif('rookas', z=-.5); h.paar('arm', x=24); h.paar('hand', x=20); h.paar('oor1', y=14); h.bij('kop', x=-4); h.paar('dij', x=-30)
