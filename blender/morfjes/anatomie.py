"""Herbruikbare lichamen, bewegingen en onderdelen. Een Morfje geeft gewrichten (gemeten in het ontwerp) en karakter op;
het skelet, de zes bewegingen en de poten die op de grond blijven komen hieruit. Eigen accenten zet je er daarna met h.bij(...) bovenop.

Assen: kijkt naar -Y, links van het Morfje is +X, omhoog is +Z, 1 eenheid = 100 px in het ontwerp, grond is z = 0. +x draaien = neus omlaag."""
import math
from mathutils import Matrix, Vector as V
s_, c_ = math.sin, math.cos

# ================= rekenen =================
def K(t, *ps):
    """Vloeiende kromme door (tijd, waarde)-punten, tijd 0..1. Werkt dus bij elk aantal frames."""
    if t <= ps[0][0]: return ps[0][1]
    for (a, x), (b, y) in zip(ps, ps[1:]):
        if t <= b: q = (t-a)/(b-a); q = q*q*(3-2*q); return x+(y-x)*q
    return ps[-1][1]
def glad(ps, n=12):
    """Vloeiende lijn (Catmull-Rom) door een paar punten: n punten, voor buis en lok."""
    P = [V(p) for p in ps]; P = [P[0]*2-P[1], *P, P[-1]*2-P[-2]]; L = []
    for i in range(n): u = i/(n-1)*(len(P)-3); j = min(int(u), len(P)-4); t = u-j; a, b, c, d = P[j:j+4]; L.append((b*2+(c-a)*t+(a*2-b*5+c*4-d)*t*t+(b*3-a-c*3+d)*t**3)*.5)
    return L
def krul(p, richting, lengte, bochten, as_=(1, 0, 0), n=14):
    """Pad dat vanaf p in 'richting' vertrekt en buigt. bochten: graden, of lijst graden die geleidelijk toenemen (oplopend = krul aan de punt, voor vlammen, golven, horens)."""
    b = bochten if isinstance(bochten, (list, tuple)) else [bochten]; p = V(p); d = V(richting).normalized(); as_ = V(as_).normalized(); L = [p.copy()]
    for i in range(n-1): d = Matrix.Rotation(math.radians(b[min(len(b)-1, i*len(b)//(n-1))]/(n-1)*len(b)), 3, as_) @ d; p = p+d*lengte/(n-1); L.append(p.copy())
    return L
def dikte(n, r0, r1, piek=.35, punt=.02):
    """Straal per punt: begint op r0, is bij 'piek' (0..1) r1 dik, loopt uit in een punt."""
    return [max(punt, r0+(r1-r0)*s_(i/(n-1)/piek*math.pi/2) if i/(n-1) < piek else r1*c_((i/(n-1)-piek)/(1-piek)*math.pi/2)**.8) for i in range(n)]
kant = ((1, '.L'), (-1, '.R'))                            # for x, z in kant: ... q = zij(x, punt)
def zij(x, p): return V((x*p[0], p[1], p[2]))
def spiegel(bot):
    for n, (a, b, p) in list(bot.items()):
        if n.endswith('.L') and n[:-2]+'.R' not in bot: bot[n[:-2]+'.R'] = ((-a[0], *a[1:]), (-b[0], *b[1:]), p[:-2]+'.R' if p and p.endswith('.L') else p)
    return bot
def keten(naam, punten, ouder):
    """Botten naam1, naam2, ... langs de punten (staart, oor, vlam, manen, tak). 'staart.L' geeft staart1.L, staart2.L en via spiegel ook rechts."""
    n, z = (naam[:-2], naam[-2:]) if naam[-2:] in ('.L', '.R') else (naam, ''); L = {}
    for i, (a, b) in enumerate(zip(punten, punten[1:])): L[f'{n}{i+1}{z}'] = (tuple(a), tuple(b), ouder); ouder = f'{n}{i+1}{z}'
    return L
def schakels(BOT, naam): n, z = (naam[:-2], naam[-2:]) if naam[-2:] in ('.L', '.R') else (naam, ''); L = []; [L.append(f'{n}{i}{z}') for i in range(1, 12) if f'{n}{i}{z}' in BOT]; return L
def veren(BOT, naam, hz=2.6, demp=.35, hoek=24, vanaf=2):
    """NAVEER-regels voor een keten, naar de punt toe losser. Eén 'naam' zonder .L/.R doet beide kanten."""
    U = {}
    for z in ('', '.L', '.R'):
        for i, b in enumerate(schakels(BOT, naam+z)):
            if i+1 >= vanaf: U[b] = (hz*.93**i, demp*.95**i, hoek*(1+.25*i))
    return U

# ================= vormen =================
def lok(m, mat, bot, pad, breed, dik=.4, piek=.35, begin=.4, op=(0, 0, 1), n=14, rond=12, extra=0, punt=.02):
    """Eén taps toelopende lok: vlam, haarlok, golf, pluk, horen, tak. pad: punten; breed: grootste straal; dik: platheid; begin: deel van breed aan de basis."""
    P = glad(pad, n) if len(pad) < n else [V(p) for p in pad]; R = dikte(len(P), breed*begin, breed, piek, punt); m.buis(mat, bot, P, [(r, max(punt, r*dik)) for r in R], rond, op=op, extra=extra)
def vlam(m, mat, bot, pad, breed, tongen=3, dik=.55, op=(0, 1, 0), heet=-.45, n=16):
    """Levende vlam (materiaal in GLOED): geel hart onderin, rode rand en punt, met losse tongen aan de buitenkant."""
    P = glad(pad, n) if len(pad) < n else [V(p) for p in pad]; N = len(P); warm = lambda i: heet-.95*(i/(N-1))**1.3-(.5 if i == 0 else 0); lok(m, mat, bot, P, breed, dik, .42, .3, op, N, 18, [warm(i) for i in range(N)])
    for j in range(tongen):
        i = int(N*(.3+.42*j/max(1, tongen-1))); t = (P[min(N-1, i+1)]-P[i-1]).normalized(); w = V(op); w = (w-t*w.dot(t)).normalized(); u = w.cross(t)*(1 if j % 2 else -1); r = dikte(N, breed*.3, breed, .42)[i]; a = P[i]+u*r*.55; L = breed*(1.5-.25*j); lok(m, mat, bot, [a, a+u*L*.32+t*L*.4, a+u*L*.42+t*L*.95], r*.42, dik, .3, .8, op, 8, 8, [warm(i)-.12-.05*q for q in range(8)])
def poot(m, mat, botten, gewrichten, stralen, extra=0, n=14):
    """Poot langs de gewrichten met een vloeiende spiervorm. botten: (boven, onder, voet); stralen: één per gewricht (straal of (breed, diep))."""
    P = glad(gewrichten, 3*len(gewrichten)-1); G = [V(q) for q in gewrichten]; R = []; T = lambda r: r if isinstance(r, tuple) else (r, r)
    for i in range(len(P)): u = i/(len(P)-1)*(len(G)-1); j = min(int(u), len(G)-2); a, b = T(stralen[j]), T(stralen[j+1]); R.append(tuple(a[q]+(b[q]-a[q])*(u-j) for q in (0, 1)))
    m.buis(mat, lambda p: list(botten), P, R, n, op=(0, 1, 0), extra=extra)
def voet(m, mat, bot, midden, maat, tenen=3, teen=None, teenmaat=.3, extra=.08):
    """Voet als platte bol op de grond, met tenen of nagels vooraan. midden: (x, y); maat: (breed, lang, hoog)."""
    x, y = midden; b, l, h = maat; m.bol(mat, bot, (x, y, h*.95), (b, l, h), n=18, extra=extra)
    for i in range(tenen): q = (i-(tenen-1)/2)/max(1, tenen-1)*2; r = b*teenmaat; m.bol(teen or mat, bot, (x+q*b*.68, y-l*(.86-.2*q*q), r*.95+.01), (r, r*1.25, r), n=10, extra=extra+.08)
def pluk(m, mat, bot, a, b, r, dik=.5, op=(0, 0, 1), extra=0, zak=.12):
    """Pluk vacht of stekel van a naar b."""
    a, b = V(a), V(b); L = (b-a).length; lok(m, mat, bot, [a, a.lerp(b, .5)-V((0, 0, zak*L)), b], r, dik, .25, .85, op, 7, 8, extra)
def plaat(m, mat, bot, a, b, breed, dik=.22, op=(0, 0, 1), rand=None, extra=0):
    """Harde plaat, schub of steen van a naar b met een kantige punt; rand: materiaal voor de lichte bovenrand."""
    a, b = V(a), V(b); R = [(breed*q, max(.02, breed*dik*w)) for q, w in ((.55, .7), (.95, 1), (1, 1), (.72, .8), (.06, .2))]; P = [a.lerp(b, t) for t in (0, .22, .5, .78, 1)]; m.buis(mat, bot, P, R, 6, op=op, extra=extra)
    if rand: w = V(op); t = (b-a).normalized(); w = (w-t*w.dot(t)).normalized(); m.buis(rand, bot, [p+w*breed*dik*.75 for p in P[1:]], [(r[0]*.4, r[1]*.45) for r in R[1:]], 6, op=op, extra=extra+.1)
def blad(m, mat, bot, a, b, breed, nerf=None, op=(0, -.5, .8), boog=.15, dik=.05, extra=.08, n=9):
    """Blad van a naar b met een nerf in het midden."""
    a, b = V(a), V(b); L = (b-a).length; t = (b-a).normalized(); w = V(op); w = (w-t*w.dot(t)).normalized(); P = [a.lerp(b, i/(n-1))+w*boog*L*s_(i/(n-1)*math.pi) for i in range(n)]; u = t.cross(w)
    m.buis((lambda p: nerf if abs((p-a).dot(u)) < .05 else mat) if nerf else mat, bot, P, [(r, dik if r > .06 else .02) for r in dikte(n, breed*.2, breed, .45)], 20, op=w, extra=extra)
def vlies(m, mat, bot, wortel, rand, ribben=5, dik=.04, inham=.16, zoom=None, n=5, rib=.16, basis=-.2):
    """Vin of zwemvlies tussen een wortellijn en een randlijn, met ribben en een geschulpte rand. zoom: materiaal van de lichte buitenrand."""
    N = ribben*4+1; A, B = glad(wortel, N), glad(rand, N); vs, ex = [], []; f = []; M = []
    def punt(i, j): t = j/n; g = abs(s_(i/(N-1)*ribben*math.pi)); return A[i].lerp(B[i], t*(1-inham*g*t*t))
    for kant_ in (1, -1):
        for i in range(N):
            for j in range(n+1): p = punt(i, j); du = punt(min(N-1, i+1), j)-punt(max(0, i-1), j); dv = punt(i, min(n, j+1))-punt(i, max(0, j-1)); w = du.cross(dv); w = w.normalized() if w.length > 1e-6 else V((0, 0, 1)); vs.append(p+w*kant_*dik*(1-.7*j/n)); g = abs(c_(i/(N-1)*ribben*math.pi)); ex.append(basis+.42*j/n+rib*(g > .93)-.06*(g < .4))
    q = lambda k, i, j: k*N*(n+1)+i*(n+1)+j
    for k in (0, 1):
        for i in range(N-1):
            for j in range(n): f.append([q(k, i, j), q(k, i+1, j), q(k, i+1, j+1), q(k, i, j+1)][::1 if k else -1]); M.append(zoom if zoom and j == n-1 else mat)
    for i in range(N-1): f += [[q(0, i, n), q(0, i+1, n), q(1, i+1, n), q(1, i, n)], [q(0, i, 0), q(1, i, 0), q(1, i+1, 0), q(0, i+1, 0)]]; M += [zoom or mat, mat]
    for i in (0, N-1):
        for j in range(n): f.append([q(0, i, j), q(0, i, j+1), q(1, i, j+1), q(1, i, j)]); M.append(mat)
    m.erbij(vs, f, M, bot, ex)
def bos(m, mat, bot, midden, maat, aantal=9, r=.3, zaad=1, extra=0, donker=None):
    """Bladerdak, mos of schuim: een kussen van overlappende bolletjes; onderkant donkerder."""
    import random; R = random.Random(zaad); C = V(midden)
    for i in range(aantal): a = i*2.4; q = ((i+.5)/aantal)**.5; p = C+V((c_(a)*q*maat[0], s_(a)*q*maat[1], (1-q*q)**.5*maat[2])); z = r*(.8+.4*R.random()); m.bol(mat, bot, p, (z, z, z*.72), n=10, extra=lambda v, p=p, z=z: extra+.16*(v.z-p.z)/z)
    if donker: m.bol(donker, bot, C-V((0, 0, maat[2]*.1)), (maat[0]*.95, maat[1]*.95, max(.08, maat[2]*.35)), n=18, extra=extra)

# ================= gezichten =================
def oogset(stijl, lijn, wit, donker, midden, licht, lid=None):
    """Alle oog-instellingen voor een soort: globals().update(oogset('vos', ...)). Materialen: oogl/r, irisl/r, glansl/r (ogen() maakt ze)."""
    P = dict(
        vos=((7, 5), dict(open=['NN.....', 'NNNNN..', 'NCDDCNN', 'NBCDCBN', '.NNNNN.'], half=['.......', 'NNNN...', 'NNNNNNN', 'NBCDCBN', '.NNNNN.'], dicht=['.......', '.......', 'L.....L', 'LL...LL', '.LLLLL.'], blij=['.......', '.LLLLL.', 'LL...LL', 'L.....L', '.......'], knijp=['LL.....', '..LLL..', '....LLL', '..LLL..', 'LL.....'])),
        rond=((6, 6), dict(open=['.NNNN.', 'NWDDDN', 'NDDDDN', 'NBDDBN', 'NBCCBN', '.NNNN.'], half=['......', 'NNNNNN', 'NDDDDN', 'NBCCBN', '.NNNN.', '......'], dicht=['......', '......', 'N....N', 'NN..NN', '.NNNN.', '......'], blij=['......', '.NNNN.', 'NN..NN', 'N....N', '......', '......'], knijp=['NN....', '.NNN..', '...NN.', '...NN.', '.NNN..', 'NN....'])),
        streng=((6, 4), dict(open=['NNN...', 'NCDNNN', 'NBDDCN', '.NNNN.'], half=['......', 'NNNNNN', 'NBDDCN', '.NNNN.'], dicht=['......', 'N....N', 'NN..NN', '.NNNN.'], blij=['.NNNN.', 'NN..NN', 'N....N', '......'], knijp=['NN....', '..NNN.', '..NNN.', 'NN....'])))[stijl]
    d = {k: ('oog'+e, 'iris'+e, 'glans'+e) for k, e in (('L', 'l'), ('R', 'r'))}; return dict(OOGDELEN=d, OOGMAAT=P[0], OOGPATROON=P[1], OOGSPIEGEL=True, OOGKLEUR=' '.join((lijn, wit, donker, midden, licht, lid or lijn)))
def oogkleuren(lijn, iris, licht='ffffff'):
    return {n+e: k for e in 'lr' for n, k in (('oog', ' '.join([lijn]*5)), ('iris', f'{lijn} {iris} {iris} {iris} {iris}'), ('glans', ' '.join([licht]*5)))}
def ogen(m, x, z, breed, hoog, draai=.45, uit=-.03, scheef=0, bot='kop'):
    """Ogen op de huid van de kop (m.lijf van de kop moet net gemaakt zijn). scheef: graden, buitenhoek omhoog."""
    for k, e in ((1, 'l'), (-1, 'r')):
        D = Matrix.Rotation(k*draai, 3, 'Z') @ Matrix.Rotation(-k*math.radians(scheef), 3, 'Y'); C = m.voor(k*x, z, uit); m.bol('oog'+e, bot, C, (breed, .09, hoog), D, 16); m.bol('iris'+e, bot, C+D@V((0, -.05, 0)), (breed*.72, .07, hoog*.78), D, 14); m.bol('glans'+e, bot, C+D@V((-breed*.25, -.12, hoog*.3)), (breed*.18, .03, hoog*.2), D, 8)

# ================= lichamen =================
class Viervoeter:
    """Vos, wolf, hert, schildpad: alles op vier poten. Geef de gewrichten van de linkerkant.
    borst, heup, nek, kop, kruin: (y, z). voor en achter: vier punten (x, y, z): schouder/heup, elleboog/knie, pols/hak, teen.
    buik: hoogte van de onderkant van het lijf. gang: 'draf' (licht, schuine paren) of 'stap' (zwaar, vier tellen).
    zwaar 0..1: minder stuiteren en springen, meer gewicht. aanval: 'sprong', 'ram' of 'stamp'. winst: 'sprong', 'steiger' of 'brul'. slaap: 'plat' of 'opgerold'.
    kin: hoogte van de kopbasis in de slaap."""
    def __init__(s, borst, heup, nek, kop, kruin, voor, achter, buik, gang='draf', zwaar=0, stap=None, til=None, aanval='sprong', winst='sprong', slaap='plat', kin=.5, extra=None):
        s.borst, s.heup, s.nek, s.kop, s.kruin, s.voor, s.achter, s.buik, s.gang, s.zwaar, s.aanval, s.winst, s.slaap, s.kin = borst, heup, nek, kop, kruin, [V(p) for p in voor], [V(p) for p in achter], buik, gang, zwaar, aanval, winst, slaap, kin; s.L = s.voor[0].z; s.stap = stap or s.L*(.62 if gang == 'draf' else .5); s.til = til or s.L*(.24 if gang == 'draf' else .17); ym, zm = (borst[0]+heup[0])/2, (borst[1]+heup[1])/2; s.half = abs(borst[0]-heup[0])/2; t = lambda p: tuple(p)
        s.BOT = {'wortel': ((0, 0, 0), (0, 0, .5), None), 'lijf': ((0, ym, zm), (0, ym, zm+.6), 'wortel'), 'borst': ((0, ym, zm), (0, *borst), 'lijf'), 'heup': ((0, ym, zm), (0, *heup), 'lijf'), 'nek': ((0, *nek), (0, *kop), 'borst'), 'kop': ((0, *kop), (0, *kruin), 'nek')}
        for (a, b, v), p, o in ((('boven', 'onder', 'voorpoot'), s.voor, 'borst'), (('dij', 'scheen', 'achterpoot'), s.achter, 'heup')): s.BOT |= {a+'.L': (t(p[0]), t(p[1]), o), b+'.L': (t(p[1]), t(p[2]), a+'.L'), v+'.L': (t(p[2]), t(p[3]), b+'.L')}
        s.BOT |= extra or {}; spiegel(s.BOT); s.VOETEN = [v+z for v in ('voorpoot', 'achterpoot') for z in ('.L', '.R')]
        def pool(p): u = (p[2]-p[0]).normalized(); q = p[1]-p[0]; q = q-u*q.dot(u); return q
        a, b = pool(s.voor), pool(s.achter); s.pv = a.normalized() if a.length > .04 else V((0, 1, 0)); s.pa = b.normalized() if b.length > .04 else V((0, -1, 0))
    def poten(s, h, voor=((0, 0, 0),)*2, achter=((0, 0, 0),)*2, pv=(0, 0), pa=(0, 0)):
        """Zet de vier voeten neer: per kant (links, rechts) een verschuiving vanaf de ruststand (x naar buiten, y naar achteren, z omhoog), en hoeveel graden de tenen omlaag wijzen."""
        for i, (x, z) in enumerate(kant):
            a, b = V(voor[i]), V(achter[i]); h.been('boven'+z, 'onder'+z, 'voorpoot'+z, zij(x, s.voor[2]+a), zij(x, s.pv), pv[i]); h.been('dij'+z, 'scheen'+z, 'achterpoot'+z, zij(x, s.achter[2]+b), zij(x, s.pa), pa[i])
    def kop_op(s, dz, doel):                              # hoeveel graden moet de nek omlaag zodat de kopbasis op hoogte 'doel' komt?
        dy, d = s.nek[0]-s.kop[0], s.kop[1]-s.nek[1]; L = math.hypot(dy, d); return math.degrees(math.atan2(d, dy)-math.asin(max(-.95, min(.95, (doel-s.nek[1]-dz)/L))))
    def beweeg(s, h, naam, k, n):
        d, L, z, Z = h.draai, s.L, s.zwaar, 1-.6*s.zwaar; f = k/n*math.tau; t = k/max(1, n-1)
        if naam == 'rust':                                # ademen, om zich heen kijken, knipperen
            a = (1-c_(2*f))/2; u = k/n; h.schuif('lijf', z=-.022*L*(1-a)); h.maat('borst', 1+.025*a, 1, 1+.02*a); q = K(u, (.18, 0), (.32, 1), (.46, 1), (.56, 0), (.66, -.8), (.8, -.8), (.94, 0)); d('nek', z=9*q, x=-1.5*a); d('kop', z=15*q, y=5*q, x=1.5*a); s.poten(h); b = round(n*.13), round(n*.6); h.ogen = 'dicht' if k in b else 'half' if k == b[1]-1 else 'open'
        elif naam == 'loop':
            u = k/n; duty = .56 if s.gang == 'draf' else .7
            def stap(q): q %= 1; return V((0, s.stap*(q/duty-.5), 0)) if q < duty else V((0, s.stap*(.5-(r := (q-duty)/(1-duty))*r*(3-2*r)), s.til*s_(r*math.pi)))
            if s.gang == 'draf': h.schuif('lijf', z=L*(.05*Z*c_(2*f+.5)-.03)); d('lijf', x=2.2*Z*s_(2*f+.4)); d('borst', z=-5*s_(f), y=2*s_(f)); d('heup', z=5*s_(f), y=-2*s_(f)); d('nek', x=2+3*Z*s_(2*f+1), z=3*s_(f)); d('kop', x=-3*Z*s_(2*f+.6), z=2*s_(f)); F = [stap(u+q) for q in (0, .5, .5, 0)]
            else: h.schuif('lijf', x=.035*L*s_(f), z=L*(.022*c_(2*f)-.03)); d('lijf', y=3.5*s_(f), x=1.4*s_(2*f), z=2*c_(f)); d('borst', y=1.5*s_(f-.6)); d('heup', y=-1.5*s_(f-.6)); d('nek', x=2+3*s_(2*f+.7), z=3*s_(f+.4)); d('kop', x=-2*s_(2*f+.4), y=-3*s_(f)); F = [stap(u+q) for q in (.75, .25, 0, .5)]
            p = [26*s_(math.pi*min(1, q.z/s.til)) if q.z > .02*L else 0 for q in F]; s.poten(h, F[:2], F[2:], p[:2], p[2:])
        elif naam == 'aanval' and s.aanval == 'sprong':   # inveren, afzetten, gestrekt door de lucht, landen
            y = L*K(t, (0, 0), (.24, .3), (.5, -.55), (.66, -.95), (.82, -.6), (1, 0)); h.schuif('wortel', y=y); h.zweef = L*Z*K(t, (.26, 0), (.36, .3), (.5, .62), (.62, .3), (.7, 0)); d('lijf', x=K(t, (0, 0), (.24, 8), (.38, -17), (.52, 2), (.66, 14), (.82, 4), (1, 0))); h.schuif('lijf', z=L*K(t, (0, 0), (.24, -.27), (.38, 0), (.6, 0), (.7, -.2), (1, 0)))
            d('borst', x=K(t, (.2, 0), (.38, -8), (.62, 8), (.8, 0))); d('heup', x=K(t, (.2, 0), (.38, 10), (.55, -10), (.75, 6), (1, 0))); d('nek', x=K(t, (0, 0), (.24, 14), (.4, 6), (.62, 16), (.85, 0))); d('kop', x=K(t, (0, 0), (.24, -16), (.45, -6), (.62, -14), (.85, 0)))
            v = (0, K(t, (0, 0), (.24, -.3), (.4, -.42), (.6, -.35), (.72, -.1), (1, 0))*L, L*K(t, (.24, 0), (.36, .3), (.5, .34), (.66, 0))); a = (0, K(t, (0, 0), (.24, -.3), (.4, .42), (.55, .5), (.72, .1), (1, 0))*L, L*K(t, (.3, 0), (.45, .08), (.58, .34), (.72, .12), (.8, 0))); s.poten(h, (v, v), (a, a), (K(t, (.24, 0), (.38, -20), (.6, 10), (.7, 0)),)*2, (K(t, (.24, 0), (.4, 60), (.58, 45), (.72, 0)),)*2)
            h.ogen = 'half' if t < .3 else 'open'; h.snuit = 'dicht' if t < .3 else 'groot' if t < .8 else 'open'
        elif naam == 'aanval' and s.aanval == 'ram':      # schrap zetten, kop omlaag, met het hele gewicht erin
            y = L*K(t, (0, 0), (.25, .32), (.5, -.55), (.62, -.85), (.78, -.7), (1, 0)); h.schuif('wortel', y=y); d('lijf', x=K(t, (0, 0), (.25, -6), (.5, 9), (.62, 13), (.8, 2), (1, 0))); h.schuif('lijf', z=L*K(t, (0, 0), (.25, -.16), (.5, .02), (.62, -.06), (1, 0))); d('nek', x=K(t, (0, 0), (.25, 12), (.5, 22), (.62, 26), (.85, -4), (1, 0))); d('kop', x=K(t, (0, 0), (.25, 10), (.55, 14), (.66, -10), (1, 0)))
            v = (0, L*K(t, (0, 0), (.25, -.32), (.42, -.3), (.55, 0)), L*K(t, (.25, 0), (.4, .22), (.55, 0))); a = (0, L*K(t, (0, 0), (.25, -.32), (.45, .35), (.62, .4), (.8, .1), (1, 0)), L*K(t, (.62, 0), (.74, .12), (.86, 0))); s.poten(h, (v, v), (a, a)); h.ogen = 'half' if t < .6 else 'knijp' if t < .72 else 'open'; h.snuit = 'dicht' if t < .62 else 'groot' if t < .9 else 'open'
        elif naam == 'aanval' or (naam == 'winst' and s.winst == 'steiger'):   # op de achterpoten en met een klap neer
            if naam == 'aanval': u = K(t, (0, -.12), (.18, -.25), (.46, 1), (.56, .95), (.68, -.3), (.82, -.12), (1, 0)); h.schuif('wortel', y=L*K(t, (.2, 0), (.5, -.1), (.68, -.42), (.82, -.38), (1, 0))); klap = K(t, (.6, 0), (.68, 1), (.85, .3), (1, 0))
            else: q = (k/n*2) % 1; u = K(q, (0, -.18), (.3, .8), (.55, .85), (.85, 0), (1, -.18)); klap = K(q, (0, .5), (.15, 0), (.85, 0), (1, .5))
            g = 24*max(0, u); d('lijf', x=-g+7*max(0, -u)); h.schuif('lijf', z=s_(math.radians(g))*s.half*.92-L*.2*max(0, -u), y=.12*L*max(0, u)); d('nek', x=10*max(0, u)+8*klap); d('kop', x=8*max(0, u)-6*klap); q = f*2; w = lambda i: (.05*L*max(0, u), -.16*L*max(0, u), L*max(0, u)*(.5+.09*s_(q+i*2.4))); s.poten(h, (w(0), w(1)), pv=(30*max(0, u),)*2); h.ogen = ('half' if u < 0 else 'open') if naam == 'aanval' else 'blij'; h.snuit = 'groot' if naam == 'winst' or t > .35 and t < .85 else 'dicht' if t < .2 else 'open'
        elif naam == 'geraakt':                           # schok naar achteren, inzakken, van zich afschudden
            h.schuif('wortel', y=L*Z*K(t, (0, .15), (.18, .38), (.45, .3), (1, 0))); d('lijf', x=Z*K(t, (0, -8), (.18, -13), (.45, 4), (.7, 1), (1, 0)), y=K(t, (0, 3), (.18, 7), (.42, -6), (.66, 4), (.85, 0))); h.schuif('lijf', z=L*K(t, (0, 0), (.18, -.04), (.42, -.16), (1, 0))); d('nek', x=K(t, (0, -8), (.18, -14), (.45, 14), (.75, 4), (1, 0)), z=K(t, (0, 6), (.18, 12), (.42, -9), (.66, 6), (.85, 0))); d('kop', x=K(t, (0, -10), (.18, -14), (.45, 12), (.75, 3), (1, 0)), y=K(t, (0, 8), (.18, 14), (.42, -12), (.66, 7), (.85, 0)))
            v = (.02*L, -.12*L*K(t, (0, .6), (.18, 1), (.45, 0)), L*Z*K(t, (0, .1), (.18, .2), (.45, 0))); s.poten(h, (v, v)); h.ogen = 'knijp' if t < .6 else 'half' if t < .8 else 'open'; h.snuit = 'groot' if t < .4 else 'dicht' if t < .85 else 'open'
        elif naam == 'winst' and s.winst == 'sprong':     # twee sprongen, voorpoten omhoog
            u = (k/n*2) % 1; q = K(u, (0, -.6), (.22, .4), (.45, 1), (.68, .5), (.88, -.3), (1, -.6)); r = max(0, q); h.zweef = .5*L*Z*r; h.schuif('lijf', z=.24*L*min(0, q)+.05*L*r); d('lijf', x=-13*r, y=(5 if k < n/2 else -5)*r, z=(9 if k < n/2 else -9)*r); d('nek', x=-8*r+8*min(0, q)*-1); d('kop', x=-6*r); v = (.02*L, -.2*L*r, .3*L*r); a = (0, .14*L*r, .08*L*r); s.poten(h, (v, v), (a, a), (25*r,)*2, (40*r,)*2); h.ogen = 'blij'; h.snuit = 'groot'
        elif naam == 'winst':                             # brul: borst vooruit, kop in de lucht, dan stampen
            u = k/n; q = K(u, (0, 0), (.15, -.5), (.35, 1), (.7, 1), (.9, 0)); r = max(0, q); d('lijf', x=-9*r+4*max(0, -q)); h.schuif('lijf', z=L*(.06*r-.12*max(0, -q))); d('nek', x=-20*r+10*max(0, -q), z=4*s_(3*f)*r); d('kop', x=-14*r+6*max(0, -q), y=4*s_(4*f)*r); st = lambda i: (0, -.08*L*r, .2*L*max(0, s_(2*f+i*math.pi))*r); s.poten(h, (st(0), st(1))); h.ogen = 'blij'; h.snuit = 'groot' if q > 0 else 'dicht'
        elif naam == 'slaap':                             # gaat liggen: buik op de grond, kin op de poten
            a = (1-c_(f))/2; dz = -(s.buik-.03); h.schuif('lijf', z=dz); h.maat('heup', 1+.03*a, 1, 1+.035*a); h.maat('borst', 1+.02*a, 1, 1+.025*a); g = s.kop_op(dz, s.kin); ro = s.slaap == 'opgerold'; d('nek', x=g-1.2*a, z=48*ro); d('kop', x=-g+8, y=-6, z=(30 if ro else 12))
            if ro: d('borst', z=20); d('heup', z=-18)
            v = (-.04*L, -.3*L, 0); b = (.05*L, -.12*L, 0); s.poten(h, (v, v), (b, b)); h.ogen = 'dicht'; h.snuit = 'dicht'

class Rob:
    """Zeehond en verwanten: rechtop op voorvinnen, lijf en staart erachter. Punten (y, z), behalve vin: drie punten (x, y, z) schouder, midden, punt.
    romp: draaipunt van het lijf; borst: onderkant borst; kop: kopbasis; heup, staart, eind: naar achteren. zwaar 0..1. Beweegt als een golf van voor naar achter."""
    def __init__(s, romp, borst, kop, kruin, heup, staart, eind, vin, zwaar=0, slaapkop=.5, extra=None):
        s.zwaar, s.H, s.slaapkop, s.borst, s.kop = zwaar, kruin[1], slaapkop, borst, kop; v = [tuple(p) for p in vin]
        s.BOT = {'wortel': ((0, 0, 0), (0, 0, .5), None), 'romp': ((0, *romp), (0, *borst), 'wortel'), 'borst': ((0, *borst), (0, *kop), 'romp'), 'kop': ((0, *kop), (0, *kruin), 'borst'), 'heup': ((0, *romp), (0, *heup), 'wortel'), 'staart': ((0, *heup), (0, *staart), 'heup'), 'staarteind': ((0, *staart), (0, *eind), 'staart'), 'vin.L': (v[0], v[1], 'borst'), 'vintip.L': (v[1], v[2], 'vin.L')}; s.BOT |= extra or {}; spiegel(s.BOT); s.VOETEN = []
    def beweeg(s, h, naam, k, n):
        d, p, Z = h.draai, h.paar, 1-.55*s.zwaar; u = s.H/3.7; f = k/n*math.tau; t = k/max(1, n-1)
        if naam == 'rust':
            a = (1-c_(2*f))/2; w = k/n; q = K(w, (.18, 0), (.32, 1), (.46, 1), (.56, 0), (.66, -.9), (.8, -.9), (.94, 0)); h.maat('borst', 1+.02*a, 1+.02*a, 1+.01*a); d('borst', x=-1.5*a, z=5*q); d('kop', x=1.5*a, y=6*q, z=17*q); p('vin', y=1.5*a); d('heup', z=3*s_(f)); d('staart', z=5*s_(f-.8), x=2*s_(2*f)); d('staarteind', z=8*s_(f-1.5), x=4*s_(2*f-1)); b = round(n*.13), round(n*.6); h.ogen = 'dicht' if k in b else 'half' if k == b[1]-1 else 'open'
        elif naam == 'loop':                              # vinnen reiken en trekken, de golf loopt door tot in de staart
            s1, c1 = s_(f), c_(f); d('romp', x=-6*Z*s1+1); d('borst', x=-6*Z*s_(f-.5)); d('kop', x=10*Z*s_(f-.35)+1, z=3*s1); d('heup', x=-8*Z*s_(f-1.7)+3); d('staart', x=-12*Z*s_(f-2.3)); d('staarteind', x=-16*s_(f-2.9)); h.schuif('wortel', y=-.12*u*s_(f+.7)); p('vin', x=6*s1, y=-22*Z*max(0, s1)+3, z=-12-28*c1); p('vintip', y=-18*max(0, s_(f-.5))+3, z=-9*c_(f-.6)); h.maat('wortel', 1-.025*c1, 1+.05*c1, 1-.025*c1); h.zweef = .11*u*Z*max(0, s_(f-.4))
        elif naam == 'aanval':                            # oprichten en met het hele lijf vooruit slaan
            h.schuif('wortel', y=u*K(t, (0, 0), (.22, .45), (.5, -.75), (.62, -1), (.8, -.5), (1, 0))); h.zweef = u*Z*K(t, (.24, 0), (.36, .7), (.48, 1.05), (.62, .2), (.68, 0)); d('romp', x=K(t, (0, 0), (.22, -9), (.36, -20), (.5, 0), (.62, 14), (.8, 0))); d('borst', x=K(t, (0, 0), (.22, -10), (.36, 4), (.52, 26), (.64, 24), (.82, 0))); d('kop', x=K(t, (0, 0), (.22, 10), (.4, 8), (.58, -14), (.82, 0))); d('heup', x=K(t, (0, 0), (.22, -8), (.38, 13), (.6, -10), (.85, 0))); d('staart', x=K(t, (0, 0), (.22, -16), (.4, 22), (.62, -22), (.85, 0))); d('staarteind', x=K(t, (0, 0), (.24, -14), (.44, 26), (.66, -28), (.9, 0)))
            p('vin', y=K(t, (0, 0), (.22, 5), (.38, -30), (.6, 0), (1, 0)), z=K(t, (0, 0), (.22, -16), (.45, 38), (.64, 24), (.85, 0))); p('vintip', y=K(t, (.2, 0), (.38, -18), (.6, 2)), z=K(t, (.2, 0), (.46, 22), (.8, 0))); h.ogen = 'half' if t < .3 else 'open'; h.snuit = 'dicht' if t < .28 else 'groot' if t < .8 else 'open'
        elif naam == 'geraakt':
            h.schuif('wortel', y=u*Z*K(t, (0, .3), (.2, .65), (.5, .4), (1, 0))); d('romp', x=Z*K(t, (0, -9), (.2, -15), (.6, -3), (.8, 1), (1, 0))); d('borst', x=K(t, (0, -8), (.2, -12), (.55, 3), (1, 0))); d('kop', x=K(t, (0, -12), (.2, -18), (.55, 9), (1, 0)), y=K(t, (0, 6), (.2, 12), (.42, -9), (.64, 6), (.85, 0)), z=K(t, (0, 8), (.2, 13), (.42, -6), (.7, 0))); d('heup', x=K(t, (0, 9), (.2, 12), (.6, 2), (1, 0))); d('staart', x=K(t, (0, 14), (.2, 22), (.6, -3), (1, 0))); d('staarteind', x=K(t, (0, 10), (.25, 24), (.6, -6), (1, 0))); p('vin', y=K(t, (0, -20), (.2, -30), (.7, -4), (1, 0)), z=K(t, (0, -22), (.2, -32), (.7, -6), (1, 0))); h.zweef = .15*u*Z*K(t, (0, .7), (.2, 1), (.4, 0)); h.ogen = 'knijp' if t < .65 else 'half' if t < .85 else 'open'; h.snuit = 'groot' if t < .4 else 'dicht' if t < .85 else 'open'
        elif naam == 'winst':                             # opveren en met de vinnen klappen
            w = (k/n*2) % 1; q = K(w, (0, -.6), (.2, .5), (.45, 1), (.7, .4), (.88, -.3), (1, -.6)); r = max(0, q); h.zweef = .75*u*Z*r; e = 1+.09*q; h.maat('wortel', 1/e**.5, 1/e**.5, e); d('romp', x=-15*r); d('borst', x=-7*r); d('kop', x=8*r, y=(6 if k < n/2 else -6)*r); d('heup', x=15*r); d('staart', x=17*r); d('staarteind', x=14*s_(2*f)); kl = s_(4*f); p('vin', y=-38*r-10*kl*r+4, z=-12*r); p('vintip', y=-14*r+18*kl*r); h.ogen = 'blij'; h.snuit = 'groot'
        elif naam == 'slaap':                             # laat zich zakken, kop op de vinnen, staart eromheen
            a = (1-c_(f))/2; dy, dz = s.borst[0]-s.kop[0], s.kop[1]-s.borst[1]; L = math.hypot(dy, dz); g = math.degrees(math.atan2(dz, dy)-math.asin(max(-.95, min(.95, (s.slaapkop-s.borst[1])/L)))); d('borst', x=g-a, z=-24); d('kop', x=-g+6, y=6, z=-20); d('heup', z=34); d('staart', z=38); d('staarteind', z=30); p('vin', x=-g*.8, z=-20); h.maat('romp', 1+.03*a, 1, 1+.04*a); h.maat('heup', 1+.03*a, 1, 1+.04*a); h.ogen = 'dicht'; h.snuit = 'dicht'

def deinen(h, BOT, naam, k, n, graden=6, as_='y', slagen=1, fase=.7, begin=0):
    """Golf door een keten, elke schakel iets later: staart, manen, wier, takken. Telt op bij wat er al staat."""
    f = k/n*math.tau
    for i, b in enumerate(schakels(BOT, naam)): h.bij(b, **{as_: graden*(1+.35*i)*s_(slagen*f-fase*i+begin)})
def flakker(h, BOT, naam, k, n, groot=1, wild=1, begin=0):
    """Vuur: de schakels flakkeren in hun eigen ritme. groot: 1 = gewoon, .5 = bijna uit, 1.5 = laait op."""
    f = k/n*math.tau; S = schakels(BOT, naam); a, b = (3, 4) if n > 9 else (2, 3)
    for i, q in enumerate(S): h.bij(q, x=wild*4*(i+1)*c_(a*f+begin+i), y=wild*5*(i+1)*s_((a if i % 2 else b)*f+begin-.8*i))
    if S: h.maat(S[0], *(groot*(1+.05*wild*g(b*f+begin)) for g in (s_, c_, s_)))
STANDAARD = dict(rust=dict(n=16, fps=7, richtingen=8), loop=dict(n=8, fps=11, richtingen=8), aanval=dict(n=10, fps=15, eenmalig=True), geraakt=dict(n=8, fps=13, eenmalig=True), winst=dict(n=12, fps=11), slaap=dict(n=8, fps=4))
