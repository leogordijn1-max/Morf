"""Oceaanvorst (getijdraak), naar blender/creatures/getijdraak: koninklijke zeehond met koralen kroon, parels en manen van rollende golven."""
from anatomie import *
from werkplaats import ruis
ID, NAAM = 'getijdraak', 'Oceaanvorst'
FRAME = (168, 152); PXU = 16.4; VOET = 26; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 5.4, 5.8
KEER = (1, 2, 3)                                          # de bovenste krul slaat naar een kant om
KLEUR = dict(vel='08053d 051c70 0a3aa4 0c55c2 2f86dc', wit='241b68 a3a6cc cbc9dc f2ebe6 ffffff', streep='051c70 a9b4dc d6d6e6 eeeaea ffffff', golf='08053d 04309a 0566c6 07a6e6 5fe0f6', schuim='0a4aa8 9de0f6 d6f4fc fafdfd ffffff', vin='08053d 0459b4 049fdc 10e2f0 9df6f6', zoom='08053d a6efed d8f8f4 f6fffd ffffff',
             koraal='6a2050 b8588e de8cb6 f5b4cf ffdfea', parel='5a3a78 c39ad0 ecc8e4 fdeef6 ffffff', kraal='6a2050 b06aa0 dc9cc6 f3c6de fff0f6', snor='08053d 08053d 08053d 08053d 08053d', neus='08053d 08053d 0a0a50 13084f 403f81') | oogkleuren('08053d', '0b9be0')
TOON = (.4, .72, .97); HUID = 'vel'; LIJN = DRAADKLEUR = '08053d'; PLOOI = .3; ZACHT = ('wit', 'streep', 'zoom', 'schuim'); DRAAD = ('snor',); NAAD = [('koraal', ('vel', 'wit', 'golf', 'schuim')), ('parel', ('vel', 'wit', 'vin')), ('kraal', ('vel', 'wit'))]; GEWICHT = dict(neus=2, streep=1.5, zoom=1.2, parel=1.6, kraal=1.6, koraal=1.5)
globals().update(oogset('streng', '08053d', 'ffffff', '0a2a90', '0b9be0', '6de8fa'))
SNUIT = dict(delen=('neus',), onder='wit', breed=5, kleur=dict(H='403f81', N='08053d', R='a83a48', P='ee6f78')); SNUITPATROON = dict(open=['.NNN.', '..N..', 'NN.NN'], groot=['.NNN.', '..N..', 'NNNNN', '.RPR.'], dicht=['.NNN.', '..N..', '.N.N.'])

# de golven van de manen: naam -> (begin, richting in graden (0 = naar achter, 90 = opzij), stijging, lengte, bochten, breedte, ouder, fase van voor naar achter)
GOLVEN = {'golfa.L': ((.35, -1.35, 3.55), 68, 62, 2.5, (10, 40, 110, 130), .36, 'manen', .4), 'golfb.L': ((.5, -1.15, 3.1), 74, 34, 3.0, (-5, 25, 110, 140), .4, 'manen', .9),
          'golfc.L': ((.6, -.9, 2.5), 62, 14, 3.5, (-15, 20, 110, 150), .46, 'manen', 1.5), 'golfd.L': ((.7, -.8, 1.95), 70, -4, 2.6, (-15, 20, 110, 150), .38, 'manen', 2.1),
          'golfe.L': ((.25, -.9, 3.1), 34, 42, 3.7, (0, 25, 100, 130), .5, 'manen', 1.6), 'golff': ((0, -.4, 2.55), 24, 15, 5.1, (-25, 15, 120, 150), .66, 'manen', 2.6), 'golfg.L': ((.35, -.1, 2.1), 34, 6, 2.7, (10, 25, 100, 130), .46, 'manen', 3.2),
          'golft': ((0, -.75, 3.5), 210, 114, 2.55, (-10, 25, 110, 140), .38, 'kop', 0)}
GOLVEN |= {n[:-2]+'.R': ((-g[0][0], *g[0][1:]), -g[1], *g[2:]) for n, g in list(GOLVEN.items()) if n.endswith('.L')}
def as_van(a): a = math.radians(a); return V((-c_(a), s_(a), 0))                                                  # draait omhoog naar buiten toe
def pad(g, n=22): a, e = math.radians(g[1]), math.radians(g[2]); return krul(g[0], (s_(a)*c_(e), c_(a)*c_(e), s_(e)), g[3], list(g[4]), as_van(g[1]), n)
PAD = {n: pad(g) for n, g in GOLVEN.items()}
L = Rob(romp=(-.6, 1.1), borst=(-1.65, 1.5), kop=(-1.95, 2.95), kruin=(-1.95, 3.95), heup=(.5, .9), staart=(1.3, .55), eind=(2.3, .25), vin=((.8, -1.55, 1.75), (1.0, -1.85, .85), (1.1, -2.05, .1)), zwaar=.5, slaapkop=1.0,
    extra={'manen': ((0, -1.5, 2.3), (0, -.7, 3.0), 'borst'), 'kroon': ((0, -1.95, 3.8), (0, -1.6, 4.5), 'kop'), 'takken.L': ((.75, -1.7, 1.95), (1.2, -1.0, 2.6), 'borst'), 'ketting': ((0, -2.3, 2.25), (0, -2.6, 1.7), 'borst'), 'snoer.L': ((1.1, -1.2, 2.0), (1.3, -.6, 1.55), 'borst'), 'waaier.L': ((.3, 1.3, .5), (1.7, 1.9, .15), 'staart'), 'kopvin1.L': ((.45, -1.85, 3.65), (.7, -1.45, 3.3), 'kop'), 'kopvin2.L': ((.7, -1.45, 3.3), (.85, -1.05, 2.75), 'kopvin1.L')}
    | {k: v for n, g in GOLVEN.items() for k, v in keten(n, (PAD[n][0], PAD[n][9], PAD[n][15]), g[6]).items()})
BOT, VOETEN = L.BOT, L.VOETEN
NAVEER = {k: v for n in GOLVEN for k, v in veren(BOT, n, 1.9, .4, 14, 1).items()} | veren(BOT, 'kopvin', 2.4, .32, 20, 1) | {'kroon': (4.5, .3, 5), 'ketting': (2.6, .25, 16)} | {n+z: v for z in ('.L', '.R') for n, v in (('takken', (4, .3, 7)), ('snoer', (2.6, .25, 18)), ('waaier', (2.2, .4, 14)))}
# per kijkrichting draait elke golf om zijn wortel, zodat je de krul van opzij ziet en niet als een witte balk; schuin en opzij waaien ze allemaal naar achteren, met lucht ertussen
acht = lambda a, b, c, d, e: (a, e, d, c, b, c, d, e)     # voor, achter, schuin achter, opzij, schuin voor
DRAAIMEE = {'golft1': acht(-60, -60, 78, 20, -28), 'golff1': acht(0, (0, 0, .02), 62, 6, -16)}
for q in 'abcdeg':
    zij_ = q in 'abcd'; DRAAIMEE['golf%s1.L' % q] = acht(0, 0 if zij_ else -46, 88 if zij_ else 62, 42 if zij_ else 14, 0); DRAAIMEE['golf%s1.R' % q] = acht(0, 0 if zij_ else 46, 0, -40 if zij_ else -14, -58 if zij_ else -30)
DRADEN = [('kop', (x*.26, -2.5, 3.24+dz), (x*(.95-l*.1), -2.62, 3.2+dz*4)) for x in (1, -1) for dz, l in ((.02, 0), (-.07, 1))]
SPIRAAL = lambda y, z, r, a, n=9, w=1: [(y+(r-r*.09*i)*c_(i*.75*w+a), z+(r-r*.09*i)*s_(i*.75*w+a)) for i in range(n)]
STREPEN = [glad([(0, *q) for q in l], 20) for l in (SPIRAAL(-.1, 1.12, .42, -.6)[::-1]+[(.5, .62), (.75, .4)], SPIRAAL(1.0, .56, .24, -.4, 6)[::-1]+[(1.4, .3)], [(-1.9, 1.75), (-1.5, 2.0), (-1.05, 1.75)])]
def bij_streep(p, w=.075):
    q = V((0, p.y, p.z))
    for l in STREPEN:
        for a, b in zip(l, l[1:]):
            t = max(0, min(1, (q-a).dot(b-a)/max(1e-6, (b-a).length_squared)))
            if (q-a.lerp(b, t)).length < w: return True
    return False
def ribben(m, bot, wortel, rand, n, r=.075, van=.25):     # witte ribben over een vin
    A, B = glad(wortel, n*4+1), glad(rand, n*4+1)
    for j in range(1, n): a, b = A[j*4], B[j*4]; m.buis('zoom', bot, [a.lerp(b, t) for t in (van, .6, .98)], [.03, r, r*.9], 6)
def golf(m, naam):
    """Brekende golf: donker aan de binnenkant, helder naar buiten, met een schuimkop op de bolle kant."""
    g, P = GOLVEN[naam], PAD[naam]; N, n = len(P), 14; as_ = as_van(g[1]); R = dikte(N, g[5]*.92, g[5]*.95, .38, .06); bot = schakels(BOT, naam) or [naam+'1']; vs, fs, ms, ex, buiten = [], [], [], [], []; vlak = False
    for k, p in enumerate(P):
        t = (P[min(N-1, k+1)]-P[max(0, k-1)]).normalized(); u = t.cross(as_); q = k/(N-1); buiten.append(u)
        for i in range(n): c, s = c_(i/n*math.tau), s_(i/n*math.tau); vs.append(p+u*c*R[k]+as_*s*R[k]*(.5+.1*(c > 0))); ex.append(-.62+.75*q+.3*c+.22*s_(5*math.atan2(s, c)+3*q))
    for k in range(N-1):
        for i in range(n): c = c_((i+.5)/n*math.tau); q = k/(N-1); fs.append([k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i]); ms.append('schuim' if q > (.8 if vlak else .4) and c > .95-1.0*(q-.4) else 'golf')
    fs += [list(range(n))[::-1], [(N-1)*n+i for i in range(n)]]; ms += ['golf', 'schuim']; m.erbij(vs, fs, ms, bot, ex)
    if not vlak:
        for j, k in enumerate((10, 12, 14, 16, 18, 20)): r = g[5]*(.26, .34, .38, .37, .33, .27)[j]; C = P[k]+buiten[k]*R[k]*.8; m.bol('schuim', bot, C, (r, r, r*.9), n=10, extra=lambda v, C=C, r=r: .02+.16*(v.z-C.z)/r)
def koraaltak(m, bot, lijnen, r=.095):
    for l in lijnen: P = glad(l, 6); m.buis('koraal', bot, P, [r, r, r*.95, r*.9, r*.85, r*.8], 8, extra=.04); m.bol('koraal', bot, P[-1], r*1.12, n=8, extra=.14)
def snoer(m, bot, punten, n, r=.105):
    for p in glad(punten, n): m.bol('kraal', bot, p, r, n=10, extra=.08)

def bouw(m):
    def romp(p):                                          # witte bef die in een punt op de buik eindigt
        x = abs(p.x); j = .04*ruis(p, 2)
        if p.y < -1.5-.35*max(0, min(1, (p.z-2)/.6)) and x < K((p.z-.55)/2.4, (0, .02), (.45, .5), (.7, .5), (1, .42))+j: return 'wit'
        return 'streep' if x > .5 and bij_streep(p) else 'vel'
    def kop(p):
        x = abs(p.x)
        if p.z < 3.6+.1*x-1.4*max(0, .13-x) and p.y < -1.95-.2*max(0, p.z-3.2): return 'wit'
        return 'streep' if .3 < x and 3.74 < p.z < 3.86+.1*x and p.y > -2.3 else 'vel'
    toon = lambda p: .06*ruis(p, 2)-.12*max(0, 1-p.z)
    m.lijf([((0, -1.98, 2.8), (.5, .5, .5)), ((0, -2.0, 2.4), (.6, .56, .55)), ((0, -1.8, 1.85), (.92, .8, .78)), ((0, -1.5, 1.4), (1.05, .95, .85)), ((0, -.7, 1.15), (1.35, 1.1, .95)), ((0, .15, .98), (1.6, 1.2, .9)), ((0, 1.0, .66), (1.05, .95, .56)), ((0, 1.6, .45), (.6, .6, .36)), ((.82, -1.6, 1.5), (.45, .5, .7)), ((-.82, -1.6, 1.5), (.45, .5, .7))], romp, ['romp', 'borst', 'heup', 'staart'], toon, voxel=.07)
    hals = [(q, 2.22-.1*(1-(q/.6)**2)) for q in (-.6, -.3, 0, .3, .6)]; m.buis('koraal', 'borst', [m.voor(x, z, .03) for x, z in hals], [.07]*5, 8)      # twee parelkettingen
    for i in range(9): q = (i-4)/4; m.bol('kraal', 'ketting' if abs(q) < .8 else 'borst', m.voor(q*.74, 2.16-.44*(1-q*q), .04), .125+.045*(i == 4), n=10, extra=.08)
    # onderlaag van de manen, met een lichte stroom over de rug
    stroom = lambda p: abs(p.x-.24*s_(3.1*p.z+.6))
    m.lijf([((0, -1.25, 3.65), (.5, .4, .5)), ((0, -1.35, 3.25), (.66, .5, .66)), ((0, -.85, 2.7), (.86, .8, .82)), ((0, 0, 2.1), (.78, .95, .62)), ((0, .8, 1.6), (.52, .8, .44)), ((0, 1.4, 1.15), (.3, .5, .32))], lambda p: 'schuim' if p.y > -.9 and stroom(p) < .16 else 'golf', ['manen'], lambda p: -.3+.24*s_(7*(p.z+.45*p.y)+3*abs(p.x))+(.55 if p.y > -1 and stroom(p) < .4 else 0), voxel=.08)
    for n in GOLVEN: golf(m, n)
    m.lijf([((0, -1.95, 3.45), (.55, .56, .54)), ((0, -1.8, 3.2), (.5, .5, .5)), ((0, -2.4, 3.3), (.34, .4, .25))], kop, 'kop', toon, voxel=.05, glad=8)
    ogen(m, .32, 3.54, .19, .13, .5, scheef=10); m.ankers['snuit'] = m.voor(0, 3.44); m.bol('neus', 'kop', m.voor(0, 3.41), (.13, .09, .08), n=12); m.buis('neus', 'kop', [m.voor(q, 3.23-.05*s_(abs(q)/.24*math.pi), .01) for q in (-.24, -.16, -.08, 0, .08, .16, .24)], [.03]*7, 6)
    m.bol('parel', 'kop', (0, -2.27, 3.93), .2, n=16, extra=.05); koraaltak(m, 'kroon', [[(0, -2.1, 3.9), (.02, -2.0, 4.2), (0, -1.85, 4.45)]])
    for b, p, q in DRADEN: m.buis('snor', b, [p, V(p).lerp(V(q), .5)+V((0, 0, .04)), q], [.025, .02, .012], 5)
    for x, z in kant:
        q = lambda *P, x=x: [[zij(x, p) for p in l] for l in P]
        koraaltak(m, 'kroon', q([(.12, -2.15, 3.88), (.35, -1.75, 4.2), (.55, -1.2, 4.6), (.62, -.85, 4.85)], [(.38, -1.7, 4.24), (.36, -1.7, 4.55), (.42, -1.55, 4.8)], [(.48, -1.4, 4.44), (.85, -1.1, 4.5), (1.0, -.8, 4.62)], [(.2, -2.0, 3.98), (.55, -1.7, 4.02), (.9, -1.3, 4.18)]))
        koraaltak(m, 'takken'+z, q([(.68, -1.85, 1.95), (.95, -1.55, 2.2), (1.12, -1.2, 2.5), (1.2, -.95, 2.8)], [(.95, -1.55, 2.2), (.95, -1.6, 2.5), (1.02, -1.55, 2.75)], [(1.0, -1.45, 2.26), (1.35, -1.1, 2.3), (1.5, -.75, 2.45)], [(.8, -1.75, 2.05), (1.2, -1.5, 2.0), (1.45, -1.25, 2.05)]))
        snoer(m, 'snoer'+z, q([(1.08, -1.45, 1.95), (1.36, -1.0, 1.55), (1.5, -.5, 1.5), (1.32, 0, 1.75)])[0], 8, .1)
        # lange kopvin langs de hals
        P = [zij(x, p) for p in ((.4, -1.95, 3.72), (.62, -1.65, 3.55), (.74, -1.4, 3.15), (.86, -1.05, 2.65))]; b = ['kopvin1'+z, 'kopvin2'+z]; op = (x*.75, -.65, 0); lok(m, 'zoom', b, P, .24, .22, .45, .5, op, 14, 12, .1); lok(m, 'vin', b, P, .16, .6, .45, .5, op, 14, 12, [-.3+.4*i/13 for i in range(14)])
        # voorvin met parel
        W, R = [zij(x, p) for p in ((.55, -1.98, 1.25), (.92, -1.9, 1.5), (1.14, -1.4, 1.25))], [zij(x, p) for p in ((.26, -2.8, .1), (.85, -2.72, .05), (1.5, -2.15, .05), (1.8, -1.1, .1))]; b = ['vin'+z, 'vintip'+z]
        vlies(m, 'vin', b, W, R, 4, .1, .08, 'zoom', 11, 0, -.4); ribben(m, b, W, R, 4, .085); m.bol('parel', 'vin'+z, zij(x, (.98, -2.0, 1.12)), (.17, .15, .22), n=14, extra=.08)
        # platte staartvin op de grond
        W, R = [zij(x, p) for p in ((.6, .75, .6), (.4, 1.35, .55), (.05, 1.6, .5))], [zij(x, p) for p in ((2.45, .75, .12), (2.8, 1.6, .06), (1.95, 2.7, .05), (.05, 3.05, .06))]
        vlies(m, 'vin', 'waaier'+z, W, R, 5, .1, .1, 'zoom', 11, 0, -.42); ribben(m, 'waaier'+z, W, R, 5, .09)

ANIM = STANDAARD | dict(rust=dict(n=16, fps=6, richtingen=8))
def rol(h, k, n, graden=7, slagen=1, groot=0, op=0, na=1.1):
    """Laat de manen rollen: elke golf rijst en slaat om, van voor naar achter. groot: hoeveel hij zwelt; op: vaste extra omslag (+ = naar buiten en omlaag)."""
    f = slagen*k/n*math.tau
    for naam, g in GOLVEN.items():
        a = as_van(g[1]); S = schakels_van(naam); t = f-1.25*g[7]
        for i, b in enumerate(S): q = graden*(.35 if naam == 'golft' else 1)*(1+.8*i)*s_(t-na*i)+op*(1+.5*i); h.bij(b, x=q*a.x, y=q*a.y)
        q = 1+groot+.035*graden/7*s_(t+.8); h.maat(S[0], q, q, q); q = 1+.06*graden/7*s_(t-.6); h.maat(S[1], q, q, q)
def schakels_van(n): return [n[:-2]+i+n[-2:] for i in '12'] if n[-2] == '.' else [n+i for i in '12']
def houding(h, naam, k, n):
    L.beweeg(h, naam, k, n); f = k/n*math.tau; t = k/max(1, n-1); p = h.paar
    if naam == 'rust': h.draai('heup', z=2*s_(f)); h.draai('staart', z=3*s_(f-.8)); h.draai('staarteind'); rol(h, k, n, 7); p('takken', y=2*s_(2*f-1)); h.bij('ketting', x=3*s_(2*f-1)); p('snoer', y=4*s_(2*f-1.5)); p('waaier', y=-3*max(0, s_(f-2)))
    elif naam == 'loop':                                  # de platte staart golft alleen omhoog, zodat hij het lijf niet optilt
        h.draai('heup', x=1-s_(f-1.7)); h.draai('staart', x=1.5-1.5*s_(f-2.3)); h.draai('staarteind'); rol(h, k, n, 10); p('takken', x=4*s_(f-1.5)); h.bij('ketting', x=8*s_(f-1.6)); p('snoer', x=8*s_(f-2)); p('waaier', x=3-3*s_(f-2.8))
    elif naam == 'aanval':                                # oprichten met de golven achterover, dan slaat alles naar voren
        d = h.draai; d('romp', x=K(t, (0, 0), (.3, -16), (.42, -18), (.6, 10), (.75, 6), (1, 0))); d('borst', x=K(t, (0, 0), (.3, -12), (.42, -10), (.6, 20), (.75, 12), (1, 0))); d('kop', x=K(t, (0, 0), (.3, 14), (.58, -12), (.8, -4), (1, 0))); d('heup', x=K(t, (0, 0), (.36, 4), (.62, -3), (.85, 0))); d('staart', x=K(t, (0, 0), (.36, 6), (.62, -6), (.85, 0))); d('staarteind', x=0)
        h.schuif('wortel', y=K(t, (0, 0), (.3, .35), (.6, -.8), (.75, -.65), (1, 0))); h.zweef = .25*K(t, (.36, 0), (.48, 1), (.6, 0)); d('manen', x=K(t, (0, 0), (.3, -14), (.42, -10), (.62, 26), (.76, 16), (1, 0)))
        rol(h, k, n, 2, 1, K(t, (0, 0), (.34, .1), (.6, .06), (1, 0)), K(t, (0, 0), (.34, -13), (.62, 17), (.78, 11), (1, 0))); d('golft1', x=K(t, (0, 0), (.3, -22), (.6, 12), (.8, 4), (1, 0)))
        zw = K(t, (0, 0), (.32, 14), (.42, 10), (.6, -46), (.76, -34), (1, 0))      # de zijgolven slaan als twee armen naar voren
        for g, q in (('golfa', .2), ('golfb', .5), ('golfc', 1), ('golfd', .8), ('golfe', .7), ('golfg', .5)): [h.bij(g+'1'+e, z=x*zw*q) for x, e in kant]
    elif naam == 'geraakt': rol(h, k, n, 2, 1, 0, K(t, (0, 8), (.2, 14), (.5, -10), (.75, 4), (1, 0))); h.bij('manen', x=K(t, (0, 8), (.2, 12), (.55, -7), (1, 0)))
    elif naam == 'winst':                                 # trots: vinnen wijd, manen zwellen op en rollen
        q = (1-c_(f))/2; h.nul(); d = h.draai; d('romp', x=-9*q); d('borst', x=-6*q, y=2*s_(2*f)); d('kop', x=-4*q, y=5*s_(2*f)); d('heup', x=9*q); a = s_(2*f-.6); p('vin', y=-30*q-7*a*q, z=-10*q); p('vintip', y=-12*q+10*a*q); p('waaier', y=-9*q+4*a*q); h.maat('borst', 1+.05*q, 1+.05*q, 1+.03*q); rol(h, k, n, 9, 1, .16*q, 4*q); p('takken', y=4*a); h.bij('ketting', x=6*a); h.ogen = 'blij'; h.snuit = 'groot' if q > .3 else 'open'
    elif naam == 'slaap':                                 # kop op de voorvinnen, manen als een kalme zee
        a = (1-c_(f))/2; h.nul(); d = h.draai; d('romp', x=16); d('borst', x=50-a, z=-10); d('kop', x=-60, y=5, z=-14); h.schuif('kop', y=-.25, z=-.6+.02*a); d('manen', x=-76, z=6); d('heup', x=-16, z=10); d('staart', z=12); p('vin', x=-62, z=-14); p('takken', x=-20); d('ketting', x=-30); h.maat('romp', 1+.02*a, 1, 1+.03*a); h.maat('heup', 1+.02*a, 1, .92+.03*a); h.ogen = 'dicht'; h.snuit = 'dicht'; rol(h, k, n, 4, 1, -.06, 13)
