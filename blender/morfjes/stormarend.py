"""Stormarend (stormarend), naar blender/creatures/stormarend/stormarend_ontwerp.png: een machtige, rechtopstaande arend met een gouden geweikuif, een bliksem op zijn borst en vleugels met gouden slagpennen."""
from anatomie import *
from vonkkuiken import plak, veer, tussen, beide, omwikkel, snavel, klauwpoot
ID, NAAM = 'stormarend', 'Stormarend'
FRAME = (168, 160); PXU = 17.6; VOET = 24; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 5.4, 6.4
KLEUR = dict(blauw='070205 181154 28206f 383290 6a62bc', goud='371508 c28311 f3b106 fdde0c faf07a', goudb='371508 c28311 f3b106 fdde0c faf07a', creme='371508 b8967a f3d9a1 f5eed4 fffdf0', snavel='371508 a8680c e89d06 fbcf05 fae870', nagel='070205 130d43 201861 433e97 8b8ad4') | oogkleuren('070205', 'fdde0c')
TOON = (.36, .6, .95); HUID = 'blauw'; LIJN = DRAADKLEUR = '070205'; PLOOI = .3; ZACHT = ('creme',); DRAAD = (); DRADEN = []; NAAD = [('goudb', ('blauw', 'creme')), ('creme', ('blauw',)), ('snavel', ('creme', 'blauw'))]; GEWICHT = dict(goud=1.15, snavel=1.2, nagel=1.3)
globals().update(oogset('streng', '070205', 'fffdf0', '070205', 'c28311', 'fdde0c')); OOGPATROON = OOGPATROON | dict(open=['NNN...', 'CCDNN.', 'CWDDC.', '.CCC..'], half=['......', 'NNNNN.', 'CWDDC.', '.CCC..'])
L = Tweevoeter(bekken=(.25, 1.5), borst=(-.05, 2.1), nek=(-.35, 2.8), kop=(-.5, 3.1), kruin=(-.6, 3.9), been=[(.55, .15, 1.45), (.62, .3, .85), (.58, .1, .24), (.58, -.4, .1)], vleugel=[(.6, .05, 2.75), (1.5, .05, 3.2), (2.4, .05, 3.7), (3.3, .05, 4.3)], pas=.85, til=.28, zwaar=.35, aanval='duik', slaapvleugel=(-42, 0),
               extra=keten('staart', [(0, .55, 1.5), (1.0, .55, 1.4), (2.3, .55, 1.0)], 'lijf') | keten('gewei.L', [(.18, -.75, 3.85), (.62, -.1, 4.05), (.55, .75, 4.6)], 'kop') | keten('krul.L', [(.3, -.6, 3.8), (.8, .1, 3.9), (.95, .7, 4.2)], 'kop') | {'bek': ((0, -.95, 3.3), (0, -1.3, 3.2), 'kop')})
BOT, VOETEN = L.BOT, L.VOETEN; tussen(BOT, 'schouder', 'vleugel1'); tussen(BOT, 'staartas', 'staart1'); tussen(BOT, 'staartkantel', 'staartas'); BOT['borstas'] = ((0, -.15, 2.2), (0, -.15, 2.6), 'borst')
DRAAIMEE = beide('schouder', ((42, 4), 12, (100, 0), (30, 4), (42, 4), (25, 4), (80, 10), (36, 6))) | {'staartas': ((0, 12), (128, 8), (100, 5), (42, 18), (-90, 84), (138, 18), (80, 5), (52, 8)), 'staartkantel': ((0, 0),)*4+((90, -66),)+((0, 0),)*3, 'borstas': (0, -12, -50, -50, 0, 50, 50, 12)}
NAVEER = veren(BOT, 'staart', 2.6, .4, 12, 1) | veren(BOT, 'gewei', 3, .35, 12, 2) | veren(BOT, 'krul', 3.2, .35, 14, 2) | veren(BOT, 'vleugel', 3, .5, 10, 3)
BLIKSEM = [(.14, .55), (-.32, -.05), (-.04, -.05), (-.2, -.6), (.34, .1), (.06, .12), (.3, .5)]
def bouw(m):
    m.lijf([((0, .15, 1.75), (.74, .72, .62)), ((0, -.15, 2.3), (.82, .78, .7)), ((0, -.4, 2.85), (.56, .55, .5))], lambda p: 'creme' if p.y < -.25 and p.z > 1.6 and abs(p.x) < .2+.5*(p.z-1.6) else 'blauw', ['lijf', 'borst', 'nek'])
    for z, n, y, r, l in ((3.02, 5, -.82, .26, .46), (2.72, 5, -.94, .28, .5), (2.4, 4, -.98, .28, .52), (2.08, 3, -.9, .27, .5), (1.8, 1, -.7, .3, .56)):   # borstveren
        for i in range(n): x = (i-(n-1)/2)*.29; pluk(m, 'creme', ['borst', 'nek'], (x, y+.4*x*x+.05, z+.1), (x*1.15, y-.04+.5*x*x, z-l), r*.78, .5, op=(0, -1, .1), extra=-.3 if i % 2 else .04)
    plak(m, 'goudb', 'borstas', [(q*1.1, w*1.05) for q, w in BLIKSEM], .05, extra=-.2, af=omwikkel(m, (0, -.15, 2.4), 0, .26))
    for z0, z1, n, g, r1 in ((2.7, 1.95, 5, 21, 1.1), (3.05, 2.35, 5, 26, .84)):   # crème kraag op de rug, loopt in het midden in een punt uit
        for i in range(n): j = i-(n-1)/2; a = math.radians(j*g); u = V((s_(a), c_(a), 0)); pluk(m, 'creme', ['nek', 'borst'], V((0, -.2, z0))+u*.44, V((0, -.1, z1+.13*abs(j)))+u*r1, .23, .5, op=u, extra=.05 if i % 2 else -.2)
    for z, y, n, r in ((2.02, .62, 3, .29), (1.86, .75, 4, .28), (1.65, .84, 3, .28)):
        for i in range(n): x = (i-(n-1)/2)*.38; pluk(m, 'blauw', ['lijf', 'borst'], (x, y-.25*abs(x), z+.12), (x*1.1, y+.18-.25*abs(x), z-.5), r, .4, op=(0, 1, .3), extra=(.16, -.3)[i % 2])
    for i in range(9): a = i/9*math.tau; u = V((s_(a), c_(a)*.9, 0)); pluk(m, 'blauw', 'lijf', V((0, .15, 1.6))+u*.55, V((0, .15, 1.02))+u*.5, .24, .5, op=u, extra=-.1 if i % 2 else 0)
    m.lijf([((0, -.6, 3.5), (.54, .53, .47)), ((0, -.92, 3.38), (.38, .32, .29)), ((0, -.45, 3.2), (.52, .5, .44))], lambda p: 'creme' if p.z < 3.3 and p.y < -.55 else 'blauw', 'kop', voxel=.05)
    ogen(m, .3, 3.5, .19, .15, draai=.7, uit=-.02, scheef=-14)
    snavel(m, 'kop', (-1.06, 3.42), (-1.52, 3.32), .22, haak=.85)
    for x, z in kant:
        G, H = ['kop', 'gewei1'+z, 'gewei2'+z], ['kop', 'krul1'+z, 'krul2'+z]; Q = lambda *p: [zij(x, q) for q in p]
        lok(m, 'goud', G, Q((.07, -1.08, 3.78), (.2, -.75, 4.0), (.5, -.35, 4.06), (.7, .1, 4.12), (.72, .55, 4.35), (.52, .85, 4.75)), .115, .9, .4, .55, n=18, extra=.08)
        lok(m, 'goud', H, Q((.3, -.75, 3.88), (.55, -.4, 3.88), (.85, .1, 3.8), (1.04, .55, 3.95), (.98, .9, 4.3)), .1, .9, .4, .55, n=16, extra=.02)
        lok(m, 'goud', 'kop', Q((.45, -.6, 3.72), (.68, -.3, 3.66), (.9, .1, 3.5), (.98, .3, 3.25)), .085, .9, .4, .6, n=12, extra=0)
        lok(m, 'goud', 'kop', Q((.12, -.7, 3.92), (.2, -.45, 4.2), (.26, -.1, 4.5)), .09, .8, .4, .7, n=10, extra=.1)
        for a, b, r in (((.36, -.55, 3.5), (.72, -.2, 3.4), .17), ((.36, -.5, 3.3), (.72, -.2, 3.08), .18), ((.34, -.45, 3.1), (.62, -.2, 2.72), .19), ((.2, -.25, 3.6), (.3, .3, 3.5), .2), ((.2, -.2, 3.4), (.32, .35, 3.15), .22), ((.15, -.15, 3.2), (.22, .35, 2.8), .22)): pluk(m, 'blauw', 'kop', *Q(a, b), r, .6, extra=-.03)
        # dijen met een bliksem
        m.lijf([(zij(x, (.56, .15, 1.45)), (.4, .46, .46)), (zij(x, (.6, .25, 1.0)), (.3, .34, .34))], 'blauw', ['dij'+z], 0)
        plak(m, 'goudb', 'dij'+z, [(x*u*.95, v) for u, v in ((-.24, .3), (-.02, .06), (.06, .16), (.26, .3), (.16, -.12), (.02, -.02), (-.08, -.36), (-.22, -.02))], .05, res=.1, extra=.14, af=omwikkel(m, zij(x, (.57, .18, 1.32)), x*.75, .13))
        for i in range(8): a = i/8*math.tau; u = V((s_(a), -c_(a), 0)); c = zij(x, (.6, .24, 0)); pluk(m, 'blauw', 'dij'+z, c+u*.27+V((0, 0, 1.05)), c+u*.33+V((0, 0, .6)), .18, .6, op=u, extra=-.1 if i % 2 else .05); pluk(m, 'creme', 'scheen'+z, c+u*.16+V((0, -.03, .72)), c+u*.21+V((0, -.05, .34)), .13, .6, op=u, extra=0)
        # vleugel: gouden slagpennen, twee lagen blauwe dekveren
        af = lambda u, v, w, x=x: V((x*(.6+u), .05+w, 2.75+v)); B = [f'vleugel{i}{z}' for i in (1, 2, 3)]
        P = [((1.1, .75), (2.5, 2.3), .29), ((1.15, .55), (3.0, 1.68), .29), ((1.05, .35), (3.15, .88), .29), ((.85, .2), (2.85, .1), .3), ((.65, .05), (2.25, -.55), .3), ((.4, 0), (1.5, -.95), .28), ((.2, -.05), (.75, -1.05), .26)]; KROM = (-.46, -.44, -.36, -.24, -.12, 0, 0)   # slagpennen krommen omhoog, zoals een wiek
        for i, (a, b, r) in enumerate(P): veer(m, B, a, b, r, .03+.004*i, af, grens=.55, tand=.3, extra=.02, bol=KROM[i])
        for i, (a, b, r) in enumerate(P): a = V(a); b = V(b); veer(m, B, a*.75, a.lerp(b, .56), r*.95, .065+.004*i, af, grens=2, extra=-.02+.05*(i % 2), bol=KROM[i]*.6)
        for i, (a, b, r) in enumerate(P): a = V(a); b = V(b); veer(m, B, a*.35, a.lerp(b, .2)+V((0, .04)), r*.9, .1+.004*i, af, grens=2, extra=.05*(i % 2)+.06)
        plak(m, 'blauw', B, [(-.25, .05), (-.15, -.3), (.2, -.3), (.6, .1), (1.15, .7), (1.05, .85), (.45, .5)], .14, extra=lambda u, v: .16 if v > u*.6+.1 else -.05, af=af)
    af = lambda u, v, w: V((u, .55+w, 1.5+v)); S = ['staart1', 'staart2']
    for i, h in enumerate((28, 12, -4, -20, -36)): h = math.radians(h-6); r = (2.3, 2.5, 2.6, 2.45, 2.1)[i]; veer(m, S, (0, .1-.05*i), (r*c_(h), r*s_(h)), .27, .03+.005*i, af, grens=2 if i == 0 else .56, tand=.3); veer(m, S, (0, .1-.05*i), (r*.58*c_(h), r*.58*s_(h)), .26, .07+.005*i, af, grens=2, extra=.05*(i % 2))
    klauwpoot(m, L, .15, .46)
ANIM = dict(STANDAARD, winst=dict(n=12, fps=10))
def houding(h, naam, k, n):
    L.beweeg(h, naam, k, n); f = k/n*math.tau; t = k/max(1, n-1)
    if h.snuit == 'groot': h.bij('bek', x=24)
    if naam == 'rust': a = (1-c_(2*f))/2; vleugels(h, BOT, 3*a); h.bij('staart1', y=3*s_(f)); h.paar('gewei1', x=3*s_(2*f)); h.paar('krul1', x=4*s_(2*f+1)); L.benen(h, (0, .22, 0), (0, -.22, 0))
    elif naam == 'loop': vleugels(h, BOT, -40+4*s_(2*f)); [h.maat('vleugel1'+z, .84, 1, .84) for x, z in kant]; h.bij('staart1', y=5*s_(2*f+1)); h.paar('gewei1', x=4*s_(2*f)); h.paar('krul1', x=5*s_(2*f+1))
    elif naam == 'aanval': h.bij('staart1', y=K(t, (0, 0), (.25, 12), (.6, -16), (1, 0))); h.paar('gewei1', x=K(t, (0, 0), (.3, -14), (.6, 12), (1, 0)))
    elif naam == 'geraakt': h.bij('staart1', y=14*s_(2*math.tau*t)*(1-t)); h.paar('gewei1', x=12*(1-t))
    elif naam == 'winst': h.bij('kop', x=-10+4*s_(4*f)); h.bij('staart1', y=6*s_(2*f)); h.paar('krul1', x=8*s_(4*f))
    elif naam == 'slaap': h.paar('gewei1', x=8+2*s_(f)); h.bij('staart1', y=-12); vleugels(h, BOT, -31-2*(1-c_(f))/2)
