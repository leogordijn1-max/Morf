"""Nachtvleer (nachtmompel), naar blender/creatures/nachtmompel/nachtvleer_ontwerp.png: een felle vleermuis met grote oren, een lila kraag, een edelsteen op zijn voorhoofd en roze vlieghuid. Fladdert laag boven de grond."""
from anatomie import *
from vonkkuiken import tussen, beide
from mompel import oor, vleermuisvleugel, OORSTAND
ID, NAAM = 'nachtmompel', 'Nachtvleer'
FRAME = (168, 152); PXU = 17.6; VOET = 26; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 5.0, 6.4
KLEUR = dict(huid='080217 210835 3b1a59 502670 7c3f9e', rand='080217 33134e 5b2d7c 743993 9655b0', kraag='210835 743993 9655b0 bb81ca deb6e1', vlies='2b0836 5b0c5e 8a0f77 a5127f bf1692', zoom='2b0836 8a0f77 b6158d cc2098 e93cb0', roze='2b0826 6a0a58 9b1080 b6158d db2aa2', steen='3a0a30 b6158d e93cb0 ff6ac8 ffd0f0', snoet='210835 5b2d7c 743993 9655b0 bb81ca', klauw='2b0f42 a87c85 dcb8a8 f9e4d0 ffffff', neus='080217 160529 210835 3b1a59 5b2d7c', mond='160529 6a0a58 8a0f77 b6158d e93cb0', tand='9655b0 deb6e1 ffffff ffffff ffffff') | oogkleuren('080217', 'ff6ac8')
TOON = (.36, .6, .95); HUID = 'huid'; LIJN = DRAADKLEUR = '080217'; PLOOI = .28; ZACHT = ('kraag',); DRAAD = (); DRADEN = []; NAAD = [('kraag', ('huid',)), ('huid', ('vlies', 'zoom'))]; GEWICHT = dict(tand=2.4, mond=1.5, steen=1.5, klauw=1.4, neus=2, zoom=1.1)
globals().update(oogset('streng', '080217', 'ffd0f0', 'e93cb0', 'ff6ac8', 'ffd0f0'))
OOGMAAT = (7, 5); OOGPATROON = dict(open=['NNN....', 'NCDNNN.', 'NDWWDNN', 'NBDNDCN', '.NBCCN.'], half=['.......', 'NNNNN..', 'NDWWDNN', 'NBDNDCN', '.NNNNN.'], dicht=['.......', 'C.....C', 'CC...CC', '.CCCCC.', '.......'], blij=['.......', '.CCCCC.', 'CC...CC', 'C.....C', '.......'], knijp=['CC.....', '..CCC..', '....CCC', '..CCC..', 'CC.....'])      # grote schuine ogen die gloeien
SNUIT = dict(delen=('neus', 'mond', 'tand'), onder='snoet', breed=9, kleur=dict(H='bb81ca', N='160529', R='8a0f77', W='ffffff', P='e93cb0'))
SNUITPATROON = dict(open=['...NNN...', 'NNNNNNNNN', 'NWWRRRWWN', 'NRWRRRWRN', '.NRPPPRN.', '..NNNNN..'], groot=['...NNN...', 'NNNNNNNNN', 'NWWRRRWWN', 'NRWRRRWRN', '.NRPPPRN.', '.NWPPPWN.', '..NNNNN..'], dicht=['...NNN...', '....N....', '.NNNNNNN.', '..W...W..'])
SCH = (.5, .12, 1.75)
L = Zwever(midden=(.1, .9), borst=(-.05, 1.55), kop=(-.1, 1.8), kruin=(-.25, 2.8), vleugel=[SCH, (1.2, .12, 2.7), (2.1, .12, 2.6), (3.1, .12, 1.75)], zweef=.55, slagen=2, uitslag=26, vouw=0, slaaphoek=-44,
           extra=keten('oor.L', [(.3, .05, 2.55), (.6, .05, 3.2), (.45, .05, 3.8)], 'kop') | {'dij.L': ((.3, .1, .75), (.32, .05, .12), 'lijf'), 'staart1': ((0, .4, .95), (0, .6, .4), 'lijf')})
BOT, VOETEN = L.BOT, L.VOETEN; tussen(BOT, 'oorvoet', 'oor1'); tussen(BOT, 'schouder', 'vleugel1')
for z, x in (('.L', .06), ('.R', -.06)): BOT['schouder'+z] = ((x, .12, 1.75), *BOT['schouder'+z][1:])       # draaipunt midden in het lijf: van opzij schuift de vleugel zo naar achteren
DRAAIMEE = beide('oorvoet', (0, -28, (66, 34, .88), 0, 0, 0, (74, 20), (26, 5))) | beide('schouder', (0, -16, (100, -6), (14, 0), 0, (-10, 0), (80, -4), (30, 0))); NAVEER = veren(BOT, 'oor', 3.4, .35, 14, 1) | veren(BOT, 'vleugel', 4, .5, 12, 3) | {'staart1': (3, .35, 24)}
def bouw(m):
    m.lijf([((0, .12, 1.0), (.5, .46, .5)), ((0, 0, 1.45), (.46, .44, .42)), ((0, .1, .75), (.46, .42, .32))], 'huid', ['lijf'], lambda p: -.12 if p.z < .7 else 0)
    # kraag van lila plukken rondom, vooraan met een lange punt
    for rij, (z0, z1, r0, r1, n) in enumerate(((1.74, 1.44, .44, 1.0, 11), (1.62, 1.08, .4, .78, 10))):
        for i in range(n):
            a = (i+.5*rij)/n*math.tau; u = V((s_(a), -c_(a), 0)); v = max(0, c_(a)); s = abs(s_(a)); pluk(m, 'kraag', ['lijf', 'kop'], V((0, -.08, z0+.1-.3*v))+u*r0, V((0, -.08, z1-.36*v*v+.28*s*(1-rij)))+u*(r1-.14*v), .24, .55, op=u, extra=.04 if (i+rij) % 2 else -.26)
    for x, l in ((-.2, .42), (.2, .42), (0, .8)): pluk(m, 'kraag', 'lijf', (x, -.56, 1.42), (x*.8, -.6, 1.42-l), .24, .5, op=(0, -1, 0), extra=.06 if x == 0 else -.2)
    lok(m, 'rand', ['lijf', 'staart1'], [(0, .4, 1.2), (0, .62, .9), (0, .58, .42)], .26, .6, .4, .5, op=(0, 1, 0), extra=0)
    # kop
    m.lijf([((0, -.2, 2.18), (.6, .56, .5)), ((0, -.64, 2.1), (.35, .44, .22)), ((0, -.9, 2.1), (.22, .25, .16)), ((0, -.36, 1.98), (.44, .36, .3))], lambda p: 'snoet' if p.y < -.72 and p.z < 2.17 else 'huid', 'kop', lambda p: .05, voxel=.045)
    m.bol('mond', 'kop', (0, -.7, 1.92), (.25, .34, .14), n=14); m.bol('snoet', 'kop', (0, -.66, 1.75), (.22, .34, .09), Matrix.Rotation(math.radians(14), 3, 'X'), 14)      # open bek met spitse snuit erboven
    ogen(m, .31, 2.33, .25, .19, draai=.6, uit=-.02, scheef=-18); m.ankers['snuit'] = m.voor(0, 2.12); m.bol('neus', 'kop', V((0, -1.13, 2.15)), (.09, .06, .06), n=8)
    q = m.voor(0, 2.53, -.05); m.bol('steen', 'kop', q, (.12, .09, .17), n=12, extra=.1)
    for i in range(5): x = (i-2)*.13; pluk(m, 'huid', 'kop', (x, -.2, 2.6), (x*1.6, -.1, 2.82-.05*abs(i-2)), .12, .7, extra=.15)
    for x, z in kant:
        for a, b, r in (((.45, -.25, 2.0), (.86, -.1, 2.0), .15), ((.45, -.15, 2.2), (.8, .1, 2.24), .14), ((.4, .1, 2.05), (.6, .5, 1.95), .17)): pluk(m, 'huid', 'kop', zij(x, a), zij(x, b), r, .7, extra=0)
        pluk(m, 'tand', 'kop', (x*.17, -.9, 2.04), (x*.18, -.93, 1.74), .07, .8, op=(0, -1, 0), extra=.2)
        oor(m, x, z, (.3, .02, 2.42), .84, om=[(-.3, -.1), (-.08, .28), (.1, .72), (.17, 1.2), (.06, 1.8), (.5, 1.56), (.86, 1.16), (1.03, .66), (.97, .2), (.7, -.14), (.25, -.3)], buiten='huid', rand='rand', breed=.1, voorrand=.2)
        poot(m, 'huid', ('dij'+z,), [zij(x, q) for q in ((.28, .12, .85), (.33, .02, .5), (.32, .08, .18))], [(.24, .28), .17, .15]); voet(m, 'huid', 'dij'+z, (x*.32, .0), (.17, .22, .11), 3, 'klauw', .36)
        af, B = vleermuisvleugel(m, x, z, SCH, [(-.12, -.1), (.32, .12), (.62, .92), (1.4, .95), (2.12, .6), (2.6, -.02)], [(1.84, -.84), (.86, -1.16)], [(.0, -.72), (-.15, -.3)], bol=.3, dikte_=(.13, .16, .16, .16, .13, .03))
        lok(m, 'huid', B[0], [af(*p, 0) for p in ((.58, .85), (.55, 1.12), (.82, 1.22))], .12, .9, .3, .8, op=(0, 1, 0), extra=.1)
ANIM = dict(STANDAARD, loop=dict(n=12, fps=14, richtingen=8), rust=dict(n=14, fps=9, richtingen=8))
def houding(h, naam, k, n):
    L.beweeg(h, naam, k, n); f = k/n*math.tau; t = k/max(1, n-1)
    if naam in ('rust', 'loop', 'winst'): h.paar('dij', x=(18 if naam == 'loop' else 6)+6*s_(2*f+1)); h.bij('staart1', x=8*s_(2*f))
    if naam == 'rust': h.bij('oor1.L', y=7*K(t, (.55, 0), (.62, 1), (.7, 0))); h.bij('oor1.R', y=-7*K(t, (.3, 0), (.38, 1), (.46, 0)))
    elif naam == 'loop': h.paar('oor1', x=-10, y=4*s_(2*f)); op_ = max(0, c_(2*f)); vleugels(h, BOT, 34*slaan(k/n, 2)-6*op_, .04+.34*op_, draai=.08-6*op_, slag=.45+.5*op_*0); h.paar('vleugel2', y=-15*slaan(k/n, 2, -.7)-16*op_, z=14*op_); h.paar('vleugel3', y=-12*slaan(k/n, 2, -1.3)-20*op_, z=12*op_)      # opslag: vleugel half gevouwen, neerslag: gestrekt
    elif naam == 'aanval': g = K(t, (0, 0), (.24, 1), (.6, -1), (1, 0)); h.paar('oor1', x=16*g); h.paar('dij', x=K(t, (0, 0), (.3, 20), (.6, -52), (1, 0)))   # klauwen vooruit
    elif naam == 'geraakt': h.paar('oor1', y=22*(1-t)); h.paar('dij', x=-20*(1-t))
    elif naam == 'winst': h.paar('oor1', y=6*s_(4*f)); h.bij('lijf', z=12*s_(f))
    elif naam == 'slaap': h.paar('oor1', y=30); h.paar('oor2', y=14); h.paar('dij', x=-24); h.bij('kop', x=-8)
