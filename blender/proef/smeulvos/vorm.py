"""Smeulvos-proef: de vorm. Lijf, kop en poten zijn één gebeeldhouwde huid (afstandsveld), daaroverheen losse vachtplukken.
Assen: hij kijkt naar -Y, zijn linkerkant is +X, omhoog is +Z. 1 eenheid = 100 beeldpunten van de ontwerptekening."""
import bpy, math, numpy as np, openvdb
from mathutils import Vector as V, Matrix, noise
from mathutils.bvhtree import BVHTree
KANT = ((1, 'L'), (-1, 'R'))
A = lambda *q: np.array(q, np.float32)
eenheid = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
glad = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def ruis(P, s, z=0.): return np.array([noise.noise((p[0]*s[0]+z, p[1]*s[1], p[2]*s[2])) for p in P.tolist()], np.float32)
def kromme(ps, n):
    """Vloeiende lijn door punten (Catmull-Rom), n punten."""
    P = np.array(ps, float); P = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); u = np.linspace(0, len(ps)-1-1e-6, n); i = u.astype(int); t = (u-i)[:, None]; a, b, c, d = P[i], P[i+1], P[i+2], P[i+3]
    return .5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3)

# ================= skelet =================
BOT = {'wortel': ((0, 0, 0), (0, .5, 0), None), 'heup': ((0, .55, 1.72), (0, 1.2, 1.7), 'wortel'), 'buik': ((0, .55, 1.72), (0, -.1, 1.72), 'heup'), 'borst': ((0, -.1, 1.72), (0, -.75, 1.74), 'buik'),
       'nek': ((0, -.75, 1.74), (0, -1.15, 1.95), 'borst'), 'kop': ((0, -1.15, 1.95), (0, -1.9, 1.95), 'nek'), 'kaak': ((0, -1.4, 1.6), (0, -2.1, 1.44), 'kop'), 'kuif': ((0, -1.3, 2.4), (0, -1.05, 2.75), 'kop'),
       'nekpluk': ((0, -.7, 2.05), (0, -.1, 2.4), 'borst'), 'bef': ((0, -1.05, 1.5), (0, -1.2, .8), 'borst'), 'romppluk': ((0, 1.0, 1.95), (0, 1.55, 1.8), 'heup')}
LEDEN = dict(V=dict(blad=(.26, -.42, 2.12), schouder=(.47, -.82, 1.5), elleboog=(.62, -.34, 1.06), enkel=(.64, -.62, .36), bal=(.65, -.76, .1), punt=(.65, -1.0, .1)),
             A=dict(schouder=(.36, .92, 1.66), elleboog=(.52, .56, 1.1), enkel=(.52, 1.2, .62), bal=(.52, 1.08, .1), punt=(.52, .84, .1)))
OOR = [(.42, -1.22, 2.3), (.55, -1.1, 2.72), (.64, -.98, 3.12), (.7, -.86, 3.52)]
STAART = dict(L=[(.1, .45, 2.0), (.42, .72, 2.1), (.78, .95, 2.18), (1.05, 1.06, 2.4), (1.15, 1.06, 2.66)], R=[(-.1, .2, 2.02), (-.45, .36, 2.12), (-.85, .44, 2.26), (-1.1, .42, 2.55), (-1.15, .34, 2.86)])
for x, z in KANT:
    m = lambda p, x=x: (p[0]*x, p[1], p[2]); v, a = LEDEN['V'], LEDEN['A']
    BOT |= {f'blad.{z}': (m(v['blad']), m(v['schouder']), 'borst'), f'V1.{z}': (m(v['schouder']), m(v['elleboog']), f'blad.{z}'), f'V2.{z}': (m(v['elleboog']), m(v['enkel']), f'V1.{z}'), f'A1.{z}': (m(a['schouder']), m(a['elleboog']), 'heup'), f'A2.{z}': (m(a['elleboog']), m(a['enkel']), f'A1.{z}')}
    for q, l in (('V', v), ('A', a)):                     # de voet hangt aan de wortel, niet aan het been: hij blijft staan waar hij staat en IK buigt het been ernaartoe
        k = -1 if q == 'A' else 1; e, b, h = l['enkel'], l['bal'], l['elleboog']
        BOT |= {f'{q}voet.{z}': (m(b), m(l['punt']), 'wortel'), f'{q}mid.{z}': (m(b), m(e), f'{q}voet.{z}'), f'{q}ik.{z}': (m(e), m((e[0], e[1]+.2, e[2])), f'{q}mid.{z}'), f'{q}pool.{z}': (m((h[0]+.1, h[1]+k*1.2, h[2])), m((h[0]+.1, h[1]+k*1.4, h[2])), 'heup' if q == 'A' else 'borst')}
    BOT |= {f'oor{i+1}.{z}': (m(OOR[i]), m(OOR[i+1]), f'oor{i}.{z}' if i else 'kop') for i in range(3)}
    S = STAART[z]; BOT |= {f'staart{i+1}.{z}': (S[i], S[i+1], f'staart{i}.{z}' if i else 'heup') for i in range(4)}
    BOT |= {f'kraag.{z}': (m((.4, -.75, 1.8)), m((1.0, -.3, 1.8)), 'borst'), f'wang.{z}': (m((.5, -1.42, 1.85)), m((.9, -1.15, 1.95)), 'kop'), f'wenk.{z}': (m((.15, -1.95, 2.0)), m((.5, -1.8, 2.1)), 'kop')}
VLAMWORTEL = {z: STAART[z][-1] for z in 'LR'}

# ================= beeldhouwen =================
class Klei:
    """Verzamelt vormen (ronde kegels en ellipsoïden) en smelt ze met een zachte overgang k. Elke vorm hoort bij een bot; daar komen de gewichten uit."""
    def __init__(s): s.d = []
    def erbij(s, f, bot, k, af=False): s.d.append((f, bot, k, af))
    def kegel(s, bot, a, b, r1, r2, k=.12, plat=None, af=False):
        a, b = A(*a), A(*b); ab = b-a; n = float(ab @ ab)
        def f(P):
            t = np.clip((P-a) @ ab/n, 0, 1); q = P-a-t[:, None]*ab
            if plat: ax = eenheid(A(*plat[0])); q = q+np.outer(q @ ax, ax)*(1/plat[1]-1)
            return (np.linalg.norm(q, axis=1)-(r1+(r2-r1)*t))*(plat[1] if plat and plat[1] < 1 else 1)
        s.erbij(f, bot, k, af)
    def ei(s, bot, c, r, k=.12, draai=(0, 0, 0), af=False):
        c, r = A(*c), A(*r); M = np.array(Matrix.Rotation(math.radians(draai[2]), 3, 'Z') @ Matrix.Rotation(math.radians(draai[1]), 3, 'Y') @ Matrix.Rotation(math.radians(draai[0]), 3, 'X'), np.float32)
        def f(P): q = (P-c) @ M; a = np.linalg.norm(q/r, axis=1); return a*(a-1)/np.maximum(np.linalg.norm(q/r**2, axis=1), 1e-6)
        s.erbij(f, bot, k, af)
    def paar(s, soort, bot, *a, **kw):
        for x, z in KANT:
            m = lambda p: (p[0]*x, p[1], p[2])
            if soort == 'kegel': q = [m(a[0]), m(a[1]), *a[2:]]; w = dict(kw); w.get('plat') and w.update(plat=(m(kw['plat'][0]), kw['plat'][1])); s.kegel(bot+'.'+z if bot not in BOT else bot, *q, **w)
            else: w = dict(kw); d = kw.get('draai', (0, 0, 0)); w['draai'] = (d[0], d[1]*x, d[2]*x); s.ei(bot+'.'+z if bot not in BOT else bot, m(a[0]), a[1], **w)
    def veld(s, P):
        d = np.full(len(P), 9., np.float32)
        for f, _, k, af in s.d:
            e = f(P)
            if af: e = -e; h = np.maximum(k-np.abs(d-e), 0)/k; d = np.maximum(d, e)+h*h*k*.25
            else: h = np.maximum(k-np.abs(d-e), 0)/k; d = np.minimum(d, e)-h*h*k*.25
        return d
    def gewicht(s, P, zacht=.075):
        B = {}
        for f, b, k, af in s.d:
            if not af: e = f(P); B[b] = np.minimum(B[b], e) if b in B else e
        n = list(B); D = np.stack([B[b] for b in n], 1); W = np.exp(-(D-D.min(1, keepdims=True))/zacht); o = np.sort(W, 1)[:, -min(4, len(n))][:, None]; W[W < o] = 0; W[W < .03] = 0; return n, W/W.sum(1, keepdims=True)
    def huid(s, lo, hi, h):
        n = [int((b-a)/h)+1 for a, b in zip(lo, hi)]; ax = [np.arange(q, dtype=np.float32)*h+a for q, a in zip(n, lo)]; uit = np.empty(n, np.float32)
        for i in range(0, n[0], 24): X = np.stack(np.meshgrid(ax[0][i:i+24], ax[1], ax[2], indexing='ij'), -1).reshape(-1, 3); uit[i:i+24] = s.veld(X).reshape(-1, n[1], n[2])
        g = openvdb.FloatGrid(9.); g.copyFromArray(uit); g.transform = openvdb.createLinearTransform(h); p, q = g.convertToQuads(isovalue=0.); p = p+np.array(lo); 
        me = bpy.data.meshes.new('t'); me.from_pydata(p.tolist(), [], q[:, ::-1].tolist()); return me
def lijf():
    k = Klei(); v, a = LEDEN['V'], LEDEN['A']; B, H, P = 'borst', 'heup', 'buik'
    k.ei(B, (0, -.5, 1.62), (.42, .56, .47), .1); k.ei(B, (0, -.88, 1.6), (.33, .34, .4), .15); k.ei(P, (0, .12, 1.72), (.33, .6, .33), .2); k.ei(H, (0, .78, 1.72), (.35, .5, .31), .2); k.kegel(H, (0, .9, 1.78), (0, 1.22, 1.72), .24, .14, .15)
    k.kegel(B, (0, -.65, 1.98), (0, -.1, 2.0), .13, .1, .2); k.kegel(P, (0, -.1, 2.0), (0, .7, 1.98), .1, .1, .2)                                             # schoft en ruggengraat
    k.kegel('nek', (0, -.75, 1.74), (0, -1.25, 1.92), .4, .36, .2)
    # voorpoot: schouderblad, bovenarm met triceps, puntige elleboog, slanke onderarm
    k.paar('kegel', 'blad', (.28, -.42, 2.0), (.44, -.78, 1.55), .13, .2, .16, plat=((.9, 0, .4), .6)); k.paar('ei', 'blad', (.46, -.78, 1.52), (.2, .25, .28), .12)
    k.paar('kegel', 'V1', v['schouder'], v['elleboog'], .23, .15, .12); k.paar('ei', 'V1', (.57, -.44, 1.3), (.15, .2, .28), .12, draai=(-18, 0, 0)); k.paar('kegel', 'V2', (.62, -.36, 1.08), (.64, -.14, 1.12), .11, .035, .1)
    k.paar('kegel', 'V2', v['elleboog'], v['enkel'], .165, .1, .1); k.paar('ei', 'V2', (.63, -.45, .86), (.135, .16, .24), .1, draai=(-20, 0, 0)); k.paar('kegel', 'Vmid', v['enkel'], (.65, -.72, .17), .115, .13, .09)
    # achterpoot: grote dij, kuit, scherpe hak
    k.paar('ei', 'A1', (.38, .8, 1.5), (.24, .44, .46), .14, draai=(-30, 8, 0)); k.paar('kegel', 'A1', (.42, .8, 1.35), a['elleboog'], .3, .18, .14); k.paar('kegel', 'A2', a['elleboog'], a['enkel'], .185, .095, .1); k.paar('ei', 'A2', (.51, .86, .98), (.12, .24, .15), .1, draai=(-35, 0, 0))
    k.paar('kegel', 'A2', a['enkel'], (.52, 1.3, .7), .085, .04, .06); k.paar('kegel', 'Amid', a['enkel'], (.52, 1.11, .17), .1, .115, .08)
    for q, l in (('V', v), ('A', a)):                     # tenen: vier aparte kussens met een groef ertussen
        x, y = l['bal'][0], l['bal'][1]; g = 1 if q == 'V' else .9; k.paar('ei', q+'voet', (x, y-.02, .13), (.19*g, .2, .13), .08)
        for i, (dx, dy) in enumerate(((-.155, -.13), (-.055, -.2), (.055, -.2), (.155, -.13))): k.paar('ei', q+'voet', (x+dx*g, y+dy, .105), (.068, .14, .1), .018, draai=(0, 0, dx*90))
    # kop: smalle vossenschedel, wigvormige snuit, jukbeenderen
    K = 'kop'; k.ei(K, (0, -1.4, 2.0), (.52, .5, .42), .12); k.ei(K, (0, -1.64, 1.96), (.38, .33, .28), .15); k.paar('ei', K, (.33, -1.55, 1.79), (.24, .36, .2), .14, draai=(0, 0, 18)); k.kegel(K, (0, -1.72, 1.76), (0, -2.2, 1.6), .25, .105, .16, plat=((0, 0, 1), .84)); k.kegel(K, (0, -1.72, 1.98), (0, -2.24, 1.645), .15, .065, .1)
    k.paar('kegel', K, (.13, -1.93, 1.97), (.43, -1.76, 2.1), .07, .06, .1)                                                                             # wenkbrauwboog
    k.paar('kegel', K, (.34, -1.24, 2.1), (.47, -1.14, 2.34), .16, .08, .2); k.ei(K, (0, -1.3, 2.24), (.3, .36, .33), .22); k.kegel(K, (-.5, -1.2, 1.38), (.5, -1.2, 1.38), .1, .1, .05, af=True)               # ooraanzet; kaaklijn onder de wang los van de hals
    for x, z in KANT: f, *_ = oogas(x); c = V((OOGC[0]*x, *OOGC[1:])); k.kegel(K, tuple(c+f*.12), tuple(c+f*.6), .2, .23, .03, af=True)      # oogkas: hier nemen de oogleden het over
    return k
def kaak():
    k = Klei(); k.kegel('kaak', (0, -1.6, 1.56), (0, -2.03, 1.5), .19, .08, .1, plat=((0, 0, 1), .62)); k.paar('kegel', 'kaak', (.2, -1.5, 1.61), (.05, -1.99, 1.52), .08, .05, .08); return k

# ================= kleurvlakken: elk masker is een afstand, positief = binnen. Zo blijven randen haarscherp op elke vergroting =================
def scheuren():
    """Gloeiende barsten als gebroken lijnen: (lijst punten, breedte). Alleen links; rechts is het spiegelbeeld."""
    Z = [([(.7, -.86, 1.62), (.72, -.74, 1.42), (.76, -.6, 1.33), (.74, -.42, 1.17), (.72, -.2, 1.13)], .085), ([(.75, -.6, 1.32), (.76, -.68, 1.2)], .05), ([(.77, -.44, 1.0), (.79, -.5, .86), (.76, -.44, .76), (.77, -.56, .62), (.75, -.6, .46)], .075), ([(.77, -.47, .84), (.76, -.6, .78)], .045), ([(.6, -.72, .8), (.62, -.68, .66), (.68, -.7, .58)], .05),
         ([(.63, .42, 1.72), (.66, .58, 1.6), (.64, .8, 1.5), (.63, .95, 1.36), (.58, 1.12, 1.2)], .085), ([(.62, .72, 1.76), (.64, .84, 1.62), (.62, .82, 1.5), (.62, 1.0, 1.52)], .065), ([(.6, 1.0, .92), (.63, 1.06, .8), (.61, 1.14, .7), (.63, 1.12, .54), (.63, 1.08, .4)], .07), ([(.42, 1.15, .98), (.46, 1.26, .8), (.52, 1.22, .62), (.52, 1.2, .46)], .055)]
    return Z
def lijnveld(P, ps, r):
    """Afstand tot een gebroken lijn die in het midden dik is en naar de punten taps loopt."""
    d = np.full(len(P), -9., np.float32); L = [np.linalg.norm(np.subtract(b, a)) for a, b in zip(ps, ps[1:])]; T = sum(L); s0 = 0
    for a, b, l in zip(ps, ps[1:], L): a, b = A(*a), A(*b); t = np.clip((P-a) @ (b-a)/(l*l), 0, 1); s = (s0+t*l)/T; d = np.maximum(d, r*(1-np.abs(2*s-1)**2.2)+.004-np.linalg.norm(P-a-t[:, None]*(b-a), axis=1)); s0 += l
    return d
def vlakken(P, bot, extra=True):
    """Geeft (wit, rood, lava, lijn) voor punten in rust. bot: (n,) naam van het sterkste bot."""
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; r = ruis(P, (9, 9, 3)) if extra else 0; j = ruis(P, (3, 3, 3), 7.) if extra else 0; n = len(P); wit = np.full(n, -.5, np.float32); rood = wit.copy(); lava = wit.copy(); lijn = wit.copy(); is_ = lambda *q: np.isin(bot, [b+k for b in q for k in ('', '.L', '.R')])
    K = is_('kop', 'kaak', 'wang', 'wenk'); wang = 1.625+.62*np.clip(x-.09, 0, .22)+.3*np.clip(x-.31, 0, .5)+.02*r; wit = np.where(K & (y < -1.05), np.minimum(wang-z, -1.1-y), wit); rood = np.where(K, np.maximum(np.minimum(np.minimum(x-.5+.05*r+.35*(y+1.45), 2.12+.05*r-z), y+1.62), np.minimum(np.minimum(.11+.015*r-x, -1.93-y), z-1.56)), rood)
    b = np.abs(z-(2.07+.45*(x-.3))); rood = np.where(K & (y < -1.55), np.maximum(rood, np.minimum(.022-b-.08*np.abs(x-.33), .1-np.abs(x-.33))), rood)                                                    # rode veeg boven het oog
    B = is_('borst', 'nek', 'buik', 'heup', 'bef', 'blad'); wit = np.where(B, np.minimum(np.minimum(-.86-y, 1.72-z), .34-x)+.03*r, wit); rood = np.where(B, np.minimum(np.minimum(1.44+.05*r-z, y+.42), .95-y), rood)
    V_, A_ = is_('V1', 'V2', 'Vmid', 'Vvoet'), is_('A1', 'A2', 'Amid', 'Avoet'); rood = np.where(V_, .88+.16*r+.35*(y+.45)-z, np.where(A_, .74+.16*r+.1*(x-.5)-z, rood)); rood = np.where(A_ & (x < .36), np.maximum(rood, .98+.15*r-z), rood)
    voet = is_('Vvoet', 'Avoet', 'Vmid', 'Amid'); wit = np.where(voet, .215+.03*r-z, wit)
    for ps, b in scheuren(): lava = np.where(V_ | A_ | is_('blad', 'heup'), np.maximum(lava, lijnveld(A(1, 1, 1)*np.stack([x, y, z], 1), ps, b*1.25)+.012*r), lava)
    # ruit op het voorhoofd: |x|+|z| maat, geprojecteerd langs de kijkrichting
    ruit = .275-(x*1.55+np.abs(z-2.13)*.92); hart = .07-(x*1.55+np.abs(z-2.13)*.92); lava = np.where(K & (y < -1.5), np.maximum(lava, np.where(hart > 0, .028, ruit*.55)), lava)
    mond = np.abs(z-(1.515+.1*np.clip(x-.05, 0, .4)+.32*np.clip(x-.2, 0, .3)**1.3)); lijn = np.where(is_('kop', 'kaak') & (y < -1.62) & (x < .34) & (x > .0), .0135-mond, lijn)
    groef = np.min([np.abs(x-c) for c in (.545, .65, .755)], 0); lijn = np.where(is_('Vvoet') & (y < -.9) & (z > .03) & (z < .15), .016-groef, lijn); groef = np.min([np.abs(x-c) for c in (.425, .52, .615)], 0); lijn = np.where(is_('Avoet') & (y < .95) & (z > .03) & (z < .14), .015-groef, lijn)
    return np.stack([wit, rood, lava, lijn], 1)

# ================= verzamelen =================
class Vorm:
    """Alle punten met hun gewichten en eigenschappen. zone = (wit, rood, lava, lijn), tint = lichter/donkerder, soort: 0 vacht, 1 neus, 2 bek, 3 tong, 4 tand/nagel."""
    def __init__(s): s.v, s.f, s.n, s.w, s.zone, s.tint, s.soort = [], [], [], [], [], [], []; s.aantal = 0; s.lijndik = []
    def erbij(s, v, f, gew, zone, tint=0., soort=0, normaal=None):
        v = np.asarray(v, np.float32); n = len(v); s.v.append(v); s.lijndik += [1.]*(s.aantal-len(s.lijndik)); s.f += [[i+s.aantal for i in q] for q in f]; s.aantal += n; s.w += [gew]*n if isinstance(gew, dict) else gew
        s.zone.append(np.broadcast_to(np.asarray(zone, np.float32), (n, 4))); s.tint.append(np.broadcast_to(np.asarray(tint, np.float32), (n,))); s.soort.append(np.full(n, soort, np.float32)); s.n.append(np.zeros((n, 3), np.float32) if normaal is None else np.asarray(normaal, np.float32))
WIT, ROOD, PAARS, LAVA = (.5, -.5, -.5, -.5), (-.5, .5, -.5, -.5), (-.5,)*4, (-.5, -.5, .5, -.5)
def pluk(m, ps, br, gew, op, zone=PAARS, tint=0., dik=.32, n=10, mix=.45, spits=1.25, top=.32, lijn=1.):
    """Eén gestileerde vachtpluk: een gebogen blad met een kam in het midden dat in een punt uitloopt. mix: hoeveel hij de normaal van het lijf eronder leent (rustiger schaduw)."""
    P = kromme(ps, n); t = np.linspace(0, 1, n); T = eenheid(np.gradient(P, axis=0)); O = np.asarray(op, float); O = eenheid(O-T*(T @ O)[:, None]); S = np.cross(T, O); w = br*np.where(t < top, .62+.38*np.sin(t/top*math.pi/2), np.clip(1-np.clip((t-top)/(1-top), 0, 1)**spits, 0, 1)); w[-1] = .004
    prof = ((-1, 0), (-.5, .55), (0, 1), (.5, .55), (1, 0), (0, -.55)); v, nr = [], []
    for i in range(n):
        for a, b in prof: v.append(P[i]+S[i]*a*w[i]+O[i]*b*w[i]*dik); q = S[i]*a*.8+O[i]*(1 if b >= 0 else -1); nr.append(q/np.linalg.norm(q)*(1-mix)+O[i]*(mix if b >= 0 else -mix))
    k = len(prof); f = [[i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j] for i in range(n-1) for j in range(k)]; f += [list(range(k))[::-1], [(n-1)*k+j for j in range(k)]]
    tt = tint+np.repeat(.10*t-.07+.05*(t > .8), k)+np.tile([-.03, .0, .05, .0, -.03, -.1], n); m.erbij(v, f, gew, zone, tt, 0, eenheid(np.array(nr))); m.lijndik += [1.]*(m.aantal-len(v)-len(m.lijndik))+[lijn]*len(v)
def bouw(h=.028):
    m = Vorm(); rng = np.random.default_rng(4); K = lijf(); basis = {}
    def huid(k, lo, hi, soort=0):
        me = k.huid(lo, hi, h); b = len(me.vertices); P = np.empty(b*3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); N = np.empty(b*3, np.float32); me.vertices.foreach_get('normal', N); N = N.reshape(-1, 3); e = .012; N = eenheid(np.stack([k.veld(P+A(*[e*(i == j) for j in range(3)]))-k.veld(P-A(*[e*(i == j) for j in range(3)])) for i in range(3)], 1))
        n, W = k.gewicht(P); W[W < .02] = 0; sterk = np.array(n)[W.argmax(1)]; Z = vlakken(P, sterk); f = [list(p.vertices) for p in me.polygons]; gew = [{n[j]: float(q[j]) for j in np.nonzero(q)[0]} for q in W]; tint = .05*ruis(P, (2, 2, 2), 3.)+.03*ruis(P, (12, 5, 5), 9.); bpy.data.meshes.remove(me); return P, f, N, gew, Z, tint, sterk
    P, f, N, gew, Z, tint, sterk = huid(K, (-1.05, -2.45, -.02), (1.05, 1.5, 2.8)); 
    if (f and (lambda q: np.dot(np.cross(P[q[1]]-P[q[0]], P[q[2]]-P[q[0]]), N[q[0]]))(f[0]) < 0): f = [q[::-1] for q in f]
    tint[(np.abs(P[:, 0]) < .14) & (P[:, 1] < -1.9) & (P[:, 2] > 1.56)] -= .24
    m.erbij(P, f, gew, Z, tint, 0, N); boom = BVHTree.FromPolygons([tuple(p) for p in P.tolist()], f); Pl = P; m.klei = K; m.boom = boom
    J = huid(kaak(), (-.4, -2.35, 1.2), (.4, -1.2, 1.85)); fj = J[1]
    if (lambda q: np.dot(np.cross(J[0][q[1]]-J[0][q[0]], J[0][q[2]]-J[0][q[0]]), J[2][q[0]]))(fj[0]) < 0: fj = [q[::-1] for q in fj]
    zj = J[4].copy(); zj[:, 0] = .5; zj[:, 1] = -.5; zj[:, 3] = -.5; m.erbij(J[0], fj, {'kaak': 1}, zj, J[5]-.06, 0, J[2])
    def op_huid(p, d=(0, 0, 0)):                          # dichtstbijzijnde punt op de huid, met normaal en gewichten
        q, nr, i, _ = boom.find_nearest(V(p)); i0 = f[i][0]; return np.array(q), N[i0].astype(float), gew[i0], Z[i0], tint[i0]
    m.op_huid = op_huid
    # ----- neus, bek, tong, tanden
    def bol(c, r, bot, soort, zone=PAARS, tint=0, n=16):
        a = np.array([[math.sin(j/8*math.pi)*math.cos(i/n*math.tau), math.sin(j/8*math.pi)*math.sin(i/n*math.tau), math.cos(j/8*math.pi)] for j in range(9) for i in range(n)]); m.erbij(a*A(*r)+A(*c), [[j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n] for j in range(8) for i in range(n)], {bot: 1}, zone, tint, soort, eenheid(a/A(*r)))
    bol((0, -2.285, 1.66), (.085, .06, .06), 'kop', 1); bol((0, -2.27, 1.62), (.045, .05, .05), 'kop', 1, tint=-.2); bol((0, -1.75, 1.53), (.17, .32, .05), 'kaak', 2); bol((0, -1.78, 1.56), (.17, .34, .04), 'kop', 2, tint=-.1); bol((0, -1.86, 1.565), (.085, .2, .022), 'kaak', 3)
    for x, z in KANT: pluk(m, [(x*.095, -2.08, 1.57), (x*.095, -2.085, 1.545), (x*.093, -2.085, 1.515)], .02, {'kop': 1}, (0, -1, 0), dik=1, n=5); m.soort[-1][:] = 4; pluk(m, [(x*.072, -1.98, 1.52), (x*.072, -2.0, 1.56), (x*.07, -2.0, 1.6)], .019, {'kaak': 1}, (0, -1, 0), dik=1, n=5); m.soort[-1][:] = 4
    # ----- oren: schelp met dikte, naar buiten en voren open
    for x, z in KANT:
        nt, nq = 22, 15; As = kromme([(p[0]*x, p[1], p[2]) for p in OOR], nt); T = eenheid(np.gradient(As, axis=0)); nr0 = A(x*.66, -.74, .1); t = np.linspace(0, 1, nt); br = .37*np.clip(1-t**2.1, 0, 1)**.8*(.8+.2*np.sin(np.clip(t*3, 0, 1)*math.pi/2))+.006; diep = .17*np.sin(np.clip(t*1.1+.18, 0, 1)*math.pi)**.7+.01
        for binnen in (0, 1):
            v, nn, zo, tt, ge = [], [], [], [], []
            for i in range(nt):
                O = nr0-T[i]*(T[i] @ nr0); O /= np.linalg.norm(O); S = np.cross(T[i], O)*x                         # S wijst naar achteren/buiten
                for q in np.linspace(-1, 1, nq):
                    d = -diep[i]*(1-abs(q)**2.3); p = As[i]+S*q*br[i]*(1 if binnen else 1.04)+O*(d+(.012 if binnen else -.045*(1-q**8))); v.append(p); a = O*(1 if binnen else -1)+S*q*(-.75 if binnen else .9); nn.append(a); ge.append((lambda u: {f'oor{int(u)+1}.{z}': 1-(u-int(u))*.5, **({f'oor{int(u)+2}.{z}': (u-int(u))*.5} if int(u) < 2 else {})})(min(2.99, t[i]*3))); rand = .8-.1*t[i]
                    jag = .05*math.sin(q*23+x)+.04*math.sin(q*41); zo.append((-.5, (rand-abs(q))*br[i] if binnen else (.42+jag*1.4-t[i])*.6, -.5, -.5)); tt.append((-.04-.2*(1-abs(q))*(1-t[i]) if binnen else -.03)+.05*(q*(-1) > .5))
            g = [[i*nq+j, i*nq+j+1, (i+1)*nq+j+1, (i+1)*nq+j] for i in range(nt-1) for j in range(nq-1)]; g = g if (binnen == 1) == (x > 0) else [q[::-1] for q in g]; m.erbij(v, g, ge, zo, tt, 0, eenheid(np.array(nn)))
        for i, (a, b, c) in enumerate(((.14, .62, -.38), (.12, .7, -.12), (.1, .6, .14), (.08, .46, .36), (.1, .38, -.58), (.06, .3, .1))):   # crème pluizen in de schelp
            pa, pb = [kromme([(p[0]*x, p[1], p[2]) for p in OOR], 21)[int(u*20)] for u in (a, b)]; O = nr0; S = np.cross(eenheid(pb-pa), O)*x; pluk(m, [pa+S*c*.3-O*.06, (pa+pb)/2+S*c*.3+O*.02, pb+S*c*.16+O*.0], .085, {f'oor1.{z}': .7, f'oor2.{z}': .3}, O, WIT, .02-.03*(i % 2), .3, 8)
    # ----- oogleden en ogen staan in gezicht(); staarten: stelen met vacht
    for z in 'LR':
        S = kromme(STAART[z], 26); r = np.interp(np.linspace(0, 1, 26), (0, .12, .4, .85, 1), (.17, .12, .092, .08, .06)); nq = 12; T = eenheid(np.gradient(S, axis=0)); v, nn = [], []; w = np.array((0, 0, 1.)); ge = []
        for i in range(26):
            w = w-T[i]*(w @ T[i]); w /= np.linalg.norm(w); u = np.cross(w, T[i]); s4 = min(3.99, i/25*4); a, c = int(s4), s4-int(s4); q = {f'staart{a+1}.{z}': 1-max(0, c-.5), **({f'staart{a+2}.{z}': max(0, c-.5)} if a < 3 and c > .5 else {})}
            if i < 3: q = {'heup': .8-.25*i, f'staart1.{z}': .2+.25*i}
            for j in range(nq): d = u*math.cos(j/nq*math.tau)+w*math.sin(j/nq*math.tau); v.append(S[i]+d*r[i]); nn.append(d); ge.append(q)
        g = [[i*nq+j, i*nq+(j+1) % nq, (i+1)*nq+(j+1) % nq, (i+1)*nq+j] for i in range(25) for j in range(nq)]; tt = np.repeat(np.linspace(0, 1, 26), nq); zo = np.stack([np.full(26*nq, -.5), tt-.82+.05*np.sin(np.arange(26*nq)*2.4), np.full(26*nq, -.5), np.full(26*nq, -.5)], 1); m.erbij(v, g+[[25*nq+j for j in range(nq)]], ge, zo, -.02, 0, nn)
        for i in range(2, 21, 3):                         # korte plukken die met de steel meelopen
            for c in range(3): a = c*math.tau/3+i*1.3; u = np.cross(w, T[i]); u /= np.linalg.norm(u); w2 = np.cross(T[i], u); d = u*math.cos(a)+w2*math.sin(a); e = min(25, i+5); pluk(m, [S[i]+d*r[i]*.7, (S[i]+S[e])/2+d*r[i]*1.25, S[e]+d*r[e]*1.3], .05, ge[i*nq], d, ROOD if i > 19 else PAARS, .01, .3, 7, lijn=.25)
    # ----- grote plukken, met de hand geplaatst naar de tekening
    def zij(ps, x): return [(p[0]*x, p[1], p[2]) for p in ps]
    for x, z in KANT:
        KR = [  # kraag, achterste rij eerst zodat de voorste eroverheen valt
            ([(.2, -.62, 2.02), (.34, -.28, 2.3), (.42, .12, 2.42)], .15, .0), ([(.36, -.6, 1.95), (.62, -.22, 2.12), (.74, .16, 2.2)], .16, .02), ([(.44, -.62, 1.8), (.78, -.3, 1.9), (.98, .04, 1.9)], .16, .0), ([(.46, -.68, 1.62), (.78, -.42, 1.6), (1.0, -.16, 1.5)], .15, -.03), ([(.4, -.78, 1.46), (.68, -.6, 1.38), (.86, -.42, 1.2)], .13, -.05),
            ([(.28, -.95, 2.1), (.46, -.66, 2.32), (.6, -.34, 2.5)], .14, .04), ([(.4, -.95, 1.98), (.74, -.68, 2.12), (1.0, -.4, 2.22)], .15, .05), ([(.42, -.98, 1.82), (.86, -.76, 1.9), (1.2, -.52, 1.94)], .155, .04), ([(.42, -1.0, 1.66), (.82, -.84, 1.64), (1.13, -.64, 1.56)], .15, .02), ([(.36, -1.02, 1.52), (.64, -.92, 1.4), (.86, -.8, 1.22)], .13, -.02)]
        for ps, b, t in KR: pluk(m, zij(ps, x), b, {f'kraag.{z}': .75, 'borst': .25}, (x*.8, -.25, .75), PAARS, t, .34, 11)
        for ps, b, zo, t in (([(.4, -1.42, 2.06), (.66, -1.22, 2.18), (.9, -1.02, 2.28)], .12, ROOD, .06), ([(.44, -1.42, 1.94), (.72, -1.22, 1.98), (.94, -1.04, 1.98)], .115, ROOD, .03), ([(.42, -1.36, 1.8), (.64, -1.16, 1.76), (.8, -.98, 1.68)], .1, ROOD, -.02), ([(.4, -1.62, 1.76), (.62, -1.45, 1.87), (.78, -1.3, 2.0)], .075, WIT, .04), ([(.4, -1.6, 1.68), (.68, -1.42, 1.72), (.9, -1.26, 1.74)], .09, WIT, .02), ([(.34, -1.5, 1.6), (.54, -1.34, 1.57), (.7, -1.2, 1.53)], .075, WIT, -.03)): pluk(m, zij(ps, x), b, {f'wang.{z}': .7, 'kop': .3}, (x*.75, -.6, .3), zo, t, .32, 9)
        for ps, b, t in (([(.24, -1.02, 1.5), (.33, -1.16, 1.22), (.36, -1.12, .98)], .13, -.04), ([(.13, -1.06, 1.46), (.18, -1.26, 1.12), (.2, -1.22, .8)], .135, .0), ([(.34, -.92, 1.52), (.46, -1.02, 1.3), (.52, -.98, 1.1)], .11, -.07)): pluk(m, zij(ps, x), b, {'bef': .7, 'borst': .3}, (x*.25, -1, .1), WIT, t, .62, 10)
        for ps, b, w in (([(.12, .85, 1.98), (.18, 1.2, 1.98), (.22, 1.6, 1.84)], .15, 'romppluk'), ([(.24, .95, 1.86), (.32, 1.28, 1.8), (.36, 1.6, 1.64)], .14, 'romppluk')): pluk(m, zij(ps, x), b, {w: .7, 'heup': .3}, (x*.3, .1, 1), PAARS, .03, .34, 9)
        for ps, b, w in (([(.62, -.3, 1.16), (.64, -.12, 1.17), (.65, .06, 1.2)], .085, 'V2'), ([(.52, 1.2, .74), (.53, 1.33, .8), (.53, 1.46, .9)], .07, 'A2'), ([(.5, 1.05, 1.3), (.52, 1.25, 1.2), (.53, 1.4, 1.04)], .1, 'A1'), ([(.53, 1.0, 1.05), (.55, 1.2, .96), (.55, 1.34, .84)], .08, 'A2')): pluk(m, zij(ps, x), b, {f'{w}.{z}': 1}, (x*1, .2, .3), PAARS, 0, .5, 8)
        for i, u in enumerate((.2, .35, .5)): pluk(m, zij([(.36-u*.3, -1.4+u*.2, 2.42), (.4-u*.35, -1.2+u*.2, 2.6+.04*i), (.42-u*.4, -1.02+u*.2, 2.72+.05*i)], x), .06, {'kuif': .6, 'kop': .4}, (x*.3, -.6, .8), PAARS, .02, .35, 7)
    for ps, b, w, zo in (([(0, -.95, 2.12), (0, -.62, 2.38), (0, -.22, 2.56)], .15, 'nekpluk', PAARS), ([(0, -.6, 2.06), (0, -.22, 2.26), (0, .2, 2.32)], .14, 'nekpluk', PAARS), ([(0, -1.08, 1.5), (0, -1.32, 1.08), (0, -1.28, .66)], .16, 'bef', WIT), ([(0, .9, 2.0), (0, 1.28, 2.04), (0, 1.72, 1.92)], .16, 'romppluk', PAARS), ([(0, -1.5, 2.42), (0, -1.28, 2.62), (0, -1.02, 2.84)], .085, 'kuif', PAARS)): pluk(m, ps, b, {w: 1}, (0, -1, .1) if w == 'bef' else (0, -.4, 1), zo, .03, .6 if w == 'bef' else .36, 11)
    # ----- korte vacht: plukjes die met de haarrichting mee over het lijf liggen
    gekozen, tel = [], 0; volg = rng.permutation(len(Pl)); minaf = {'kop': .2, 'V2': .15, 'A2': .15, 'Vmid': 9, 'Amid': 9, 'Vvoet': 9, 'Avoet': 9}; cel = {}
    for i in volg:
        p = Pl[i]; b = sterk[i].split('.')[0]; d0 = minaf.get(b, .19)
        if d0 > 5 or p[2] < .34 or (b in ('kop', 'nek') and (p[1] < -1.42 or p[2] < 1.6)) or Z[i][2] > -.05: continue
        c = tuple(np.floor(p/.2).astype(int)); buur = [q for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1) for q in cel.get((c[0]+dx, c[1]+dy, c[2]+dz), ())]
        if any(np.sum((p-q)**2) < d0*d0 for q in buur): continue
        cel.setdefault(c, []).append(p); nr = N[i].astype(float); poot = b in ('V1', 'V2', 'A1', 'A2'); stroom = np.array((0, .45, -1.) if poot else (0, 1, .25) if b in ('kop', 'nek') else (0, 1, -.35)); stroom = stroom-nr*(stroom @ nr)
        if np.linalg.norm(stroom) < .15: continue
        stroom /= np.linalg.norm(stroom); stroom += np.cross(nr, stroom)*rng.uniform(-.28, .28); l = {'V2': .2, 'A2': .22, 'kop': .2}.get(b, .3)*rng.uniform(.85, 1.35); zo = np.where(np.abs(Z[i]) < .02, -.02, Z[i]).copy(); zo[3] = -.5; q, nq_, *_ = op_huid(p+stroom*l); pluk(m, [p-nr*.012, op_huid(p+stroom*l*.5)[0]+nr*.022, q+nq_*.036], l*.2, gew[i], nr, zo, float(tint[i])+rng.uniform(-.05, .05), .16, 6, .9, lijn=.12); tel += 1
    m.telling = dict(punten=m.aantal, plukjes=tel); return m

# ================= gezicht: ogen met oogleden =================
OOGR = .27; OOGC = (.262, -1.655, 1.845); OOGA = 45
def oogas(x):
    f = V((x*.42, -.9, .05)).normalized(); r = V((0, 0, 1)).cross(f).normalized()*-1; r = r if r.x*x > 0 else -r; u = r.cross(f)*(1 if r.cross(f).z > 0 else -1); return f, r, u      # vooruit, naar buiten, omhoog
def lidrand(a, stand):
    """Hoogte (graden) van boven- en onderlid bij azimut a; a > 0 is de buitenhoek. Buiten ligt hoger: de felle vossenblik."""
    s = a/OOGA; k = max(0, 1-s*s); sch = 18*s
    return dict(open=(sch+17*k**.75+9*s*k, sch-23*k**.8), wijd=(sch*.8+27*k**.7, sch*.8-26*k**.8), half=(sch+4*k, sch-20*k**.8), dicht=(sch*.7-11*k, sch*.7-11.5*k), blij=(sch*.3+19*k-15, sch*.3+18*k-15), knijp=(sch*1.2+3*k-3, sch*1.2+1*k-3))[stand]
STANDEN = ('open', 'wijd', 'half', 'dicht', 'blij', 'knijp')
def gezicht():
    """Oogleden als één object met vormsleutels, en de oogbollen. Geeft lijsten: leden {stand: punten}, vlakken, zones, tint; bollen."""
    uit = {s: [] for s in STANDEN}; F, zone, tint, N = [], [], [], []; bol = []; na, ne = 25, 9
    for x, z in KANT:
        f, r, u = oogas(x); C = V((OOGC[0]*x, OOGC[1], OOGC[2])); p = lambda a, e, R: C+R*(f*math.cos(math.radians(e))*math.cos(math.radians(a))+r*math.sin(math.radians(a))+u*math.sin(math.radians(e))*math.cos(math.radians(a)))
        for boven in (1, 0):
            n0 = len(uit['open'])
            for i in range(na):
                a = -72+144*i/(na-1)
                for j in range(ne):
                    t = j/(ne-1); dik = 1.0+.075*min(1, t*4)
                    for s in STANDEN: e = lidrand(max(-OOGA, min(OOGA, a)), s)[0 if boven else 1]; q = e+(80*(1 if boven else -1)-e)*t; uit[s].append(p(a, q, OOGR*dik))
                    P = uit['open'][-1]; zone.append((-.5 if boven else .4, .05 if abs(a) < 0 else -.5, -.5, ((.17+.05*max(-1, min(1, a/OOGA)))*(abs(a) < 62)-t if boven else .085*(abs(a) < OOGA)-t)*.3)); tint.append(.0 if boven else -.02); N.append((p(a, e+(80*(1 if boven else -1)-e)*t, 1)-C).normalized())
            F += [(lambda q: q if (boven == 1) == (x > 0) else q[::-1])([n0+i*ne+j, n0+(i+1)*ne+j, n0+(i+1)*ne+j+1, n0+i*ne+j+1]) for i in range(na-1) for j in range(ne-1)]
        n = 33; bv = [(p(-80+160*i/(n-1), -80+160*j/(n-1), OOGR), ((-80+160*i/(n-1))/OOGA, (-80+160*j/(n-1))/OOGA, float(x))) for i in range(n) for j in range(n)]; bol.append((bv, [(lambda q: q if x > 0 else q[::-1])([i*n+j, (i+1)*n+j, (i+1)*n+j+1, i*n+j+1]) for i in range(n-1) for j in range(n-1)], z))
    return uit, F, zone, tint, N, bol
