"""Smeulvos (smeulvos), naar blender/creatures/smeulvos/smeulvos_ontwerp.png: een sluipende vos met twee vlammen aan dunne staarten.
Hij staat laag en in spreidstand; elke vlam flakkert in zijn eigen ritme en zwiept bij de sprong over hem heen naar voren."""
from anatomie import *
from werkplaats import ruis
ID, NAAM = 'smeulvos', 'Smeulvos'
FRAME = (152, 152); PXU = 17; VOET = 22; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 4.8, 5.2; OPZIJ = .2
KLEUR = dict(vacht='1b0426 240832 3c1746 582a5d 7a4090', manen='1b0426 2a0a38 432050 5f3672 8456a6', wit='43132c df997d f0b890 fcdca5 fff2cf', rood='1b0426 5c0626 860829 b81431 e52c33', vlam='c0102a e01c2c fe5a08 fd9c13 fed51c', lava='770529 e83a1c fe5a08 fd9c13 fed51c', merk='4a1414 e5411b fd7111 fec421 ffe25a', neus='1b0426 1b0426 2e1023 3a1530 6b3a5a') | oogkleuren('1b0426', 'fdc31c')
TOON = (.4, .72, .97); HUID = 'vacht'; LIJN = DRAADKLEUR = '1b0426'; PLOOI = .28; ZACHT = ('wit', 'vlam', 'lava'); DRAAD = (); DRADEN = []; GLOED = ('vlam', 'lava'); NAAD = [('manen', ('vacht',))]; GEWICHT = dict(neus=2, merk=1.6, lava=1.5)
globals().update(oogset('vos', '1b0426', 'fff6d0', '4a1210', 'e8920f', 'fdc81e', 'd8a8f0'))
SNUIT = dict(delen=('neus',), onder='wit', breed=5, kleur=dict(H='6b3a5a', N='1b0426', R='a83a48', P='ee6f78')); SNUITPATROON = dict(open=['.NNN.', '..N..', 'NN.NN'], groot=['.NNN.', '..N..', 'NNNNN', '.RPR.'], dicht=['.NNN.', '..N..', '.N.N.'])
# staarten: rechts hoog en naar voren, links lager en verder naar achteren. De vlammen liggen plat in het vlak dat je van voren ziet en krullen naar binnen
def krulpad(basis, kant, *uv): return [(basis[0]+kant*u, basis[1], basis[2]+v) for u, v in uv]
SL = [(.12, .5, 1.85), (.55, .65, 2.0), (.95, .8, 2.2)]+krulpad((1.25, .9, 2.5), -1, (0, 0), (-.3, .42), (-.27, .85), (.12, 1.2), (.5, 1.52), (.5, 1.92), (.08, 2.05))
SR = [(-.12, .25, 1.85), (-.55, .28, 2.12), (-.95, .22, 2.42)]+krulpad((-1.22, .12, 2.75), 1, (0, 0), (-.32, .42), (-.27, .85), (.12, 1.2), (.5, 1.5), (.5, 1.88), (.08, 2.0))
# per kijkrichting: steel (staart1) en vlam (staart3) draaien mee, zodat je altijd de volle krul ziet en er lucht tussen de twee vlammen blijft: rechts staat hoog, links waait lager naar achteren.
# naar rechts is het spiegelbeeld van naar links (KEER), dus alleen voor, achter en de drie linkse richtingen staan hier: voor, achter, schuin achter, opzij, schuin voor
KEER = (1, 2, 3); acht = lambda a, b, c, d, e: (a, e, d, c, b, c, d, e)
STEEL = dict(L=acht(0, -40, 105, 22, 60), R=acht(0, 25, 42, 0, -42)); KANTEL = dict(L=acht(0, -10, 50, 42, 42), R=acht(0, -10, 6, 14, 8)); WAAI = dict(L=acht(180, 180, 138, 80, 32), R=acht(0, 0, 138, 80, 32))
DRAAIMEE = {'staart1.'+z: STEEL[z] for z in 'LR'} | {'staart3.'+z: tuple(((w-b-q+180) % 360-180, e*g) for w, q, g in zip(WAAI[z], STEEL[z], KANTEL[z])) for z, b, e in (('L', 180, -1), ('R', 0, 1))} | {'oor1.R': acht(0, 0, 0, 0, 38)}   # het verste oor draait schuin van voren zijn schelp naar je toe
OOR = [(.46, -1.28, 2.1), (.6, -1.13, 2.75), (.67, -.98, 3.45)]; G = (0, 2, 3, 5, 7, 9)
class Sluiper(Viervoeter):
    """Spreidstand: linksvoor en rechtsachter naar binnen, de andere twee ver uit elkaar. stand 0..1."""
    stand = 1
    def poten(s, h, voor=((0, 0, 0),)*2, achter=((0, 0, 0),)*2, pv=(0, 0), pa=(0, 0)): v = lambda L, D: tuple(tuple(V(q)+V((0, d*s.stand, 0))) for q, d in zip(L, D)); Viervoeter.poten(s, h, v(voor, (.38, -.42)), v(achter, (.55, -.6)), pv, pa)
L = Sluiper(borst=(-.8, 1.5), heup=(.75, 1.5), nek=(-.85, 1.6), kop=(-1.3, 1.8), kruin=(-1.4, 2.6), voor=[(.48, -.75, 1.45), (.72, -.5, .92), (.94, -1.15, .22), (.95, -1.5, .1)], achter=[(.4, .75, 1.5), (.55, .5, .92), (.62, 1.15, .52), (.63, 1.05, .1)], buik=1.1, stap=.76, kin=.68, extra=keten('staart.L', [SL[i] for i in G], 'heup') | keten('staart.R', [SR[i] for i in G], 'heup') | keten('oor.L', OOR, 'kop'))
BOT, VOETEN = L.BOT, L.VOETEN; NAVEER = {'oor2.L': (4.5, .4, 20), 'oor2.R': (4.5, .4, 20)} | veren(BOT, 'staart', hz=3.4, hoek=12)
def scheur(m, bot, ps, r=.08, extra=-.52): m.buis('lava', bot, glad(ps, 9) if len(ps) < 4 else ps, [r*q for q in ((.35, 1, 1.15, 1, .3) if len(ps) == 5 else (.35, 1, .9, .25))], 8, extra=extra)
def krulvlam(m, S, bot, op):
    """Dikke vlam die taps uitloopt in een krul, met losse tongen langs de buitenbocht."""
    P = glad(S, 26); R = [K(i/25, (0, .08), (.2, .35), (.38, .44), (.58, .35), (.74, .19), (.9, .09), (1, .02)) for i in range(26)]; warm = lambda i: -.62-.6*(i/25)**2-(.4 if i < 2 else 0); m.buis('vlam', bot, P, [(r, max(.02, r*.8)) for r in R], 20, op=op, extra=[warm(i) for i in range(26)])
    for i, kz, l in ((5, 1, .4), (9, 1, .48), (13, 1, .4), (12, -1, .36)):
        t = (P[i+1]-P[i-1]).normalized(); w = V(op); w = (w-t*w.dot(t)).normalized(); d = P[i]-(P[i-4]+P[i+4])/2; d = (d-w*d.dot(w)-t*d.dot(t)).normalized()*kz; a = P[i]+d*R[i]*.55; e = -.8-.012*i; lok(m, 'vlam', bot, [a, a+d*l*.42+t*l*.35, a+d*l*.5+t*l*1.0], R[i]*.5, .7, .25, .9, op, 9, 9, [e-.07*q for q in range(9)])
def bouw(m):
    m.lijf([((0, -.72, 1.5), (.55, .6, .48)), ((0, .05, 1.6), (.42, .7, .36)), ((0, .75, 1.52), (.5, .55, .42)), ((0, -1.1, 1.72), (.42, .42, .42))], lambda p: 'rood' if p.z < 1.33+.06*s_(p.y*14) and -.35 < p.y < .5 else 'vacht', ['heup', 'borst', 'nek'], lambda p: .1*ruis(p)-.12)
    for x, z in kant:                                     # manen: stekels naar achteren en opzij, plus een paar op de rug
        for a, b, r in (((.12, -.95, 2.1), (.28, -.2, 2.55), .2), ((.35, -.95, 1.98), (.72, -.1, 2.3), .22), ((.45, -.9, 1.82), (1.18, -.3, 2.0), .22), ((.45, -.9, 1.62), (1.26, -.4, 1.68), .22), ((.45, -.9, 1.42), (1.12, -.5, 1.28), .2)): pluk(m, 'manen', ['nek', 'borst'], zij(x, a), zij(x, b), r, .5, (x*.6, 0, 1), extra=.05)
        for a, b, r in (((.2, .55, 1.85), (.3, 1.38, 1.85), .16), ((.3, .85, 1.7), (.42, 1.6, 1.5), .16)): pluk(m, 'manen', 'heup', zij(x, a), zij(x, b), r, .5, (x*.5, 0, 1))
        for a, b, r in (((.18, -1.3, 1.42), (.24, -1.55, .82), .19), ((.36, -1.15, 1.42), (.5, -1.3, .98), .18)): pluk(m, 'wit', ['nek', 'borst'], zij(x, a), zij(x, b), r, .6, (0, -1, 0), extra=.05)
    pluk(m, 'manen', ['nek', 'borst'], (0, -.8, 2.0), (0, .15, 2.35), .2); pluk(m, 'wit', ['nek', 'borst'], (0, -1.35, 1.4), (0, -1.6, .66), .22, .6, (0, -1, 0), extra=.12)
    def huid(p):
        x = abs(p.x); j = .05*ruis(p, 5)
        if p.z < 1.5+.34*max(0, x-.14)+j and p.y < -1.05 and not (x < .1 and p.z > 1.46): return 'wit'
        return 'rood' if (x > .48+j and 1.6 < p.z < 2.15) or (x < .12 and p.y < -1.9) else 'vacht'
    m.lijf([((0, -1.4, 1.95), (.7, .66, .58)), ((0, -1.6, 1.66), (.56, .55, .4)), ((0, -2.02, 1.51), (.31, .5, .27)), ((0, -2.36, 1.44), (.19, .26, .18)), ((.34, -1.5, 1.6), (.4, .45, .3)), ((-.34, -1.5, 1.6), (.4, .45, .3))], huid, 'kop', lambda p: -.1+.1*max(0, p.z-2)/.4, voxel=.045, glad=8)
    ogen(m, .33, 1.8, .25, .16, .5, scheef=20); m.ankers['snuit'] = m.voor(0, 1.53); m.bol('neus', 'kop', m.voor(0, 1.5), (.11, .09, .08), n=12, extra=.1)
    C = m.voor(0, 2.14); T = Matrix.Rotation(-.45, 3, 'X'); m.bol('merk', 'kop', C-V((0, .02, 0)), (.27, .11, .34), T, 4, extra=-.1); m.bol('lava', 'kop', C-V((0, .09, 0)), (.1, .07, .15), T, 4, extra=-.75)
    for x, z in kant:
        Z = lambda *q: [zij(x, p) for p in q]
        for mt, a, b, r in (('rood', (.48, -1.45, 2.0), (.95, -1.2, 2.22), .17), ('rood', (.5, -1.4, 1.82), (.98, -1.1, 1.92), .17), ('wit', (.42, -1.6, 1.62), (.86, -1.3, 1.72), .14)): pluk(m, mt, 'kop', zij(x, a), zij(x, b), r, .6, (0, -.6, 1))
        # oren: paarse schelp, achterkant rood, van binnen rood met een crème hart
        A = glad(Z(*OOR), 9); nr = V((x*.78, -.68, .1)).normalized(); o = ['oor1'+z, 'oor2'+z]; B = (.36, .44, .46, .43, .37, .29, .2, .1, .02)
        def oor(p, A=A, nr=nr): i = min(range(9), key=lambda i: (A[i]-p).length); d = p-A[i]; return 'rood' if d.dot(nr) < 0 and (d-nr*d.dot(nr)).length < B[i]*.72 and p.z < 3.05 else 'vacht'
        m.buis(oor, o, A, [(b, .1 if b > .1 else .03) for b in B], 22, op=nr); m.buis('rood', o, [q+nr*.08+V((x*.03, 0, -.03)) for q in A[:8]], [(b*.76, .05) for b in B[:8]], 14, op=nr, extra=.1); m.buis('wit', o, [q+nr*.13-V((x*.02, 0, .06)) for q in A[:7]], [(b*.5, .05) for b in (*B[:5], .16, .03)], 12, op=nr, extra=.05)
        # poten
        kous = lambda g: lambda p: 'rood' if p.z < g+.1*s_(p.x*24+p.y*9) else 'vacht'
        poot(m, kous(.78), ['boven'+z, 'onder'+z, 'voorpoot'+z], Z(*L.voor[:3], (.88, -1.25, .12)), [.36, .26, .185, .18], n=20); voet(m, 'wit', 'voorpoot'+z, (x*.94, -1.36), (.27, .3, .15), teenmaat=.34)
        poot(m, kous(.6), ['dij'+z, 'scheen'+z, 'achterpoot'+z], Z(*L.achter[:3], (.63, 1.12, .12)), [(.38, .54), (.3, .38), .19, .17], n=20); voet(m, 'wit', 'achterpoot'+z, (x*.63, 1.0), (.23, .3, .15), teenmaat=.34)
        scheur(m, ['boven'+z, 'onder'+z], Z((.8, -.8, 1.42), (.94, -.66, 1.18), (.88, -.86, 1.02), (1.0, -.76, .74), (1.0, -1.02, .46))); scheur(m, 'dij'+z, Z((.74, .35, 1.72), (.83, .62, 1.52), (.84, .58, 1.36), (.8, .95, 1.12)), .13); scheur(m, 'scheen'+z, Z((.78, .72, .92), (.8, .95, .74), (.78, 1.0, .62), (.75, 1.2, .42)), .07)
        # dunne staart met een krullende vlam
        S = SL if x > 0 else SR; st = ['staart%d%s' % (i, z) for i in (1, 2, 3, 4, 5)]; m.buis('vacht', st[:3], glad(S[:5], 12), [.12, .11, .1, .095, .09, .09, .09, .09, .09, .09, .08, .06], 10, extra=.1); krulvlam(m, S[3:], st[1:], (0, 1, 0))
ANIM = STANDAARD | dict(rust=dict(n=14, fps=6, richtingen=8))
def vuur(h, k, n, groot=1, wild=1):                       # elke vlam zijn eigen ritme
    f = k/n*math.tau; T = (3, 4) if n > 9 else (2, 3)
    for (x, z), (a, b), q in zip(kant, (T, T[::-1]), (0, 2.1)): g = groot*(1+.06*s_(b*f+q)); h.maat('staart3'+z, g, g, groot*(1+.09*s_(a*f+q+1))); h.bij('staart3'+z, y=5*wild*s_(a*f+q), x=4*wild*c_(b*f+q)); h.bij('staart4'+z, y=9*wild*s_(b*f+q-.8), x=6*wild*s_(a*f+q)); h.bij('staart5'+z, y=15*wild*s_(a*f+q-1.6), x=9*wild*c_(b*f+q-1))
def houding(h, naam, k, n):
    f = k/n*math.tau; t = k/max(1, n-1); u = k/n; L.stand = dict(rust=1, aanval=K(t, (0, 1), (.3, .3), (.75, .3), (1, 1)), geraakt=1).get(naam, 0); L.beweeg(h, naam, k, n); oor = lambda x=0, y=0: [h.bij('oor1'+z, x=x, y=q*y) for q, z in kant]; staart = lambda x=0, y=0: [h.bij('staart1'+z, x=x, y=q*y) for q, z in kant]
    if naam == 'rust': vuur(h, k, n); staart(3*s_(f), 3*s_(f+1)); h.bij('oor1.L', y=K(u, (.15, 0), (.22, 14), (.3, 0)), z=K(u, (.15, 0), (.22, 16), (.3, 0))); h.bij('oor1.R', y=-K(u, (.6, 0), (.68, 14), (.78, 0)), z=-K(u, (.6, 0), (.68, 16), (.78, 0)))
    elif naam == 'loop':                                  # laag sluipen; de linkerstaart loopt een derde pas achter op de rechter en elke golf loopt van steel naar punt
        h.bij('nek', x=8); h.bij('kop', x=-8); oor(-14-4*s_(2*f))
        for (x, z), q in zip(kant, (2.1, 0)):
            h.bij('staart1'+z, x=-9+5*s_(f-q), y=x*(2+4*s_(f-q+.6))); g = 1+.05*s_(2*f-q); h.maat('staart3'+z, g, g, 1+.08*s_(2*f-q+1))
            for i, a in ((3, 5), (4, 8), (5, 13)): b = a*s_(f-q-.8*(i-2))+.4*a*s_(2*f-q-.9*i); h.bij(f'staart{i}{z}', x=b-(3 if i == 4 else 0), y=.6*b)
    elif naam == 'aanval': oor(K(t, (0, 0), (.24, -26), (.6, -26), (.85, 0))); [h.bij('staart1'+z, x=K(t-q, (0, 0), (.26, -30), (.42, -20), (.64, g), (.8, g/2), (1-q, 0)), y=x*K(t, (.3, 0), (.6, -8), (1, 0))) for (x, z), q, g in zip(kant, (.09, 0), (14, 50))]; vuur(h, k, n, K(t, (0, 1), (.24, 1.05), (.55, 1.22), (.75, 1.2), (1, 1)), .7); [h.bij('staart4'+z, x=K(t, (.4, 0), (.66, 22), (1, 0))) for x, z in kant]
    elif naam == 'geraakt': oor(K(t, (0, -20), (.2, -30), (.6, -22), (1, 0)), K(t, (0, 5), (.2, 18), (1, 0))); staart(K(t, (0, 8), (.2, 24), (.55, -18), (1, 0)), K(t, (0, 0), (.4, 10), (1, 0))); vuur(h, k, n, K(t, (0, .85), (.25, .5), (.55, .55), (.85, 1.08), (1, 1)), .8)
    elif naam == 'winst': oor(8*s_(2*f)); [h.bij('staart1'+z, x=g+4*s_(2*f-q), y=x*(2*s_(2*f+1-q)-e)) for (x, z), q, g, e in zip(kant, (1.2, 0), (-4, 8), (-5, 3))]; vuur(h, k, n, 1.08+.06*s_(2*f-1), .6); h.zweef *= 1.25
    elif naam == 'slaap': oor(-22, 6); staart(-30, 4); vuur(h, k, n, .5+.03*s_(f), .5)
