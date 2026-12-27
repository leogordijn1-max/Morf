"""Bouwt het Fluisterbos en schrijft alles wat de game nodig heeft naar game/public/wereld/.

blender -b --factory-startup -P blender/fluisterbos/wereld.py -- <alles|held|snel> [map voor controlebeelden]
  alles : modellen, grond, licht (Cycles), plaatsing, .blend en controlebeelden
  snel  : zonder licht bakken
  held  : alleen de spritesheet van de hoofdpersoon (gerigd model uit blender/proef/gebied.py)
Coordinaten: Blender x = rechts, y = weg van de camera. In de game wordt dat (x, hoogte, -y).
"""
import bpy, sys, os, math, json, time, numpy as np
from mathutils import Vector
HIER = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HIER)); sys.path.insert(0, HIER)
A = sys.argv[sys.argv.index('--')+1:]; MODUS = A[0] if A else 'alles'; KIJK = A[1] if len(A) > 1 else None
UIT = os.path.join(ROOT, 'game', 'public', 'wereld'); os.makedirs(UIT, exist_ok=True)

def bewaar(naam, a):                                     # a: rij 0 = onder
    h, w = a.shape[:2]; im = bpy.data.images.new(naam, w, h, alpha=True); p = np.ones((h, w, 4), np.float32); p[..., :a.shape[2]] = a; im.pixels.foreach_set(p.ravel()); im.filepath_raw = os.path.join(UIT, naam); im.file_format = 'PNG'; im.save(); return im

# ================= held =================
def rond(lijf):
    """rondt de voxeldelen af, zodat het testpersonage zachter oogt; elk bot-deel blijft los"""
    me = lijf.data; n = len(me.vertices); co = np.empty(n*3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); gr = np.array([v.groups[0].group for v in me.vertices]); kl = np.empty(len(me.loops)*4, np.float32); me.color_attributes['Kleur'].data.foreach_get('color', kl); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li)
    sl, inv = np.unique(np.concatenate([np.round(co*1000).astype(np.int64), gr[:, None]], 1), axis=0, return_inverse=True); inv = inv.ravel(); p = sl[:, :3]/1000.; F = inv[li].reshape(-1, 4); E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]); hoofd = np.array([g.name == 'hoofd' for g in lijf.vertex_groups])[sl[:, 3]]
    for stap in range(16):
        som = np.zeros_like(p); t = np.zeros(len(p)); np.add.at(som, E[:, 0], p[E[:, 1]]); np.add.at(t, E[:, 0], 1); np.add.at(som, E[:, 1], p[E[:, 0]]); np.add.at(t, E[:, 1], 1); q = som/t[:, None]; w = np.where(hoofd, .55, .4 if stap < 4 else 0)[:, None]; p = p+(q-p)*w
    m2 = bpy.data.meshes.new('rond'); m2.from_pydata(p.tolist(), [], F.tolist()); a = m2.color_attributes.new('Kleur', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', kl); m2.color_attributes.active_color = a; m2.materials.append(me.materials[0]); [setattr(f, 'use_smooth', True) for f in m2.polygons]
    namen = [g.name for g in lijf.vertex_groups]; lijf.data = m2; lijf.vertex_groups.clear()
    for i, nm in enumerate(namen): lijf.vertex_groups.new(name=nm).add(np.nonzero(sl[:, 3] == i)[0].tolist(), 1, 'REPLACE')
    return m2

def held_sheet():
    src = open(os.path.join(ROOT, 'blender', 'proef', 'gebied.py'), encoding='utf-8').read(); oud = sys.argv; tmp = KIJK or bpy.app.tempdir; sys.argv = ['x', '--', 'geen', tmp]
    g = {'__file__': os.path.join(ROOT, 'blender', 'proef', 'gebied.py'), '__name__': 'proef'}; h = "box('hoofd', (-6, 6), (-3, 5), (21, 28), haar)"; assert h in src; src = src.replace(h, "box('hoofd', (-6, 6), (0, 5), (21, 24), haar); box('hoofd', (-6, 6), (-3, 5), (24, 28), haar)")  # gezicht ook van opzij zichtbaar
    exec(compile(src, 'gebied.py', 'exec'), g); sys.argv = oud
    rig, lijf = g['held'](); sc = bpy.context.scene; F = 96; KOL = [('rust', k*12) for k in range(4)]+[('lopen', k*3) for k in range(8)]; hoek = math.radians(38); cam_op = Vector((0, math.sin(hoek), math.cos(hoek))); B = 2.15
    lijf.data = rond(lijf); lijf.modifiers.active = lijf.modifiers['Skelet']
    for r in range(8):                                    # rij r: kijkrichting r*45 graden, 0 = naar de camera, daarna naar rechts
        for k, (act, f) in enumerate(KOL):
            rig.rotation_euler.z = r*math.pi/4; g['pose'](rig, act, f); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); e = lijf.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e, depsgraph=dg); o = bpy.data.objects.new('p', me); o.matrix_world = e.matrix_world.copy(); o.location += Vector(((k-5.5)*B, 0, 0))+cam_op*((3.5-r)*B); sc.collection.objects.link(o)
    lijf.hide_render = True; c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 12*B; co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); co.rotation_euler = (math.pi/2-hoek, 0, 0); co.location = Vector((0, -math.cos(hoek), math.sin(hoek)))*30+cam_op*.72; sc.camera = co
    s = bpy.data.lights.new('s', 'SUN'); s.energy = 3.4; s.color = (1, .93, .8); s.use_shadow = False; so = bpy.data.objects.new('s', s); so.rotation_euler = (.75, -.6, 0); sc.collection.objects.link(so)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .56, .72, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .85
    sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 16; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = 12*F, 8*F; sc.render.resolution_percentage = 100; sc.render.filepath = os.path.join(tmp, '_held.png'); bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(sc.render.filepath); a = np.empty(12*F*8*F*4, np.float32); im.pixels.foreach_get(a); a = a.reshape(8*F, 12*F, 4); m = a[..., 3] > .5; a[..., :3] = np.round(a[..., :3]*17)/17
    rand = np.zeros_like(m)                               # donkere omtrek, zoals bij de creatures
    for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)): rand |= np.roll(m, d, ax)
    rand &= ~m; a[~m] = 0; a[rand] = (.13, .1, .17, 1); a[m, 3] = 1; bewaar('held.png', a); os.remove(sc.render.filepath); C = a.reshape(8, F, 12, F, 4)[..., 3]; anders = [int((np.abs(C[r, :, 4]-C[r, :, 4+k]) > .5).sum()) for r in range(8) for k in (2, 6)]; assert min(anders) > 25, ('held beweegt niet', anders); print('held klaar, bewegende pixels', min(anders), max(anders))

if MODUS == 'held': bpy.ops.wm.read_factory_settings(use_empty=True); held_sheet(); sys.exit()

# ================= indeling =================
bpy.ops.wm.read_factory_settings(use_empty=True)
import kunst
from kunst import ruis, tint, H, GROEN, STEEN
T00 = time.time(); sc = bpy.context.scene; rng = np.random.default_rng(42); BX, BY = 40, 66; X0, Y0 = -20, -3
PLEK = dict(start=(0, 6, 4.4), kruising=(.5, 18, 3.8), ruine=(-11, 19, 5), kring=(11.2, 17.5, 4.6), wei=(-2, 35, 5.2), oever=(7.3, 36, 3.6), berken=(-12, 36, 5.2), plein=(0, 48.5, 7), geheim=(15.4, 28.3, 2.7))
PAD = [[(0, 0), (0, 6), (-1, 11), (1, 14), (.5, 18)], [(.5, 18), (-4, 16.8), (-8, 18.4), (-11, 19)], [(.5, 18), (4, 19.4), (8, 18.4), (11, 17.5)], [(.5, 18), (1.6, 22.5), (1, 24.6), (1, 29.4), (0, 31.5), (-2, 35)], [(-2, 35), (3, 36.6), (7, 36)], [(-2, 35), (-6.5, 37.2), (-12, 36)], [(-2, 35), (-3.2, 39.5), (-.6, 43), (0, 47)]]
SLUIP = [[(1.2, 24.2), (4.6, 24.3), (8.2, 26.2)]]          # smalle doorgang zonder zichtbaar pad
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
    d = np.minimum.reduce([np.hypot(x-a, y-b)-r for a, b, r in PLEK.values()]); d = np.minimum(d, paddist(x, y)-1.7); d = np.minimum(d, seg(x, y, SLUIP[0])-1.0); return d+1.1*(N(x, y, 2.2, 6)-.5)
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
grond_im = bewaar('grond.png', schilder())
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
vast = [(b[0], b[1], b[2]) for b in BOTS]+[(-6.2, 53.6, 1.5), (-6.2, 55.4, 1.7)]; bomen = []; KEUS = ['eik1', 'eik2', 'eik3', 'den1', 'den2']
vrij = lambda x, y, m: all(math.hypot(x-a, y-b) > r+m for a, b, r in vast)
for _ in range(9000):                                     # bomen: dicht om de open plekken heen
    x, y = rng.uniform(X0-1, X0+BX+1), rng.uniform(Y0-1, Y0+BY+4); o = float(Fo(x, y))
    if o < .75 or o > 9 or Fw(x, y) < .8 or not vrij(x, y, 1) or (x > 8 and 39.5 < y < 42) or math.hypot(x, y-55) < 5: continue
    zicht = any(float(Fo(x, y+q)) < 0 for q in (1.5, 3, 4.5, 6)) and o < 5; berk = math.hypot(x+12, y-36) < 9.5
    if zicht and (o < 1.6 or rng.random() < .8): continue              # niet te veel hoog spul voor de camera
    if any(math.hypot(x-a, y-b) < (1.75 if o < 3 else 2.3) for a, b in bomen): continue
    m = ['berk1', 'berk2'][len(bomen) % 2] if berk and rng.random() < .8 else ('eik3' if zicht else KEUS[int(rng.integers(5))]); bomen.append((x, y)); vast.append((x, y, .4)); zet(m, x, y, rng.uniform(.85, 1.2)*(1.12 if o > 3 else 1), rng.uniform(-.3, .3), None, .42, rng.uniform(.85, 1.08)*(1-.12*ss(2, 7, o)))
def strooi(n, keus, regel, s=(.8, 1.2), afst=.7, bots=0, r=.35):
    gez = []
    for _ in range(n):
        x, y = rng.uniform(X0+.5, X0+BX-.5), rng.uniform(Y0+.5, Y0+BY-1)
        o, w = float(Fo(x, y)), float(Fw(x, y))
        if not regel(x, y, o, w, float(Fp(x, y))) or not vrij(x, y, .15 if not bots else .7) or any(abs(x-a) < afst and abs(y-b) < afst for a, b in gez): continue
        gez.append((x, y)); q = rng.uniform(*s); m = keus[int(rng.integers(len(keus)))]; zet(m, x, y, q, rng.uniform(-r, r), None, bots*q, rng.uniform(.88, 1.08))
        if bots: vast.append((x, y, bots*q))
strooi(2600, ['struik1', 'struik2', 'struik1', 'struik3'], lambda x, y, o, w, p: .05 < o < 1.6 and w > .5, (.85, 1.35), .85, .5)
strooi(900, ['struik1', 'struik2'], lambda x, y, o, w, p: 1.6 < o < 5 and w > .5, (1, 1.6), 1.4)
strooi(500, ['steen1', 'steen2', 'steen3'], lambda x, y, o, w, p: -.6 < o < 1 and p > 1.5 and w > .3, (.7, 1.1), 2.2, .5)
strooi(1600, ['varen'], lambda x, y, o, w, p: -.7 < o < 2.2 and p > 1.3 and w > .35, (.75, 1.25), .8)
strooi(1500, ['riet'], lambda x, y, o, w, p: -.25 < w < .3 and not (-1 < x < 3) and not (7.6 < x < 14.4 and 26 < y < 30.6), (.8, 1.2), .5)
strooi(700, ['pad1', 'pad2', 'pad2'], lambda x, y, o, w, p: -.4 < o < 1 and p > 1.2 and w > .4, (.8, 1.2), 1.9)
strooi(500, ['lelie'], lambda x, y, o, w, p: w < -.9 and x > 9 and y > 34 or (w < -.7 and x < -4), (.7, 1.2), .9)
for c, (bx, by, br) in zip(('blP', 'blW', 'blG', 'blB', 'blR', 'blW', 'blP', 'blG', 'blR', 'blB', 'blP', 'blW'), ((-3, 7, 2), (3, 6, 2), (-3, 17, 2), (3.4, 16.6, 1.6), (-13, 20, 3), (8.4, 15.2, 2.4), (-4.5, 36.5, 2.8), (-12, 37, 4), (-10, 34.5, 3), (6.5, 37.5, 2.4), (4.5, 50, 2.6), (-4.6, 47, 2.6))): strooi(1500, [c], lambda x, y, o, w, p: math.hypot(x-bx, y-by) < br and o < .3 and p > 1.05 and w > .3, (.85, 1.25), .42)
nplant = len(INST)
for _ in range(26000):                                    # graspollen, in plukken
    x, y = rng.uniform(X0+.5, X0+BX-.5), rng.uniform(Y0+.5, Y0+BY-2)
    if N(x, y, 1.5, 40) < .42+.25*rng.random(): continue
    o, w, p = float(Fo(x, y)), float(Fw(x, y)), float(Fp(x, y))
    if o > 1.4 or w < .3 or p < .95 or math.hypot(x+11, y-19.4) < 2.6 or math.hypot(x, y-47.5) < 3.6 or not vrij(x, y, -.1): continue
    zet('g'+str(int(rng.integers(3))+1) if o < .1 else 'g3', x, y, rng.uniform(.75, 1.25), 0, None, 0, rng.uniform(.88, 1.1))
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
wd = np.clip(water(px[::2, ::2], py[::2, ::2])/4+.5, 0, 1)                                 # afstand tot de oever, voor schuim en diepte

# ================= Blender-scene, licht bakken en controlebeelden =================
gmat = bpy.data.materials.new('Grond'); gmat.use_nodes = True; gt = gmat.node_tree; gt.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1; ti = gt.nodes.new('ShaderNodeTexImage'); ti.image = grond_im; ti.interpolation = 'Closest'; gt.links.new(ti.outputs[0], gt.nodes['Principled BSDF'].inputs[0])
wit = bpy.data.materials.new('Wit'); wit.use_nodes = True; wit.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.8, .8, .8, 1); wit.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1; wit.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0
go = bpy.data.objects.new('Grond', gm); gm.materials.append(gmat); sc.collection.objects.link(go); cols = {}
for m, a, b_, z, s, r, li_ in INST:
    if m not in cols: cols[m] = bpy.data.collections.new(m); sc.collection.children.link(cols[m])
    q = bpy.data.objects.new(m, ME[m]); q.location = (a, b_, z); q.scale = (s,)*3; q.rotation_euler.z = r; cols[m].objects.link(q)
s = bpy.data.lights.new('Zon', 'SUN'); s.energy = 4; s.angle = .035; s.color = (1, .92, .74); so = bpy.data.objects.new('Zon', s); so.rotation_euler = Vector((.62, .5, -1)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(so)
w = bpy.data.worlds.new('Lucht'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.35, .55, .62, 1); bg.inputs[1].default_value = .8; sc.view_settings.view_transform = 'Standard'
cam = bpy.data.cameras.new('Cam'); co = bpy.data.objects.new('Cam', cam); sc.collection.objects.link(co); sc.camera = co; L = np.ones((BY*8, BX*8), np.float32)*.8
if MODUS == 'alles':
    t0 = time.time(); sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.cycles.transparent_max_bounces = 24
    for q in sc.objects:
        if q.type == 'MESH' and q is not go: q.visible_camera = False; q.hide_render = q.name[0] == 'g' and q.name[1:2].isdigit()
    gm.materials[0] = wit; s.color = (1, 1, 1); bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = .55; cam.type = 'ORTHO'; cam.ortho_scale = BY; co.location = (X0+BX/2, Y0+BY/2, 60); sc.render.resolution_x, sc.render.resolution_y = BX*8, BY*8; sc.render.resolution_percentage = 100; sc.view_settings.view_transform = 'Raw'; f_ = os.path.join(KIJK or bpy.app.tempdir, '_licht.exr'); sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.filepath = f_; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(f_); a = np.empty(BX*8*BY*8*4, np.float32); im.pixels.foreach_get(a); a = a.reshape(BY*8, BX*8, 4)[..., 0]; L = np.clip(a/np.percentile(a, 97), 0, 1)**.8; os.remove(f_); bpy.data.images.remove(im); print('licht gebakken in', round(time.time()-t0), 's, spreiding', round(float(L.std()), 3))
    for q in sc.objects: q.visible_camera = True; q.hide_render = False
    gm.materials[0] = gmat; s.color = (1, .92, .74); bg.inputs[0].default_value = (.35, .55, .62, 1); bg.inputs[1].default_value = .8; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'
hoog = np.clip((HG+2)/6, 0, 1)
bewaar('licht.png', np.stack([L, wd, L*0], -1))
if KIJK:
    wm = bpy.data.meshes.new('Water'); wm.from_pydata([(X0, 20, -.28), (X0+BX, 20, -.28), (X0+BX, 41, -.28), (X0, 41, -.28)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new('Water'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.05, .35, .4, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .15; wm.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('Water', wm))
    sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 16; cam.type = 'ORTHO'; cam.ortho_scale = 70; co.location = (0, 30, 80); co.rotation_euler = (0, 0, 0); sc.render.resolution_x, sc.render.resolution_y = 850, 1400; sc.render.filepath = KIJK+'/boven.png'; bpy.ops.render.render(write_still=True)
    cam.type = 'PERSP'; cam.angle = math.radians(42); sc.render.resolution_x, sc.render.resolution_y = 390, 844
    for nm, (a, b_) in dict(start=(0, 7), ruine=(-11, 18), kring=(11, 16.5), brug=(1, 25), boom=(0, 48)).items(): co.location = (a, b_-9.6, hg(a, b_)+11.5); co.rotation_euler = (Vector((a, b_+1.2, hg(a, b_)+.8))-co.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{KIJK}/zicht_{nm}.png'; bpy.ops.render.render(write_still=True)
    if MODUS == 'alles': cam.angle = math.radians(42); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.file.pack_all(); sc.render.filepath = '//'; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'blender', 'scenes', 'fluisterbos.blend'), compress=True)
print('KLAAR', {q: os.path.getsize(os.path.join(UIT, q))//1024 for q in os.listdir(UIT)})
