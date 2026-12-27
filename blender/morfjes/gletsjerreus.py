"""Gletsjerreus (gletsjerreus), naar blender/creatures/gletsjerreus/gletsjerreus_ontwerp.png: rechtopstaande ijsbeer met kristallen vuisten en een scheve waaier van noorderlicht-ijs op zijn rug.
De grote kant van de waaier staat links; in de richtingen naar rechts wordt hij gespiegeld (KEER), zodat je hem altijd ziet."""
from vriesbeer import *
ID, NAAM = 'gletsjerreus', 'Gletsjerreus'
FRAME = (152, 152); PXU = 19.6; VOET = 22; HOOGTE, BREEDTE = 5.6, 5.6; KEER = (1, 2, 3)
IJS = IJS | dict(noord='0a3d89 0793eb 1bcaf8 56e8f0 b0f8f4', groen='0a3d89 12a3c4 21d9c4 3cf0b0 9cf9b4')
KLEUR = dict(vacht='041146 4582b5 90c6da d4edeb f3fbf5', schaduw='041146 0a2968 235693 4582b5 90c6da', oor='041146 235693 4582b5 569ac8 90c6da', neus='020526 020526 0a1a44 2a3f66 5c6f96', mond='020526 0a2968 0c3fa8 2a6ead 569ac8', tand='0a2968 aed8e2 f0faf3 ffffff ffffff', klauw='041146 78b4d2 d4edeb f0faf3 ffffff') | IJS | oogkleuren('041146', '1ddefb')
LIJN = DRAADKLEUR = '041146'; ZACHT = ('vacht', 'schaduw', 'klauw'); PLOOI = .3; GEWICHT = dict(neus=2, oor=1.2, ijs=1.2, ijsl=1.4, ijsd=1.1, klauw=1.3, tand=1.5); NAAD = [('klauw', ('vacht',)), ('ijs', ('vacht',)), ('ijsd', ('vacht',)), ('ijsl', ('vacht',))]
globals().update(oogset('streng', '041146', 'ffffff', '0355bd', '1ddefb', '89f7fb')); OOGMAAT = (5, 4)
OOGPATROON = dict(open=['NN...', 'NCNNN', '.NCCN', '..NN.'], half=['.....', 'NNN..', '.NCCN', '..NN.'], dicht=['.....', '.....', 'N...N', '.NNN.'], blij=['.....', '.NNN.', 'N...N', '.....'], knijp=['NN...', '..NN.', '..NN.', 'NN...'])
SNUIT = dict(delen=('neus', 'mond', 'tand'), onder='vacht', breed=9, kleur=dict(H='5c6f96', N='020526', R='0a2968', P='2a6ead', W='ffffff'))
BRUL = ['...HNN...', '..NNNNN..', '.NWRRRWN.', '.NRRRRRN.', '.NRPPPRN.', '.NWPPPWN.', '..NNNNN..']
SNUITPATROON = dict(open=BRUL, groot=BRUL[:4]+BRUL[3:], dicht=['...HNN...', '..NNNNN..', '....N....', '.NNNNNNN.', '..W...W..'])
# waaier van noorderlicht-ijs: wortel, knik, punt, breedte. De eerste vier staan links (groot), de rest rechts (klein)
WIEK = [((.45, .55, 3.75), (.8, 1.0, 4.45), (1.15, 1.65, 5.02), .3), ((.7, .65, 3.3), (1.35, 1.35, 4.15), (1.95, 2.3, 4.72), .46), ((.8, .7, 2.85), (1.4, 1.4, 3.15), (1.9, 2.05, 3.75), .28), ((.8, .7, 2.45), (1.45, 1.35, 2.72), (2.05, 2.1, 3.02), .21),
        ((-.45, .5, 3.7), (-.7, .75, 4.35), (-.95, 1.15, 4.85), .26), ((-.75, .55, 3.4), (-1.1, .85, 3.95), (-1.4, 1.2, 4.35), .24), ((-1.0, .5, 3.1), (-1.4, .75, 3.45), (-1.7, .95, 3.8), .2)]
L = Tweevoeter(bekken=(.05, 1.75), borst=(-.05, 2.7), nek=(-.2, 3.45), kop=(-.4, 3.8), kruin=(-.5, 4.6), been=[(.62, .05, 1.75), (.8, -.2, 1.0), (.88, .05, .32), (.92, -.6, .14)], arm=[(1.05, 0, 3.3), (1.48, .05, 2.8), (1.62, -.12, 2.3), (1.68, -.2, 1.65)], zwaar=.85, aanval='stamp', winst='brul',
               extra={f'wiek{"ABCDEFG"[i]}': (a, b, 'borst') for i, (a, k, b, r) in enumerate(WIEK)} | keten('oor.L', [(.38, -.35, 4.4), (.52, -.32, 4.72)], 'kop'))
DRAAIMEE = {f'wiek{q}': (0, 0, 0, -48, 0, -48, 0, 0) for q in 'ABCD'}   # schuin van achteren zie je de bladen anders op hun smalle kant
BOT, VOETEN = L.BOT, L.VOETEN; NAVEER = {f'wiek{q}': (2.4+.12*i, .35, 9) for i, q in enumerate('ABCDEFG')}

def wiek(m, bot, a, k, b, r, uit=None, klein=False):
    """Blad van ijs: blauw aan de wortel, noorderlichtgroen naar de punt, met een lichte bovenhelft."""
    P = glad([a, k, b], 11); d = P[-1]-P[0]; n = V((d.y, -d.x, 0)).normalized(); n = V(uit).normalized() if uit else n; vs = []; f = []; M = []
    for i, p in enumerate(P):
        u = i/10; t = (P[min(10, i+1)]-P[max(0, i-1)]).normalized(); w = n.cross(t).normalized(); w = w if w.z > 0 else -w; q = r*K(u, (0, .5), (.42, 1), (.7, .72), (1, .03)); z = .22*q+.02; vs += [p+w*q*.8, p+n*z+w*q*.12, p-w*q*1.1, p-n*z+w*q*.12]
    for i in range(10):
        for j in range(4): f.append([i*4+j, i*4+(j+1) % 4, (i+1)*4+(j+1) % 4, (i+1)*4+j]); boven = j in (0, 3); M.append(('ijs' if boven else 'ijsd') if i < 3 else 'noord' if boven or i in (3, 9) or klein else 'groen')
    f += [[0, 1, 2, 3], [40, 41, 42, 43]]; M += ['ijsd', 'noord']; m.erbij(vs, f, M, bot, .1)
def vuist(m, x, bot):
    """Vuist van ijs: hoekige klomp met vier vingers en stekels langs de pols."""
    R = random.Random(4); W = ['ijs', 'ijsl', 'ijs', 'ijsd']; c = V((x*1.68, -.18, 2.0)); m.bol([W[(i*3+j*2) % 4] for j in range(5) for i in range(10)], bot, c, (.52, .56, .58), n=10, extra=.06)
    for i in range(4): a = V((x*(1.32+.24*i), -.58-.08*s_(i), 1.98)); m.buis(['ijs', 'ijs', 'ijsd', 'ijsd', 'ijsl']*2+['ijs']*2, bot, [a, a+V((0, -.12, -.2)), a+V((0, .1, -.42))], [.13, .16, .11], 5, extra=.05)
    for a, b, r in (((1.5, -.35, 2.2), (1.35, -.3, 2.95), .2), ((1.78, -.25, 2.2), (1.85, -.1, 3.15), .23), ((2.0, 0, 2.1), (2.25, .3, 2.9), .2), ((1.75, .25, 2.1), (1.85, .7, 2.75), .19), ((1.95, -.35, 2.05), (2.2, -.45, 2.55), .16)): kristal(m, bot, zij(x, a), zij(x, b), r, 6, .4)
def bouw(m):
    E = tint(3.4, .12, .25); rug = ['lijf', 'borst']
    m.lijf([((0, 0, 1.85), (.78, .62, .6)), ((0, -.05, 2.5), (.82, .66, .7)), ((0, .05, 3.1), (1.12, .74, .62)), ((0, .1, 3.45), (.8, .62, .5))], 'vacht', rug, E)
    # vacht in lagen, van onder naar boven
    for c, r, a, l, w, u, zd in (((0, 0, 1.6), (.72, .6), 12, .5, .28, .25, 1), ((0, .02, 2.05), (.8, .66), 12, .5, .3, .25, 2), ((0, .05, 2.6), (.86, .72), 12, .55, .32, .3, 3)): krans(m, 'vacht', rug, c, r, a, l, w, 0, 360, u, .1, zd)
    krans(m, 'vacht', 'borst', (0, .08, 3.2), (1.12, .74), 14, .6, .34, 0, 360, .75, .14, 4); krans(m, 'vacht', ['borst', 'nek'], (0, -.05, 3.62), (.72, .62), 11, .6, .33, 0, 360, .6, .16, 5)
    pels(m, 'vacht', 'lijf', (0, -.55, 1.9), (0, -.62, 1.1), .34, .5, (0, -1, 0), extra=.12); pels(m, 'schaduw', 'lijf', (0, .35, 1.5), (0, .5, .7), .34, .5, (0, 1, 0)); pels(m, 'schaduw', 'lijf', (0, 0, 1.4), (0, -.05, .85), .3, .8, (0, 1, 0))
    for i, (a, k, b, r) in enumerate(WIEK): wiek(m, 'wiek'+'ABCDEFG'[i], a, k, b, r, (.35, -1, 0) if i > 3 else None, i > 3)
    # stenen: borst, buik, rug
    ruit(m, 'borst', (0, -1.02, 2.95), (0, -1, .1), .27, .46, .18); ruit(m, 'lijf', (0, -.95, 2.05), (0, -1, .1), .32, .36, .16); pels(m, 'vacht', 'lijf', (0, -.85, 2.6), (0, -1.12, 2.12), .24, .5, (0, -1, 0), .1)
    ruit(m, 'borst', (0, .92, 3.45), (0, 1, .25), .24, .6, .16); ruit(m, rug, (0, .92, 2.55), (0, 1, .1), .2, .34, .14)
    # kop: brullende bek
    m.lijf([((0, -.55, 4.12), (.5, .5, .44)), ((.28, -.52, 3.98), (.32, .42, .34)), ((-.28, -.52, 3.98), (.32, .42, .34)), ((0, -1.02, 4.12), (.26, .4, .18)), ((0, -.85, 3.68), (.24, .32, .13))], 'vacht', 'kop', lambda p: .16+.04*ruis(p, 3)-.3*max(0, 3.95-p.z), voxel=.04, glad=6)
    m.ankers['snuit'] = m.voor(0, 4.24); ogen(m, .27, 4.24, .14, .1, .4, scheef=20); m.bol('neus', 'kop', (0, -1.38, 4.24), (.14, .1, .1), n=12)
    m.bol('mond', 'kop', (0, -.98, 3.9), (.24, .34, .17), n=14)
    for x, z in kant:
        for y, zz, d in ((-1.28, 4.0, -.14), (-1.05, 4.0, -.1), (-1.12, 3.78, .12)): m.buis('tand', 'kop', [(x*.17, y, zz), (x*.17, y-.02, zz+d)], [.05, .01], 6)
        for a, b, r in (((.5, -.5, 4.1), (.8, -.3, 3.95), .17), ((.45, -.55, 3.9), (.72, -.4, 3.62), .19), ((.28, -.65, 3.72), (.4, -.55, 3.35), .19), ((.38, -.25, 4.15), (.62, .1, 3.85), .2)): pels(m, 'vacht', 'kop', zij(x, a), zij(x, b), r, .7, (x*.3, -1, .2), extra=.12)
        O = V((x*.45, -.35, 4.5)); D = Matrix.Rotation(x*.4, 3, 'Z'); m.bol('vacht', 'oor1'+z, O, (.17, .12, .18), D, 14, .2); m.bol('oor', 'oor1'+z, O+D@V((0, -.08, -.02)), (.1, .06, .1), D, 10)
        # armen, vuisten, benen
        m.bol('vacht', 'boven'+z, (x*1.12, .02, 3.2), (.46, .5, .5), n=18, extra=tint(3.3, .16, .7)); poot(m, 'vacht', ['boven'+z, 'onder'+z], [zij(x, p) for p in ((1.1, 0, 3.2), (1.42, .02, 2.85), (1.6, -.08, 2.4))], [.44, .4, .34], extra=tint(3.1, .14, .9), n=16); krans(m, 'vacht', 'onder'+z, (x*1.55, .0, 2.65), (.36, .38), 8, .35, .2, 0, 360, .4, .1, 6)
        vuist(m, x, 'hand'+z); bn = ['dij'+z, 'scheen'+z, 'voet'+z]
        poot(m, 'vacht', bn, [zij(x, p) for p in ((.6, 0, 1.65), (.76, -.1, 1.05), (.88, .05, .3))], [(.52, .6), (.48, .52), .4], extra=tint(1.7, .13, .25), n=18); krans(m, 'vacht', bn[:2], (x*.78, -.03, .95), (.46, .5), 9, .4, .25, 0, 360, .3, .1, 7); krans(m, 'vacht', bn[1:], (x*.86, .02, .55), (.42, .45), 9, .32, .22, 0, 360, .45, .1, 8)
        voet(m, 'vacht', 'voet'+z, (x*.92, -.25), (.42, .55, .22), 3, 'vacht', .34, .04)
        for i in (-1, 0, 1): m.buis('klauw', 'voet'+z, [(x*.92+i*.27, -.68, .24), (x*.92+i*.29, -.9, .18), (x*.92+i*.3, -1.02, .03)], [.09, .08, .015], 7, extra=.1)
        ruit(m, 'dij'+z, (x*.86, -.62, 1.35), (x*.35, -1, .1), .17, .38, .14, scheef=-x*6)
ANIM = dict(STANDAARD, loop=dict(n=12, fps=10, richtingen=8), winst=dict(n=12, fps=9))
def houding(h, naam, k, n):
    L.beweeg(h, naam, k, n); f = k/n*math.tau; t = k/max(1, n-1); kr = dict(rust=1, loop=1.3, winst=1.8, slaap=.5).get(naam, 0); op = 0; g = 1
    if naam == 'rust': h.bij('hand.L', x=-5*s_(2*f)); h.bij('hand.R', x=5*s_(2*f)); h.snuit = 'dicht' if .55 < k/n < .95 else 'open'
    elif naam == 'loop': h.bij('lijf', y=3*s_(f))
    elif naam == 'aanval': op = K(t, (0, 0), (.4, 1), (.6, 1.2), (.75, -.3), (1, 0)); g = 1+.15*max(0, op)
    elif naam == 'geraakt': op = -K(t, (0, .4), (.2, 1), (.6, .5), (1, 0)); g = 1+.1*op
    elif naam == 'winst': op = K(k/n, (0, 0), (.16, -.3), (.36, 1), (.7, 1), (.9, 0)); g = 1+.12*max(0, op)
    elif naam == 'slaap': h.bij('nek', x=-12); h.bij('kop', x=-16); op = -1.3; g = .92; [(h.bij('boven'+z, x=22), h.bij('onder'+z, x=14)) for x, z in kant]
    for i, q in enumerate('ABCDEFG'): x = 1 if i < 4 else -1; w = kr*3*s_((1 if i % 2 else 2)*f+i); h.bij('wiek'+q, x=-w-9*op*(1-.4*(i % 4)/3), z=-x*(w*.7+8*op)); h.maat('wiek'+q, g, g, g)
