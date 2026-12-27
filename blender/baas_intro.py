"""Maakt van een baas-sprite een 3D-voxelintro voor in de game.

blender -b --factory-startup -P blender/baas_intro.py -- <id> <uitmap> [test|video]
"""
import bpy, sys, os, math, random
import numpy as np
from mathutils import Vector

ID, OUT, MODE = (sys.argv[sys.argv.index('--') + 1:] + ['video'])[:3]
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HORS = [29, 26.5, 28, 31, 23.5, 22.5]     # zelfde horizon als GR in index.html
# tint: (hue van, hue tot, min. verzadiging, min. helderheid, sterkte) van wat er gloeit op het beest
THEMA = {
    'knopbeer': dict(maat=(116, 113), bg=0, tint=[(60, 100, .6, .68, .45)], gloed=(.75, 1, .25), vonk=(.95, 1, .5), scheur=1.6, breed=.16, weer='op', rand1=(1, .85, .35), rand2=(.3, 1, .45)),
    'neonkikker': dict(maat=(109, 79), bg=1, tint=[(50, 95, .55, .7, 1.3), (300, 350, .7, .85, .45)], gloed=(.7, 1, .1), vonk=(.75, 1, .2), scheur=2.2, breed=.2, weer='op', rand1=(1, .45, .3), rand2=(.75, .25, 1)),
    'vulkaros': dict(maat=(258, 215), bg=2, tint=None, gloed=(1, .5, .11), vonk=(1, .5, .15), scheur=5, weer='op', rand1=(1, .3, .07), rand2=(.45, .22, 1)),
    'schimvorst': dict(maat=(261, 218), bg=3, tint=[(262, 325, .45, .66, 1.1)], gloed=(.65, .3, 1), vonk=(.45, .8, 1), scheur=4, weer='op', rand1=(.9, .2, 1), rand2=(.2, .5, 1), licht=1.3),
    'gletsjerreus': dict(maat=(251, 210), bg=4, tint=[(160, 205, .45, .75, .75)], gloed=(.3, .95, 1), vonk=(1, 1, 1), scheur=2.5, weer='sneeuw', rand1=(.2, 1, .7), rand2=(.35, .5, 1), licht=1.25, hoofd=(.9, .95, 1), grond=.6),
    'stormarend': dict(maat=(291, 213), bg=5, tint=[(38, 62, .72, .85, .7)], gloed=(1, .85, .25), vonk=(.7, .8, 1), scheur=3, breed=.2, weer='regen', rand1=(1, .75, .2), rand2=(.55, .4, 1)),
    'kosmosvlinder': dict(maat=(313, 208), bg=5, tint=[(28, 52, .35, .85, .7), (225, 262, .35, .85, .7)], gloed=(.7, .4, 1), vonk=(1, .85, .5), scheur=4, weer='op', rand1=(1, .6, .25), rand2=(.55, .3, 1), licht=1.1, zweef=1.6),
}
TH = THEMA[ID]; (FW, FH), BG = TH['maat'], TH['bg']
VOX = min(12.6 / FW, 10.6 / FH)          # elk beest even groot in beeld
N, FPS, LEN = 6, 24, 62
random.seed(7); rng = np.random.default_rng(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def lin(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)

def link(o, col):
    if col not in bpy.data.collections:
        sc.collection.children.link(bpy.data.collections.new(col))
    bpy.data.collections[col].objects.link(o); return o

def shift(a, dx, dz, fill=0):
    r = np.full_like(a, fill); H, W = a.shape[:2]
    r[max(0, -dz):H - max(0, dz), max(0, -dx):W - max(0, dx)] = a[max(0, dz):H + min(0, dz), max(0, dx):W + min(0, dx)]
    return r

NB = [(1, 0), (-1, 0), (0, 1), (0, -1)]

def quads_to_obj(name, quads, cols, glow, mat, col):
    v = np.concatenate(quads).reshape(-1, 3).astype(np.float32); n = len(v) // 4
    me = bpy.data.meshes.new(name)
    me.vertices.add(n * 4); me.vertices.foreach_set('co', v.ravel())
    me.loops.add(n * 4); me.loops.foreach_set('vertex_index', np.arange(n * 4, dtype=np.int32))
    me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n * 4, 4, dtype=np.int32))
    c = np.concatenate(cols); rgba = np.ones((n, 4), np.float32); rgba[:, :3] = c
    me.attributes.new('Kleur', 'FLOAT_COLOR', 'FACE').data.foreach_set('color', rgba.ravel())
    me.attributes.new('Gloed', 'FLOAT', 'FACE').data.foreach_set('value', np.concatenate(glow).astype(np.float32))
    me.update(calc_edges=True); me.validate(); me.materials.append(mat)
    return link(bpy.data.objects.new(name, me), col)

# ---------- sprite -> voxels ----------
def sheet():
    im = bpy.data.images.load(os.path.join(SRC, 'px', ID + '.png'))
    W, H = im.size; a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a)
    a = a.reshape(H, W, 4); bpy.data.images.remove(im)
    assert (W, H) == (FW * 6, FH * 2), (W, H)
    return a[H - FH:]            # bovenste rij = stilstaan

def fill_holes(rgb, m, maxsize=45):
    """kleine doorschijnende gaatjes in het lijf dichten"""
    H, W = m.shape; seen = m.copy()
    for z, x in zip(*np.where(~m)):
        if seen[z, x]: continue
        st, comp = [(z, x)], []; seen[z, x] = True; edge = False
        while st:
            q, p = st.pop(); comp.append((q, p))
            for dx, dz in NB:
                a, b = q + dz, p + dx
                if not (0 <= a < H and 0 <= b < W): edge = True
                elif not seen[a, b]: seen[a, b] = True; st.append((a, b))
        if edge or len(comp) > maxsize: continue
        todo = comp
        while todo:
            rest = []; add = []
            for q, p in todo:
                n = [rgb[q + dz, p + dx] for dx, dz in NB if m[q + dz, p + dx]]
                (add.append((q, p, np.mean(n, 0))) if n else rest.append((q, p)))
            for q, p, c in add: rgb[q, p] = c; m[q, p] = True
            todo = rest

def drop_shadow_bits(m):
    """losse streepjes van de platte schaduw onder de sprite weghalen"""
    lo = np.where(m.any(1))[0][0]; seen = ~m
    for x in range(m.shape[1]):
        for z in range(lo, lo + 7):
            if seen[z, x]: continue
            st, comp = [(z, x)], []; seen[z, x] = True
            while st:
                q, p = st.pop(); comp.append((q, p))
                for dx in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        a, b = q + dz, p + dx
                        if 0 <= a < m.shape[0] and 0 <= b < m.shape[1] and not seen[a, b]: seen[a, b] = True; st.append((a, b))
            if max(q for q, _ in comp) - min(q for q, _ in comp) < 3:
                for q, p in comp: m[q, p] = False

def depth(m, rgb):
    d = np.zeros(m.shape, np.float32); cur = m.copy(); i = 0
    while cur.any():
        d[cur] += 1; e = cur.copy()
        for dx, dz in NB + ([(1, 1), (1, -1), (-1, 1), (-1, -1)] if i % 2 else []): e &= shift(cur, dx, dz, False)
        cur = e; i += 1
    h = 2.3 * np.sqrt(d)
    for _ in range(3):           # zacht afronden
        s = h.copy(); w = m.astype(np.float32)
        for dx, dz in NB: s += shift(h, dx, dz); w += shift(m.astype(np.float32), dx, dz)
        h = np.where(m, s / np.maximum(w, 1), 0)
    lum = rgb @ np.array([.3, .59, .11], np.float32)
    h += np.clip(lum - .3, -.3, .5) * 4      # donkere lijnen worden groeven
    return np.where(m, np.maximum(1, np.round(h)), 0)

def glow_mask(rgb):
    mx, mn = rgb.max(-1), rgb.min(-1); sat = (mx - mn) / np.maximum(mx, 1e-4)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    if TH['tint']:
        d = np.maximum(mx - mn, 1e-4); out = np.zeros_like(mx)
        hue = np.where(mx == r, (g - b) / d % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
        for a, z, s, v, k in TH['tint']: out = np.maximum(out, ((hue >= a) & (hue <= z) & (sat > s) & (mx > v)) * k)
        return out
    hot = (r > .85) & (sat > .72) & (g > .25)
    return np.where(hot, .35 + 1.5 * np.clip((g - .3) / .5, 0, 1), 0)

def voxel_creature(rgb, m, name, mat):
    drop_shadow_bits(m); fill_holes(rgb, m); h = depth(m, rgb); g = glow_mask(rgb); c = lin(rgb)
    Q, C, G = [], [], []
    def emit(sel, corners):
        z, x = np.where(sel)
        if not len(z): return
        Q.append(np.stack([np.stack(k(x.astype(np.float32), z.astype(np.float32), z, x), -1) for k in corners], 1))
        C.append(c[z, x]); G.append(g[z, x])
    H_ = h
    emit(m, [lambda x, z, i, j: (x, -H_[i, j], z), lambda x, z, i, j: (x + 1, -H_[i, j], z),
             lambda x, z, i, j: (x + 1, -H_[i, j], z + 1), lambda x, z, i, j: (x, -H_[i, j], z + 1)])
    emit(m, [lambda x, z, i, j: (x + 1, H_[i, j], z), lambda x, z, i, j: (x, H_[i, j], z),
             lambda x, z, i, j: (x, H_[i, j], z + 1), lambda x, z, i, j: (x + 1, H_[i, j], z + 1)])
    for dx, dz in NB:
        n = shift(h, dx, dz); s = m & (n < h)
        (x0, z0), (x1, z1) = {(1, 0): ((1, 0), (1, 1)), (-1, 0): ((0, 1), (0, 0)), (0, 1): ((1, 1), (0, 1)), (0, -1): ((0, 0), (1, 0))}[(dx, dz)]
        for sg in (-1, 1):
            f = (lambda i, j: -h[i, j]) if sg < 0 else (lambda i, j, n=n: n[i, j])
            b = (lambda i, j, n=n: -n[i, j]) if sg < 0 else (lambda i, j: h[i, j])
            emit(s, [lambda x, z, i, j, f=f: (x + x0, f(i, j), z + z0), lambda x, z, i, j, b=b: (x + x0, b(i, j), z + z0),
                     lambda x, z, i, j, b=b: (x + x1, b(i, j), z + z1), lambda x, z, i, j, f=f: (x + x1, f(i, j), z + z1)])
    lo = np.where(m.any(1))[0][0]
    Q = [(q - np.array([FW / 2, 0, lo + .15 / VOX], np.float32)) * VOX for q in Q]
    return quads_to_obj(name, Q, C, G, mat, 'Beest')

# ---------- materialen ----------
def key(sock, vals):
    for f, v in vals: sock.default_value = v; sock.keyframe_insert('default_value', frame=f)
# het donker in, dan een flits, dan vol licht
def reveal(v, dark=.05, peak=1.5): return [(1, v * dark), (13, v * dark), (17, v * peak), (30, v), (LEN, v)]

def material(name, strength, rough, dark):
    mt = bpy.data.materials.new(name); mt.use_nodes = True; nt = mt.node_tree; b = nt.nodes['Principled BSDF']
    a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Kleur'
    g = nt.nodes.new('ShaderNodeAttribute'); g.attribute_name = 'Gloed'
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; key(mu.inputs[1], reveal(strength, dark))
    nt.links.new(a.outputs['Color'], b.inputs['Base Color']); nt.links.new(a.outputs['Color'], b.inputs['Emission Color'])
    nt.links.new(g.outputs['Fac'], mu.inputs[0]); nt.links.new(mu.outputs[0], b.inputs['Emission Strength'])
    b.inputs['Roughness'].default_value = rough
    return mt

M_beest, M_grond, M_vonk = material('Beest', .95, .5, .35), material('Grond', TH['scheur'], .8, .15), material('Vonk', 7, .5, .4)

# ---------- beest ----------
a = sheet(); frames = []
for i in range(N):
    f = a[:, i * FW:(i + 1) * FW]
    frames.append(voxel_creature(f[..., :3].copy(), f[..., 3] > .6, f'{ID}_{i}', M_beest))
for i, o in enumerate(frames):
    prev = None
    for t in range(LEN):
        v = int(t / 4.4) % N != i
        if v != prev: o.hide_render = v; o.keyframe_insert('hide_render', frame=t + 1); prev = v
    o.location.z = TH.get('zweef', 0)

# ---------- achtergrond en grond, allebei uit je eigen artwork ----------
im = bpy.data.images.load(os.path.join(SRC, 'bg', f'{BG}.webp')); IW, IH = im.size
art = np.empty(IW * IH * 4, np.float32); im.pixels.foreach_get(art); art = lin(art.reshape(IH, IW, 4)[..., :3])
HOR = HORS[BG] / 100; RAD, ARC, SEG = 27, 95, 64
zt = ARC * IH / IW * (1 - HOR); th = np.linspace(-1.75, 1.75, SEG + 1)
me = bpy.data.meshes.new('Decor')
me.from_pydata([(RAD * math.sin(q), RAD * math.cos(q) - 4, z) for z in (0, zt) for q in th], [], [(k, k + 1, k + SEG + 2, k + SEG + 1) for k in range(SEG)])
uv = me.uv_layers.new().data
for lp in me.loops:
    k = lp.vertex_index; uv[lp.index].uv = (.5 + th[k % (SEG + 1)] * RAD / ARC, HOR if k <= SEG else 1)
dec = link(bpy.data.objects.new('Decor', me), 'Wereld'); dec.location.z = -.4
mt = bpy.data.materials.new('Decor'); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear()
t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; t.interpolation = 'Closest'; t.extension = 'MIRROR'
e = nt.nodes.new('ShaderNodeEmission'); key(e.inputs[1], reveal(.8, .06, 1.6)); o = nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(t.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0]); me.materials.append(mt)

T = .25; X, Y = 220, 170
gx, gy = np.meshgrid(np.arange(X), np.arange(Y)); px = (gx - X / 2) * T; py = (gy - 78) * T
pts = np.stack([rng.uniform(-28, 28, 120), rng.uniform(-20, 23, 120)], 1)
dd = np.sort(np.sqrt((px[..., None] - pts[:, 0]) ** 2 + (py[..., None] - pts[:, 1]) ** 2), -1)
edge = dd[..., 1] - dd[..., 0]; crack = (edge < TH.get('breed', .28)) & (rng.random(edge.shape) > .05)
hh = np.round((np.clip(edge, 0, 1) * .12 + rng.random(edge.shape) * .07) / .05) * .05
far = np.clip((np.abs(px) - 9) / 9, 0, 1) + np.clip((py - 6) / 10, 0, 1)
hh += np.round(far * rng.random(edge.shape) * .9 / .25) * .25 - .22; hh[crack] = -.27
v = np.clip((HOR - .03) * gy / Y * .8 + .02, .01, HOR - .02)
u = np.clip(.18 + .64 * gx / X + rng.uniform(-.01, .01, gx.shape), 0, .999)
col = art[(v * IH).astype(int), (u * IW).astype(int)] * (.65 + rng.random(edge.shape)[..., None] * .6) * TH.get('grond', 1)
hot = lin(np.array(TH['gloed'], np.float32)) * (.75 + .5 * rng.random(edge.shape)[..., None])
col = np.where(crack[..., None], hot, col)
def boxes(name, cx, cy, z0, z1, s, c, g, mat, colname):
    cx, cy, z0, z1, s = [np.asarray(q, np.float32).ravel() for q in np.broadcast_arrays(cx, cy, z0, z1, s)]
    s = s / 2; P = lambda sx, sy, z: np.stack([cx + sx * s, cy + sy * s, z], -1)
    Q = [np.stack(q, 1) for q in ([P(-1, -1, z1), P(1, -1, z1), P(1, 1, z1), P(-1, 1, z1)], [P(-1, -1, z0), P(1, -1, z0), P(1, -1, z1), P(-1, -1, z1)],
         [P(1, -1, z0), P(1, 1, z0), P(1, 1, z1), P(1, -1, z1)], [P(1, 1, z0), P(-1, 1, z0), P(-1, 1, z1), P(1, 1, z1)], [P(-1, 1, z0), P(-1, -1, z0), P(-1, -1, z1), P(-1, 1, z1)])]
    return quads_to_obj(name, Q, [np.reshape(c, (-1, 3))] * 5, [np.ravel(g)] * 5, mat, colname)
boxes('Grond', px, py, -1.2, hh, T, col, crack * 1., M_grond, 'Wereld')
R = []
for _ in range(80):
    x = random.choice((-1, 1)) * random.uniform(9, 19); y = random.uniform(0, 14)
    R.append((x, y, max(.4, (abs(x) - 8) * .34 * random.uniform(.4, 1.5)), random.uniform(.7, 1.6)))
R = np.array(R); steen = art[int(IH * .03):int(IH * HOR * .8)].reshape(-1, 3).mean(0) * .7 * TH.get('grond', 1)
boxes('Zuilen', R[:, 0], R[:, 1], -1, R[:, 2], R[:, 3], steen * (.6 + rng.random((len(R), 1))), np.zeros(len(R)), M_grond, 'Wereld')

# ---------- deeltjes: opstijgend, sneeuw of regen ----------
cube = bpy.data.meshes.new('Vonk'); s = .5
cube.from_pydata([(x, y, z) for x in (-s, s) for y in (-s, s) for z in (-s, s)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
at = cube.attributes.new('Kleur', 'FLOAT_COLOR', 'FACE'); ag = cube.attributes.new('Gloed', 'FLOAT', 'FACE'); vc = lin(np.array(TH['vonk'], np.float32))
W = TH['weer']; sterk = {'op': 1, 'sneeuw': .25, 'regen': .12}[W]
for i in range(6): at.data[i].color = (*[float(q) for q in vc], 1); ag.data[i].value = sterk
cube.materials.append(M_vonk)
for i in range(150 if W == 'regen' else 100):
    o = link(bpy.data.objects.new(f'Vonk_{i}', cube), 'Deeltjes'); k = random.uniform(.03, .1); x, ph, sw = random.uniform(-10, 10), random.random(), random.uniform(.2, .8)
    o.scale = (.025, .025, .9) if W == 'regen' else (k,) * 3; H = 18; o.location.y = random.uniform(-7, 11)
    sp = {'op': .012, 'sneeuw': -.008, 'regen': -.07}[W] * random.uniform(.6, 1.5)
    if W != 'regen': o.rotation_euler = [random.random() * 3 for _ in range(3)]
    for f in range(1, LEN + 1, 1 if W == 'regen' else 3):
        o.location.x = x + (0 if W == 'regen' else sw * math.sin(f * .06 + ph * 6)); o.location.z = ((ph + f * sp) % 1) * H; o.keyframe_insert('location', frame=f)

# ---------- licht ----------
def light(n, loc, en, colr, size, dark):
    l = bpy.data.lights.new(n, 'AREA'); l.color = colr; l.size = size
    for f, v in reveal(en, dark): l.energy = v; l.keyframe_insert('energy', frame=f)
    o = link(bpy.data.objects.new(n, l), 'Licht'); o.location = loc
    o.rotation_euler = (Vector((0, 0, 5)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
light('Hoofdlicht', (-9, -11, 12), 1500 * TH.get('licht', 1), TH.get('hoofd', (1, .86, .76)), 5, .01)
light('Rand_warm', (8, 8, 9), 2600, TH['rand1'], 4, .25)       # randen zie je al in het donker
light('Rand_koel', (-10, 7, 8), 2000, TH['rand2'], 4, .35)
w = bpy.data.worlds.new('Wereld'); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']
b.inputs[0].default_value = (*(art[int(IH * .5):].reshape(-1, 3).mean(0)), 1); key(b.inputs[1], reveal(.9, .05))

# ---------- camera: laag en dichtbij, zwaait uit naar voren ----------
aim = link(bpy.data.objects.new('Focus', None), 'Camera'); cd = bpy.data.cameras.new('Camera')
cam = link(bpy.data.objects.new('Camera', cd), 'Camera'); sc.camera = cam
cd.lens = 34; cd.dof.use_dof = True; cd.dof.focus_object = aim; cd.dof.aperture_fstop = .8
c = cam.constraints.new('TRACK_TO'); c.target = aim; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
HI = FH * VOX
for f in range(1, LEN + 1):
    p = min(1, (f - 1) / 44); p = 1 - (1 - p) ** 3; q = f / LEN
    an = -.8 + .92 * p + .06 * q; di = 14 + 10 * p - .7 * q
    sh = max(0, 1 - abs(f - 18) / 7) * .22
    aim.location = (sh * math.sin(f * 2.3), 0, HI * .62 - HI * .12 * p + TH.get('zweef', 0) + sh * math.cos(f * 3.1)); aim.keyframe_insert('location', frame=f)
    cam.location = (di * math.sin(an), -di * math.cos(an), 1.4 + 2.8 * p); cam.keyframe_insert('location', frame=f)

# ---------- render ----------
r = sc.render; r.resolution_x, r.resolution_y, r.fps = 540, 960, FPS; sc.frame_start, sc.frame_end = 1, LEN
sc.view_settings.view_transform = 'Standard'; sc.eevee.taa_render_samples = 24
g = bpy.data.node_groups.new('Bloom', 'CompositorNodeTree'); g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
rl, gla, go = g.nodes.new('CompositorNodeRLayers'), g.nodes.new('CompositorNodeGlare'), g.nodes.new('NodeGroupOutput')
for k, v in dict(Type='Bloom', Threshold=1.0, Strength=.55, Size=.6).items(): gla.inputs[k].default_value = v
g.links.new(rl.outputs['Image'], gla.inputs['Image']); g.links.new(gla.outputs['Image'], go.inputs[0]); sc.compositing_node_group = g
os.makedirs(OUT, exist_ok=True)
if MODE == 'test':
    r.resolution_percentage = 60
    for f in (9, 20, LEN): sc.frame_set(f); r.filepath = os.path.join(OUT, f'{ID}_{f}.png'); bpy.ops.render.render(write_still=True)
else:
    s = r.image_settings; s.media_type = 'VIDEO'; s.file_format = 'FFMPEG'
    r.ffmpeg.format = 'MPEG4'; r.ffmpeg.codec = 'H264'; r.ffmpeg.constant_rate_factor = 'MEDIUM'; r.ffmpeg.ffmpeg_preset = 'BEST'
    r.use_file_extension = False; r.filepath = os.path.join(OUT, ID + '.mp4'); bpy.ops.render.render(animation=True)
print('KLAAR', ID)
