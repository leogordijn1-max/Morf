"""Bliksemvleugel (bliksemvleugel), naar blender/creatures/bliksemvleugel/bliksemvleugel_ontwerp.png: een snelle blauwe valk, laag naar voren, met gouden wenkbrauwkuif en bliksems op zijn vleugels."""
from anatomie import *
from vonkkuiken import plak, veer, tussen, beide, omwikkel, snavel, klauwpoot
ID, NAAM = 'bliksemvleugel', 'Bliksemvleugel'
FRAME = (152, 136); PXU = 18; VOET = 22; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 4.9, 6.0
KLEUR = dict(blauw='060411 201754 302573 42368c 7061ba', donker='060411 160f42 201754 302573 4d409a', goud='402a21 b58018 f9ce07 fce613 f9e957', creme='402a21 c9a58a e0bd92 f9edc7 fffbe8', snavel='402a21 a87414 dda412 f9ce07 fce97a', nagel='060411 160f42 281d67 42368c b3abd2') | oogkleuren('060411', 'f9ce07')
TOON = (.36, .6, .95); HUID = 'blauw'; LIJN = DRAADKLEUR = '060411'; PLOOI = .28; ZACHT = ('creme',); DRAAD = (); DRADEN = []; NAAD = [('creme', ('blauw',)), ('snavel', ('creme', 'blauw'))]; GEWICHT = dict(goud=1.15, snavel=1.2, nagel=1.3)
globals().update(oogset('streng', '060411', 'fffbe8', '060411', '302573', 'f9ce07')); OOGPATROON = OOGPATROON | dict(open=['NNN...', 'CCDNN.', 'CWDDC.', '.CCC..'], half=['......', 'NNNNN.', 'CWDDC.', '.CCC..'])
L = Tweevoeter(bekken=(.6, 1.35), borst=(.0, 1.6), nek=(-.55, 1.95), kop=(-.95, 2.3), kruin=(-1.2, 3.0), been=[(.5, .3, 1.3), (.56, .5, .75), (.52, .3, .2), (.52, -.2, .08)], vleugel=[(.5, -.15, 2.0), (1.3, -.15, 2.35), (2.2, -.15, 2.8), (3.4, -.15, 3.3)], pas=.95, til=.3, aanval='duik', slaapvleugel=(-34, 0),
               extra=keten('staart', [(0, .8, 1.35), (.9, .8, 1.35), (2.2, .8, 1.3)], 'lijf') | keten('kuif.L', [(.25, -1.5, 2.8), (.46, -1.0, 3.2), (.36, -.6, 3.95)], 'kop') | {'bek': ((0, -1.45, 2.35), (0, -1.8, 2.2), 'kop')})
BOT, VOETEN = L.BOT, L.VOETEN; tussen(BOT, 'schouder', 'vleugel1'); tussen(BOT, 'staartas', 'staart1'); tussen(BOT, 'staartkantel', 'staartas')
DRAAIMEE = beide('schouder', ((50, -25, .7, (0, 0, -1.15)), (140, -4), (100, -8), (42, 8), (71, 32), (22, 12), 80, 40)) | {'staartas': ((90, 0), (128, 7), (100, 7), (42, 22), (-90, 90), (138, 22), (80, 7), (52, 7)), 'staartkantel': ((0, 0),)*4+((90, -80),)+((0, 0),)*3}
NAVEER = veren(BOT, 'staart', 3, .4, 12, 1) | veren(BOT, 'kuif', 3.5, .35, 14, 2) | veren(BOT, 'vleugel', 4, .5, 10, 3)
def bouw(m):
    def romp(p): return 'creme' if p.y < .15 and p.z < 2.0+.35*min(0, p.y) *-1 and abs(p.x) < .42 and (p.y < -.35 or p.z < 1.35) else 'blauw'
    m.lijf([((0, .55, 1.5), (.62, .8, .5)), ((0, -.15, 1.65), (.72, .75, .62)), ((0, -.6, 1.95), (.56, .5, .52)), ((0, -.95, 2.3), (.46, .42, .42))], romp, ['lijf', 'borst', 'nek'])
    for z, n, y, r, l in ((2.22, 3, -1.12, .22, .36), (1.98, 4, -1.05, .24, .4), (1.7, 4, -.88, .25, .42), (1.42, 3, -.62, .25, .4), (1.2, 2, -.3, .22, .34)):   # crème bef in lagen
        for i in range(n): x = (i-(n-1)/2)*.27; pluk(m, 'creme', ['borst', 'nek'], (x, y+.5*x*x+.05, z+.1), (x*1.12, y-.02+.6*x*x, z-l), r*.8, .5, op=(0, -1, .1), extra=-.3 if i % 2 else .04)
    for y, z, n, r in ((-.55, 2.42, 3, .27), (-.2, 2.25, 3, .28), (.2, 2.1, 3, .28), (.6, 1.98, 3, .27), (.95, 1.75, 3, .24)):   # rugveren
        for i in range(n): x = (i-1)*.34; pluk(m, 'blauw', ['lijf', 'borst'], (x, y, z-.25*abs(x)-.05), (x*1.1, y+.5, z-.3-.25*abs(x)), r, .4, op=(0, .3, 1), extra=(.16, -.3)[i % 2])
    # kop: blauw met crème wang, gouden wenkbrauwen die als horens doorlopen
    m.lijf([((0, -1.24, 2.6), (.62, .6, .5)), ((0, -1.6, 2.44), (.42, .36, .3)), ((0, -1.0, 2.52), (.55, .5, .45))], lambda p: 'creme' if p.z < 2.38 and p.y < -1.05 else 'blauw', 'kop', voxel=.05)
    ogen(m, .33, 2.56, .2, .16, draai=.7, uit=-.02, scheef=-14)
    snavel(m, 'kop', (-1.74, 2.46), (-2.2, 2.38), .22, haak=.8)
    for x, z in kant:
        K1 = ['kuif1'+z, 'kuif2'+z]
        lok(m, 'goud', ['kop', *K1], [zij(x, q) for q in ((.05, -1.86, 2.68), (.26, -1.66, 2.92), (.5, -1.3, 3.1), (.6, -.95, 3.3), (.54, -.72, 3.65), (.4, -.62, 4.08))], .16, .8, .45, .5, op=(0, -.6, .8), n=16, extra=.1)
        lok(m, 'blauw', ['kop', *K1], [zij(x, q) for q in ((.36, -1.2, 2.95), (.56, -.9, 3.08), (.7, -.55, 3.42), (.66, -.2, 3.66), (.6, -.02, 3.95))], .21, .7, .4, .7, op=(0, -.6, .8), extra=.02)
        lok(m, 'goud', 'kop', [zij(x, q) for q in ((.3, -1.52, 2.82), (.5, -1.15, 2.95), (.62, -.8, 3.18))], .1, .8, .4, .5, extra=.1)
        lok(m, 'blauw', ['kop', 'kuif1'+z], [zij(x, q) for q in ((.3, -1.0, 2.85), (.42, -.5, 3.05), (.46, -.05, 3.45))], .2, .7, .4, .7, extra=-.02)
        for a, b, r in (((.5, -1.05, 2.6), (.95, -.7, 2.62), .17), ((.48, -.9, 2.42), (.9, -.5, 2.28), .18), ((.38, -.85, 2.25), (.62, -.45, 1.98), .17), ((.2, -.8, 2.7), (.32, -.2, 2.75), .2), ((.2, -.75, 2.5), (.35, -.12, 2.42), .2)): pluk(m, 'blauw', 'kop', zij(x, a), zij(x, b), r, .6, extra=-.03)
        # dijen: blauwe veren met een crème pluk
        m.lijf([(zij(x, (.5, .32, 1.28)), (.34, .44, .42)), (zij(x, (.54, .42, .92)), (.24, .28, .3))], 'blauw', ['dij'+z], 0)
        for i in range(7): a = i/7*math.tau; u = V((s_(a), -c_(a), 0)); c = zij(x, (.54, .42, 0)); pluk(m, 'blauw', 'dij'+z, c+u*.22+V((0, 0, .95)), c+u*.27+V((0, 0, .52)), .16, .6, op=u, extra=-.1 if i % 2 else .05)
        for dy, zz in ((.1, 1.35), (.42, 1.25)): pluk(m, 'creme', 'dij'+z, zij(x, (.78, dy+.1, zz)), zij(x, (.8, dy+.5, zz-.62)), .15, .5, op=(x, 0, 0), extra=0)
        af = lambda u, v, w, x=x: V((x*(.5+u), -.15+w, 2.0+v)); B = [f'vleugel{i}{z}' for i in (1, 2, 3)]
        for i, (a, b, r, g, d) in enumerate((((.7, .4), (3.1, 1.62), .29, .48, .03), ((.7, .25), (2.85, 1.12), .25, .6, .035), ((.6, .1), (2.5, .66), .22, 2, .04), ((.4, .3), (2.3, 1.5), .3, 2, .05), ((.3, .1), (1.95, .36), .22, 2, .055), ((.2, .2), (1.5, 1.2), .32, 2, .065), ((.1, .0), (1.6, .66), .33, 2, .075))): veer(m, B, a, b, r, d, af, grens=g, extra=-.05+.03*(i % 3))
        plak(m, 'blauw', B, [(-.15, .05), (-.05, -.25), (.35, -.22), (1.0, .02), (1.1, .5), (.75, .72), (.3, .45)], .1, extra=lambda u, v: .15 if v > u*.55+.12 else -.12 if v < .02 else 0, af=af)
        plak(m, 'goud', B, [(1.75, 1.32), (1.02, .72), (1.36, .66), (.62, .02), (1.62, .42), (1.36, .5), (2.05, .94), (1.68, .92)], .13, extra=.12, af=af)
    af = lambda u, v, w: V((u, .8+w, 1.35+v))
    for a, b, r, g, d in (((0, .05), (2.0, .3), .2, 2, .04), ((0, 0), (2.35, -.05), .2, .62, .05), ((0, -.05), (2.2, -.4), .2, .5, .06), ((0, -.1), (1.75, -.62), .2, .42, .07), ((-.1, .05), (1.35, .12), .24, 2, .09), ((-.1, -.05), (1.2, -.25), .24, 2, .1)): veer(m, ['staart1', 'staart2'], a, b, r, d, af, grens=g)
    klauwpoot(m, L, .12, .4)
ANIM = dict(STANDAARD)
def houding(h, naam, k, n):
    L.beweeg(h, naam, k, n); f = k/n*math.tau; t = k/max(1, n-1)
    if h.snuit == 'groot': h.bij('bek', x=24)
    if naam == 'rust': L.benen(h, (0, .3, 0), (0, -.36, 0)); h.bij('staart1', y=2.4*s_(f)); g = K(t, (.6, 0), (.68, 1), (.8, 0)); vleugels(h, BOT, 9*g+2*s_(f)); h.paar('kuif1', x=-8*g)
    elif naam == 'loop': vleugels(h, BOT, -11+5*s_(2*f)); h.bij('lijf', x=6); h.bij('nek', x=-6); [h.maat('vleugel2'+z, .84, 1, .84) for x, z in kant]; h.bij('staart1', y=5*s_(2*f)); h.paar('kuif1', x=5*s_(2*f+1))   # op de grond: vleugels half gevouwen, laag over de rug
    elif naam == 'aanval': h.bij('staart1', y=K(t, (0, 0), (.25, 14), (.6, -20), (1, 0))); h.paar('kuif1', x=K(t, (0, 0), (.3, -20), (.6, 14), (1, 0)))
    elif naam == 'geraakt': h.bij('staart1', y=16*s_(2*math.tau*t)*(1-t)); h.paar('kuif1', x=K(t, (0, 12), (.4, 24), (1, 0)))
    elif naam == 'winst': h.bij('staart1', y=-8+7*s_(4*f)); h.paar('kuif1', x=-12)
    elif naam == 'slaap': h.bij('nek', x=2); h.bij('kop', x=-14); h.bij('staart1', y=4); h.paar('kuif1', x=18+2*s_(f))
