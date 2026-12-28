"""Gletsjerreus (gletsjerreus), naar blender/creatures/gletsjerreus/gletsjerreus_ontwerp.png: rechtopstaande ijsbeer met kristallen vuisten en een scheve waaier van noorderlicht-ijs op zijn rug.
De grote kant van de waaier staat links; in de richtingen naar rechts wordt hij gespiegeld (KEER), zodat je hem altijd ziet."""
from vriesbeer import *
ID, NAAM = 'gletsjerreus', 'Gletsjerreus'
FRAME = (152, 152); PXU = 19.6; VOET = 22; HOOGTE, BREEDTE = 5.6, 5.6; KEER = (1, 2, 3)
IJS = IJS | dict(noord='0a3d89 0793eb 1bcaf8 56e8f0 b0f8f4', groen='0a3d89 12a3c4 21d9c4 3cf0b0 9cf9b4')
TOON = (.46, .76, .98)
KLEUR = dict(rijp='041146 1c6fc4 4aaee6 94dcf4 d8f6fa', vacht='041146 4582b5 90c6da d4edeb f3fbf5', schaduw='041146 0a2968 235693 4582b5 90c6da', oor='041146 235693 4582b5 569ac8 90c6da', neus='020526 020526 0a1a44 2a3f66 5c6f96', glim='56e8f0 89f7fb e7fcfb ffffff ffffff', mond='020526 0a2968 0c3fa8 2a6ead 569ac8', tand='0a2968 aed8e2 f0faf3 ffffff ffffff', klauw='041146 78b4d2 d4edeb f0faf3 ffffff') | IJS | oogkleuren('041146', '1ddefb')
LIJN = DRAADKLEUR = '041146'; ZACHT = ('vacht', 'rijp', 'schaduw', 'klauw'); PLOOI = .3; GEWICHT = dict(neus=2, oor=1.2, ijs=1.2, ijsl=1.4, ijsd=1.1, klauw=1.3, tand=1.5, glim=1.6); NAAD = [('klauw', ('vacht',))]+[(q, ('vacht', 'rijp')) for q in ('ijs', 'ijsd', 'ijsl', 'noord')]
globals().update(oogset('streng', '041146', 'ffffff', '0355bd', '1ddefb', '89f7fb')); OOGMAAT = (6, 5)
OOGPATROON = dict(open=['NNN...', 'NNNNN.', '.NCCNN', '.NBCCN', '..NNN.'], half=['......', 'DDDD..', 'NNNNNN', '.NCCNN', '..NNN.'], dicht=['......', 'DDDD..', 'N....N', 'NN..NN', '.NNNN.'], blij=['......', '.NNNN.', 'NN..NN', 'N....N', '......'], knijp=['NN....', '.NNN..', '...NNN', '.NNN..', 'NN....'])
SNUIT = dict(delen=('neus', 'mond', 'tand'), onder='vacht', breed=11, kleur=dict(H='5c6f96', N='020526', R='0a2968', P='2a6ead', D='235693', W='ffffff'))
BRUL = ['...DHNND...', '..DNNNNND..', '.DNNNNNNND.', '.NWWRRRWWN.', '.NWRRRRRWN.', '.NRRRRRRRN.', '.NRRPPPRRN.', '.NRPPPPPRN.', '.NWRPPPRWN.', '.NWWNNNWWN.', '..NNNNNNN..']
SNUITPATROON = dict(open=BRUL, groot=BRUL[:6]+BRUL[5:], dicht=['...DHNND...', '..DNNNNND..', '..D..N..D..', '.DNNNNNNND.', '.NNWWWWWNN.', '..NNNNNNN..'])
# waaier van noorderlicht-ijs: wortel, knik, punt, breedte. De eerste vier staan links (groot), de rest rechts (klein)
WIEK = [((.55, .45, 3.7), (.95, .75, 4.25), (1.3, 1.1, 4.68), .32), ((.8, .5, 3.3), (1.5, .9, 3.85), (2.15, 1.4, 4.28), .46), ((.95, .5, 2.95), (1.6, .9, 3.2), (2.2, 1.3, 3.6), .28), ((.9, .55, 2.55), (1.55, .95, 2.75), (2.2, 1.35, 2.98), .21),
        ((-.55, .4, 3.7), (-.9, .6, 4.2), (-1.2, .85, 4.55), .3), ((-.85, .4, 3.4), (-1.35, .6, 3.8), (-1.75, .85, 4.1), .28), ((-1.05, .4, 3.1), (-1.6, .55, 3.35), (-2.05, .7, 3.6), .23)]
L = Tweevoeter(bekken=(.05, 1.75), borst=(-.05, 2.7), nek=(-.2, 3.45), kop=(-.4, 3.8), kruin=(-.5, 4.6), been=[(.66, .05, 1.75), (.9, -.2, 1.0), (1.0, .05, .32), (1.04, -.6, .14)], arm=[(1.05, 0, 3.3), (1.48, .05, 2.8), (1.62, -.12, 2.3), (1.68, -.2, 1.65)], zwaar=.85, aanval='stamp', winst='brul',
               extra={f'wiek{"ABCDEFG"[i]}': (a, b, 'borst') for i, (a, k, b, r) in enumerate(WIEK)} | keten('oor.L', [(.38, -.35, 4.4), (.52, -.32, 4.72)], 'kop'))
# per kijkrichting draaien de bladen met hun brede kant naar de camera; schuin van achteren wijzen ze naar achteren, zodat de kop vrij blijft
DRAAIMEE = {f'wiek{q}': ((-34, 0, .92), 0, 0, (78, 0, .95), (-34, 0, .9), (78, 0, .95), 0, 0) for q in 'ABCD'} | {f'wiek{q}': (0, 0, (0, 0, .2), (-50, 0, 1), 0, (-50, 0, 1), (0, 0, .2), 0) for q in 'EFG'}
BOT, VOETEN = L.BOT, L.VOETEN; NAVEER = {f'wiek{q}': (2.4+.12*i, .35, 9) for i, q in enumerate('ABCDEFG')}

def wiek(m, bot, a, k, b, r, uit=None, klein=False):
    """Scherf van ijs: breed bij de wortel, met een holle zwiep naar de punt; donkerblauw in de vacht, daarna licht boven de kam en noorderlichtgroen eronder."""
    a, k, b = V(a), V(k), V(b); L_ = (b-a).length; P = glad([a, k-V((0, 0, .07*L_)), b], 13); d = b-a; n = V(uit).normalized() if uit else V((d.y, -d.x, 0)).normalized(); vs = []; f = []; M = []; kam = []; N = len(P)-1
    for i, p in enumerate(P):
        u = i/N; t = (P[min(N, i+1)]-P[max(0, i-1)]).normalized(); w = n.cross(t).normalized(); w = w if w.z > 0 else -w; q = r*K(u, (0, .7), (.34, 1.12), (.6, .95), (.8, .5), (1, .03)); z = .22*q+.02; vs += [p+w*q*.85, p+n*z+w*q*.1, p-w*q*1.15, p-n*z+w*q*.1]; kam.append((p+w*q*.1, z))
    for i in range(N):
        for j in range(4): f.append([i*4+j, i*4+(j+1) % 4, (i+1)*4+(j+1) % 4, (i+1)*4+j]); boven = j in (0, 3); M.append(('ijsd' if i < 2 else 'ijs') if i < 3 else 'ijsl' if boven else 'noord' if i in (3, 4) or i > 10 or klein else 'groen')
    f += [[0, 1, 2, 3], [N*4+q for q in range(4)]]; M += ['ijsd', 'noord']; m.erbij(vs, f, M, bot, .04)
    if r > .25: [m.buis('glim', bot, [p+n*e*z for p, z in kam[3:11]], [.028]*8, 5) for e in (1, -1)]
def vuist(m, x, bot):
    """Zware vuist van ijs: grote geslepen vlakken met lichte ribben, drie vingers vooraan, een losse duim aan de binnenkant en een kroon van scherven om de pols."""
    c = V((x*1.74, -.12, 0)); Z = 6; R = ((2.74, .3), (2.42, .5), (1.98, .66), (1.52, .5), (1.34, .22)); g = lambda i, z, r: c+V((c_(math.radians(30+60*i))*r*x, s_(math.radians(30+60*i))*r*1.02, z)); vs = [g(i, *q) for q in R for i in range(Z)]; f = []; M = []
    for j in range(4):
        for i in range(Z): e = (i+1) % Z; f.append([j*Z+i, j*Z+e, (j+1)*Z+e, (j+1)*Z+i]); M.append((('ijsl', 'ijs', 'ijsl'), ('ijsl', 'ijs', 'ijs'), ('ijs', 'ijsd', 'ijsd'), ('ijsd', 'ijsd', 'ijsd'))[j][i % 3])
    f += [list(range(Z)), [4*Z+i for i in range(Z)]]; M += ['ijsl', 'ijsd']; m.erbij(vs, f, M, bot, .04)
    m.bol('ijsd', bot, (x*1.74, -.52, 1.72), (.55, .2, .4), n=12, extra=-.5)                                                      # donkere spleet waar vingers en duim uit komen
    for i in range(3): a = V((x*(1.58+.31*i), -.66+.05*abs(i-1), 0)); m.buis('ijs', bot, [a+V((0, .2, 2.12)), a+V((0, -.1, 1.98)), a+V((0, -.14, 1.6)), a+V((0, .12, 1.42))], [.13, .15, .145, .1], 6, extra=lambda p: .12 if p.z > 1.85 else -.1)
    m.buis('ijsl', bot, [(x*1.16, -.3, 2.12), (x*1.12, -.62, 1.98), (x*1.24, -.86, 1.78), (x*1.46, -.92, 1.68)], [.14, .17, .15, .07], 6, extra=.05)
    for a, b, r in (((1.45, -.05, 2.4), (1.38, .1, 3.0), .22), ((2.0, -.15, 2.3), (2.18, -.05, 3.2), .3), ((1.85, .35, 2.15), (2.0, .75, 2.85), .28)): kristal(m, bot, zij(x, a), zij(x, b), r, 5, .35)
def bouw(m):
    rug = ['lijf', 'borst']; flank = lambda p: .1-.24*max(0, 1-p.z/3.4)-(.5*max(0, abs(p.x)-.5) if p.y < .2 and p.z < 3 else 0)+.04*ruis(p, 2)
    m.lijf([((0, .02, 1.85), (.82, .72, .6)), ((0, -.18, 2.35), (.78, .78, .6)), ((0, -.12, 3.05), (1.12, .95, .68)), ((0, .2, 3.35), (.95, .72, .58))], lambda p: 'schaduw' if p.y < .35 and p.z < 2.95 and abs(p.x) > .58+.2*max(0, 2.2-p.z) else 'vacht', rug, flank)
    bors, buik = m.voor(0, 2.95, -.02), m.voor(0, 2.2, -.02)
    # rug: drie lagen grote vachtpunten; voorkant glad met een V van spieren naar het midden
    for z, a, l, i in ((1.75, 6, .75, 1), (2.3, 6, .75, 2), (2.85, 6, .75, 3)): krans(m, 'vacht', rug, (0, .08, z), (.76, .66), a-i % 2, l, .4, -8+16*(i % 2), 188-16*(i % 2), .45, .06, i)
    for x, z in kant:
        for a, b, r in (((.92, -.62, 2.62), (.1, -.98, 2.02), .2), ((.85, -.5, 2.2), (.12, -.86, 1.6), .22)): pels(m, 'vacht', 'lijf', zij(x, a), zij(x, b), r, .5, (0, -1, 0), extra=.06)
    pels(m, 'vacht', 'lijf', (0, -.72, 1.95), (0, -.78, 1.05), .32, .5, (0, -1, 0), extra=.12); pels(m, 'schaduw', 'lijf', (0, .35, 1.5), (0, .5, .7), .34, .5, (0, 1, 0)); pels(m, 'schaduw', 'lijf', (0, 0, 1.4), (0, -.05, .85), .3, .8, (0, 1, 0))
    # gelaagde kraag: berijpte ijspunten over de schouders, daarboven twee lagen witte manen
    krans(m, 'rijp', 'borst', (0, .04, 3.62), (1.05, .8), 12, .85, .38, 0, 360, 1.7, .04, 4, .45); krans(m, 'vacht', 'borst', (0, 0, 3.8), (.82, .68), 11, .85, .38, 0, 360, 1.5, .08, 5, .45); krans(m, 'vacht', ['borst', 'nek'], (0, -.18, 3.92), (.52, .56), 9, .74, .33, 0, 360, .6, .12, 6)
    for i, (a, k, b, r) in enumerate(WIEK): wiek(m, 'wiek'+'ABCDEFG'[i], a, k, b, r, (.35, -1, 0) if i > 3 else None, i > 3)
    # stenen: borst, buik, rug
    ruit(m, 'borst', bors, (0, -1, .1), .27, .48, .2)
    for x in (1, -1): m.buis('ijsl' if x > 0 else 'ijs', 'lijf', [buik+V((x*.34, .06, .28)), buik+V((x*.16, -.05, .02)), buik+V((0, -.08, -.3))], [.07, .13, .05], 6)
    ruit(m, 'borst', (0, 1.3, 3.5), (0, 1, .35), .28, .72, .2); ruit(m, rug, (0, 1.12, 2.55), (0, 1, .1), .24, .4, .16)
    def masker(p):                                        # donkerblauwe wenkbrauw die naar de neus zakt, en schaduw langs de snuit
        x = abs(p.x); return 'oor' if p.y < -.6 and 4.33+.32*x < p.z < 4.47+.4*x and x < .5 else 'schaduw' if p.y < -.55 and (3.95 < p.z < 4.2 and .17 < x < .32 or p.z < 3.75 or x < .1 and 4.28 < p.z < 4.5) else 'vacht'
    # kop: brullende bek, diep in de manen
    m.lijf([((0, -.55, 4.12), (.5, .5, .44)), ((.28, -.52, 3.98), (.32, .42, .34)), ((-.28, -.52, 3.98), (.32, .42, .34)), ((0, -1.02, 4.12), (.26, .4, .18)), ((0, -.82, 3.56), (.27, .36, .13))], masker, 'kop', lambda p: .14+.04*ruis(p, 3)-.35*max(0, 3.95-p.z), voxel=.04, glad=6)
    m.ankers['snuit'] = m.voor(0, 4.24); ogen(m, .27, 4.24, .14, .1, .4, scheef=20); m.bol('neus', 'kop', (0, -1.38, 4.24), (.14, .1, .1), n=12)
    m.bol('mond', 'kop', (0, -.98, 3.84), (.26, .36, .25), n=14)
    krans(m, 'schaduw', 'borst', (0, -.2, 3.78), (.7, .7), 9, .55, .4, 180, 360, 1.0, -.12, 8)          # schaduwrand die de kop losmaakt van de kraag
    krans(m, 'vacht', 'kop', (0, -.3, 4.3), (.4, .42), 5, .62, .3, 15, 165, .75, .08, 9)
    for x, z in kant:
        for y, zz, d in ((-1.28, 4.02, -.22), (-1.02, 4.0, -.15), (-1.12, 3.64, .2)): m.buis('tand', 'kop', [(x*.17, y, zz), (x*.17, y-.02, zz+d)], [.065, .012], 6)
        for a, b, r in (((.46, -.5, 4.12), (.95, -.25, 3.98), .2), ((.42, -.6, 3.9), (.84, -.42, 3.6), .22), ((.24, -.72, 3.72), (.42, -.7, 3.28), .2)): pels(m, 'vacht', 'kop', zij(x, a), zij(x, b), r, .6, (x*.3, -1, .2), extra=.1)
        O = V((x*.45, -.35, 4.5)); D = Matrix.Rotation(x*.4, 3, 'Z'); m.bol('vacht', 'oor1'+z, O, (.17, .12, .18), D, 14, .2); m.bol('oor', 'oor1'+z, O+D@V((0, -.08, -.02)), (.1, .06, .1), D, 10)
        # armen, vuisten, benen
        m.bol('vacht', 'boven'+z, (x*1.12, .02, 3.08), (.44, .48, .46), n=18, extra=tint(3.3, .04, .7)); poot(m, lambda p, x=x: 'schaduw' if x*p.x < 1.2 and p.z < 3.05 else 'vacht', ['boven'+z, 'onder'+z], [zij(x, p) for p in ((1.1, 0, 3.1), (1.45, .02, 2.85), (1.66, -.06, 2.45))], [.44, .42, .36], extra=tint(3.1, .06, .8), n=16)
        vuist(m, x, 'hand'+z); bn = ['dij'+z, 'scheen'+z, 'voet'+z]
        poot(m, lambda p, x=x: 'schaduw' if x*p.x < .56 else 'vacht', bn, [zij(x, p) for p in ((.62, 0, 1.65), (.86, -.1, 1.05), (1.0, .05, .3))], [(.54, .64), (.5, .56), .42], extra=lambda p, x=x: .1-.5*max(0, .55-abs(p.x))-.22*max(0, 1-p.z/1.7), n=18)
        krans(m, 'vacht', bn[1:], (x*.98, .02, .72), (.42, .46), 7, .5, .3, 0, 360, .5, .06, 8)
        voet(m, 'vacht', 'voet'+z, (x*1.04, -.3), (.46, .6, .24), 3, 'vacht', .34, .02)
        for i in (-1, 0, 1): m.buis('klauw', 'voet'+z, [(x*1.04+i*.29, -.76, .28), (x*1.04+i*.31, -1.02, .22), (x*1.04+i*.32, -1.18, .03)], [.11, .1, .015], 7, extra=.1)
        ruit(m, 'dij'+z, (x*.95, -.68, 1.35), (x*.35, -1, .1), .19, .42, .16, scheef=-x*6)
ANIM = dict(STANDAARD, loop=dict(n=12, fps=10, richtingen=8), winst=dict(n=12, fps=9))
def houding(h, naam, k, n):
    L.beweeg(h, naam, k, n); f = k/n*math.tau; t = k/max(1, n-1); kr = dict(rust=1, loop=1.3, winst=1.8, slaap=.5).get(naam, 0); op = 0; g = 1
    if naam == 'rust': h.bij('hand.L', x=-5*s_(2*f)); h.bij('hand.R', x=5*s_(2*f)); h.snuit = 'dicht' if .68 < k/n < .92 else 'open'
    elif naam == 'loop':                                  # gewicht boven de steunvoet, zakt door na elke voetplaatsing; de zware vuisten slingeren er vertraagd achteraan
        h.schuif('lijf', x=.24*s_(f), z=L.L*(.045*c_(2*f+1.9)-.06)); h.draai('lijf', x=5, y=5*s_(f), z=-7*c_(f)); h.draai('borst', y=-3*s_(f), z=13*c_(f-.2)); h.draai('nek', x=-4, z=-5*c_(f-.2)); h.draai('kop', y=-2*s_(f), z=-1*c_(f))
        for x, z in kant: h.draai('boven'+z, x=x*23*c_(f-.3)+3, y=-x*11); h.draai('onder'+z, x=-16+10*x*c_(f-.9)); h.draai('hand'+z, x=x*12*c_(f-1.2))
        A, B = stap(k/n, L.pas, L.til, L.duty), stap(k/n+.5, L.pas, L.til, L.duty); L.benen(h, A, B, 28*A.z/L.til, 28*B.z/L.til)
    elif naam == 'aanval': op = K(t, (0, 0), (.4, 1), (.6, 1.2), (.75, -.3), (1, 0)); g = 1+.15*max(0, op)
    elif naam == 'geraakt': op = -K(t, (0, .4), (.2, 1), (.6, .5), (1, 0)); g = 1+.1*op
    elif naam == 'winst': op = K(k/n, (0, 0), (.16, -.3), (.36, 1), (.7, 1), (.9, 0)); g = 1+.12*max(0, op)
    elif naam == 'slaap': h.bij('nek', x=-12); h.bij('kop', x=-16); op = -1.3; g = .92; [(h.bij('boven'+z, x=22), h.bij('onder'+z, x=14)) for x, z in kant]
    for i, q in enumerate('ABCDEFG'): x = 1 if i < 4 else -1; w = kr*3*s_((1 if i % 2 else 2)*f+i); h.bij('wiek'+q, x=-w-9*op*(1-.4*(i % 4)/3), z=-x*(w*.7+8*op)); h.maat('wiek'+q, g, g, g)
    h.maat('kop', 1.12, 1.12, 1.12)                          # de kop mag het gezicht dragen, ook klein
