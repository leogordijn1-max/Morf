"""Bewegingen van de Smeulvos-proef. Elke beweging is een vloeiende functie van de tijd t (0..1); daarna veren oren, vacht en staarten vanzelf na."""
import bpy, math, numpy as np
from mathutils import Vector as V, Matrix, Quaternion
s_, c_ = lambda x: math.sin(x*math.tau), lambda x: math.cos(x*math.tau)
def K(t, *p):
    """Waarde op tijd t langs sleutelpunten (tijd, waarde), met zachte overgangen."""
    if t <= p[0][0]: return p[0][1]
    for (a, x), (b, y) in zip(p, p[1:]):
        if t <= b: q = (t-a)/(b-a); return x+(y-x)*q*q*(3-2*q)
    return p[-1][1]
# n: beelden in de game, fps, sub: tussenstappen (voor de veren en de vloeiende weergave), ronden: hoe vaak de vlam rondstroomt
ANIM = dict(rust=dict(n=20, fps=8, sub=3, ronden=3, acht=True), loop=dict(n=16, fps=14, sub=2, ronden=2, acht=True), aanval=dict(n=15, fps=20, sub=2, ronden=1, eenmalig=True), geraakt=dict(n=11, fps=16, sub=2, ronden=1, eenmalig=True), winst=dict(n=16, fps=13, sub=2, ronden=2), slaap=dict(n=14, fps=5, sub=4, ronden=2))
PASLENGTE = 2.25; STEUN = .62                              # eenheden per loopronde; deel van de tijd dat een poot staat
VOET = {'V.L': (.65, -.76), 'V.R': (-.65, -.76), 'A.L': (.52, 1.08), 'A.R': (-.52, 1.08)}
# veren: slagen per seconde, demping, hoogste uitslag, zwaarte van de zwiep
VEREN = {}
for z in 'LR': VEREN |= {f'staart1.{z}': (2.6, .5, 14), f'staart2.{z}': (2.2, .42, 22), f'staart3.{z}': (2.0, .38, 28), f'staart4.{z}': (1.9, .36, 32), f'oor1.{z}': (5, .5, 7), f'oor2.{z}': (4.4, .4, 14), f'oor3.{z}': (3.8, .34, 22), f'kraag.{z}': (3.6, .42, 13), f'wang.{z}': (4.4, .45, 9)}
VEREN |= {'kuif': (4, .36, 20), 'nekpluk': (3.3, .4, 15), 'bef': (2.8, .36, 24), 'romppluk': (3.2, .4, 20)}
class Pop:
    """Alles wat een houding kan zetten. Draaien en schuiven in wereldassen, ten opzichte van het bot erboven."""
    def __init__(s, rig): s.rig = rig; s.B = rig.pose.bones; s.R = {b.name: b.bone.matrix_local.to_3x3() for b in s.B}; s.nul()
    def nul(s):
        for p in s.B: p.rotation_quaternion = (1, 0, 0, 0); p.location = (0, 0, 0); p.scale = (1, 1, 1)
        s.gezicht = {}; s.kijk = (0., 0.); s.vlam = 1.; s.gloed = 1.; s.zweef = 0.
    def draai(s, n, x=0, y=0, z=0): R = s.R[n]; Q = Matrix.Rotation(math.radians(z), 3, 'Z') @ Matrix.Rotation(math.radians(y), 3, 'Y') @ Matrix.Rotation(math.radians(x), 3, 'X'); s.B[n].rotation_quaternion = (R.inverted() @ Q @ R).to_quaternion() @ s.B[n].rotation_quaternion
    def schuif(s, n, x=0, y=0, z=0): s.B[n].location += s.R[n].inverted() @ V((x, y, z))
    def maat(s, n, x, y, z): R = s.R[n]; s.B[n].scale = [sum(R[i][j]**2*q for i, q in enumerate((x, y, z))) for j in range(3)]
    def paar(s, n, x=0, y=0, z=0): s.draai(n+'.L', x, y, z); s.draai(n+'.R', x, -y, -z)
    def voet(s, k, x, y, z=0., op=0., teen=0., draai=0.):
        """Zet een voet op (x, y, z). op: hiel omhoog (graden), teen: tenen kantelen. Het been volgt met inverse kinematica."""
        q, z_ = k.split('.'); a, b = VOET[k]; s.schuif(f'{q}voet.{z_}', x-a, y-b, z); s.draai(f'{q}voet.{z_}', teen, 0, draai); s.draai(f'{q}mid.{z_}', op)
    def adem(s, a): s.maat('borst', 1+.045*a, 1, 1+.03*a); s.maat('buik', 1+.05*a, 1, 1+.03*a); s.paar('blad', 0, -1.5*a, 0)
STAND = {'V.L': (.86, -.62), 'V.R': (-.84, -1.42), 'A.L': (.72, 1.66), 'A.R': (-.66, .5)}                    # lage spreidstand uit de tekening
def rust(h, t):
    a = s_(t*2)*.5+.5; a = a*a*(3-2*a); w = s_(t)                                                        # twee ademhalingen, één keer het gewicht verplaatsen
    for k, (x, y) in STAND.items(): h.voet(k, x, y, 0, 26 if k == 'A.L' else 4 if k == 'A.R' else -6 if k == 'V.R' else 6, 0, (8 if x > 0 else -8) if k[0] == 'V' else 0)
    h.schuif('heup', .045*w, .16-.02*w, -.2-.018*a); h.draai('heup', 1, 1.5*w, -2*w); h.draai('buik', 3, 0, 1.5*w); h.schuif('borst', .02*w, 0, -.07+.03*a); h.draai('borst', 3-1.6*a, -1.5*w, 2*w); h.adem(a); h.draai('blad.L', 4); h.draai('blad.R', -9)
    blik = K(t, (0, 0), (.3, 0), (.38, 1), (.58, 1), (.66, 0), (1, 0)); h.draai('nek', -1-1.5*a, 0, 3*blik); h.draai('kop', -9+1.2*a, 3.5*blik, 7*blik-1.5*w); h.kijk = (.16*K(t, (.27, 0), (.31, 1), (.6, 1), (.63, 0)), 0)
    dicht = max(K(t, (.10, 0), (.125, 1), (.14, 1), (.18, 0)), K(t, (.62, 0), (.645, 1), (.655, 1), (.69, 0))); h.gezicht = dict(dicht=dicht, half=.25*(1-dicht)*(1-blik), wijd=.25*blik*(1-dicht))
    h.draai('oor1.L', K(t, (.22, 0), (.27, -7), (.33, 0)), K(t, (.22, 0), (.27, 12), (.34, 0)), K(t, (.22, 0), (.26, 20), (.36, 0))); h.draai('oor1.R', K(t, (.72, 0), (.76, -7), (.82, 0)), -K(t, (.72, 0), (.76, 12), (.83, 0)), -K(t, (.72, 0), (.76, 22), (.85, 0)))
    for z, q, k in (('L', .0, 1), ('R', .37, -1)): h.draai('staart1.'+z, 4*s_(t+q), k*3*s_(t+q+.2), 5*s_(t+q)); h.draai('staart2.'+z, 5*s_(t+q-.12), 0, 6*s_(t+q-.1)); h.draai('staart3.'+z, 5*s_(t+q-.25), k*5*s_(t+q-.2)); h.draai('staart4.'+z, 6*s_(t+q-.38), k*6*s_(t+q-.3))
    h.gloed = 1+.9*(a-.4)
def pasvoet(p, midden, S, hoog, hang):
    """Eén poot in de loop: staat stil op de grond (schuift dus precies even snel naar achteren als het lijf vooruitgaat), rolt af over de tenen en zwaait dan vooruit."""
    if p < STEUN: q = p/STEUN; return midden-S/2+S*q, 0., 34*max(0, (q-.66)/.34)**1.7-9*max(0, 1-q/.16), 0.
    q = (p-STEUN)/(1-STEUN); e = q*q*(3-2*q); e = e*.8+.2*q; return midden+S/2-S*e, hoog*math.sin(math.pi*q**.85)**1.1, K(q, (0, 34), (.35, hang), (.75, 12), (1, -9)), K(q, (0, 0), (.3, hang*.55), (.7, 6), (1, 0))
def loop(h, t):
    S = PASLENGTE*STEUN; F = {'A.L': 0., 'V.L': .25, 'A.R': .5, 'V.R': .75}; st = {}
    for k, f in F.items():
        p = (t+f) % 1; y, z, op, teen = pasvoet(p, -.8 if k[0] == 'V' else 1.02, S, .3 if k[0] == 'V' else .24, 58 if k[0] == 'V' else 44); x = VOET[k][0]; h.voet(k, x*(.86 if k[0] == 'V' else .9), y, z, op, teen); st[k] = (p, (y-(-.8 if k[0] == 'V' else 1.02))/(S/2))
    # het gewicht gaat naar de poot die staat; bekken en borst kantelen tegen elkaar in
    heup, borst = s_(t+.06), s_(t+.31); h.schuif('heup', .055*heup, 0, -.13+.035*c_(2*t+.1)); h.draai('heup', 1.5*s_(2*t+.1), 3.2*heup, -5*c_(t)); h.draai('buik', 2, -1.5*heup, 3*c_(t)); h.schuif('borst', .05*borst-.03*heup, 0, -.05+.03*c_(2*t-.4)); h.draai('borst', 3+1.4*s_(2*t-.4), 2.4*borst-1.7*heup, 5*c_(t-.25)-1)
    for z, k in (('L', 'V.L'), ('R', 'V.R')):              # schouderblad: draait met de poot mee en komt omhoog zodra daar gewicht op staat
        p, u = st[k]; last = math.sin(math.pi*min(1, p/STEUN))**.8 if p < STEUN else 0; h.schuif('blad.'+z, 0, .05*u, .1*last-.03); h.draai('blad.'+z, 11*u, (-3 if z == 'L' else 3)*last)
    h.draai('nek', 9-1.6*s_(2*t-.35), 0, -2.2*c_(t-.25)); h.draai('kop', -11+2.2*s_(2*t-.45), -.8*borst, -1.8*c_(t-.25)); h.gezicht = dict(half=.45); h.paar('oor1', -11-4*s_(2*t-.2), 3); h.kijk = (0, 0); h.adem(.5*s_(2*t)+.5)
    for z, q, k in (('L', .0, 1), ('R', .42, -1)):
        h.draai('staart1.'+z, -7+6*s_(t+q), 0, 9*s_(t+q+.1))
        for i, a in ((2, 8), (3, 10), (4, 12)): h.draai(f'staart{i}.{z}', a*s_(t+q-.14*i)+.35*a*s_(2*t+q-.1*i), k*.4*a*s_(t+q-.14*i+.2), .5*a*s_(t+q-.14*i))
    h.gloed = 1.15+.35*s_(2*t); h.vlam = 1+.04*s_(2*t+.2)
def aanval(h, t):
    duik = K(t, (0, 0), (.24, 1), (.33, 1), (.47, 0)); sprong = K(t, (.3, 0), (.48, 1), (.62, .9), (.95, 0)); hoogte = K(t, (.32, 0), (.44, 1), (.56, 0)); klap = K(t, (.5, 0), (.57, 1), (.72, .5), (.92, 0)); st = K(t, (0, 1), (.2, 1), (.4, .3), (.65, .3), (1, 1))
    h.schuif('heup', 0, .16+.3*duik-.62*sprong, -.2-.2*duik+.26*hoogte-.14*klap); h.draai('heup', -7*duik+13*hoogte+3*klap); h.draai('buik', 6*duik-9*hoogte+6*klap); h.schuif('borst', 0, -.05*sprong, -.07-.22*duik+.26*hoogte-.09*klap); h.draai('borst', 9*duik-20*hoogte+7*klap); h.adem(1-duik*.6)
    for k, (x, y) in STAND.items():
        bx, by = VOET[k]; z_ = 1 if x > 0 else -1; X = bx+(x-bx)*st
        if k[0] == 'V': g = K(t, (.3, 0), (.42, 1), (.5, .85), (.57, 0)); u = K(t, (.3, 0), (.5, 1), (.7, 1), (.95, 0)); q = K(t, (.72, 0), (.83, 1), (.95, 0))*.16; h.voet(k, X-z_*.12*u, y+(-1.5-y)*u-.16*u*z_, .78*g+q, 30*g+20*q-6*(1-g), -28*g+46*K(t, (.42, 0), (.5, 1), (.57, 0)))
        else: g = K(t, (.4, 0), (.48, 1), (.58, 0)); q = K(t, (.76, 0), (.86, 1), (.97, 0))*.14; u = K(t, (.4, 0), (.57, 1), (.76, 1), (.96, 0)); h.voet(k, X, y+(.75-y)*u+(.12 if z_ > 0 else -.12)*u, .22*g+q, K(t, (0, 26 if z_ > 0 else 4), (.3, 8), (.42, 62), (.5, 40), (.6, 6), (1, 26 if z_ > 0 else 4)))
    h.draai('bef', -38*duik-20*klap); h.paar('blad', 10*duik-16*hoogte); h.draai('nek', -8*duik+10*hoogte-3*klap); h.draai('kop', -14*duik-12*hoogte+7*klap*K(t, (.55, 1), (.7, 0)), 0, 0); bek = K(t, (.3, 0), (.42, 1), (.52, .95), (.575, .08), (.68, .3), (.85, 0)); h.draai('kaak', 34*bek)
    h.gezicht = dict(half=.75*duik, wijd=.8*bek*(1-klap), knijp=.55*K(t, (.53, 0), (.58, 1), (.7, 0))); h.paar('oor1', -34*duik-26*hoogte-16*klap, 6*duik); h.vlam = K(t, (0, 1), (.26, .86), (.46, 1.24), (.6, 1.3), (1, 1)); h.gloed = 1+2.2*K(t, (.1, 0), (.45, 1), (.65, 1), (1, 0)); h.zweef = .001 if hoogte > .5 else 0
    for z, q, k in (('L', .0, 1), ('R', .05, -1)): w = K(t-q, (0, 0), (.26, -26), (.4, -34), (.58, 34), (.7, 24), (.95, 0)); h.draai('staart1.'+z, w*.8, k*-10*duik); h.draai('staart2.'+z, w*.5); h.draai('staart3.'+z, w*.4, k*8*hoogte)
def geraakt(h, t):
    a = K(t, (0, .25), (.16, 1), (.4, .75), (1, 0)); tr = math.exp(-5*t)*s_(t*4.5); st = 1
    for k, (x, y) in STAND.items(): g = K(t, (.05, 0), (.2, 1), (.38, 0)) if k == 'V.R' else K(t, (.5, 0), (.62, .5), (.75, 0)) if k == 'V.L' else 0; u = a if k[0] == 'V' else a*.35; h.voet(k, x, y+.34*u, .34*g, 6+26*g if k[0] == 'V' else (26 if k == 'A.L' else 8)-6*a, 24*g)
    h.schuif('heup', .05*tr, .16+.34*a, -.2-.16*a); h.draai('heup', 5*a, 5*tr, 4*a); h.draai('buik', -6*a, 0, 5*a); h.schuif('borst', .03*a, .06*a, -.07+.05*a); h.draai('borst', -9*a, 6*a+4*tr, 5*a); h.draai('nek', -9*a, 7*a, 9*a); h.draai('kop', -7*a+12*K(t, (.35, 0), (.55, 1), (.9, 0)), 13*a, 15*a+14*tr)
    h.gezicht = dict(knijp=K(t, (0, .6), (.1, 1), (.55, 1), (.72, .3), (1, 0)), half=K(t, (.6, 0), (.75, .5), (1, 0))); h.draai('kaak', 20*K(t, (0, .3), (.14, 1), (.42, .5), (.65, 0))); h.paar('oor1', -34*a, 16*a); h.adem(-.6*a); h.vlam = K(t, (0, .8), (.2, .55), (.5, .68), (.85, 1.06), (1, 1)); h.gloed = K(t, (0, .5), (.25, .0), (.7, 1.6), (1, 1))
    for z, k in (('L', 1), ('R', -1)): h.draai('staart1.'+z, 26*a-14*K(t, (.3, 0), (.5, 1), (.9, 0)), k*6*a); h.draai('staart2.'+z, 18*a); h.draai('staart3.'+z, 14*a+8*tr)
def winst(h, t):
    u = (2*t) % 1; kant = 1 if t < .5 else -1; op = max(0, math.sin(math.pi*min(1, max(0, (u-.22)/.56)))); in_ = K(u, (0, .7), (.14, 1), (.28, 0), (.76, 0), (.9, .8), (1, .7))   # twee blije hupjes, om en om naar links en rechts
    for k, (x, y) in VOET.items(): v = k[0] == 'V'; o = max(0, math.sin(math.pi*min(1, max(0, (u-(.16 if v else .24))/(.52 if v else .5))))); h.voet(k, x*(1.02 if v else 1.05), y+(-.12*o if v else .02)-(.1 if v else 0), (.52 if v else .26)*o, (46 if v else 40)*o+(4 if v else 8), (34 if v else 22)*o)
    h.schuif('heup', .05*kant*op, .02, -.09-.17*in_+.2*op); h.draai('heup', -5*op+2*in_, 4*kant*op, 5*kant*op); h.draai('buik', -5*op); h.schuif('borst', 0, 0, -.04-.09*in_+.1*op); h.draai('borst', -10*op+3*in_, -3*kant*op, 4*kant*op); h.paar('blad', -7*op+4*in_); h.draai('nek', -7-1*op+3*in_); h.draai('kop', -1+3*op+4*in_, 9*kant*K(u, (0, .6), (.4, 1), (1, .6))*(1 if kant else 1)*math.sin(math.pi*min(1, max(0, u)))**.5, 7*kant*op)
    h.draai('kaak', 19+7*op); h.gezicht = dict(blij=1.); h.paar('oor1', 5*op-9*in_, -4*op+5*in_); h.adem(op); h.vlam = 1.08+.12*op; h.gloed = 1.3+.9*op; h.zweef = .001 if op > .75 else 0
    for z, q, k in (('L', 0, 1), ('R', .13, -1)): h.draai('staart1.'+z, -12+5*s_(2*t+q), k*6, 14*s_(2*t+q)); h.draai('staart2.'+z, 8*s_(2*t+q-.15), 0, 12*s_(2*t+q-.12)); h.draai('staart3.'+z, 9*s_(2*t+q-.3), 0, 12*s_(2*t+q-.24)); h.draai('staart4.'+z, 10*s_(2*t+q-.42))
def slaap(h, t):
    a = .5-.5*c_(t); a = K(a, (0, 0), (1, 1))                                                               # opgekruld liggen, één diepe ademhaling
    h.voet('V.L', .52, -1.22, .02, -52, 0, 14); h.voet('V.R', -.44, -1.38, .02, -56, 0, -16); h.voet('A.L', .82, .5, .02, -46, 0, 12); h.voet('A.R', -.74, .46, .02, -46, 0, -12)
    h.schuif('heup', .04, .06, -1.0+.012*a); h.draai('heup', -3, 7, -5); h.draai('buik', 4, 0, -4); h.schuif('borst', 0, 0, .0+.028*a); h.draai('borst', 1-1.3*a, -5, -4); h.draai('bef', 72); h.schuif('Vpool.L', 1.2, -.2, 1.5); h.schuif('Vpool.R', -1.2, -.2, 1.5); h.adem(1.15*a); h.paar('blad', 7, 4); h.draai('nek', 17-1.4*a, 0, -6); h.draai('kop', -9+1.2*a, 5, -10); h.gezicht = dict(dicht=1.); tr = K(t, (.68, 0), (.71, 1), (.75, 0)); h.paar('oor1', -24, 9); h.draai('oor1.L', -7*tr, 10*tr, 14*tr)
    for z, k in (('L', 1), ('R', -1)): h.draai('staart1.'+z, 16, k*8); h.draai('staart2.'+z, 10+2*s_(t+.3*k), k*10); h.draai('staart3.'+z, 6+2.5*s_(t+.2*k), k*6); h.draai('staart4.'+z, 3*s_(t+.1*k))
    h.vlam = .66+.03*a; h.gloed = .35+.55*a
HOUDING = dict(rust=rust, loop=loop, aanval=aanval, geraakt=geraakt, winst=winst, slaap=slaap)
ROOT = {b: None for b in ()}
def bak(rig, naam):
    """Zet een beweging om naar losse standen per tussenbeeld: IK blijft werken, veren zijn uitgerekend. Geeft per beeld de botstanden, het gezicht, de vlam en de snelheid van de staartpunten."""
    an = ANIM[naam]; n = an['n']*an['sub']; dt = 1/(an['fps']*an['sub']); rond = not an.get('eenmalig'); h = Pop(rig); B = rig.pose.bones; F = []; volg = [b.name for b in B if b.name in VEREN]
    for k in range(n): h.nul(); HOUDING[naam](h, k/n if rond else k/(n-1)); bpy.context.view_layer.update(); F.append(dict(basis={b.name: b.matrix_basis.copy() for b in B}, m={b.name: b.matrix.copy() for b in B}, gezicht=dict(h.gezicht), kijk=h.kijk, vlam=h.vlam, gloed=h.gloed, zweef=h.zweef, t=k/n))
    rel = {b: B[b].parent.bone.matrix_local.inverted() @ B[b].bone.matrix_local for b in volg}; L = {b: B[b].bone.length for b in volg}
    vooruit = V((0, -PASLENGTE/(n*dt), 0)) if naam == 'loop' else V()                                             # tijdens het lopen voelt de vacht de rijwind
    for b in volg:                                         # van romp naar punt: elk bot loopt achter zijn eigen gewenste stand aan
        hz, demp, hoogst = VEREN[b]; w = hz*math.tau; pr = B[b].parent.name; M = [F[k]['m'][pr] @ rel[b] @ F[k]['basis'][b] for k in range(n)]; tip = [m @ V((0, L[b], 0)) for m in M]; x, v = tip[0].copy(), V(); X = [None]*n; sub = 8
        for ronde in range(6 if rond else 1):
            for k in range(n):
                X[k] = x.copy(); k2 = (k+1) % n if rond else min(n-1, k+1)
                for j in range(sub): v += ((tip[k].lerp(tip[k2], (j+1)/sub)-x)*w*w-v*2*demp*w-vooruit*w*.05)*(dt/sub); x += v*(dt/sub)
        for k in range(n):
            o = M[k].translation; q = (tip[k]-o).rotation_difference(X[k]-o); hk = min(q.angle, math.radians(hoogst)); N = Matrix.Translation(o) @ (Matrix.Rotation(hk, 4, q.axis) if q.angle > 1e-5 else Matrix()) @ Matrix.Translation(-o) @ M[k]; F[k]['m'][b] = N; F[k]['basis'][b] = (F[k]['m'][pr] @ rel[b]).inverted() @ N
    for k in range(n):
        for z in 'LR': T = lambda i: F[i % n if rond else max(0, min(n-1, i))]['m'][f'staart4.{z}'] @ V((0, L[f'staart4.{z}'], 0)); F[k]['v'+z] = (T(k+1)-T(k-1))/(2*dt)+vooruit*.35
    return F
def toepassen(D, naam, f):
    """Zet één gebakken beeld op het model."""
    B = D['rig'].pose.bones; [setattr(B[b], 'matrix_basis', m) for b, m in f['basis'].items()]
    for k in D['leden'].data.shape_keys.key_blocks[1:]: k.value = f['gezicht'].get(k.name, 0)
    for e in D['ogen']: e['kijk_x'], e['kijk_z'] = f['kijk']; e.update_tag()
    for q in ('lijf', 'leden'): D[q]['gloed'] = f['gloed']; D[q].update_tag()
