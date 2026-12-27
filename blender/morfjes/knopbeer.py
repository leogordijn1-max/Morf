"""Mospantser (knopbeer), naar blender/creatures/knopbeer/mospantser_ontwerp.png: een rustige schildpad met een stenen schild vol mos en een jong boompje erop.
Ook de eindbaas 'De Oude Mospantser': gezicht en schild zijn daarom grof en duidelijk. Vier tellen per pas; het boompje deint na en in slaap schuift alles onder het schild."""
from anatomie import *
from werkplaats import ruis
ID, NAAM = 'knopbeer', 'Mospantser'
FRAME = (136, 136); PXU = 18; VOET = 22; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 4.9, 4.7
KLEUR = dict(huid='0d081e 31442e 3c612d 5a8a26 84a616', schub='0d081e 3c612d 4a7929 7a9f1e a7c606', kop='0d081e 3c612d 56802a 84a62e a8b63a', wit='31163b a8794f c9a474 f0d3a4 fbe6c4', voeg='31163b 7d5a45 a07450 b88758 c9a474', steenl='1e0a2d 6c6163 9f8887 b9a19f d6c9ce', steen='1e0a2d 433946 5f5055 897678 b9a19f', steenb='1e0a2d 3b323f 5a4b4d 7f6d70 a8928f', diep='0d081e 1e1428 26282f 31442e 3c612d',
             mos='1c3324 3c7029 669119 a0c40c d6e81c', loof='0d2a24 2f7a24 669f1a a0c810 d6ea24', onder='0d2a24 14532f 1f6b30 3c8a2a 669119', nerf='0d2a24 2f6b22 4a8a1e 7fae14 a7c606', hout='1e0a2d 5a2e24 8a4a2c b06a3a d08e55', teken='1c3324 3c612d 3c612d 4a7929 4a7929', neus='0d081e 0d081e 26201f 4a3530 5a4b4d') | oogkleuren('0d081e', '669119')
TOON = (.42, .72, .97); HUID = 'kop'; LIJN = DRAADKLEUR = '0d081e'; PLOOI = .28; ZACHT = ('wit', 'voeg'); DRAAD = (); DRADEN = []; NAAD = [('steen', ('steenb', 'diep')), ('mos', ('steen', 'steenb')), ('kop', ('huid',))]; GEWICHT = dict(neus=2, teken=1.15, voeg=1.25, nerf=1.2, hout=1.3)
globals().update(oogset('rond', '0d081e', 'ffffff', '0d081e', '4a7929', 'a7c606'))
SNUIT = dict(delen=('neus',), onder='wit', breed=11, kleur=dict(H='8f6e51', N='2a1420', R='a83a48', P='ee6f78'))
SNUITPATROON = dict(open=['....N.N....', '...........', '...NNNNN...', '.NN.....NN.', 'N.........N'], groot=['....N.N....', '...NNNNN...', '.NNRRRRRNN.', 'NRRRRRRRRRN', '.NPPPPPPPN.', '..NNNNNNN..'], dicht=['....N.N....', '...........', '..NNNNNNN..', '.N.......N.'])
TH = .22                                                  # het boompje steekt met een vrije stam boven het mos uit
SY = .4                                                   # het boompje staat midden op het schild
# bladeren: richting in graden, begin (straal, hoogte), knik, punt, breedte. Rondom verdeeld, zodat het boompje van elke kant breed is
BLAD = [(22, (.38, 3.5), (.95, 3.86), (1.5, 3.38), .37), (112, (.38, 3.5), (.95, 3.84), (1.5, 3.36), .37), (202, (.38, 3.5), (.95, 3.86), (1.5, 3.38), .37), (292, (.38, 3.5), (.95, 3.8), (1.45, 3.34), .37),
        (65, (.08, 3.95), (.6, 4.4), (1.12, 4.3), .34), (185, (.08, 3.95), (.6, 4.4), (1.15, 4.3), .34), (330, (.08, 3.95), (.6, 4.4), (1.12, 4.28), .34), (40, (.0, 4.0), (.2, 4.5), (.62, 4.92), .3)]
def rond(a, r, z): return V((r*c_(math.radians(a)), SY+r*s_(math.radians(a)), z+(TH if z > 3.2 else 0)))
extra = keten('stam', [(0, SY-.05, 2.7), (0, SY, 3.3+TH*.5), (0, SY, 3.95+TH)], 'lijf') | {'staart1': ((0, 1.75, 1.05), (0, 2.1, 1.0), 'heup'), 'staart2': ((0, 2.1, 1.0), (0, 2.45, .85), 'staart1')}
for i, (a, b, k, e, w) in enumerate(BLAD): extra |= keten(f'loof{"ABCDEFGH"[i]}', [rond(a, *b), rond(a, *k), rond(a, *e)], 'stam2' if i > 3 else 'stam1')
L = Viervoeter(borst=(-.35, 1.25), heup=(1.25, 1.2), nek=(-.55, 1.35), kop=(-1.35, 2.2), kruin=(-1.6, 2.95), voor=[(.86, -.35, 1.35), (.9, -.22, .78), (.88, -.45, .24), (.88, -.95, .15)], achter=[(1.1, 1.45, 1.25), (1.2, 1.3, .75), (1.2, 1.55, .24), (1.2, 1.05, .15)], buik=.55, gang='stap', zwaar=.75, stap=.7, aanval='stamp', winst='brul', kin=.62, extra=extra)
def platter(L, kx, ky, kz):
    """Maakt een skelet iets lager en breder: de spritecamera kijkt 17 graden van boven en telt de diepte bij de hoogte op. Doe daarna hetzelfde met de vorm (platter_vorm)."""
    f = lambda p: V((p[0]*kx, p[1]*ky, p[2]*kz)); g = lambda p: (p[0]*ky, p[1]*kz)
    L.BOT = {n: (tuple(f(a)), tuple(f(b)), o) for n, (a, b, o) in L.BOT.items()}; L.voor, L.achter = [f(p) for p in L.voor], [f(p) for p in L.achter]; L.half *= ky
    for q in ('borst', 'heup', 'nek', 'kop', 'kruin'): setattr(L, q, g(getattr(L, q)))
    for q in ('buik', 'kin', 'L', 'til'): setattr(L, q, getattr(L, q)*kz)
    L.stap *= ky; return kx, ky, kz
def platter_vorm(m, k): m.v = [V((p[0]*k[0], p[1]*k[1], p[2]*k[2])) for p in m.v]; m.ankers = {n: V((p[0]*k[0], p[1]*k[1], p[2]*k[2])) for n, p in m.ankers.items()}
PLAT = platter(L, 1.05, 1.03, .92); BOT, VOETEN = L.BOT, L.VOETEN; TAKKEN = [f'loof{q}' for q in 'ABCDEFGH']; NAVEER = veren(BOT, 'stam', 3.2, .4, 9, 1) | veren(BOT, 'staart', 3, .4, 18, 1)
for q in TAKKEN: NAVEER |= veren(BOT, q, 2.7, .3, 12, 1)
DRAAIMEE = {'kop': (0, 0, 0, 0, (0, 0, 1, (0, 0, -.4)), 0, 0, 0)}   # van achteren piepen de ogen anders boven het mos uit

def dakblad(m, mat, onder, nerf, bot, pad, breed, op=(0, 0, 1), helling=.55, dik=.05, n=13):
    """Groot blad met een nok op de nerf en aflopende helften: van alle kanten te zien, met een donkere onderkant."""
    P = glad(pad, n); R = [breed*(.2 if i == 0 else .03 if i == n-1 else s_((i/(n-1))**.85*math.pi)**.6) for i in range(n)]; C = (-1, -.75, -.4, -.12, .12, .4, .75, 1); vs, ex, f, M = [], [], [], []; q = len(C)
    for kant_ in (1, -1):
        for i, p in enumerate(P):
            t = (P[min(n-1, i+1)]-P[max(0, i-1)]).normalized(); w = V(op); w = (w-t*w.dot(t)).normalized(); u = w.cross(t)
            for c in C: vs.append(p+u*c*R[i]-w*(abs(c)*R[i]*helling-kant_*dik*(1-.6*abs(c)))); ex.append((-.12+.05*abs(c)+.1*i/n) if kant_ > 0 else -.1)
    g = lambda k, i, j: k*n*q+i*q+j
    for k in (0, 1):
        for i in range(n-1):
            for j in range(q-1): f.append([g(k, i, j), g(k, i, j+1), g(k, i+1, j+1), g(k, i+1, j)]); M.append(onder if k else nerf if j == 3 else mat)
    for i in range(n-1):
        for j in (0, q-1): f.append([g(0, i, j), g(0, i+1, j), g(1, i+1, j), g(1, i, j)]); M.append(mat)
    for i in (0, n-1):
        for j in range(q-1): f.append([g(0, i, j), g(1, i, j), g(1, i, j+1), g(0, i, j+1)]); M.append(mat)
    m.erbij(vs, f, M, bot, ex)
def kussen(m, mat, bot, p, r, uit, zaad=0, druip=5, plat=.72, hoog=.36):
    """Moskussen: bolle lichte bovenkant met donkere druipers langs de onderrand. uit: richting naar buiten."""
    import random; R = random.Random(zaad); p = V(p); u = V((uit[0], uit[1], 0)).normalized(); w = V((-u.y, u.x, 0)); licht = lambda v: max(-.42, min(.06, hoog*((v.z-p.z)/r-.25)))
    m.bol(mat, bot, p, (r, r, r*plat), n=16, extra=licht)
    for i in range(druip):
        q = (i-(druip-1)/2)/max(1, druip-1)*2; z = r*(.27+.08*R.random()); a = p+w*q*r*.85+u*r*(.72-.35*q*q)-V((0, 0, r*.12)); b = a+(u*.22+w*q*.12-V((0, 0, .5+.35*R.random())))*r; m.buis(mat, bot, [a, a.lerp(b, .5)+u*z*.3, b, b-V((0, 0, z*.6))], [z*.8, z, z*.75, .03], 8, op=u, extra=licht)

def bouw(m):
    A, B = V((0, -.55, 1.2)), V((0, -1.45, 2.25)); as_ = (B-A).normalized(); vooruit = V((0, -as_.z, as_.y))
    def romp(p):
        s = (p-A).dot(as_); q = (p-A).dot(vooruit)
        if p.y < -.3 and q > -.02-.1*(p.z < 1.1) and abs(p.x) < .47: return 'voeg' if (s*2.7+.1-abs(p.x)*.35) % 1 < .2 and s < 1.25 else 'wit'
        if p.z < 1.12 and p.y > -.6: return 'voeg' if abs(p.z-.86) < .035 or (p.y*2.1) % 1 < .13 else 'wit'
        return 'schub' if ruis(p, 4.5) > .12 else 'huid'
    m.lijf([((0, .5, 1.1), (1.2, 1.5, .56)), ((0, -.5, 1.05), (.62, .5, .5)), ((0, -.65, 1.35), (.52, .46, .46)), ((0, -.95, 1.68), (.46, .42, .42)), ((0, -1.22, 2.0), (.42, .38, .4)), ((0, -1.42, 2.25), (.4, .38, .36))], romp, ['heup', 'borst', 'nek'], voxel=.065, glad=8)
    # schild: donkere kern, een krans van overlappende steenplaten, daarop mos
    m.bol('diep', 'lijf', (0, .5, 1.72), (1.5, 1.4, .6), n=28); N = 14
    for i in range(N):
        a = math.pi/2+i*math.tau/N; ca, sa = c_(a), s_(a); z = 1.28+.64*max(0, -sa)**2+(-.12 if i == 0 else 0); dy = 1 if sa > 0 else .86; uit = 1.05 if i == 0 else 1+.025*(i % 2); r = lambda q, h: V((ca*(1.05+.72*q)*uit, .47+sa*(1.05+.72*q)*uit*dy, z+h)); b = .41
        if i == N//2: continue                            # hier komt de nek eruit
        st = 'steenb' if i % 2 else 'steen'; m.buis([st]*24+['steenl']*8+[st]*10, 'lijf', [r(0, .82), r(.42, .64), r(.84, .26), r(.9, .17), r(.96, .04), r(.98, -.1)], [(b*.8, .16), (b*.95, .19), (b, .2), (b*1.02, .2), (b*.96, .17), (b*.8, .1)], 8, op=(ca, sa, 1.2), extra=[-.2, -.02, .02, .12, .05, -.1])
    C = V((0, .42, 1.8)); m.bol('mos', 'lijf', C, (1.24, 1.16, 1.02), n=28, extra=-.2)
    for rij, (hoek, aantal, r) in enumerate(((70, 11, .35), (48, 8, .38), (25, 5, .4))):
        for i in range(aantal):
            a = (i+.5*(rij % 2))/aantal*math.tau+.3
            if rij == 0 and s_(a) < -.8: continue         # achter de nek blijft het steen vrij
            t = math.radians(hoek+(6 if i % 2 else -4)); kussen(m, 'mos', 'lijf', C+V((1.4*s_(t)*c_(a), 1.3*s_(t)*s_(a), 1.05*c_(t))), r*(1.08 if i % 2 else .95), (c_(a), s_(a)), i+20*rij)
    # boompje
    m.buis('hout', ['stam1', 'stam2'], glad([(-.12, SY-.1, 2.55), (-.03, SY-.03, 2.95), (.1, SY, 3.3+TH*.5), (-.02, SY, 3.65+TH), (.02, SY, 4.05+TH)], 12), [.36, .29, .24, .21, .195, .185, .175, .165, .15, .14, .12, .1], 12, extra=.05)
    for a in (200, 320, 80): m.buis('hout', 'lijf', [rond(a, .05, 3.0), rond(a, .25, 2.86), rond(a, .48, 2.7)], [.12, .11, .07], 8)
    for i, (a, b, k, e, w) in enumerate(BLAD):
        n = TAKKEN[i]; o = 'stam2' if i > 3 else 'stam1'; pb = rond(a, *b); m.buis('hout', o, glad([(0, SY, b[1]-.25+TH), rond(a, b[0]*.6, b[1]-.12), pb+V((0, 0, .06))], 6), [.1, .09, .085, .08, .07, .06], 8, extra=.05)
        dakblad(m, 'loof', 'onder', 'nerf', [n+'1', n+'2'], [pb, rond(a, *k), rond(a, *e)], w, op=(0, 0, 1) if i < 7 else (-.5, -.75, .5), helling=.55 if i < 7 else .3)
        if i < 4: dakblad(m, 'onder', 'onder', 'onder', n+'1', [pb, rond(a+26, .75, 3.5), rond(a+30, 1.05, 3.28)], .16, helling=.7)
    # kop: rond en geschubd, met een brede crème snuit
    def hoofd(p): return 'wit' if p.z < 2.56-.22*abs(p.x)+.12*min(0, p.y+1.75)*-1 and p.y < -1.42 else 'schub' if p.y > -1.75 and ruis(p, 5) > .2 else 'kop'
    m.lijf([((0, -1.62, 2.56), (.55, .54, .44)), ((0, -1.92, 2.36), (.46, .4, .29)), ((0, -1.45, 2.3), (.42, .4, .34))], hoofd, 'kop', lambda p: .05, voxel=.05, glad=8)
    ogen(m, .34, 2.66, .19, .2, draai=.62, uit=-.02); m.ankers['snuit'] = m.voor(0, 2.45)
    for x in (-.09, .09): m.bol('neus', 'kop', m.voor(x, 2.46), (.035, .04, .04), n=8)
    for x in (1, -1): m.buis('neus', 'kop', [m.voor(x*q, 2.3-.12*q*q-.05*(q > .3), .0) for q in (0, .12, .24, .36)]+[V((x*.45, -1.8, 2.26)), V((x*.47, -1.62, 2.24))], [.03]*6, 6)
    lok(m, 'schub', ['staart1', 'staart2'], [(0, 1.65, 1.12), (0, 1.95, 1.08), (0, 2.25, .92), (0, 2.6, .66)], .3, .8, .25, .9)
    for x, z in kant:
        for b, G, r, vm, zd in ((('boven', 'onder', 'voorpoot'), L.voor, .47, (.86, -.5), 40), (('dij', 'scheen', 'achterpoot'), L.achter, .47, (1.2, 1.5), 60)):
            b = [q+z for q in b]; c = V((x*vm[0], vm[1]+.08, 0))
            def vel(p, c=c): rij, a = p.z/.27, math.atan2(p.y-c.y, p.x-c.x)/math.tau*9; g = abs((a+.5*(int(rij) % 2)) % 1-.5)*2; return 'huid' if rij % 1 < .2+.3*g*g or g > .86 else 'schub'
            m.buis(vel, b, glad([c+V((0, .1, 1.35)), c+V((x*.03, .04, .75)), c+V((0, 0, .1))], 26), [.42+.06*i/25 for i in range(26)], 36, op=(0, 1, 0)); voet(m, vel, b[2], (c.x, c.y-.06), (.47, .5, .2), 3, 'wit', .37)
            v = vm[1] < 0; H = c+V((0, 0, 1.5 if v else 1.18))
            for i, h in enumerate((-95, -45, 5, 55, 110)): u = V((x*c_(math.radians(h)), s_(math.radians(h)), 0)); kussen(m, 'mos', b[0], H+u*.34, .24, u, zd+i, 3)
            m.bol('mos', b[0], H+V((0, 0, .04)), (.42, .42, .26), n=14, extra=.1)
            for h, zz, s in ((74, .5, .16), (52, .32, .12)) if v else ((-20, .62, .17), (-52, .5, .13)): h = math.radians(h); u = V((x*s_(h), -c_(h), 0)) if v else V((x*c_(h), s_(h), 0)); m.bol('steen', b[1], c+u*.45+V((0, 0, zz)), (s, s, s*1.1), n=8, extra=.12)
        # crème schijf met een ring op de voorknie, iets naar buiten gedraaid zodat hij ook van opzij te zien is
        h = x*.5; u = V((s_(h), -c_(h), 0)); q = V((x*.86, -.42, .9))+u*.45; D = Matrix.Rotation(h, 3, 'Z')
        def schijf(p, q=q, u=u): d = p-q; r = (d-u*d.dot(u)).length; return 'teken' if .13 < r < .215 or r < .045 else 'wit'
        m.bol(schijf, 'boven'+z, q, (.35, .13, .35), D, 56, .1)
    platter_vorm(m, PLAT)
def zwaarstap(L, h, k, n, pas, zak, duty=.54):
    """Lange zware pas in vier tellen: het lijf zakt zodat de poten ver kunnen reiken en leunt over de staande kant. Aanroepen na alle andere bewegingen van lijf, borst en heup, dan staan de voeten vast."""
    f = k/n*math.tau; u = k/n; til = L.L*.2
    def stap(q): q %= 1; return V((0, pas*(q/duty-.5), 0)) if q < duty else V((0, pas*(.5-(r := (q-duty)/(1-duty))*r*(3-2*r)), til*s_(r*math.pi)))
    h.schuif('lijf', x=.08*L.L*s_(f), z=-zak+.03*L.L*c_(2*f)); h.draai('lijf', y=4.5*s_(f), x=1.6*s_(2*f), z=2.5*c_(f)); h.zweef = 0
    F = [stap(u+q) for q in (.75, .25, 0, .5)]; p = [14*min(1, max(0, q.z)/til)**1.5 for q in F]; L.poten(h, F[:2], F[2:], p[:2], p[2:])
ANIM = dict(STANDAARD, loop=dict(n=12, fps=11, richtingen=8), aanval=dict(n=11, fps=14, eenmalig=True), winst=dict(n=12, fps=9))
def houding(h, naam, k, n):
    L.beweeg(h, naam, k, n); f = k/n*math.tau; t = k/max(1, n-1); kr = dict(rust=1, loop=1.3, winst=1.6, slaap=.7).get(naam, 0)
    for i, q in enumerate(TAKKEN):                        # elk blad wuift in zijn eigen maat op en neer
        a = math.radians(BLAD[i][0]); w = kr*(4*s_((1 if i % 2 else 2)*f+i*1.3)); w2 = kr*7*s_((1 if i % 2 else 2)*f+i*1.3-.9); [h.bij(q+j, x=-g*s_(a), y=g*c_(a)) for j, g in (('1', w), ('2', w2))]
    if naam == 'rust': h.bij('stam1', y=1.5*s_(f), x=1.2*s_(2*f)); h.bij('staart1', z=9*s_(2*f)); a = (1-c_(2*f))/2; h.schuif('nek', z=.05*a, y=-.03*a)
    elif naam == 'loop': h.bij('stam1', y=-3.5*s_(f-.9), x=2*s_(2*f-.8)); h.bij('stam2', y=-3.5*s_(f-1.5), x=2*s_(2*f-1.4)); h.bij('staart1', z=14*s_(f)); h.bij('nek', x=3*s_(2*f+.3)); zwaarstap(L, h, k, n, 1.13, .02)
    elif naam == 'aanval':                                # het boompje zwiept mee in de klap
        g = K(t, (0, 0), (.4, -12), (.6, 8), (.7, 24), (.85, -6), (1, 0)); h.bij('stam1', x=g*.5); h.bij('stam2', x=g*.6)
        for i, q in enumerate(TAKKEN): a = math.radians(BLAD[i][0]); w = K(t, (.3, 0), (.6, -14), (.7, 26), (.85, -8), (1, 0)); h.bij(q+'1', x=-w*s_(a), y=w*c_(a))
    elif naam == 'geraakt': h.schuif('nek', y=K(t, (0, 0), (.3, .4), (.6, .3), (1, 0)), z=K(t, (0, 0), (.3, -.15), (1, 0))); h.bij('stam1', x=K(t, (0, -8), (.2, -16), (.45, 12), (.7, -5), (1, 0)))
    elif naam == 'winst': h.bij('stam1', y=5*s_(2*f)); h.bij('staart1', z=16*s_(2*f))
    elif naam == 'slaap':                                 # kop en poten onder het schild, de bladeren hangen
        h.schuif('nek', y=.78, z=-.1); L.poten(h, ((-.05, .3, 0),)*2, ((-.12, -.32, 0),)*2); h.bij('staart1', z=30); h.bij('stam1', y=3+s_(f))
        for i, q in enumerate(TAKKEN): a = math.radians(BLAD[i][0]); w = 16 if i < 7 else 6; h.bij(q+'1', x=-w*s_(a), y=w*c_(a)); h.bij(q+'2', x=-w*s_(a), y=w*c_(a))
