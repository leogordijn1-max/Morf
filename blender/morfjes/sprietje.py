"""Eikelpad (sprietje), naar blender/creatures/sprietje/eikelpad_ontwerp.png: een schildpad met een eikeldop als schild en twee blaadjes op de steel.
Traag en zwaar: vier tellen per pas, het schild deint mee en de blaadjes veren vanzelf na."""
import math
from mathutils import Matrix, Vector as V
from werkplaats import ruis, spiegel
ID, NAAM = 'sprietje', 'Eikelpad'
FRAME = (96, 88); PXU = 10.8; VOET = 18; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 4.9, 4.4; PRENTMAAT = (58, 61)
KLEUR = dict(schild='3f1323 8f3f2b b8552d d97434 f0a042', groef='3f1323 3f1323 501d21 5c2422 713026', rand='2a0f1e 5c2422 7e3224 a54b2d ca6430', steel='2a0f1e 722d23 924026 c05d2d dc7c3d', kop='22321a 4f821f 76a01e 94ba1e b9d315', poot='22321a 4f821f 76a01e 94ba1e bcdd0b', vlek='1f3a16 2f5e1c 42741e 55891f 6a9c22', huid='1a1a20 242e26 303e2d 4c6a2a 6f9028',
             wit='4a2a20 d0a160 e6c283 fee5ac fff3cc', buik='4a2a20 bc8250 dcad64 fadd9d fff0c0', blad='14401a 3f8a10 86b808 b5db04 d8f22a', nerf='14401a 2e7112 4f9410 7cb80c 9ccc10', neus='2a0f1e 2a0f1e 2a0f1e 3a1c22 5a3030', lijn='2a0f1e 2a0f1e 2a0f1e 2a0f1e 2a0f1e', roze='7a2030 be4243 df4d53 fc8281 ffa8a0', oogl='0e0211 0e0211 160618 200c20 3a2438', irisl='23480e 3b6112 4f8a14 6cb52d 9ada40', witl='b8b8a8 d8d8c8 f4f4ef fefdfc ffffff', glansl='ffffff ffffff ffffff ffffff ffffff')
KLEUR |= {k[:-1]+'r': KLEUR[k] for k in ('oogl', 'irisl', 'witl', 'glansl')}
TOON = (.42, .73, .99); HUID = 'kop'; LIJN = DRAADKLEUR = '2a0f1e'; PLOOI = .3; ZACHT = ('wit', 'buik'); DRAAD = (); DRADEN = []; NAAD = [('kop', ('huid', 'buik')), ('poot', ('huid', 'buik')), ('rand', ('kop', 'huid'))]; GEWICHT = dict(groef=1.35, vlek=1.2, neus=2, lijn=1.6, roze=1.4, blad=1.3, nerf=1.2, steel=1.2)
OOGDELEN = {k: ('oog'+e, 'wit'+e, 'iris'+e, 'glans'+e) for k, e in (('L', 'l'), ('R', 'r'))}; OOGMAAT = (6, 6); OOGKLEUR = '2a0f1e ffffff 12040f 4f9a1c f6f4e6 2f5e1c'; OOGSPIEGEL = True
OOGPATROON = dict(open=['.NNNN.', 'NCWDDN', 'NCBDDN', 'NCBDDN', 'NCBBBN', '.NNNN.'], half=['......', 'NNNNNN', 'NCBDDN', 'NCBBBN', '.NNNN.', '......'], dicht=['......', '......', 'N....N', 'NN..NN', '.NNNN.', '......'], blij=['......', '.NNNN.', 'NN..NN', 'N....N', '......', '......'], knijp=['NN....', '.NNN..', '...NN.', '...NN.', '.NNN..', 'NN....'])
SNUIT = dict(delen=('lijn', 'neus', 'roze'), onder='wit', breed=9, kleur=dict(H='6b3a3a', N='2a0f1e', R='df4d53', P='fc8281'))
SNUITPATROON = dict(open=['...N.N...', 'N.......N', 'NNNNNNNNN', '.NRRRRRN.', '.NRPPPRN.', '..NPPPN..', '...NNN...'], groot=['...N.N...', '.NNNNNNN.', 'NNRRRRRNN', '.NRPPPRN.', '..NPPPN..', '...NNN...'], dicht=['...N.N...', '.........', 'N.......N', '.NN...NN.', '...NNN...'])
BOT = spiegel({'wortel': ((0, 0, 0), (0, 0, .5), None), 'lijf': ((0, .3, 1.0), (0, -.5, 1.05), 'wortel'), 'schild': ((0, .1, 1.5), (0, .1, 2.6), 'lijf'), 'steel': ((0, -.1, 3.1), (.05, -.1, 3.65), 'schild'), 'bladg': ((.05, -.1, 3.6), (.6, -.15, 4.1), 'steel'), 'bladgtip': ((.6, -.15, 4.1), (1.2, -.2, 4.4), 'bladg'), 'bladk': ((.05, -.1, 3.6), (-.3, -.15, 3.92), 'steel'), 'bladktip': ((-.3, -.15, 3.92), (-.75, -.2, 4.12), 'bladk'),
    'nek': ((0, -.5, 1.2), (0, -1.0, 1.45), 'lijf'), 'kop': ((0, -1.0, 1.45), (0, -1.1, 2.3), 'nek'), 'kaak': ((0, -1.7, 1.15), (0, -2.1, 1.1), 'kop'), 'oog.L': ((.58, -1.9, 1.75), (.66, -2.2, 1.75), 'kop'), 'staart': ((0, 1.35, .8), (0, 2.1, .62), 'lijf'),
    'boven.L': ((.78, -.6, 1.05), (.84, -.68, .6), 'lijf'), 'onder.L': ((.84, -.68, .6), (.84, -.62, .2), 'boven.L'), 'voorpoot.L': ((.84, -.62, .2), (.84, -1.0, .15), 'onder.L'), 'dij.L': ((.78, .95, .95), (.86, .85, .55), 'lijf'), 'scheen.L': ((.86, .85, .55), (.86, .95, .2), 'dij.L'), 'achterpoot.L': ((.86, .95, .2), (.86, .57, .15), 'scheen.L')})
NAVEER = {'steel': (3.2, .4, 9), 'bladg': (3.0, .32, 12), 'bladgtip': (2.6, .28, 14), 'bladk': (3.4, .32, 12), 'bladktip': (3.0, .28, 14), 'staart': (3, .4, 14)}
KEER = (1, 2, 3); VOETEN = [v+z for v in ('voorpoot', 'achterpoot') for z in ('.L', '.R')]
acht = lambda a, b, c, d, e: (a, e, d, c, b, c, d, e)      # voor, achter, schuin achter, opzij, schuin voor; naar rechts is het spiegelbeeld
DRAAIMEE = {'steel': acht(0, 0, -42, 72, 30), 'oog.R': acht(0, 0, 0, (0, 0, 1, (.22, .25, 0)), 0), 'oog.L': acht(0, 0, 0, (28, 0, 1, (.04, .2, 0)), 0)}   # de blaadjes staan van elke kant breed; opzij kijkt alleen het dichtste oog
SC, SR, ST = V((0, .05, 1.63)), V((1.85, 1.85, 1.6)), Matrix.Rotation(-.43, 3, 'X')   # eikeldop: midden, maat, van voren opgewipt
RIJ = (4, 7, 10, 12, 12, 12)
def schub(p):                                             # dakpansgewijs: elke rij ligt over de volgende. Geeft de afstand tot de onderrand en of het een groef is
    q = ST.inverted() @ (p-SC); q = V((q.x/SR.x, q.y/SR.y, q.z/SR.z)).normalized(); r = math.acos(max(-1, min(1, q.z)))/(math.pi/2)*4.1; a = math.atan2(q.y, q.x)/math.tau
    for i, n in enumerate(RIJ):
        u = (a*n+.5*(i % 2)) % 1; e = i+.75+.42*(1-(2*abs(u-.5))**1.6)
        if r < e: return e-r, e-r < .13 or (abs(u-.5) > .46 and r > i-.1)
    return 1, False

def rand_(a): d = (a+math.pi/2+math.pi) % math.tau-math.pi; return math.pi/2*(1-.3*math.exp(-(d/.62)**2))   # de voorrand buigt in een boog om de kop
KM, KG, KS = V((0, -.9, 1.3)), 1.2, V((0, -.14, -.04))    # kop: draaipunt, vergroting, verschuiving
def groter(m, v0): m.v[v0:] = [KM+(V(p)-KM)*KG+KS for p in m.v[v0:]]
def bouw(m):
    # lijf onder het schild, buik in platen
    def onder(p): return ('groef' if abs((p.z*3.4) % 1-.5) > .44 and p.z > .55 else 'buik') if p.y < -.55 and abs(p.x) < .62 and p.z < 1.35 else 'vlek' if ruis(p, 3) > .45 else 'huid'
    m.lijf([((0, .15, 1.12), (1.35, 1.45, .6)), ((0, -.6, 1.0), (.8, .6, .55)), ((0, .9, .95), (.95, .75, .5))], onder, 'lijf', voxel=.07, glad=8)
    # eikeldop
    n, h = 144, 44; bol_ = lambda t, a: 1+.05*min(1, max(0, 1-schub(SC+ST @ V((SR.x*math.sin(t)*math.cos(a), SR.y*math.sin(t)*math.sin(a), SR.z*math.cos(t))))[0])); dop = [SC+ST @ (V((SR.x*math.sin(t)*math.cos(a), SR.y*math.sin(t)*math.sin(a), SR.z*math.cos(t)))*bol_(t, a)) for j in range(h+1) for a in (i/n*math.tau for i in range(n)) for t in ((j+.02)/h*rand_(a),)]
    vl = [(j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n) for j in range(h) for i in range(n)]; bodem = len(dop); dop.append(SC+ST @ V((0, 0, .12))); vl += [(h*n+(i+1) % n, h*n+i, bodem) for i in range(n)]
    m.erbij(dop, vl, lambda p: 'huid' if V((q := ST.inverted() @ (p-SC), ) and (q.x/SR.x, q.y/SR.y, q.z/SR.z)).length < .9 else 'groef' if schub(p)[1] else 'schild', 'schild', extra=lambda p: (.17-.34*min(1, schub(p)[0])-.1*max(0, 1.7-p.z)))
    R = [SC+ST @ V((1.82*math.cos(t)*math.sin(rand_(t)), 1.82*math.sin(t)*math.sin(rand_(t)), 1.58*math.cos(rand_(t))-.04)) for t in (i/72*math.tau for i in range(73))]; m.buis('rand', 'schild', R, [.12]*73, 10)
    m.buis('steel', lambda p: ['schild', 'steel'], [V((0, -.12, 2.95)), V((0, -.12, 3.2)), V((.03, -.1, 3.45)), V((.07, -.1, 3.72))], [.3, .2, .16, .17], 10)
    # blaadjes: plat, met nerf en een punt
    for bot, P, B in (('bladg', ((.05, -.1, 3.6), (.28, -.13, 3.85), (.6, -.17, 4.12), (.92, -.2, 4.32), (1.2, -.2, 4.44), (1.45, -.16, 4.46)), (.07, .3, .44, .4, .23, .02)), ('bladk', ((.05, -.1, 3.6), (-.12, -.13, 3.78), (-.33, -.17, 3.96), (-.55, -.2, 4.08), (-.75, -.2, 4.14), (-.92, -.18, 4.14)), (.06, .2, .29, .26, .15, .02))):
        P = [V(q) for q in P]; as_ = (P[-1]-P[0]).normalized(); op = V((0, -.8, .6)); op = (op-as_*op.dot(as_)).normalized(); dw = as_.cross(op).normalized()
        def kl(p, P=P, dw=dw): i = min(range(len(P)-1), key=lambda j: ((P[j]+P[j+1])/2-p).length); q = P[i]; r = (P[i+1]-q).normalized(); t = (p-q).dot(r); return 'nerf' if abs((p-q-r*t).dot(dw)) < .055 else 'blad'
        m.buis(kl, lambda p, b=bot: [b, b+'tip'], P, [(b, .07 if b > .1 else .03) for b in B], 24, op=op, extra=.1)
    # kop
    v0 = len(m.v)
    def hoofd(p): return 'wit' if p.y < -1.25 and p.z < 1.5-.16*abs(p.x)+.05*math.sin(p.x*9) else 'vlek' if p.z > 1.95 and ruis(p, 4) > .5 else 'kop'
    m.lijf([((0, -1.3, 1.58), (.98, .84, .72)), ((0, -1.62, 1.28), (.78, .56, .44)), ((0, -.75, 1.25), (.55, .6, .42))], hoofd, lambda p: {'kop': (t := max(0, min(1, (-.45-p.y)/.45))), 'nek': 1-t}, lambda p: .06, voxel=.055, glad=8)
    m.ankers['snuit'] = KM+(m.voor(0, 1.47)-KM)*KG+KS
    for x in (-.1, .1): m.bol('neus', 'kop', m.voor(x, 1.5, .0), (.045, .04, .05), n=8)
    m.buis('lijn', 'kop', [m.voor(q, 1.14+.45*q*q, .01) for q in (-.42, -.28, -.14, 0, .14, .28, .42)], [.035]*7, 6); m.bol('roze', 'kaak', m.voor(0, 1.06, -.03), (.2, .08, .09), n=12)
    groter(m, v0)
    m.buis('poot', 'staart', [V((0, 1.3, .85)), V((0, 1.65, .75)), V((0, 2.05, .64)), V((0, 2.42, .6))], [.3, .24, .16, .02], 10, extra=.1)
    vl = lambda p: 'vlek' if ruis(p, 5) > .38 and p.z > .28 else 'poot'
    for x, z in ((1, '.L'), (-1, '.R')):
        o = 'oog'+z; e = 'l' if x > 0 else 'r'; D = Matrix.Rotation(x*.5, 3, 'Z'); C = m.voor(x*.58, 1.78, -.02); v0 = len(m.v)
        for n, u, w in (('oog', (0, 0, 0), (.25, .1, .26)), ('wit', (x*.05, -.05, 0), (.18, .08, .2)), ('iris', (-x*.03, -.08, 0), (.14, .07, .18)), ('glans', (-.04, -.15, .08), (.05, .03, .05))): m.bol(n+e, o, C+D@V(u), w, D, 14)
        m.bol('oog'+e, o, C+D@V((-x*.05, -.12, 0)), (.09, .05, .13), D, 12); groter(m, v0)
        for b, on, v, y0, y1 in (('boven', 'onder', 'voorpoot', -.6, -.64), ('dij', 'scheen', 'achterpoot', .95, .92)):
            m.buis(vl, lambda p, b=b, on=on, z=z: [b+z, on+z], [V((x*.74, y0, 1.15)), V((x*.82, y0-.04, .8)), V((x*.85, y1, .45)), V((x*.86, y1, .1))], [.42, .4, .37, .39], 16, op=(0, 1, 0), extra=.06); m.bol(vl, v+z, (x*.86, y1-.05, .17), (.4, .42, .18), n=16, extra=.06)
            for t in (-.24, 0, .24): m.bol('wit', v+z, (x*.86+t, y1-.38+.3*abs(t), .15), (.125, .14, .115), n=10, extra=.15)

ANIM = dict(rust=dict(n=16, fps=6, richtingen=8), loop=dict(n=12, fps=11, richtingen=8), aanval=dict(n=9, fps=14, eenmalig=True), geraakt=dict(n=8, fps=13, eenmalig=True), winst=dict(n=12, fps=11), slaap=dict(n=8, fps=4))
PRENT = [0, 1, 2, 3, 4, 15]; s, c = math.sin, math.cos; O = (0, 0, 0)
VP, AP = (.84, -.62, .2), (.86, .95, .2)
def poten(h, voor=(O, O), achter=(O, O), pv=(0, 0), pa=(0, 0)):
    for i, (x, z) in enumerate(((1, '.L'), (-1, '.R'))):
        a, b = voor[i], achter[i]; h.been('boven'+z, 'onder'+z, 'voorpoot'+z, (x*(VP[0]+a[0]), VP[1]+a[1], VP[2]+a[2]), (x*.4, .9, 0), pv[i]); h.been('dij'+z, 'scheen'+z, 'achterpoot'+z, (x*(AP[0]+b[0]), AP[1]+b[1], AP[2]+b[2]), (x*.4, -.9, 0), pa[i])
def wind(h, f, kracht=1):                                 # briesje door de blaadjes; het naveren komt er vanzelf bij
    h.draai('bladg', y=5*kracht*s(f), x=4*kracht*s(2*f+.5)); h.draai('bladgtip', y=9*kracht*s(f-.9), x=6*kracht*s(2*f)); h.draai('bladk', y=-6*kracht*s(f+.6), x=4*kracht*c(2*f)); h.draai('bladktip', y=-10*kracht*s(f-.3))
def intrek(h, q): h.schuif('kop', y=.72*q, z=(-.4 if q > 0 else -.12)*q)      # 0 = kop buiten, 1 = in het schild
def houding(h, naam, k, n):
    f = k/n*math.tau; d, p = h.draai, h.paar; T = lambda *r: r[k]
    if naam == 'rust':                                    # ademt diep, rekt zijn nek en kijkt bedachtzaam om zich heen
        a = (1-c(2*f))/2; h.schuif('lijf', z=.04*a); h.maat('schild', 1+.012*a, 1+.012*a, 1+.025*a); d('schild', x=-1.5*a); intrek(h, T(0, 0, 0, 0, .1, .1, 0, -.12, -.15, -.15, -.1, 0, .05, .05, 0, 0)); d('kop', z=T(0, 0, 0, 0, 8, 18, 22, 22, 16, 0, -12, -20, -22, -16, -6, 0), y=T(0, 0, 0, 0, 2, 5, 7, 7, 4, 0, -3, -6, -7, -4, 0, 0), x=-2*a); d('staart', z=10*s(2*f)); wind(h, f, 1.6); poten(h); h.ogen = {2: 'dicht', 9: 'half', 10: 'dicht'}.get(k, 'open')
    elif naam == 'loop':                                  # vier losse tellen: achter, voor, andere achter, andere voor; schild rolt naar het standbeen
        d('lijf', y=5*s(f), x=2*s(2*f), z=3*c(f)); h.schuif('lijf', x=.08*s(f), z=.02+.05*c(2*f)); d('schild', y=3.5*s(f-.5), x=2.5*s(2*f-.5)); h.wereld('kop', x=4*s(2*f+.6), z=5*s(f+.4), y=0); intrek(h, -.1+.09*s(2*f)); d('steel', x=-4, y=5*s(f-.9)); d('bladg', x=-5, y=6*s(f-1.5)); d('bladk', x=-5, y=6*s(f-1.7)); d('staart', z=16*s(f))
        def stap(t): q = t % 1; return (0, -.54+1.08*q/.56, 0) if q < .56 else (0, .54-1.08*(r := (q-.56)/.44)*r*(3-2*r), .28*s(r*math.pi))
        t = k/n; q = [stap(t+w) for w in (.75, .25, 0, .5)]; w = lambda u: 22*(u[2] > .05); poten(h, q[:2], q[2:], (w(q[0]), w(q[1])), (w(q[2]), w(q[3])))
    elif naam == 'aanval':                                # trekt zijn kop in, zet zich schrap en ramt met de eikeldop
        y = T(.1, .35, .5, .1, -.75, -1.15, -1.0, -.5, 0); h.schuif('wortel', y=y); d('lijf', x=T(-3, -7, -9, 6, 20, 26, 14, 4, 0)); h.schuif('lijf', z=T(0, -.12, -.18, .1, .2, .12, 0, 0, 0)); d('schild', x=T(0, -3, -4, 6, 12, 16, 6, 0, 0)); intrek(h, T(.3, .8, 1, 1, 1, .95, .5, .05, 0)); d('kop', x=T(0, 4, 6, 0, -14, -18, -10, -4, 0))
        d('steel', x=T(0, 5, 8, -10, -16, 6, 8, -4, 0)); d('bladg', x=T(0, 6, 8, -16, -22, 8, 12, -6, 0)); d('bladk', x=T(0, 6, 8, -16, -22, 8, 12, -6, 0)); v = T((0, -.1, 0), (0, -.35, 0), (0, -.5, 0), (0, -.45, .15), (0, -.3, .25), (0, -.2, .05), (0, 0, 0), (0, 0, .1), O); a = T((0, 0, 0), (0, -.1, 0), (0, -.2, 0), (0, .3, 0), (0, .5, 0), (0, .45, 0), (0, .3, 0), (0, .1, .1), O); poten(h, (v, v), (a, a)); h.ogen = T('half', 'half', 'half', 'half', 'half', 'knijp', 'open', 'open', 'open'); h.snuit = T('dicht', 'dicht', 'dicht', 'dicht', 'dicht', 'dicht', 'groot', 'groot', 'open')
    elif naam == 'geraakt':                               # schiet in zijn schild, dat nog even natolt, en gluurt dan weer naar buiten
        h.schuif('wortel', y=T(.2, .45, .5, .4, .28, .15, .05, 0)); d('lijf', x=T(-12, -16, -6, 5, -3, 0, 0, 0), y=T(6, 12, -10, 7, -4, 0, 0, 0)); h.schuif('lijf', z=T(0, -.08, -.2, -.22, -.18, -.1, -.05, 0)); d('schild', y=T(4, 8, -8, 5, -3, 1, 0, 0), x=T(0, -4, -9, -9, -7, -4, 0, 0)); intrek(h, T(.3, .8, 1, 1, .95, .6, .2, 0)); d('kop', x=T(-8, -6, 6, 6, 4, 0, 0, 0))
        d('steel', x=T(-14, -26, 20, 12, -8, 4, 0, 0)); d('bladg', x=T(-24, -36, 20, 24, -14, 6, 0, 0), y=T(-10, -26, 16, 20, -10, 4, 0, 0)); d('bladk', x=T(-24, -36, 20, 24, -14, 6, 0, 0), y=T(10, 26, -16, -20, 10, -4, 0, 0)); q = T((0, -.1, .1), (0, -.15, .2), (0, -.1, .05), O, O, O, O, O); poten(h, (q, q), (O, O)); h.ogen = T('knijp', 'knijp', 'knijp', 'knijp', 'knijp', 'half', 'open', 'open'); h.snuit = T('groot', 'groot', 'dicht', 'dicht', 'dicht', 'dicht', 'dicht', 'open')
    elif naam == 'winst':                                 # richt zich op, stampt twee keer en laat zijn blaadjes als een propeller draaien
        u = T(0, .5, .9, 1, .85, .3, 0, .5, .9, 1, .85, .3); d('lijf', x=-30*u+T(5, 0, 0, 0, 0, 0, 5, 0, 0, 0, 0, 0), y=(6 if k < 6 else -6)*u); h.schuif('lijf', z=.42*u-T(.14, 0, 0, 0, 0, 0, .14, 0, 0, 0, 0, 0), y=.25*u); h.wereld('kop', x=-6*u, y=(8 if k < 6 else -8)*u); intrek(h, -.12*u); d('schild', x=T(6, -2, -3, 0, 2, 4, 6, -2, -3, 0, 2, 4)); d('steel', z=-30*k); d('bladg', y=-14*u, x=6*s(3*f)); d('bladk', y=14*u, x=6*c(3*f)); d('staart', z=18*s(2*f))
        x = lambda j: (.12*u, -.15*u, (.75+.2*s(4*f+j*math.pi))*u); poten(h, (x(0), x(1)), (O, O), (-40*u, -40*u)); h.ogen = 'blij'; h.snuit = 'groot'
    elif naam == 'slaap':                                 # poten en kop ingetrokken: een eikel in het gras, met slappe blaadjes die op de adem meegaan
        a = (1-c(f))/2; h.schuif('lijf', z=-.52); h.maat('schild', 1+.02*a, 1+.02*a, 1+.045*a); d('schild', x=-6-1.5*a); d('kop', x=-4-1.5*a, z=6); h.schuif('kop', y=.38, z=-.3+.02*a); d('steel', y=8+2*a, x=6); d('bladg', y=34-7*a, x=8); d('bladgtip', y=30-6*a); d('bladk', y=-38+7*a, x=8); d('bladktip', y=-30+6*a); d('staart', z=28); poten(h, ((-.06, .12, 0),)*2, ((-.06, -.15, 0),)*2); h.ogen = 'dicht'; h.snuit = 'dicht'
