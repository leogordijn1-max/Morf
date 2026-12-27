"""Oerwoudreus (eikentoren), naar blender/creatures/eikentoren/oerwoudreus_ontwerp.png: een wandelende heuvel met een oude gedraaide boom.
Heel zwaar: elke stap geeft een naschok door schild en kroon, de vruchten slingeren traag na, en in slaap is hij gewoon een heuvel met een boom."""
from anatomie import *
from knopbeer import dakblad, kussen, platter, platter_vorm, zwaarstap
from werkplaats import ruis
ID, NAAM = 'eikentoren', 'Oerwoudreus'
FRAME = (160, 144); PXU = 19; VOET = 24; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 5.0, 5.4; LOS = 260
KLEUR = dict(huid='070513 284024 3a5a1e 5a8018 7a9c16', schub='070513 3a5a1e 5a8018 82a814 b1d004', kop='070513 34561f 57801b 84ab14 b1d004', veer='0b2023 34561f 5c8a18 96bc0c cee407', wit='221e24 96704f c3a588 eed5a8 fbe9c8', voeg='221e24 6e4f40 96704f af8a62 c3a588', steen='140b20 382931 5f5457 8a7a74 aa9a92', steenb='140b20 332530 524749 786a66 927f79', steenl='140b20 5f5457 927f79 b0a29a cfc4ba', groef='140b20 221e24 382931 41383d 5f5457', diep='070513 140b20 1a2320 284024 34561f',
             mos='0b2023 2c5a22 5c8a18 9cc20a d6e81c', kroon='0b2023 17492a 4b7d18 8fb50c cfe61c', onder='070513 0b2023 0d3a2e 145032 1f6b34', nerf='0b2023 2c5a22 4b701d 6e9113 91b309', hout='140b20 59352e 7c4a36 a86b42 d08947', vrucht='4a2414 b8700c e49b08 f8c41c fff08a', teken='0b2023 34561f 3f6a1e 4b701d 5c8a18', neus='140b20 140b20 2a1a1c 59352e 794935') | oogkleuren('070513', 'e49b08', 'fff3b0')
TOON = (.42, .73, 1.0); HUID = 'kop'; LIJN = DRAADKLEUR = '070513'; PLOOI = .28; ZACHT = ('wit', 'voeg'); DRAAD = (); DRADEN = []; NAAD = [('steen', ('steenb', 'diep')), ('mos', ('steen', 'steenb', 'steenl')), ('hout', ('steen', 'steenb', 'steenl', 'mos', 'diep'))]; GEWICHT = dict(neus=2, teken=1.2, voeg=1.2, groef=1.25, hout=1.4, vrucht=1.6)
globals().update(oogset('streng', '070513', 'fff3b0', '140b20', 'e49b08', 'ffd83a'))
SNUIT = dict(delen=('neus',), onder='wit', breed=9, kleur=dict(H='96704f', N='221e24', R='8a2c3a', P='d9606a')); SNUITPATROON = dict(open=['...N.N...', '.........', '..NNNNN..', 'NN..N..NN'], groot=['...N.N...', '..NNNNN..', 'NNRRNRRNN', '.NRRRRRN.', '.NPPPPPN.', '..NNNNN..'], dicht=['...N.N...', '.........', '.NNNNNNN.', 'N...N...N'])
rad = math.radians; CY = .45
def dop(a, t, uit=0):                                     # punt op het schild: richting a, helling t (0 = top, 90 = rand), in graden
    a, t = rad(a), rad(t); n = V((s_(t)*c_(a)/1.66, s_(t)*s_(a)/1.7, c_(t)/1.45)).normalized(); return V((1.66*s_(t)*c_(a), CY+1.74*s_(t)*s_(a), 1.4+1.45*c_(t)))+n*uit, n
# kroon: bladerwolken (midden, straal); de eerste zes hebben een eigen tak en bot, met een paar vruchten eronder
WOLK = [((1.82, -.5, 3.96), .56), ((-1.82, -.5, 4.0), .56), ((1.55, 1.5, 3.98), .55), ((-1.55, 1.5, 3.94), .55), ((.05, 2.12, 4.12), .52), ((-.15, -1.4, 4.42), .5)]
TOP = [((-.62, -.15, 4.66), .6), ((.68, .3, 4.68), .62), ((-.2, .95, 4.56), .56), ((-1.05, .4, 4.42), .48), ((1.15, .55, 4.4), .46), ((.35, -.75, 4.52), .46)]
VRUCHT = [(0, (1.55, -.75, 3.46)), (1, (-1.5, -.75, 3.5)), (2, (1.4, 1.45, 3.46)), (3, (-1.55, 1.6, 3.46)), (5, (-.42, -1.3, 3.98))]
DWAAL = [(-1.7, -1.2, 4.35), (1.75, -1.2, 4.5), (2.1, .3, 4.45), (-2.25, .2, 3.05), (1.95, -.9, 2.75), (-1.75, 1.7, 2.9), (.9, 2.2, 4.4)]
STAM = [(0, .2, 2.55), (-.24, .08, 3.0), (.1, .26, 3.42), (.5, .5, 3.85), (.3, .4, 4.42)]
extra = keten('kroon', [(0, .2, 2.8), (.2, .3, 3.5), (.45, .45, 4.3)], 'lijf') | keten('staart', [(0, 2.05, 1.2), (0, 2.45, .85), (0, 2.8, .35)], 'heup')
for i, (p, r) in enumerate(WOLK): extra |= {f'tak{i}': ((p[0]*.35, .3+(p[1]-.3)*.35, 3.75), p, 'kroon1')}
for i, (o, p) in enumerate(VRUCHT): extra |= {f'vrucht{i}': (tuple(V(p)+V((0, 0, .28))), tuple(V(p)-V((0, 0, .2))), f'tak{o}')}
for i, p in enumerate(DWAAL): extra |= {f'dwaal{i}': (p, tuple(V(p)+V((0, 0, .2))), 'lijf')}
L = Viervoeter(borst=(-.7, 1.25), heup=(1.6, 1.25), nek=(-1.0, 1.3), kop=(-2.05, 2.15), kruin=(-2.25, 2.85), voor=[(1.12, -.8, 1.45), (1.18, -.68, .82), (1.14, -.9, .26), (1.14, -1.45, .15)], achter=[(1.36, 1.8, 1.35), (1.44, 1.62, .8), (1.4, 1.86, .26), (1.4, 1.36, .15)], buik=.55, gang='stap', zwaar=.9, stap=.64, aanval='stamp', winst='brul', kin=.6, extra=extra)
PLAT = platter(L, 1.07, 1.05, .9); BOT, VOETEN = L.BOT, L.VOETEN; NAVEER = {'kroon1': (2.2, .4, 3.5), 'kroon2': (2.0, .38, 4.5)} | {f'tak{i}': (2.0+.12*i, 0.34, 5.5) for i in range(6)} | {f'vrucht{i}': (1.6+.1*i, .22, 18) for i in range(5)} | veren(BOT, 'staart', 2.4, .35, 18, 1)

def tegel(m, mat, bot, p, n, r, hoeken=6, dik=.16, draai=0, op=(0, 0, 1), extra=0):
    """Kantige steen of plaatje op de huid. mat: naam, of functie van (u, v, straal, hoek) in het vlak van de tegel."""
    p, n = V(p), V(n).normalized(); w = V(op); w = (w-n*w.dot(n)).normalized(); u = w.cross(n); A, R = (48, 12) if hoeken == 6 else (36, 8); vs, f, M = [], [], []; stap = math.tau/hoeken
    def punt(j, i): a = i/A*math.tau; q = (a+draai) % stap-stap/2; t = j/R; s = r*t*(c_(stap/2)/c_(q))**.75; return s*c_(a), s*s_(a), dik*(1-max(0, t-.62)**2*5.2)
    for j in range(1, R+1):
        for i in range(A): x, y, z = punt(j, i); vs.append(p+u*x+w*y+n*z)
    vs += [v-n*dik*1.6 for v in vs[-A:]]; top = len(vs); vs.append(p+n*dik)
    kies = lambda x, y: mat(x, y, math.hypot(x, y), math.atan2(y, x)) if callable(mat) else mat
    for j in range(R):
        for i in range(A): f.append([j*A+i, j*A+(i+1) % A, (j+1)*A+(i+1) % A, (j+1)*A+i]); x, y, _ = punt(j+1.5, i+.5); M.append(kies(x, y) if j < R-1 else kies(*punt(R, i)[:2]))
    for i in range(A): f.append([top, (i+1) % A, i]); x, y, _ = punt(.6, i+.5); M.append(kies(x, y))
    f.append([R*A+i for i in range(A)]); M.append(kies(r, 0)); m.erbij(vs, f, M, bot, extra)
def wolk(m, bot, p, r, zaad):
    """Bladerwolk: donkere hangende onderkant, lichte kussens erbovenop."""
    p = V(p); kussen(m, 'onder', bot, p-V((0, 0, r*.12)), r*.95, (1, 0), zaad, 0, .4, 0)
    for i in range(7 if zaad < 10 else 0): a = i/7*math.tau+zaad; u = V((c_(a), s_(a), 0)); q = p+u*r*.72-V((0, 0, .05)); dakblad(m, 'onder', 'onder', 'onder', bot, [q, q+u*r*.3-V((0, 0, .1)), q+u*r*.42-V((0, 0, .36))], .17, op=u+V((0, 0, .5)), n=5)
    for i in range(5): a = i/5*math.tau+zaad*.7; u = (c_(a), s_(a)); kussen(m, 'kroon', bot, p+V((u[0], u[1], 0))*r*.62+V((0, 0, .06)), r*.45, u, zaad*10+i, 4, .6, .6)
    kussen(m, 'kroon', bot, p+V((0, 0, .2)), r*.6, (.2, -1), zaad*10+8, 3, .5, .42)

def bouw(m):
    A, B = V((0, -.95, 1.15)), V((0, -2.2, 2.15)); as_ = (B-A).normalized(); vooruit = V((0, -as_.z, as_.y))
    def romp(p):
        s = (p-A).dot(as_); q = (p-A).dot(vooruit)
        if p.y < -.6 and q > -.14 and abs(p.x) < .6: return 'voeg' if (s*2.3+.1+abs(p.x)*.6) % 1 < .17 and s < 1.45 else 'wit'
        if p.z < 1.12 and p.y > -1.1: return 'voeg' if abs(p.z-.86) < .035 or (p.y*1.8) % 1 < .12 else 'wit'
        return 'schub' if ruis(p, 4) > 0 else 'huid'
    m.lijf([((0, .5, 1.12), (1.45, 1.9, .58)), ((0, -.85, 1.05), (.75, .62, .52)), ((0, -1.15, 1.32), (.65, .58, .54)), ((0, -1.46, 1.62), (.56, .54, .5)), ((0, -1.76, 1.92), (.48, .48, .44)), ((0, -1.98, 2.15), (.42, .42, .36))], romp, ['heup', 'borst', 'nek'], voxel=.08, glad=7)
    # schild: donkere heuvel, een brede rand van platen, stenen met een spiraal, mos en wortels
    m.bol('steenb', 'lijf', (0, CY, 1.4), (1.6, 1.68, 1.38), n=36, extra=-.12); N = 14
    for q in m.v[-36*19:]: q.z = max(q.z, 1.2)              # alleen de bovenste helft
    for i in range(N):
        a = math.pi/2+(i+.5)*math.tau/N; ca, sa = c_(a), s_(a); z = 1.3+.3*max(0, -sa)**3; dy = 1 if sa > 0 else .9; r = lambda q, h: V((ca*(1.38+.65*q), CY+sa*(1.42+.68*q)*dy, z+h)); b = .47; st = 'steenb' if i % 2 else 'steen'
        if sa < -.95: continue                            # ruimte voor de nek
        m.buis([st]*24+['steenl']*8+[st]*10, 'lijf', [r(0, .4), r(.45, .34), r(.84, .18), r(.91, .12), r(.97, .0), r(1, -.13)], [(b*.85, .16), (b*.97, .2), (b, .2), (b*1.02, .2), (b*.96, .17), (b*.8, .1)], 8, op=(ca, sa, 1.2), extra=[-.2, -.04, 0, .1, .04, -.12])
    def spiraal(x, y, s, a): return 'groef' if (s/.25-a/math.tau) % 1 < .38 and s < .43 else 'steenl' if s > .49 and y > .1 else 'steen'
    for a, t, r in ((228, 56, .55), (312, 56, .55), (0, 56, .56), (180, 56, .56), (47, 56, .54), (133, 56, .54), (90, 55, .62)): p, n = dop(a, t, .1); tegel(m, spiraal, 'lijf', p, n, r, 6, .17, .2)
    for a, t, r in ((270, 30, .38), (225, 34, .36), (315, 34, .36), (340, 38, .38), (200, 38, .38), (90, 30, .42), (40, 34, .4), (140, 34, .4), (0, 30, .36), (180, 30, .36), (336, 70, .3), (204, 70, .3), (24, 72, .3), (156, 72, .3), (290, 62, .3), (250, 62, .3)): p, n = dop(a, t, .04); kussen(m, 'mos', 'lijf', p, r, (n.x, n.y+1e-3), int(a+t), 4, .6)
    for a, t in ((336, 76), (204, 76), (24, 78), (156, 78), (68, 80), (112, 80)):   # bladtrossen hangen over de rand
        p, n = dop(a, t, .16); u = V((n.x, n.y, 0)).normalized()
        for q, l in ((-.16, .42), (.16, .42), (0, .62)): w = V((-u.y, u.x, 0))*q; dakblad(m, 'veer', 'huid', 'nerf', 'lijf', [p+w, p+w*1.5+u*.14-V((0, 0, l*.5)), p+w*1.4+u*.1-V((0, 0, l))], .14, op=u, helling=.3, n=7)
    for a, w, t1 in ((300, 14, 86), (238, -13, 86), (338, 14, 92), (202, -14, 92), (68, 13, 90), (112, -13, 90), (20, 12, 78), (160, -12, 78)):
        P = [dop(a+w*s_(j/6*math.tau*.9)*min(1, j/2), 6+(t1-6)*j/6, .13)[0] for j in range(7)]; P[0] = V((P[0].x*.6, .15+(P[0].y-CY)*.6, 2.8)); m.buis('hout', 'lijf', glad(P, 18), [.24-.15*(j/17)**.8 for j in range(18)], 10, extra=lambda p: .05+.12*s_(p.z*16))
    # boom: twee om elkaar gedraaide stammen, takken, wolken en vruchten
    S = glad(STAM, 20); nerf = lambda p: -.1+.2*s_((p.x-p.y)*9+p.z*7); m.buis('hout', ['kroon1', 'kroon2'], S, [.42*(1-j/19)**2.2+.25-.1*j/19 for j in range(20)], 16, extra=nerf)
    m.buis('hout', ['kroon1', 'kroon2'], [p+V((c_(j*.42+2.4), s_(j*.42+2.4), 0))*(.3-.008*j) for j, p in enumerate(S)], [.17-.004*j for j in range(20)], 10, extra=lambda p: nerf(p)+.06)
    for i, (p, r) in enumerate(WOLK):
        p = V(p); a = S[9 if i in (0, 2, 4) else 7]; b = a.lerp(p, .5)+V((.12 if i % 2 else -.12, .1, -.1)); m.buis('hout', ['kroon1', f'tak{i}'], glad([a, a.lerp(p, .22)+V((0, 0, .08)), b, p-V((0, 0, .12))], 12), [.2-.009*j for j in range(12)], 10, extra=-.02); wolk(m, f'tak{i}', p, r, i+1)
    for i, (p, r) in enumerate(TOP): wolk(m, 'kroon2', p, r, i+11); m.buis('hout', 'kroon2', [S[13], S[15].lerp(V(p), .5), V(p)], [.13, .1, .07], 8)
    for i, (o, p) in enumerate(VRUCHT):
        p = V(p); m.buis('hout', f'vrucht{i}', [p+V((0, 0, .4)), p+V((0, 0, .1))], [.045, .04], 6)
        for x, y in ((-.14, -.03), (.14, .03)): m.bol('vrucht', f'vrucht{i}', p+V((x, y*2+.0, -.05)), .17, n=14, extra=.12)
    for i, p in enumerate(DWAAL): p = V(p); d = V((.13, .05*(-1)**i, .07*(-1)**i)); m.buis('veer', f'dwaal{i}', [p-d, p-d*.4, p+d*.4, p+d], [(.02, .02), (.085, .05), (.08, .05), (.02, .02)], 8, op=(0, -1, .6), extra=.05)
    # kop: bladveren, zware wenkbrauwen en een haaksnavel
    def hoofd(p): return 'wit' if p.y < -2.22 and p.z < 2.45-.3*abs(p.x) else 'schub' if ruis(p, 5) > .25 else 'kop'
    m.lijf([((0, -2.16, 2.44), (.5, .54, .38)), ((0, -2.46, 2.27), (.4, .36, .27)), ((0, -2.72, 2.16), (.18, .13, .2)), ((0, -2.05, 2.2), (.42, .4, .32))], hoofd, 'kop', .04, voxel=.05, glad=6)
    ogen(m, .31, 2.54, .17, .13, draai=.7, uit=-.01, scheef=14); m.ankers['snuit'] = m.voor(0, 2.36)
    for x in (-.08, .08): m.bol('neus', 'kop', m.voor(x, 2.36), (.03, .04, .035), n=8)
    for x in (1, -1): m.buis('neus', 'kop', [m.voor(x*q, h, .0) for q, h in ((0, 2.1), (.12, 2.16), (.22, 2.15))]+[V((x*.4, -2.42, 2.14)), V((x*.46, -2.16, 2.2))], [.028]*5, 6)
    vr = lambda b, P, w, op: dakblad(m, 'veer', 'huid', 'nerf', b, P, w, op=op, helling=.35, n=7)
    for x in (1, -1):
        q = lambda *p: zij(x, p); vr('kop', [q(.1, -2.58, 2.6), q(.32, -2.42, 2.72), q(.56, -2.08, 2.84)], .13, (0, -.5, 1)); vr('kop', [q(.4, -2.15, 2.42), q(.52, -1.9, 2.42), q(.6, -1.58, 2.3)], .18, (x, 0, .3)); vr('kop', [q(.36, -2.1, 2.24), q(.5, -1.88, 2.16), q(.56, -1.62, 1.95)], .17, (x, 0, .2)); vr('kop', [q(.22, -2.2, 2.7), q(.34, -1.9, 2.74), q(.42, -1.52, 2.62)], .18, (x*.6, 0, 1))
        for j, (y, z, w) in enumerate(((-1.8, 2.02, .46), (-1.52, 1.86, .52), (-1.25, 1.72, .58), (-1.62, 1.68, .55), (-1.32, 1.46, .63))): vr(['nek', 'borst'], [q(w-.1, y-.12, z+.22), q(w+.06, y+.02, z), q(w+.04, y+.16, z-.34)], .2, (x, -.2, .3))
    vr('kop', [V((0, -2.55, 2.64)), V((0, -2.25, 2.82)), V((0, -1.85, 2.86))], .17, (0, 0, 1)); vr('kop', [V((0, -2.2, 2.74)), V((0, -1.85, 2.74)), V((0, -1.45, 2.58))], .24, (0, 0, 1)); vr(['nek', 'kop'], [V((0, -1.8, 2.45)), V((0, -1.5, 2.35)), V((0, -1.1, 2.1))], .28, (0, 0, 1))
    # bladstaart
    lok(m, 'schub', ['staart1', 'staart2'], [(0, 1.9, 1.2), (0, 2.3, 1.0), (0, 2.6, .7), (0, 2.8, .35)], .27, .9, .3, .9)
    for P, w in (([(0, 1.95, 1.3), (0, 2.4, 1.15), (0, 2.85, .3)], .34), ([(.12, 2.0, 1.25), (.3, 2.3, .98), (.36, 2.5, .5)], .22), ([(-.12, 2.0, 1.25), (-.3, 2.3, .98), (-.36, 2.5, .5)], .22), ([(0, 2.0, 1.4), (0, 2.45, 1.3), (0, 2.72, .85)], .26)): dakblad(m, 'veer', 'huid', 'nerf', ['staart1', 'staart2'], P, w, op=(0, 1, .6), helling=.4)
    for x, z in kant:
        for b, vm, H, zd in ((('boven', 'onder', 'voorpoot'), (1.14, -.86), 1.4, 40), (('dij', 'scheen', 'achterpoot'), (1.4, 1.82), 1.24, 60)):
            b = [q+z for q in b]; c = V((x*vm[0], vm[1]+.04, 0)); v = vm[1] < 0
            def vel(p, c=c): rij, a = p.z/.3, math.atan2(p.y-c.y, p.x-c.x)/math.tau*9; g = abs((a+.5*(int(rij) % 2)) % 1-.5)*2; return 'huid' if rij % 1 < .2+.4*g*g or g > .88 else 'schub'
            m.buis(vel, b, glad([c+V((0, .1, 1.4)), c+V((x*.03, .04, .78)), c+V((0, 0, .1))], 26), [.48+.06*i/25 for i in range(26)], 36, op=(0, 1, 0)); voet(m, vel, b[2], (c.x, c.y-.05), (.53, .55, .22), 4, 'wit', .3)
            for i, h in enumerate((-110, -70, -30, 15, 60, 110)): u = V((x*c_(rad(h)), s_(rad(h)), 0)); vr(b[0], [c+u*.34+V((0, 0, H+.12)), c+u*.56+V((0, 0, H-.12)), c+u*.58+V((0, 0, H-.48+(.12 if v and h < -20 else 0)))], .24, u)
            m.bol('veer', b[0], c+V((0, 0, H)), (.5, .5, .26), n=16, extra=0)
        h = x*.5; u = V((s_(h), -c_(h), 0)); tegel(m, lambda s, t, r, a: 'teken' if .13 < abs(s)+abs(t) < .235 else 'wit', 'boven'+z, V((x*1.14, -.82, .84))+u*.5, u, .34, 4, .1, 0, extra=.1)
    platter_vorm(m, PLAT)
# 12 tellen in rust: 16 frames naast elkaar worden bij deze breedte te groot voor één render (16384 px) en komen dan leeg terug
ANIM = dict(STANDAARD, rust=dict(n=12, fps=5, richtingen=8), loop=dict(n=12, fps=9, richtingen=8), aanval=dict(n=12, fps=13, eenmalig=True), winst=dict(n=12, fps=8))
def houding(h, naam, k, n):
    L.beweeg(h, naam, k, n); f = k/n*math.tau; t = k/max(1, n-1); kr = dict(rust=1, loop=1.2, winst=1.8, slaap=.6).get(naam, 0)
    h.bij('kroon1', x=.8*kr*s_(f+.6), y=1.2*kr*s_(f)); h.bij('kroon2', y=1.5*kr*s_(f-.7))
    for i, (p, r) in enumerate(WOLK): a = math.atan2(p[1]-.3, p[0]); w = 1.5*kr*s_(f+i*1.1); h.bij(f'tak{i}', x=-w*s_(a), y=w*c_(a))
    for i in range(5): h.bij(f'vrucht{i}', x=5*kr*s_(f+i), y=8*kr*s_(f+i*1.7))
    wild = dict(aanval=2.2, geraakt=1.8, winst=1.6).get(naam, 1); lus = naam not in ('aanval', 'geraakt'); g = f if lus else t*math.tau
    for i in range(len(DWAAL)): q = g+i*1.9; h.schuif(f'dwaal{i}', x=.12*wild*s_(q), y=.08*wild*c_(q), z=.13*wild*s_(q+1.2)); h.bij(f'dwaal{i}', y=35*s_(q+.6), z=20*c_(q))
    if naam == 'rust': h.bij('staart1', z=6*s_(f))
    elif naam == 'loop':                                  # elke voet die neerkomt geeft een naschok, die in de kroon natrilt
        klap = lambda q: K(((k/n-q) % .5)*2, (0, 1), (.2, .5), (.45, -.25), (.7, 0)); a, v = klap(0), klap(.25); h.schuif('heup', z=-.025*max(0, a)); h.schuif('borst', z=-.025*max(0, v)); h.bij('nek', x=2.5*v); h.bij('kroon1', x=.9*v-.9*a); h.bij('staart1', z=8*s_(f), x=17-3*a)
        for i, (p, r) in enumerate(WOLK): b = math.atan2(p[1]-.3, p[0]); w = 1.6*(a+v); h.bij(f'tak{i}', x=-w*s_(b), y=w*c_(b))
        zwaarstap(L, h, k, n, 1.38, 0)
    elif naam == 'aanval':                                # stamp: de kroon zwiept naar voren en de bladeren schudden na
        w = K(t, (0, 0), (.2, 5), (.45, -10), (.6, 4), (.7, 17), (.84, -5), (1, 0)); h.bij('kroon1', x=w); h.bij('kroon2', x=w*.7); s = K(t, (.62, 0), (.7, 1), (1, 0))*s_(k*2.6)
        for i, (p, r) in enumerate(WOLK): b = math.atan2(p[1]-.3, p[0]); q = 9*s+w*.4; h.bij(f'tak{i}', x=-q*s_(b), y=q*c_(b))
        for i in range(5): h.bij(f'vrucht{i}', x=w*1.6, y=14*s)
    elif naam == 'geraakt': w = K(t, (0, -5), (.2, -10), (.45, 8), (.7, -3), (1, 0)); h.bij('kroon1', x=w); h.bij('kroon2', x=w*.8); h.schuif('nek', y=K(t, (0, 0), (.3, .22), (.6, .15), (1, 0)))
    elif naam == 'winst': h.bij('kroon1', y=3.5*s_(2*f)); q = K(k/n, (.15, 0), (.35, 1), (.7, 1), (.9, 0)); h.bij('nek', x=13*q); h.bij('kop', x=-4*q); h.bij('staart1', z=9*s_(2*f))
    elif naam == 'slaap':                                 # zakt door zijn poten: een heuvel met een boom
        h.schuif('nek', y=.85, z=-.08); L.poten(h, ((-.04, .25, 0),)*2, ((-.12, -.3, 0),)*2); h.bij('staart1', x=20, z=12)
        for i, (p, r) in enumerate(WOLK): b = math.atan2(p[1]-.3, p[0]); h.bij(f'tak{i}', x=-5*s_(b), y=5*c_(b))
