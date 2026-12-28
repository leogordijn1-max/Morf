"""Bouwt het Fluisterbos en schrijft alles wat de game nodig heeft naar game/public/wereld/.

blender -b --factory-startup -P blender/fluisterbos/wereld.py -- <alles|snel> [map voor controlebeelden]
  alles : modellen, grond, licht (Cycles), plaatsing, .blend en controlebeelden
  snel  : zonder licht bakken; het vorige licht blijft staan
De hoofdpersoon staat apart in blender/held/held.py.
Coordinaten: Blender x = rechts, y = weg van de camera. In de game wordt dat (x, hoogte, -y).
"""
import bpy, sys, os, math, json, time, numpy as np
from mathutils import Vector
HIER = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HIER)); sys.path.insert(0, HIER)
A = sys.argv[sys.argv.index('--')+1:]; MODUS = A[0] if A else 'alles'; KIJK = A[1] if len(A) > 1 else None
UIT = os.path.join(ROOT, 'game', 'public', 'wereld'); os.makedirs(UIT, exist_ok=True)

def bewaar(naam, a):                                     # a: rij 0 = onder
    h, w = a.shape[:2]; im = bpy.data.images.new(naam, w, h, alpha=True); p = np.ones((h, w, 4), np.float32); p[..., :a.shape[2]] = a; im.pixels.foreach_set(p.ravel()); im.filepath_raw = os.path.join(UIT, naam); im.file_format = 'PNG'; im.save(); return im


# ================= indeling =================
bpy.ops.wm.read_factory_settings(use_empty=True)
import kunst, stof
from kunst import ruis, tint, H, GROEN, STEEN
T00 = time.time(); sc = bpy.context.scene; rng = np.random.default_rng(42); BX, BY = 40, 66; X0, Y0 = -20, -3
PLEK = dict(start=(0, 6, 4.4), kruising=(.5, 18, 3.8), ruine=(-11, 19, 5), kring=(11.2, 17.5, 4.6), wei=(-2, 35, 5.2), oever=(7.3, 36, 3.6), berken=(-12, 36, 5.2), plein=(0, 48.5, 7), geheim=(15.4, 28.3, 2.7), donker=(10.6, 7.2, 3.3), altaar=(-10.4, 8.4, 2.9))
PAD = [[(0, 0), (0, 6), (-1, 11), (1, 14), (.5, 18)], [(.5, 18), (-4, 16.8), (-8, 18.4), (-11, 19)], [(.5, 18), (4, 19.4), (8, 18.4), (11, 17.5)], [(.5, 18), (1.6, 22.5), (1, 24.6), (1, 29.4), (0, 31.5), (-2, 35)], [(-2, 35), (3, 36.6), (7, 36)], [(-2, 35), (-6.5, 37.2), (-12, 36)], [(-2, 35), (-3.2, 39.5), (-.6, 43), (0, 47)], [(.1, 7.2), (3.4, 8.5), (6.8, 6.9), (10.6, 7.2)]]
SLUIP = [[(1.2, 24.2), (4.6, 24.3), (8.2, 26.2)], [(10.6, 7.2), (13.6, 9.4), (13, 12.2), (11.8, 14.8)], [(-1, 12), (-4.4, 12.6), (-7.6, 11), (-10.4, 8.4)]]          # smalle doorgang zonder zichtbaar pad
BEEK = [(13, 37), (12.3, 33), (10.4, 29), (6, 27.6), (1, 27), (-6, 28.2), (-12, 26.6), (-21, 28.5)]
STAP = [(8.55+i*.93, 26.75+i*.5) for i in range(6)]
def seg(px, py, L):
    d = np.full(np.shape(px), 1e9)
    for (a, b), (c, e) in zip(L, L[1:]): t = np.clip(((px-a)*(c-a)+(py-b)*(e-b))/((c-a)**2+(e-b)**2), 0, 1); d = np.minimum(d, np.hypot(px-a-t*(c-a), py-b-t*(e-b)))
    return d
def gl(L):                                                # Catmull-Rom, zodat paden en beek vloeiend lopen
    P = [L[0]]+list(L)+[L[-1]]; uit = []
    for i in range(1, len(P)-2):
        p = [np.array(q, float) for q in P[i-1:i+3]]
        for t in np.linspace(0, 1, 7)[:-1]: uit.append(tuple(.5*(2*p[1]+(p[2]-p[0])*t+(2*p[0]-5*p[1]+4*p[2]-p[3])*t*t+(3*p[1]-p[0]-3*p[2]+p[3])*t**3)))
    return uit+[tuple(L[-1])]
PAD, SLUIP, BEEK = [gl(p) for p in PAD], [gl(p) for p in SLUIP], gl(BEEK)
_n = {}
def N(px, py, f, s):
    if s not in _n: _n[s] = np.random.default_rng(s).random((90, 90))
    g = _n[s]; u, v = (np.asarray(px, float)+40)/f, (np.asarray(py, float)+20)/f; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u-i, v-j; a, b = a*a*(3-2*a), b*b*(3-2*b); i, j = i % 89, j % 89
    return (g[i, j]*(1-a)+g[i+1, j]*a)*(1-b)+(g[i, j+1]*(1-a)+g[i+1, j+1]*a)*b
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def paddist(x, y): return np.minimum.reduce([seg(x, y, p) for p in PAD])+.55*(N(x, y, 1.1, 5)-.5)
def water(x, y):                                          # <0 is water
    d = seg(x, y, BEEK)-1.35; d = np.minimum(d, np.hypot((x-13)/1.1, (y-37.2)/.95)-3.6); d = np.minimum(d, np.hypot(x-10.9, y-28.7)-2.45); return d+.6*(N(x, y, 1.4, 9)-.5)
def open_(x, y):                                          # <0 is begaanbaar terrein, >0 is bos
    d = np.minimum.reduce([np.hypot(x-a, y-b)-r for a, b, r in PLEK.values()]); d = np.minimum(d, paddist(x, y)-1.7); d = np.minimum(d, np.minimum.reduce([seg(x, y, q) for q in SLUIP])-1.0); return d+1.1*(N(x, y, 2.2, 6)-.5)
def hoogte(x, y):
    o, p, w = open_(x, y), paddist(x, y), water(x, y); vlak_ = ss(-1.5, 3, o); h = .32*(N(x, y, 5, 1)-.5)+.12*(N(x, y, 1.8, 2)-.5)
    h = h+vlak_*(.35+1.5*N(x, y, 4, 7))*ss(.5, 3.5, w)*ss(0, 6, o); h = h-.1*(1-ss(.4, 1.1, p))*ss(.2, 1.4, w)
    h = h+1.15*ss(40.2, 43.6, y+.8*np.sin(x*.5))*ss(3.5, 6, np.hypot(x-13, y-37)); h = h+.5*np.exp(-((x+11)**2+(y-19.5)**2)/12)      # plein ligt hoger, ruine op een heuveltje
    h = h+3.1*ss(40.4, 41.2, y)*ss(8.4, 10.2, x)*(1-ss(40.3, 43.6, y)*.35)                                                # rotswand bij de waterval
    return np.where(w < 1, h*ss(.1, 1, w)+(.02-.75*(1-ss(-.9, .25, w)))*(1-ss(.1, 1, w)), h)

# ================= grond: mesh + geschilderde pixeltextuur =================
T = .5; nx, ny = int(BX/T)+1, int(BY/T)+1; gy, gx = np.mgrid[0:ny, 0:nx]; wx, wy = X0+gx*T, Y0+gy*T; HG = hoogte(wx, wy)
def hg(x, y): u, v = (x-X0)/T, (y-Y0)/T; i, j = min(nx-2, max(0, int(u))), min(ny-2, max(0, int(v))); a, b = u-i, v-j; return float((HG[j, i]*(1-a)+HG[j, i+1]*a)*(1-b)+(HG[j+1, i]*(1-a)+HG[j+1, i+1]*a)*b)
PX = 16; W, Hh = BX*PX, BY*PX; yy, xx = np.mgrid[0:Hh, 0:W]; px, py = X0+(xx+.5)/PX, Y0+(yy+.5)/PX
def schilder():
    r = np.random.default_rng(5); o, p, w = open_(px, py), paddist(px, py), water(px, py); fijn = r.random((Hh, W)); streep = np.repeat(r.random((Hh, W//3+1)), 3, 1)[:, :W]
    GRAS = [H(x) for x in ('2f5a2c', '3d6e30', '4f8235', '66983a', '80ad40', '9cc04a', 'b8cf5a')]; AARDE = [H(x) for x in ('4a3428', '5f4531', '77593b', '8f6f48', 'a68657', 'bb9d69')]; BOS = [H(x) for x in ('1a2f2b', '213c30', '2b4a34', '385a37', '4a6a38')]; ZAND = [H(x) for x in ('4b4a3c', '66614a', '857c5c', 'a59a70')]
    v = .2+.42*N(px, py, 3.2, 21)+.3*N(px, py, .8, 22)+.2*(streep-.5)+.1*(fijn-.5); k = tint(GRAS, np.clip(v, 0, .99))
    s = np.clip(o/1.6+.5+.35*(streep-.5), 0, 1); d = s > .5; k[d] = tint(BOS, np.clip(.15+.6*N(px, py, 1.2, 23)+.3*(streep-.5), 0, .99))[d]; blad = d & (fijn > .985); k[blad] = H('8a6a35')
    pr = p+.32*(streep-.5)+.15*(fijn-.5); m = pr < .85; av = .5+.35*(N(px, py, 1.3, 24)-.5)*2*.8-.25*ss(.35, .85, pr)+.16*(streep-.5); k[m] = tint(AARDE, np.clip(av, 0, .99))[m]
    for _ in range(900):                                  # steentjes in het pad
        i, j = r.integers(3, Hh-4), r.integers(3, W-4)
        if p[i, j] < .75 and w[i, j] > .4: q = r.uniform(.45, .75); k[i:i+2, j:j+3] = tint(STEEN, q); k[i-1, j:j+3] = AARDE[0]
    for cx, cy, R in ((-11, 19.4, 3.7), (0, 47.5, 4.6)):  # oude tegelvloeren
        h = np.hypot(px-cx, py-cy)+1.6*(N(px, py, 1.1, 31)-.5); rij = np.floor(py/.75).astype(int); kol = np.floor((px+(rij % 2)*.55)/1.1).astype(int); vx, vy = (px+(rij % 2)*.55)/1.1 % 1, py/.75 % 1; hs = np.random.default_rng(9).random((200, 200))[rij % 200, kol % 200]
        t = (h < R) & (hs > .16+.5*ss(R-2, R, h)); vo = t & ((vx < .07) | (vy < .1)); k[t] = tint(STEEN, np.clip(.38+.28*hs+.18*(vy-.5)+.12*(streep-.5), 0, .99))[t]; k[vo] = GRAS[0]; ms = t & (N(px, py, .5, 32) > .7); k[ms] = GRAS[2]
    ring = np.abs(np.hypot(px-11.2, py-17.5)-2.7) < .28+.1*(streep-.5); k[ring] = tint([H(x) for x in ('2f6a50', '3f8a62', '6fc08a')], np.clip(.3+.6*fijn, 0, .99))[ring]
    oe = (w < .55+.3*(streep-.5)); k[oe] = tint(ZAND, np.clip(.75-.55*ss(.5, -.6, w)*0-.5*(1-ss(-.8, .5, w))+.2*(streep-.5), 0, .99))[oe]
    ste = (np.abs(np.gradient(hoogte(px[::4, ::4], py[::4, ::4]), axis=0))*4 > .85).repeat(4, 0).repeat(4, 1) & (w > .2); k[ste] = tint(STEEN, np.clip(.25+.5*N(px, py, .6, 33)+.25*(streep-.5), 0, .99))[ste]
    return k.astype(np.float32)
grond_im = bpy.data.images.new('grond', W, Hh); _g = np.ones((Hh, W, 4), np.float32); _g[..., :3] = schilder(); grond_im.pixels.foreach_set(_g.ravel()); grond_im.pack()   # alleen voor de controlebeelden
bewaar('stof.png', stof.maak())
v = np.stack([wx, wy, HG], -1).reshape(-1, 3); f = [(j*nx+i, j*nx+i+1, (j+1)*nx+i+1, (j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)]; gm = bpy.data.meshes.new('grond'); gm.from_pydata(v.tolist(), [], f); [setattr(q, 'use_smooth', True) for q in gm.polygons]
u = gm.uv_layers.new(name='UV'); li = np.empty(len(gm.loops), np.int32); gm.loops.foreach_get('vertex_index', li); u.data.foreach_set('uv', np.stack([(v[:, 0]-X0)/BX, (v[:, 1]-Y0)/BY], -1)[li].astype(np.float32).ravel())

# velden een keer uitrekenen en daarna opzoeken: scheelt minuten bij duizenden planten
_gy, _gx = np.mgrid[0:(BY+12)*8, 0:(BX+8)*8]; _mx, _my = X0-4+(_gx+.5)/8, Y0-6+(_gy+.5)/8
def opzoek(f):
    G = f(_mx, _my); return lambda x, y: float(G[min(G.shape[0]-1, max(0, int((y-Y0+6)*8))), min(G.shape[1]-1, max(0, int((x-X0+4)*8)))])
Fo, Fw, Fp = opzoek(open_), opzoek(water), opzoek(paddist)
# ================= plaatsing =================
atlas = kunst.maak_atlas(os.path.join(UIT, 'atlas.png')); BIB = kunst.bibliotheek(); INST = []; BOTS = []
def zet(m, x, y, s=1., r=0., z=None, bots=0, l=1.): INST.append([m, round(float(x), 2), round(float(y), 2), round((hg(x, y) if z is None else z), 3), round(float(s), 2), round(float(r), 2), round(float(l), 2)]); bots and BOTS.append([round(float(x), 2), round(float(y), 2), round(bots, 2)])
KEI = (4.6, 46.8)                                         # hier slaapt de Oude Mospantser
zet('fluisterboom', 0, 55.2, 1, 0, None, 0); [BOTS.append([a, b, r]) for a, b, r in ((0, 55.2, 2.7), (-2.6, 54, 1.4), (2.6, 54, 1.4), (-1.4, 52.7, .8), (1.5, 52.7, .8))]
zet('poort', -6.2, 52.2, 1, .12); BOTS += [[-8.6, 52.4, 1.3], [-3.9, 52.4, 1.2]]
zet('boog', 0, 10.4, 1.05, 0, None); BOTS += [[-1.65, 10.4, .5], [1.65, 10.4, .5]]
zet('brug', 1, 27, 1, 0, .06)
for i, (x, y) in enumerate(STAP): zet('stapsteen', x, y, .95, i*.1, -.3)
for m, x, y, s, r in (('pilaar1', -14.2, 21.8, 1, .1), ('pilaar3', -11.6, 22.8, 1, -.1), ('pilaar1', -8.4, 22., 1, .05), ('pilaar2', -14.8, 18.2, 1, .2), ('pilaar2', -7.6, 17.1, 1, -.2), ('runesteen', -11, 21.2, 1.35, 0)): zet(m, x, y, s, r, None, .55)
for i in range(9):
    h = i/9*6.283+.35; x, y = 11.2+math.cos(h)*2.75, 17.5+math.sin(h)*2.75
    if i in (1, 4, 7): zet('glim1', x, y, 1, 0, None, .4)
    elif not (2.6 < h < 3.7): zet('glim2' if i % 2 else 'pad1', x, y, .95, .3*i % 1-.4)
zet('kist', 15.9, 29.2, 1, -.15, None, .6); zet('stam', -4.3, 34, 1, .25, None, 0); BOTS += [[-5.3, 33.7, .5], [-4.3, 34, .5], [-3.3, 34.2, .5]]; zet('stronk', 2.6, 20.4, 1, 0, None, .6); zet('stronk', -13.6, 34.2, .9, 1, None, .55); zet('stam', 13.6, 20.8, .9, -.3, None, 0); BOTS += [[13, 21, .5], [14.2, 20.6, .5]]
zet('runesteen', -2.4, 45.2, 1, 0, None, .4); zet('runesteen', 2.4, 45.2, 1, .1, None, .4)
for x, y, s in ((9.4, 40.9, 1.3), (11.1, 41.4, 1.15), (15., 41.4, 1.2), (17, 40.8, 1.4), (10.1, 40.0, .7), (16.2, 39.9, .7)): zet('steen4', x, y, s, x, hg(x, y-.9)*.4-.1, 1.1*s)
for x, y in ((11.2, 39.8), (15.1, 39.6), (9.4, 38.6), (16.6, 38), (9.3, 34.3)): zet('steen1', x, y, .9, x, -.35)
WSTEEN = [(-4.6, 27.6, .85), (-5.7, 28.4, .6), (-9.4, 27.1, .75), (4.6, 27.9, .7), (11.7, 32.2, .8), (12.7, 33.3, .55)]   # keien midden in de stroom: hier splitst het water
for i, (x, y, s) in enumerate(WSTEEN): zet('steen1' if i % 2 else 'steen2', x, y, s, i*1.3, -.30, 0, 1.05)
# ruine: muren achter en links, een omgevallen zuil en een echte tegelvloer
zet('muur1', -13.4, 23.7, 1, .06); zet('muur2', -8.7, 23.9, .95, -.08); zet('muur2', -16.3, 19.6, .9, 1.35); zet('pilaarlig', -7.3, 20.4, .95, .5); BOTS += [[-14.7, 23.7, .5], [-13.4, 23.7, .5], [-12.1, 23.7, .5], [-9.9, 23.9, .5], [-8.7, 23.9, .5], [-7.6, 23.9, .5], [-16.3, 18.4, .5], [-16.3, 19.6, .5], [-16.3, 20.8, .5], [-8.1, 20., .42], [-7.3, 20.4, .42], [-6.5, 20.8, .42]]
_h = np.random.default_rng(9).random((90, 90, 3))
for cx, cy, R in ((-11, 19.4, 3.7), (0, 47.5, 4.6)):
    for j in range(-7, 8):
        for i in range(-5, 6):
            x, y = cx+i*1.1+(j % 2)*.55, cy+j*.75; q = _h[j+20, i+20+int(cy)]; h = math.hypot(x-cx, y-cy)+1.6*(float(N(x, y, 1.1, 31))-.5)
            if h > R or q[0] < .14+.5*float(ss(R-2, R, h)): continue
            zet('tegel'+str(1+int(q[1]*4)), x, y, 1, (q[2]-.5)*.14, hg(x, y)-.035+.03*q[1], 0, .92+.2*q[2])
# berkenkring: slanke witte stammen in een halve boog achter de open plek
for i, (h, q) in enumerate(((.05, 6.1), (.42, 6.9), (.75, 6.1), (1.08, 7.1), (1.36, 6.2), (1.68, 6.9), (1.98, 6.0), (2.3, 7.), (2.62, 6.1), (2.95, 6.7), (3.3, 6.2))): x, y = -12+math.cos(h)*q, 36+math.sin(h)*q*.92; zet('berk1' if i % 2 else 'berk2', x, y, .95+.05*(i % 4), i*.6, None, .32, 1.04)
# donker woud: woudreuzen dicht om een kleine open plek, met lichtgevende paddenstoelen als wegwijzers
for x, y, s in ((8, 10.9, 1), (13.9, 6.2, 1.05), (11.4, 11.4, .95), (15.2, 9.6, 1), (5.4, 10.6, .9)): zet('reus1' if s >= 1 else 'reus2', x, y, s, x, None, .85, .95)
for x, y in ((12.6, 8.9), (8.8, 8.9), (12.9, 5.4), (8.2, 5.4), (5, 9.1), (3.2, 7.1), (13.9, 11.6), (12.2, 13.4)): zet('glimK', x, y, 1.05, x)
zet('stam', 9.9, 9.8, .85, .15, None, 0); BOTS += [[9, 9.7, .45], [9.9, 9.8, .45], [10.8, 9.9, .45]]
# vergeten altaar: runesteen tussen kristallen, alleen te vinden via een smalle doorgang
zet('runesteen', -10.6, 10.3, 1.5, 0, None, .55); zet('boog', -10.5, 11.5, .74, 0); BOTS += [[-11.7, 11.4, .5], [-9.3, 11.4, .5]]
for x, y, s, m in ((-12.3, 9.7, 1.1, 1), (-8.9, 9.9, .95, 1), (-12.7, 7.7, .8, 2), (-8.3, 7.9, .8, 2), (-11.6, 10.3, .8, 2), (-6.2, 11.9, .65, 2), (-3.2, 13.3, .5, 2)): zet(f'kristal{m}', x, y, s, x, None, .35 if s > .7 else 0)
for x, y in ((-12.2, 6.9), (-9., 6.7), (-7.9, 9.1), (-13, 8.9)): zet('glimP', x, y, 1, x)
# aankomst bij de Fluisterboom: treden, lantaarns en een krans van lichtgevende bloemen
for x, y in ((-2.9, 40.5), (-2.5, 41.25), (-2., 42.), (-1.45, 42.75), (-.95, 43.5)): zet('trede', x, y, 1, -.12, hg(x, y)-.03)
LAMP = [(-4.4, 41.2), (-.6, 40.9), (-2.9, 44), (1.3, 43.6), (-4.6, 47.6), (4.9, 49.3)]
for x, y in LAMP: zet('lantaarn', x, y, 1, x*.1, None, .42); zet('glimlamp', x, y, 1, x*.1, hg(x, y))
for i in range(17):
    h = 3.5+i/16*2.42; x, y = math.cos(h)*4.3, 54.6+math.sin(h)*4.1
    if abs(x) > 1.35: zet('blN' if i % 3 else 'glimK', x, y, 1.05, 0)
for x, y, s in ((-.45, 53.1, .8), (.35, 53, .65), (.0, 53.4, 1.05)): zet('glimK', x, y, s, x*3, hg(x, y)+.12)
for i in range(26): h = i/26*6.283; q = 2.75+.25*math.sin(i*5); zet('glimK' if i % 4 == 0 else 'klaver', 11.2+math.cos(h)*q, 17.5+math.sin(h)*q, .8, h)
vast = [(b[0], b[1], b[2]) for b in BOTS]+[(-6.2, 53.6, 1.5), (-6.2, 55.4, 1.7)]; bomen = []
vrij = lambda x, y, m: all(math.hypot(x-a, y-b) > r+m for a, b, r in vast)
HOOG_ = dict(reus1=8.8, reus2=8, den1=6.8, eik2=6.1, eik4=5.8, eik1=5.4, berk1=5.8, den2=5.3, berk2=5, eik3=4.5, wilg1=4.6, wilg2=4.1, dood1=4.4, dood2=3.6, jong1=2.7, jong2=2.3, jong3=3)
for _ in range(11000):                                    # bomen: dicht om de open plekken heen, soort past bij de plek
    x, y = rng.uniform(X0-1, X0+BX+1), rng.uniform(Y0-1, Y0+BY+4); o, w = float(Fo(x, y)), float(Fw(x, y))
    if o < .75 or o > 9 or w < .8 or not vrij(x, y, 1) or (x > 8 and 39.5 < y < 42) or math.hypot(x, y-55) < 5: continue
    dk, bk = math.hypot(x-10.6, y-8.5), math.hypot(x+12, y-36); k = rng.random()
    if bk < 9.5 and k < .75: m = ['berk1', 'berk2'][len(bomen) % 2]
    elif w < 3.6 and k < .6: m = ['wilg1', 'wilg2'][len(bomen) % 2]
    elif dk < 7: m = ['eik4', 'den1', 'dood1', 'reus2', 'dood2', 'eik4'][int(k*6)]
    elif math.hypot(x+10.4, y-8.4) < 6: m = ['eik4', 'eik2', 'dood2', 'den2'][int(k*4)]
    else: m = ['eik1', 'eik2', 'eik3', 'den1', 'den2', 'eik4', 'jong1', 'jong3', 'jong2'][int(k*9)]
    # wat voor de camera staat verbergt zijn eigen hoogte aan grond erachter: daar alleen laag spul
    ver = HOOG_[m]*.95; dekt = any(float(Fo(x, y+q)) < -.2 for q in np.arange(.8, ver, .8))
    if dekt:
        if o < 1.2 or rng.random() < .72: continue
        m = ['jong1', 'jong2', 'jong3'][int(k*3)]
        if any(float(Fo(x, y+q)) < -.2 for q in np.arange(.8, 2.6, .8)): continue
    if any(math.hypot(x-a, y-b) < (1.75 if o < 3 else 2.3)*(.75 if m[:4] == 'jong' else 1) for a, b in bomen): continue
    bomen.append((x, y)); vast.append((x, y, .4)); zet(m, x, y, rng.uniform(.85, 1.2)*(1.1 if o > 3 and m[:4] != 'reus' else 1), rng.uniform(-.3, .3), None, .42 if m[:4] != 'jong' else .2, rng.uniform(.88, 1.08)*(1-.10*float(ss(2, 7, o))))
class Rooster:                                            # Poisson-schijf: nooit dichter dan r op elkaar
    def __init__(s, r): s.r, s.d = r, {}
    def mag(s, x, y):
        i, j = int(x//s.r), int(y//s.r)
        if any(math.hypot(x-a, y-b) < s.r for di in (-1, 0, 1) for dj in (-1, 0, 1) for a, b in s.d.get((i+di, j+dj), ())): return False
        s.d.setdefault((i, j), []).append((x, y)); return True
BOOMR = Rooster(1.); [BOOMR.d.setdefault((int(a//1.), int(b//1.)), []).append((a, b)) for a, b in bomen]
def boomaf(x, y): i, j = int(x//1.), int(y//1.); return min([math.hypot(x-a, y-b) for di in (-2, -1, 0, 1, 2) for dj in (-2, -1, 0, 1, 2) for a, b in BOOMR.d.get((i+di, j+dj), ())] or [9])
def strooi(n, keus, regel, s=(.8, 1.2), afst=.7, bots=0, r=.35, tros=0., z=None):
    R = Rooster(afst)
    for _ in range(n):
        x, y = rng.uniform(X0+.5, X0+BX-.5), rng.uniform(Y0+.5, Y0+BY-1)
        if tros and N(x, y, 1.9, 60+len(keus[0])) < tros: continue
        o, w = float(Fo(x, y)), float(Fw(x, y))
        if not regel(x, y, o, w, float(Fp(x, y))) or not vrij(x, y, .15 if not bots else .7) or not R.mag(x, y): continue
        q = rng.uniform(*s); m = keus[int(rng.integers(len(keus)))]; zet(m, x, y, q, rng.uniform(-r, r), None if z is None else hg(x, y)+z, bots*q, rng.uniform(.88, 1.08))
        if bots: vast.append((x, y, bots*q))
donk = lambda x, y: math.hypot(x-10.6, y-8.5) < 7.5
strooi(1500, ['wortel1', 'wortel2'], lambda x, y, o, w, p: -.9 < o < 1.6 and w > .6 and 1. < p and (boomaf(x, y) < 1.5 or donk(x, y)), (.8, 1.25), 2.1, 0, 3.1)
strooi(2600, ['struik1', 'struik2', 'struik1', 'struik3'], lambda x, y, o, w, p: .05 < o < 1.6 and w > .5 and not donk(x, y), (.85, 1.35), .95, .5)
strooi(900, ['struik4', 'struik4', 'struik2'], lambda x, y, o, w, p: .1 < o < 2 and w > .5 and donk(x, y), (.9, 1.4), 1.1, .5)
strooi(900, ['struik1', 'struik2', 'struik4'], lambda x, y, o, w, p: 1.6 < o < 5 and w > .5, (1, 1.6), 1.5)
strooi(500, ['steen1', 'steen2', 'steen3'], lambda x, y, o, w, p: -.6 < o < 1 and p > 1.5 and w > .3, (.7, 1.1), 2.4, .5)
strooi(900, ['kiezels'], lambda x, y, o, w, p: -.3 < w < .9 or (o < 0 and .7 < p < 1.2), (.7, 1.3), 1.5, 0, 3.1)
strooi(1500, ['varen'], lambda x, y, o, w, p: -.7 < o < 2.2 and p > 1.3 and w > .35, (.75, 1.25), .95, tros=.42)
strooi(1200, ['varen2'], lambda x, y, o, w, p: -.4 < o < 2.6 and p > 1.4 and w > .3 and (donk(x, y) or w < 3 or boomaf(x, y) < 1.4), (.7, 1.15), 1.35, tros=.35)
strooi(1300, ['hosta1', 'hosta2', 'hosta1'], lambda x, y, o, w, p: .25 < w < 2.4 and p > 1.1 and o < 2 or (-.3 < o < 1 and p > 1.3 and donk(x, y)), (.75, 1.25), .85, tros=.40)
strooi(1500, ['riet'], lambda x, y, o, w, p: -.25 < w < .3 and not (-1 < x < 3) and not (7.6 < x < 14.4 and 26 < y < 30.6), (.8, 1.25), .42, tros=.35)
strooi(700, ['pad1', 'pad2', 'pad2'], lambda x, y, o, w, p: -.4 < o < 1 and p > 1.2 and w > .4 and not donk(x, y), (.8, 1.2), 1.7, tros=.5)
strooi(500, ['lelie'], lambda x, y, o, w, p: w < -.9 and x > 9 and y > 34 or (w < -.7 and x < -4), (.7, 1.25), .75, z=0, tros=.35)
for q in INST:
    if q[0] == 'lelie': q[3] = -.255
strooi(1400, ['klaver'], lambda x, y, o, w, p: o < .1 and p > .9 and w > .5 and not donk(x, y), (.8, 1.3), .62, tros=.56)
strooi(1700, ['blaadjes', 'blaadjes', 'twijgen'], lambda x, y, o, w, p: -1.4 < o < 2.5 and w > .5 and (boomaf(x, y) < 2.1 or donk(x, y) or math.hypot(x+12, y-36) < 6), (.7, 1.3), 1.15, 0, 3.1)
for c, (bx, by, br) in zip(('blP', 'blW', 'blG', 'blB', 'blR', 'blW', 'blP', 'blG', 'blR', 'blB', 'blP', 'blW', 'blR', 'blG', 'blW', 'blP'), ((-3, 7, 2), (3, 5, 2), (-3, 17, 2), (3.4, 16.6, 1.6), (-13, 20, 3), (8.4, 15.2, 2.4), (-4.5, 36.5, 2.8), (-12, 37, 4), (-10, 34.5, 3), (6.5, 37.5, 2.4), (4.5, 50, 2.6), (-4.6, 47, 2.6), (-3.4, 32.6, 2.2), (.6, 36.6, 2.6), (-5.2, 38, 2.4), (.8, 33.2, 1.6))): strooi(1500, [c], lambda x, y, o, w, p: math.hypot(x-bx, y-by) < br and o < .3 and p > 1.05 and w > .3, (.85, 1.25), .40)
nplant = len(INST)
for _ in range(38000):                                    # graspollen, in plukken; hoger en voller waar het vochtig en zonnig is
    x, y = rng.uniform(X0+.5, X0+BX-.5), rng.uniform(Y0+.5, Y0+BY-2)
    if N(x, y, 1.5, 40) < .40+.25*rng.random(): continue
    o, w, p = float(Fo(x, y)), float(Fw(x, y)), float(Fp(x, y))
    if o > 1.4 or w < .3 or p < .95 or math.hypot(x+11, y-19.4) < 2.6 or math.hypot(x, y-47.5) < 3.6 or not vrij(x, y, -.1) or (donk(x, y) and rng.random() < .6): continue
    zet('g'+str(int(rng.integers(3))+1) if o < .1 and w > 1.6 else 'g3', x, y, rng.uniform(.72, 1.15)*(1.12 if w < 2.2 else 1), 0, None, 0, rng.uniform(.88, 1.1))
for i, (c, w_, h_) in enumerate((('gras1', .72, .5), ('gras2', .72, .4), ('gras3', .6, .56))): BIB[f'g{i+1}'] = (lambda b: (b.kaart((0, 0, -.03), w_, h_, c, (1, 1, 1), (0, .55), (0, -1, .25), 0, lambda p: Vector((0, -.3, 1)), voet=True), b)[1])(kunst.Bouw())
print(round(time.time()-T00), 's tot plaatsing'); print('objecten', nplant, 'gras', len(INST)-nplant, 'bomen', len(bomen))

# ================= botsing: raster van 0,25 m =================
C = .25; cx, cy = np.meshgrid(X0+(np.arange(int(BX/C))+.5)*C, Y0+(np.arange(int(BY/C))+.5)*C); loop = (open_(cx, cy) < .35) & (water(cx, cy) > .12) & (cy > 1.5)
loop |= (np.abs(cx-1) < .85) & (np.abs(cy-27) < 2.7)                                        # brug
for x, y in STAP: loop |= np.hypot(cx-x, cy-y) < .72
def bruggen(x, y): return .16+.3*(1-(2*(y-27)/5.2)**2) if abs(x-1) < 1.05 and abs(y-27) < 2.6 else None
for x, y, r in BOTS: loop &= np.hypot(cx-x, cy-y) > r+.12
# alleen wat vanaf de start te bereiken is, blijft begaanbaar
ber = np.zeros_like(loop); st = [(int((6-Y0)/C), int((0-X0)/C))]; ber[st[0]] = True
while st:
    j, i = st.pop()
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        q, k = j+a, i+b
        if 0 <= q < loop.shape[0] and 0 <= k < loop.shape[1] and loop[q, k] and not ber[q, k]: ber[q, k] = True; st.append((q, k))
wat = (water(cx, cy) < .1)
for n, (a, b, r) in PLEK.items(): print('bereikbaar', n, bool(ber[int((b-Y0)/C), int((a-X0)/C)]))

# ================= uitvoer =================
mat = bpy.data.materials.new('Bos'); mat.use_nodes = True; nt = mat.node_tree; n = nt.nodes; l = nt.links; n.clear(); t = n.new('ShaderNodeTexImage'); t.image = atlas; t.interpolation = 'Closest'; k = n.new('ShaderNodeVertexColor'); k.layer_name = 'Kleur'; x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; b = n.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0; g = n.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .5; o = n.new('ShaderNodeOutputMaterial')
l.new(t.outputs[0], x.inputs[6]); l.new(k.outputs[0], x.inputs[7]); l.new(x.outputs[2], b.inputs['Base Color']); l.new(t.outputs[1], g.inputs[0]); l.new(g.outputs[0], b.inputs['Alpha']); l.new(b.outputs[0], o.inputs[0])
ME = {nm: bb.mesh(nm, mat) for nm, bb in BIB.items()}
# compact modelbestand: per model int16 positie (mm), uint16 uv, uint8 kleur+meewaai, int8 normaal, uint16 index
import struct; kop = {}; blob = bytearray()
for nm, bb in BIB.items():
    p = np.array(bb.v, np.float32); idx = []
    for q in bb.f: idx += [q[0], q[1], q[2]]+([q[0], q[2], q[3]] if len(q) == 4 else [])
    P3 = np.round(np.stack([p[:, 0], p[:, 2], -p[:, 1], p[:, 0]*0], -1)*1000).astype('<i2'); U = np.round(np.array(bb.uv)*65535).clip(0, 65535).astype('<u2'); K = np.round((np.array(bb.k, np.float32)*(.5, .5, .5, 1)).clip(0, 1)*255).astype('u1'); no = np.array([Vector(q).normalized() for q in bb.n]); NO = np.round(np.stack([no[:, 0], no[:, 2], -no[:, 1], no[:, 0]*0], -1)*127).astype('i1'); I = np.array(idx, '<u2')
    s0 = len(blob); blob += P3.tobytes()+U.tobytes()+K.tobytes()+NO.tobytes()+I.tobytes(); blob += b'\0'*(-len(blob) % 4); kop[nm] = [s0, len(p), len(idx)]
open(os.path.join(UIT, 'modellen.bin'), 'wb').write(blob)
veld = bytearray(np.round((HG+2)*1000).clip(0, 65535).astype('<u2').tobytes())+bytearray((ber.astype('u1')+2*wat.astype('u1')).tobytes()); open(os.path.join(UIT, 'veld.bin'), 'wb').write(veld)
per = {}
for m, a, b_, z, s, r, li_ in INST: per.setdefault(m, []).append([a, z, round(-b_, 2), s, r, li_])
json.dump(dict(x0=X0, y0=Y0, bx=BX, by=BY, stap=T, nx=nx, ny=ny, cel=C, cx=ber.shape[1], cy=ber.shape[0], modellen=kop, inst=per, plekken={k: [a, -b_, r] for k, (a, b_, r) in PLEK.items()}, kei=[KEI[0], -KEI[1]], stapstenen=[[round(a, 2), round(-b_, 2)] for a, b_ in STAP], waterval=[13, -40.55], brug=[1, -27]), open(os.path.join(UIT, 'wereld.json'), 'w'), separators=(',', ':'))
qx, qy = px[::2, ::2], py[::2, ::2]; wd = np.clip(water(qx, qy)/4+.5, 0, 1)                # afstand tot de oever, voor schuim en diepte
# splat: r = afstand tot pad, g = bos of open, b = steile rots. Sluipwegen krijgen een smal, half vergaan spoor.
spoor = np.minimum.reduce([seg(qx, qy, q) for q in SLUIP])+.42+.7*(N(qx, qy, .9, 70)-.5); padv = np.minimum(paddist(qx, qy)-.85, spoor-.45); steil = np.hypot(*np.gradient(hoogte(qx, qy)))*8
bewaar('splat.png', np.stack([np.clip(padv/4+.5, 0, 1), np.clip(open_(qx, qy)/8+.5, 0, 1), ss(.75, 1.15, steil)*(water(qx, qy) > .15)], -1))
# stroomkaart: rg = richting en snelheid langs de beek, b = nabijheid van een steen
fx, fy, fw = np.zeros_like(qx), np.zeros_like(qx), np.zeros_like(qx)+1e-6
for (a, b_), (c, e) in zip(BEEK, BEEK[1:]): g_ = np.exp(-((qx-(a+c)/2)**2+(qy-(b_+e)/2)**2)/1.6); l_ = math.hypot(c-a, e-b_) or 1; fx += g_*(c-a)/l_; fy += g_*(e-b_)/l_; fw += g_
fx, fy = fx/fw, fy/fw; diep_ = np.clip(-water(qx, qy)/1.1, 0, 1); poel = np.exp(-((qx-13)**2+(qy-37.4)**2)/9.); snel = (.35+.65*diep_)*(1-.6*poel); fx, fy = fx*snel, fy*snel-.25*poel; nab = np.zeros_like(qx)
for x, y, s in WSTEEN+[(a, b_, .75) for a, b_ in STAP]+[(-.1, 27.6, .2), (2.1, 27.6, .2), (-.1, 26.4, .2), (2.1, 26.4, .2)]:
    R = .85*s; dx, dy = qx-x, qy-y; d = np.hypot(dx, dy); k = np.exp(-np.clip(d-R*.6, 0, 9)*2.4); nab = np.maximum(nab, np.clip(1-(d-R*.75)/.5, 0, 1)); uit = (fx*dx+fy*dy)/np.maximum(d, .1); fx -= np.minimum(uit, 0)*dx/np.maximum(d, .1)*k; fy -= np.minimum(uit, 0)*dy/np.maximum(d, .1)*k
bewaar('stroom.png', np.stack([np.clip(fx/2.6+.5, 0, 1), np.clip(-fy/2.6+.5, 0, 1), nab], -1))      # y van de game loopt andersom

# ================= Blender-scene, licht bakken en controlebeelden =================
gmat = bpy.data.materials.new('Grond'); gmat.use_nodes = True; gt = gmat.node_tree; gt.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1; ti = gt.nodes.new('ShaderNodeTexImage'); ti.image = grond_im; ti.interpolation = 'Closest'; gt.links.new(ti.outputs[0], gt.nodes['Principled BSDF'].inputs[0])
wit = bpy.data.materials.new('Wit'); wit.use_nodes = True; wit.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.8, .8, .8, 1); wit.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1; wit.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0
go = bpy.data.objects.new('Grond', gm); gm.materials.append(gmat); sc.collection.objects.link(go); cols = {}
for m, a, b_, z, s, r, li_ in INST:
    if m not in cols: cols[m] = bpy.data.collections.new(m); sc.collection.children.link(cols[m])
    q = bpy.data.objects.new(m, ME[m]); q.location = (a, b_, z); q.scale = (s,)*3; q.rotation_euler.z = r; cols[m].objects.link(q)
s = bpy.data.lights.new('Zon', 'SUN'); s.energy = 4; s.angle = .035; s.color = (1, .92, .74); so = bpy.data.objects.new('Zon', s); so.rotation_euler = Vector((.62, .5, -1)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(so)
w = bpy.data.worlds.new('Lucht'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.35, .55, .62, 1); bg.inputs[1].default_value = .8; sc.view_settings.view_transform = 'Standard'
cam = bpy.data.cameras.new('Cam'); co = bpy.data.objects.new('Cam', cam); sc.collection.objects.link(co); sc.camera = co; L = np.ones((BY*8, BX*8), np.float32)*.8; HM = L*.9
if MODUS == 'alles':
    t0 = time.time(); sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.cycles.transparent_max_bounces = 24
    for q in sc.objects:
        if q.type == 'MESH' and q is not go: q.visible_camera = False; q.hide_render = q.name[0] == 'g' and q.name[1:2].isdigit()
    gm.materials[0] = wit; s.color = (1, 1, 1); bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = .55; cam.type = 'ORTHO'; cam.ortho_scale = BY; co.location = (X0+BX/2, Y0+BY/2, 60); sc.render.resolution_x, sc.render.resolution_y = BX*8, BY*8; sc.render.resolution_percentage = 100; sc.view_settings.view_transform = 'Raw'; f_ = os.path.join(KIJK or bpy.app.tempdir, '_licht.exr'); sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.filepath = f_; 
    def bak():
        bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f_); a = np.empty(BX*8*BY*8*4, np.float32); im.pixels.foreach_get(a); a = a.reshape(BY*8, BX*8, 4)[..., 0].copy(); os.remove(f_); bpy.data.images.remove(im); return np.clip(a/np.percentile(a, 97), 0, 1)
    L = bak()**.8; s.energy = 0; sc.cycles.samples = 40; HM = bak()**.75; s.energy = 4   # tweede keer alleen hemellicht: indirect licht en omgevingsschaduw
    print('licht gebakken in', round(time.time()-t0), 's, spreiding', round(float(L.std()), 3))
    for q in sc.objects: q.visible_camera = True; q.hide_render = False
    gm.materials[0] = gmat; s.color = (1, .92, .74); bg.inputs[0].default_value = (.35, .55, .62, 1); bg.inputs[1].default_value = .8; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'
hoog = np.clip((HG+2)/6, 0, 1)
if MODUS == 'alles': bewaar('licht.png', np.stack([L, wd, HM], -1))
if KIJK:
    wm = bpy.data.meshes.new('Water'); wm.from_pydata([(X0, 20, -.28), (X0+BX, 20, -.28), (X0+BX, 41, -.28), (X0, 41, -.28)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new('Water'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.05, .35, .4, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .15; wm.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('Water', wm))
    sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 16; cam.type = 'ORTHO'; cam.ortho_scale = 70; co.location = (0, 30, 80); co.rotation_euler = (0, 0, 0); sc.render.resolution_x, sc.render.resolution_y = 850, 1400; sc.render.filepath = KIJK+'/boven.png'; bpy.ops.render.render(write_still=True)
    cam.type = 'PERSP'; cam.angle = math.radians(42); sc.render.resolution_x, sc.render.resolution_y = 390, 844
    for nm, (a, b_) in dict(start=(0, 7), ruine=(-11, 18), kring=(11, 16.5), brug=(1, 25), boom=(0, 48)).items(): co.location = (a, b_-9.6, hg(a, b_)+11.5); co.rotation_euler = (Vector((a, b_+1.2, hg(a, b_)+.8))-co.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{KIJK}/zicht_{nm}.png'; bpy.ops.render.render(write_still=True)
    if MODUS == 'alles': cam.angle = math.radians(42); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.file.pack_all(); sc.render.filepath = '//'; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'blender', 'scenes', 'fluisterbos.blend'), compress=True)
print('KLAAR', {q: os.path.getsize(os.path.join(UIT, q))//1024 for q in os.listdir(UIT)})
