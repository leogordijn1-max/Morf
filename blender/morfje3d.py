"""Eerste 3D-proef: maakt blender/scenes/vulkaros.blend (Asmuil, liggend, loop van 5 s).
blender -b --factory-startup -P morfje3d.py -- <id> <framebreedte> <framehoogte> <bg> <uitmap> <still|save>
"""
import bpy, sys, os, math, random
import numpy as np
from mathutils import Vector

ID, FW, FH, BG, OUT, MODE = sys.argv[sys.argv.index('--') + 1:][:6]
FW, FH = int(FW), int(FH)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = ROOT
VOX = 0.05                       # een pixel = 5 cm
N, FPS, LEN = 6, 24, 120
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
    hot = (r > .85) & (sat > .72) & (g > .25)
    return np.where(hot, .35 + 1.5 * np.clip((g - .3) / .5, 0, 1), 0)

def voxel_creature(rgb, m, name, mat):
    fill_holes(rgb, m); h = depth(m, rgb); g = glow_mask(rgb); c = lin(rgb)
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
    Q = [(q - np.array([FW / 2, 0, lo + 4], np.float32)) * VOX for q in Q]
    return quads_to_obj(name, Q, C, G, mat, 'Beest')

# ---------- materialen ----------
def material(name, strength, rough=.55, pulse=False):
    mt = bpy.data.materials.new(name); mt.use_nodes = True; nt = mt.node_tree; b = nt.nodes['Principled BSDF']
    a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Kleur'
    g = nt.nodes.new('ShaderNodeAttribute'); g.attribute_name = 'Gloed'
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = strength
    nt.links.new(a.outputs['Color'], b.inputs['Base Color']); nt.links.new(a.outputs['Color'], b.inputs['Emission Color'])
    nt.links.new(g.outputs['Fac'], mu.inputs[0]); nt.links.new(mu.outputs[0], b.inputs['Emission Strength'])
    b.inputs['Roughness'].default_value = rough
    if pulse:                    # lava ademt, loopt rond over de hele clip
        d = mu.inputs[1].driver_add('default_value').driver
        d.expression = f'{strength}*(1+0.28*sin(frame/{LEN}*2*pi*3))'
    return mt

M_beest, M_grond, M_vonk = material('Beest', .95, .5, True), material('Grond', 5, .8, True), material('Vonk', 9)

# ---------- beest ----------
a = sheet(); frames = []
for i in range(N):
    f = a[:, i * FW:(i + 1) * FW]
    frames.append(voxel_creature(f[..., :3].copy(), f[..., 3] > .6, f'{ID}_{i}', M_beest))
seq = [int(t / LEN * 5 * N) % N for t in range(LEN + 1)]
for i, o in enumerate(frames):
    prev = None
    for t, s in enumerate(seq):
        v = s != i
        if v != prev:
            o.hide_render = o.hide_viewport = v
            o.keyframe_insert('hide_render', frame=t + 1); o.keyframe_insert('hide_viewport', frame=t + 1); prev = v

# ---------- grond: voxeltegels met lavascheuren ----------
T = .25; X, Y = 240, 150
gx, gy = np.meshgrid(np.arange(X), np.arange(Y)); px = (gx - X / 2) * T; py = (gy - 60) * T
pts = np.stack([rng.uniform(-30, 30, 130), rng.uniform(-15, 22, 130)], 1)
dd = np.sort(np.sqrt((px[..., None] - pts[:, 0]) ** 2 + (py[..., None] - pts[:, 1]) ** 2), -1)
edge = dd[..., 1] - dd[..., 0]; crack = (edge < .3) & (rng.random(edge.shape) > .04)
hh = np.round((np.clip(edge, 0, 1) * .12 + rng.random(edge.shape) * .07) / .05) * .05
far = np.clip((np.abs(px) - 9) / 9, 0, 1) + np.clip((py - 5) / 9, 0, 1)
hh += np.round(far * rng.random(edge.shape) * 1.1 / .25) * .25
hh -= 0.22; hh[crack] = -.27
base = np.array([.030, .017, .045]); col = base * (.6 + rng.random(edge.shape)[..., None] * .9)
hot = np.stack([np.ones_like(edge), .12 + .3 * rng.random(edge.shape), np.full_like(edge, .012)], -1)
col = np.where(crack[..., None], hot, col); gl = crack * 1.
def boxes(name, cx, cy, z0, z1, s, c, g, mat, colname):
    cx, cy, z0, z1, s = [np.asarray(q, np.float32).ravel() for q in np.broadcast_arrays(cx, cy, z0, z1, s)]
    s = s / 2; P = lambda sx, sy, z: np.stack([cx + sx * s, cy + sy * s, z], -1)
    Q = [np.stack(q, 1) for q in ([P(-1, -1, z1), P(1, -1, z1), P(1, 1, z1), P(-1, 1, z1)], [P(-1, -1, z0), P(1, -1, z0), P(1, -1, z1), P(-1, -1, z1)],
         [P(1, -1, z0), P(1, 1, z0), P(1, 1, z1), P(1, -1, z1)], [P(1, 1, z0), P(-1, 1, z0), P(-1, 1, z1), P(1, 1, z1)], [P(-1, 1, z0), P(-1, -1, z0), P(-1, -1, z1), P(-1, 1, z1)])]
    return quads_to_obj(name, Q, [np.reshape(c, (-1, 3))] * 5, [np.ravel(g)] * 5, mat, colname)
boxes('Grond', px, py, -1.2, hh, T, col, gl, M_grond, 'Wereld')

# basaltzuilen links en rechts
R = []
for _ in range(95):
    sd = random.choice((-1, 1)); x = sd * random.uniform(9.5, 19); y = random.uniform(-1, 13)
    R.append((x, y, max(.5, (abs(x) - 8) * .42 * random.uniform(.5, 1.5)), random.uniform(.7, 1.7)))
R = np.array(R)
boxes('Zuilen', R[:, 0], R[:, 1], -1, R[:, 2], R[:, 3], base * (.7 + rng.random((len(R), 1)) * 1.1), np.zeros(len(R)), M_grond, 'Wereld')

# ---------- achtergrond: eigen artwork als lichtgevend decor ----------
im = bpy.data.images.load(os.path.join(SRC, 'bg', BG + '.webp')); HOR = .29
RAD, ARC, SEG = 27, 62, 48          # halve cilinder, artwork spiegelt aan de randen
bhh = ARC * im.size[1] / im.size[0]; zt = bhh * (1 - HOR)
th = np.linspace(-1.75, 1.75, SEG + 1)
me = bpy.data.meshes.new('Decor')
me.from_pydata([(RAD * math.sin(q), RAD * math.cos(q) - 4, z) for z in (0, zt) for q in th], [], [(k, k + 1, k + SEG + 2, k + SEG + 1) for k in range(SEG)])
uv = me.uv_layers.new().data
for lp in me.loops:
    k = lp.vertex_index; uv[lp.index].uv = (.5 + th[k % (SEG + 1)] * RAD / ARC, HOR if k <= SEG else 1)
dec = link(bpy.data.objects.new('Decor', me), 'Wereld'); dec.location.z = -.6
mt = bpy.data.materials.new('Decor'); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear()
t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; t.interpolation = 'Closest'; t.extension = 'MIRROR'
e = nt.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value = .85; o = nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(t.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0]); me.materials.append(mt)

# ---------- vonken ----------
cube = bpy.data.meshes.new('Vonk')
s = .5; V = [(x, y, z) for x in (-s, s) for y in (-s, s) for z in (-s, s)]
cube.from_pydata(V, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
at = cube.attributes.new('Kleur', 'FLOAT_COLOR', 'FACE'); ag = cube.attributes.new('Gloed', 'FLOAT', 'FACE')
for i in range(6): at.data[i].color = (1, .2, .02, 1); ag.data[i].value = 1
cube.materials.append(M_vonk)
for i in range(90):
    o = link(bpy.data.objects.new(f'Vonk_{i}', cube), 'Vonken'); k = random.uniform(.03, .1); o.scale = (k,) * 3
    x, y = random.uniform(-11, 11), random.uniform(-5, 10); H = 11; ph = random.random(); sp = random.choice((1, 1, 2)); sw = random.uniform(.2, .8)
    for ax, ex in ((0, f'{x:.3f}+{sw:.3f}*sin(frame/{LEN}*2*pi*{sp}+{ph*6:.3f})'), (2, f'(({ph:.4f}+frame/{LEN}*{sp})%1)*{H}')):
        o.driver_add('location', ax).driver.expression = ex
    o.location.y = y; o.rotation_euler = [random.random() * 3 for _ in range(3)]

# ---------- licht ----------
def light(n, kind, loc, tgt, en, colr, size=3):
    l = bpy.data.lights.new(n, kind); l.energy = en; l.color = colr
    if kind == 'AREA': l.size = size
    o = link(bpy.data.objects.new(n, l), 'Licht'); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
light('Hoofdlicht', 'AREA', (-9, -11, 12), (0, 0, 5), 1500, (1, .80, .68), 5)
light('Rand_vuur', 'AREA', (8, 8, 9), (0, 0, 5), 2600, (1, .30, .07), 4)
light('Rand_paars', 'AREA', (-10, 7, 8), (0, 0, 5), 2000, (.45, .22, 1), 4)
light('Lava_onder', 'AREA', (0, -5, .4), (0, 0, 5), 90, (1, .25, .04), 6)
w = bpy.data.worlds.new('Wereld'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.05, .02, .09, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8

# ---------- camera: boog om het beest, naadloze loop ----------
aim = link(bpy.data.objects.new('Focus', None), 'Camera'); aim.location = (0, 0, 4.9)
cd = bpy.data.cameras.new('Camera'); cam = link(bpy.data.objects.new('Camera', cd), 'Camera'); sc.camera = cam
cd.lens = 36; cd.dof.use_dof = True; cd.dof.focus_object = aim; cd.dof.aperture_fstop = .5
c = cam.constraints.new('TRACK_TO'); c.target = aim; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
ang = f'0.62*sin(frame/{LEN}*2*pi)'; dist = f'(22.5-1.5*cos(frame/{LEN}*4*pi))'
for ax, ex in ((0, f'{dist}*sin({ang})'), (1, f'-{dist}*cos({ang})'), (2, f'5.6+1.5*sin(frame/{LEN}*2*pi+1)')):
    cam.driver_add('location', ax).driver.expression = ex

# ---------- render ----------
r = sc.render; r.resolution_x, r.resolution_y, r.fps = 1280, 720, FPS
sc.frame_start, sc.frame_end = 1, LEN
sc.view_settings.view_transform = 'Standard'; sc.eevee.taa_render_samples = 24
if hasattr(sc.eevee, 'use_raytracing'): sc.eevee.use_raytracing = False
g = bpy.data.node_groups.new('Bloom', 'CompositorNodeTree'); g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
rl, gla, go = g.nodes.new('CompositorNodeRLayers'), g.nodes.new('CompositorNodeGlare'), g.nodes.new('NodeGroupOutput')
for k, v in dict(Type='Bloom', Threshold=1.0, Strength=.55, Size=.6).items():
    try: gla.inputs[k].default_value = v
    except Exception as ex: print('GLARE', k, ex)
g.links.new(rl.outputs['Image'], gla.inputs['Image']); g.links.new(gla.outputs['Image'], go.inputs[0]); sc.compositing_node_group = g

os.makedirs(OUT, exist_ok=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, ID + '.blend'), compress=True)
print('FACES', sum(len(o.data.polygons) for o in frames))
if MODE == 'still':
    import time
    for f in (31, 60, 91):
        t0 = time.time(); sc.frame_set(f); r.filepath = os.path.join(OUT, f'test_{f}.png'); bpy.ops.render.render(write_still=True); print('RENDER', f, round(time.time() - t0, 1), 's')
