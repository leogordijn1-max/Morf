"""Haalbaarheidsproef voor de audit: held met skelet + procedureel bosgebied. Geen productiecode.

blender -b --factory-startup -P blender/proef/gebied.py -- <beeld|sprites|glb|bake> <uitmap>
"""
import bpy, sys, os, math, json, time
import numpy as np
from mathutils import Vector
MODUS, UIT = sys.argv[sys.argv.index('--') + 1:][:2]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
src = open(os.path.join(ROOT, 'blender', 'baas_intro.py'), encoding='utf-8').read()
sys.argv = ['x', '--', 'knopbeer', UIT]; __file__ = os.path.join(ROOT, 'blender', 'baas_intro.py')
exec(src[:src.index('# ---------- materialen')])          # hergebruikt sprite -> voxel uit de baas-intro's
MODE, OUT = MODUS, UIT; rng = np.random.default_rng(3); info = {}

def mat(name, rough=.8, glow=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Kleur'; nt.links.new(a.outputs[0], b.inputs['Base Color'])
    if glow: nt.links.new(a.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow
    return m
M, MG, MW = mat('Mat'), mat('Gloeit', .6, 3), mat('Water', .08, .25)

DIR = [((1,0,0), [(1,0,0),(1,1,0),(1,1,1),(1,0,1)]), ((-1,0,0), [(0,1,0),(0,0,0),(0,0,1),(0,1,1)]), ((0,1,0), [(1,1,0),(0,1,0),(0,1,1),(1,1,1)]),
       ((0,-1,0), [(0,0,0),(1,0,0),(1,0,1),(0,0,1)]), ((0,0,1), [(0,0,1),(1,0,1),(1,1,1),(0,1,1)]), ((0,0,-1), [(0,1,0),(1,1,0),(1,0,0),(0,0,0)])]
def grid_mesh(name, occ, col, size, origin=(0, 0, 0), bottom=True):
    """alleen buitenvlakken van een voxelraster (sRGB-kleuren)"""
    p = np.pad(occ, 1); Q, C = [], []
    for d, cs in (DIR if bottom else DIR[:5]):
        n = p[1+d[0]:p.shape[0]-1+d[0], 1+d[1]:p.shape[1]-1+d[1], 1+d[2]:p.shape[2]-1+d[2]]; w = np.argwhere(occ & ~n)
        if len(w): Q.append(w[:, None] + np.array(cs)[None]); C.append(col[tuple(w.T)])
    v = (np.concatenate(Q).reshape(-1, 3) * size + np.array(origin)).astype(np.float32); k = len(v) // 4
    me = bpy.data.meshes.new(name); me.vertices.add(k*4); me.vertices.foreach_set('co', v.ravel()); me.loops.add(k*4)
    me.loops.foreach_set('vertex_index', np.arange(k*4, dtype=np.int32)); me.polygons.add(k); me.polygons.foreach_set('loop_start', np.arange(0, k*4, 4, dtype=np.int32))
    c = np.ones((k*4, 4), np.float32); c[:, :3] = np.repeat(lin(np.concatenate(C).astype(np.float32)), 4, 0)
    a = me.color_attributes.new('Kleur', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', c.ravel()); me.color_attributes.active_color = a
    me.update(calc_edges=True); return me
def obj(me, m, col, loc=(0, 0, 0), rot=0, s=1):
    if not me.materials: me.materials.append(m)
    o = link(bpy.data.objects.new(me.name, me), col); o.location = loc; o.rotation_euler.z = rot; o.scale = (s,)*3; return o

# ---------- held: voxeldelen, elk vast aan een bot ----------
def held():
    V = .055; huid, haar, jas, broek, laars, sjaal, tas = (.96,.76,.6), (.36,.2,.16), (.18,.42,.52), (.24,.22,.34), (.42,.26,.18), (.96,.66,.18), (.62,.4,.22)
    parts = {}
    def box(b, x, y, z, c):                     # halfopen bereiken in voxels
        parts.setdefault(b, []).append((x, y, z, c))
    for s, n in ((-1, 'L'), (1, 'R')):
        lx = (-4, -1) if s < 0 else (1, 4); ax = (-7, -4) if s < 0 else (4, 7)
        box('been'+n, lx, (-2, 2), (5, 10), broek); box('scheen'+n, lx, (-2, 2), (2, 5), broek); box('scheen'+n, lx, (-3, 2), (0, 2), laars); box('scheen'+n, lx, (-2, 2), (2, 3), laars)
        box('arm'+n, ax, (-2, 1), (13, 17), jas); box('onderarm'+n, ax, (-2, 1), (10, 13), jas); box('onderarm'+n, ax, (-2, 1), (9, 10), huid)
    box('romp', (-4, 4), (-2, 2), (9, 17), jas); box('romp', (-4, 4), (-2, 2), (9, 10), laars); box('romp', (-1, 1), (-3, -2), (10, 16), (.13,.32,.41))
    box('romp', (-3, 3), (2, 5), (10, 16), tas); box('romp', (-3, 3), (5, 6), (11, 13), (.5,.31,.17)); box('romp', (-5, 5), (-3, 3), (16, 18), sjaal); box('romp', (2, 4), (3, 4), (8, 17), sjaal)
    box('hoofd', (-5, 5), (-4, 4), (18, 26), huid); box('hoofd', (-6, 6), (-3, 5), (21, 28), haar); box('hoofd', (-5, 5), (-5, -3), (24, 28), haar); box('hoofd', (-6, -4), (-5, -3), (22, 25), haar); box('hoofd', (-5, 5), (3, 5), (18, 22), haar)
    box('hoofd', (-3, -2), (-5, -4), (20, 23), (.12,.1,.16)); box('hoofd', (2, 3), (-5, -4), (20, 23), (.12,.1,.16)); box('hoofd', (-1, 2), (-1, 2), (28, 29), haar); box('hoofd', (0, 3), (0, 3), (29, 30), haar)
    meshes = []
    ar = bpy.data.armatures.new('Skelet'); rig = link(bpy.data.objects.new('Held', ar), 'Held'); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
    B = dict(romp=((0,0,9),(0,0,17),None), hoofd=((0,0,17),(0,0,26),'romp'))
    for s, n in ((-1,'L'),(1,'R')): B.update({'been'+n:((2.5*s,0,10),(2.5*s,0,5),'romp'), 'scheen'+n:((2.5*s,0,5),(2.5*s,0,0),'been'+n), 'arm'+n:((5.5*s,-.5,17),(5.5*s,-.5,13),'romp'), 'onderarm'+n:((5.5*s,-.5,13),(5.5*s,-.5,9),'arm'+n)})
    for n, (h, t, p) in B.items():
        b = ar.edit_bones.new(n); b.head = Vector(h)*V; b.tail = Vector(t)*V; b.parent = ar.edit_bones[p] if p else None; b.roll = 0
    bpy.ops.object.mode_set(mode='OBJECT')
    for bone, bs in parts.items():
        occ = np.zeros((24, 20, 34), bool); col = np.zeros((24, 20, 34, 3), np.float32)
        for x, y, z, c in bs:
            sl = (slice(x[0]+12, x[1]+12), slice(y[0]+10, y[1]+10), slice(*z)); occ[sl] = True; col[sl] = np.array(c) * (1 - .1 * rng.random((x[1]-x[0], y[1]-y[0], z[1]-z[0], 1)))
        o = obj(grid_mesh('h_'+bone, occ, col, V, (-12*V, -10*V, 0)), M, 'Held'); g = o.vertex_groups.new(name=bone); g.add(range(len(o.data.vertices)), 1, 'REPLACE'); meshes.append(o)
    with bpy.context.temp_override(active_object=meshes[0], selected_editable_objects=meshes, object=meshes[0]): bpy.ops.object.join()
    lijf = meshes[0]; lijf.name = 'Held_lijf'; lijf.parent = rig; lijf.modifiers.new('Skelet', 'ARMATURE').object = rig
    rig.animation_data_create()
    def act(name, n, pose):
        a = bpy.data.actions.new(name); a.use_fake_user = True; rig.animation_data.action = a
        for f in range(0, n + 1, 3):
            for b, (rx, dz) in pose(f / n * 2 * math.pi).items():
                pb = rig.pose.bones[b]; pb.rotation_mode = 'XYZ'; pb.rotation_euler.x = rx; pb.keyframe_insert('rotation_euler', frame=f)
                if dz is not None: pb.location.y = dz; pb.keyframe_insert('location', frame=f)
        t = rig.animation_data.nla_tracks.new(); t.name = name; st = t.strips.new(name, 0, a); t.mute = True; return a
    S = math.sin
    def loop(p): return {'romp': (-.07, abs(S(p))*.05), 'hoofd': (.05, None), 'beenL': (.75*S(p), None), 'beenR': (-.75*S(p), None), 'scheenL': (-.9*max(0, S(p-1.4)), None), 'scheenR': (-.9*max(0, -S(p-1.4)), None),
                         'armL': (-.6*S(p), None), 'armR': (.6*S(p), None), 'onderarmL': (.45, None), 'onderarmR': (.45, None)}
    def rust(p): return {'romp': (0, .012*S(p)), 'hoofd': (.04*S(p), None), 'beenL': (0, None), 'beenR': (0, None), 'scheenL': (0, None), 'scheenR': (0, None), 'armL': (.05*S(p), None), 'armR': (-.05*S(p), None), 'onderarmL': (.12, None), 'onderarmR': (.12, None)}
    act('rust', 48, rust); w = act('lopen', 24, loop)
    info['held'] = dict(driehoeken=len(lijf.data.polygons)*2, botten=len(ar.bones), animaties=['rust', 'lopen']); return rig, lijf

# ---------- gebied: Fluisterbos, volledig procedureel ----------
def gebied():
    T = .25; X, Y = 104, 190; gx, gy = np.meshgrid(np.arange(X), np.arange(Y), indexing='ij'); x, y = (gx-X/2)*T, (gy-46)*T
    def noise(f, seed):
        r = np.random.default_rng(seed); g = r.random((64, 64)); u, v = x/f+20, y/f+20; i, j = u.astype(int) % 63, v.astype(int) % 63; a, b = u % 1, v % 1; a, b = a*a*(3-2*a), b*b*(3-2*b)
        return (g[i,j]*(1-a)+g[i+1,j]*a)*(1-b)+(g[i,j+1]*(1-a)+g[i+1,j+1]*a)*b
    pad = np.abs(x - 1.5*np.sin(y*.32) - .5) + .5*noise(1, 5); opp = noise(4, 1)*.7 + noise(1.6, 2)*.3
    h = 3 + np.round(opp*3 + np.clip(np.abs(x) - 4.5, 0, 9)*.9*noise(3, 7)).astype(int); weg = pad < 1.35; h[weg] = 4
    pl = ((x+4.2)/2.5)**2 + ((y-3.6)/3.1)**2 + .5*noise(1.2, 9); water = pl < 1.05; oever = (pl < 1.45) & ~water; h[water] = 2; h[oever] = 3
    H = h.max() + 1; occ = np.arange(H)[None, None] < h[..., None]; r = rng.random((X, Y, 1))
    gras = np.array([.33,.53,.17])*(1-r) + np.array([.5,.68,.24])*r; gras = gras*(.72+.5*opp[..., None]); pd_ = np.array([.62,.49,.31])*(.82+.3*r); st = np.array([.44,.42,.36])*(.8+.4*r)
    top = np.where(weg[..., None], pd_, np.where((oever | water)[..., None], st, gras)); col = np.repeat((np.array([.33,.24,.16])*(.8+.4*r))[:, :, None], H, 2)
    zi = np.clip(h-1, 0, H-1); np.put_along_axis(col, zi[..., None, None].repeat(3, 3), top[:, :, None], 2)
    ver = np.clip((y-9)/16, 0, .75)[..., None, None]; col = col*(1-ver) + np.array([.30,.55,.50])*ver           # sfeernevel in de kleur gebakken
    org = (-X/2*T, -46*T, 0); obj(grid_mesh('Grond', occ, col, T, org, False), M, 'Gebied')
    wo = np.zeros((X, Y, 1), bool); wo[..., 0] = water; wc = np.repeat((np.array([.12,.5,.55])*(.85+.35*r))[:, :, None], 1, 2); obj(grid_mesh('Water', wo, wc, T, (org[0], org[1], 1.7*T), False), MW, 'Gebied')
    hoogte = lambda a, b: h[int(np.clip(a/T+X/2, 0, X-1)), int(np.clip(b/T+46, 0, Y-1))]*T
    def boom(seed):
        q = np.random.default_rng(seed); n = 30; o = np.zeros((n, n, 40), bool); c = np.zeros((n, n, 40, 3), np.float32); g = np.stack(np.meshgrid(np.arange(n), np.arange(n), np.arange(40), indexing='ij'), -1)
        for z in range(24):
            R = 2.1 + max(0, 5-z)*.5; m = np.hypot(g[..., z, 0]-15-math.sin(z*.2+seed), g[..., z, 1]-15) < R; o[..., z] |= m; c[..., z, :][m] = np.array([.36,.24,.15])*(.8+.4*q.random((m.sum(), 1)))
        for _ in range(8):
            p = np.array([15+q.uniform(-6, 6), 15+q.uniform(-6, 6), q.uniform(20, 32)]); R = q.uniform(4.5, 6.8); d = np.sqrt((((g-p)/(1, 1, .75))**2).sum(-1)) + q.random(o.shape)*1.5; m = d < R
            o |= m; c[m] = (np.array([.2,.42,.14]) + np.array([.32,.32,.1])*np.clip((g[m][:, 2:]-p[2])/R*.6+.4, 0, 1))*(.85+.3*q.random((m.sum(), 1)))
        return grid_mesh(f'Boom{seed}', o, c, .17, (-15*.17, -15*.17, 0))
    BM = [boom(s) for s in range(4)]; geplant = []
    for _ in range(900):
        a, b = rng.uniform(-12, 12), rng.uniform(-5, 34); i, j = int(a/T+X/2), int(b/T+46)
        if pad[i, j] < 3.4 or pl[i, j] < 1.9 or any(math.hypot(a-p, b-q) < 2.5 for p, q in geplant) or (b < 2 and abs(a) < 5.5): continue
        geplant.append((a, b)); obj(BM[len(geplant) % 4], M, 'Gebied', (a, b, hoogte(a, b)-.2), rng.uniform(0, 6.3), rng.uniform(.8, 1.35))
    def ding(n, dims, f, V):
        o = np.zeros(dims, bool); c = np.zeros((*dims, 3), np.float32)
        for i in np.ndindex(dims):
            k = f(*i)
            if k is not None: o[i] = True; c[i] = np.array(k)*(.85+.3*rng.random())
        return grid_mesh(n, o, c, V, (-dims[0]*V/2, -dims[1]*V/2, 0))
    R9 = lambda i, j, k: math.dist((i, j, k*1.3), (4, 4, 2))
    rots = ding('Rots', (9, 9, 7), lambda i, j, k: None if R9(i, j, k) > 4.3+math.sin(i*2+j)*.5 else ((.36,.5,.2) if k > 3 else (.46,.46,.42)), .13)
    pol = ding('Pol', (7, 7, 6), lambda i, j, k: (.42+.05*k,.64+.04*k,.2) if (i*3+j*5) % 7 < 2 and k < 3+(i*j) % 4 else None, .07)
    bloem = lambda n, c: ding(n, (3, 3, 6), lambda i, j, k: (.3,.55,.2) if i == j == 1 and k < 4 else c if k == 4 and (i == 1 or j == 1) else (1,.9,.4) if k == 5 and i == j == 1 else None, .06)
    BL = [bloem('BloemP', (.72,.45,.95)), bloem('BloemW', (.97,.95,.9)), bloem('BloemR', (.95,.45,.5))]
    padd = ding('Paddenstoel', (7, 7, 7), lambda i, j, k: (.95,.9,.75) if k < 4 and abs(i-3) < 1.1 and abs(j-3) < 1.1 else (.98,.55,.16) if k >= 4 and math.dist((i, j), (3, 3)) < 3.7-(k-4) else None, .07)
    for k, (me, n) in enumerate([(rots, 60), (pol, 620), (BL[0], 130), (BL[1], 130), (BL[2], 70), (padd, 60)]):
        for _ in range(n):
            a, b = rng.uniform(-11, 11), rng.uniform(-6, 24); i, j = int(a/T+X/2), int(b/T+46)
            if weg[i, j] or water[i, j] or (k == 0 and pad[i, j] < 1.9): continue
            obj(me, MG if me is padd else M, 'Gebied', (a, b, hoogte(a, b)-.03), rng.uniform(0, 6.3), rng.uniform(.7, 1.4))
    os_ = bpy.data.collections['Gebied'].objects; info['gebied'] = dict(objecten=len(os_), unieke_meshes=len({o.data for o in os_}), driehoeken=sum(len(o.data.polygons)*2 for o in os_), driehoeken_uniek=sum(len(m.polygons)*2 for m in {o.data for o in os_}))
    return hoogte

def zon():
    s = bpy.data.lights.new('Zon', 'SUN'); s.energy = 4.2; s.color = (1, .87, .62); s.angle = .03; o = link(bpy.data.objects.new('Zon', s), 'Licht'); o.rotation_euler = (.75, .5, .35)
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.22, .45, .5, 1); b.inputs[1].default_value = .75
def camera(loc, tgt, lens):
    c = bpy.data.cameras.new('Cam'); o = link(bpy.data.objects.new('Cam', c), 'Licht'); o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); c.lens = lens; sc.camera = o; return c
def bloom():
    g = bpy.data.node_groups.new('B', 'CompositorNodeTree'); g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); a, b, c = g.nodes.new('CompositorNodeRLayers'), g.nodes.new('CompositorNodeGlare'), g.nodes.new('NodeGroupOutput')
    for k, v in dict(Type='Bloom', Threshold=.9, Strength=.35, Size=.6).items(): b.inputs[k].default_value = v
    g.links.new(a.outputs['Image'], b.inputs['Image']); g.links.new(b.outputs['Image'], c.inputs[0]); sc.compositing_node_group = g
def billboard(sp, fw, fh, breed, loc, flip=False):
    im = bpy.data.images.load(os.path.join(ROOT, 'px', sp + '.png')); hh = breed*fh/fw; me = bpy.data.meshes.new(sp); me.from_pydata([(-breed/2, 0, 0), (breed/2, 0, 0), (breed/2, .35*hh, hh*.94), (-breed/2, .35*hh, hh*.94)], [], [(0, 1, 2, 3)])
    u = me.uv_layers.new().data; a, b = (1/6, 0) if flip else (0, 1/6)
    for i, q in enumerate([(a, .5), (b, .5), (b, 1), (a, 1)]): u[i].uv = q
    m = bpy.data.materials.new(sp); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; t.interpolation = 'Closest'
    r = nt.nodes.new('ShaderNodeMath'); r.operation = 'GREATER_THAN'; r.inputs[1].default_value = .6; nt.links.new(t.outputs[1], r.inputs[0]); nt.links.new(r.outputs[0], p.inputs['Alpha'])
    nt.links.new(t.outputs[0], p.inputs['Base Color']); nt.links.new(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .35; p.inputs['Roughness'].default_value = 1
    return obj(me, m, 'Creatures', loc)
def render(name, w, h, n=32):
    r = sc.render; r.resolution_x, r.resolution_y = w, h; sc.eevee.taa_render_samples = n; sc.view_settings.view_transform = 'Standard'; r.filepath = os.path.join(OUT, name); t = time.time(); bpy.ops.render.render(write_still=True); info[name] = round(time.time()-t, 1)
def pose(rig, naam, f): rig.animation_data.action = bpy.data.actions[naam]; rig.animation_data.action_slot = bpy.data.actions[naam].slots[0]; sc.frame_set(f)
def glb(path, **k): bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_vertex_color='ACTIVE', export_all_vertex_colors=False, **k); return os.path.getsize(path)//1024

os.makedirs(OUT, exist_ok=True)
if MODE == 'beeld':
    rig, _ = held(); z = gebied(); zon(); bloom(); pose(rig, 'lopen', 4); rig.location = (.2, -1.6, z(.2, -1.6)); rig.rotation_euler.z = math.pi - .25; rig.scale = (1.15,)*3
    c = camera((.3, -12.5, 10.2), (.3, 2.1, .9), 44); c.dof.use_dof = True; c.dof.focus_distance = 15.5; c.dof.aperture_fstop = .35
    K = (1.7, 3.2, z(1.7, 3.2)); b1 = billboard('knopbeer', 116, 113, 3.2, K); b2 = billboard('drupsel', 64, 48, 1.15, (-2.0, 1.0, z(-2.0, 1.0))); render('richting_B_25D.png', 720, 1280)
    b1.hide_render = b2.hide_render = True; a = sheet(); f = a[:, :FW]; M2 = mat('Beest', .6); o = voxel_creature(f[..., :3].copy(), f[..., 3] > .6, 'knopbeer3D', M2); me = o.data
    at = np.empty(len(me.polygons)*4, np.float32); me.attributes['Kleur'].data.foreach_get('color', at); me.attributes.remove(me.attributes['Kleur']); ca = me.color_attributes.new('Kleur', 'FLOAT_COLOR', 'CORNER'); ca.data.foreach_set('color', np.repeat(at.reshape(-1, 4), 4, 0).ravel())
    o.scale = (.27,)*3; o.location = K; o.rotation_euler.z = .45; info['knopbeer_voxel_driehoeken'] = len(me.polygons)*2; render('richting_C_3D.png', 720, 1280)
    o.hide_render = True; rig.children[0].hide_render = True; c.dof.use_dof = False; sc.compositing_node_group = None; render('_D_achtergrond.png', 240, 426, 16)
    bpy.context.preferences.filepaths.save_version = 0; b1.hide_render = b2.hide_render = rig.children[0].hide_render = False; bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'blender', 'scenes', 'proef_fluisterbos.blend'), compress=True)
elif MODE == 'sprites':
    rig, _ = held(); zon(); sc.render.film_transparent = True; c = camera((0, -8, 6.6), (0, 0, .78), 50); c.type = 'ORTHO'; c.ortho_scale = 2.1; S = 64; vel = np.zeros((4*S, 8*S, 4), np.float32); t = time.time()
    for d in range(4):
        for k in range(8):
            pose(rig, 'lopen', k*3); rig.rotation_euler.z = d*math.pi/2; render('_s.png', S, S, 8); im = bpy.data.images.load(os.path.join(OUT, '_s.png'), check_existing=False); a = np.empty(S*S*4, np.float32); im.pixels.foreach_get(a); a = a.reshape(S, S, 4); a[..., 3] = a[..., 3] > .5; a[..., :3] = np.round(a[..., :3]*20)/20; bpy.data.images.remove(im); vel[(3-d)*S:(4-d)*S, k*S:(k+1)*S] = a
    info['32 frames in s'] = round(time.time()-t, 1); os.remove(os.path.join(OUT, '_s.png')); g = vel.repeat(3, 0).repeat(3, 1)
    for n, v in (('held_spritesheet.png', vel), ('held_spritesheet_3x.png', g)): o = bpy.data.images.new(n, v.shape[1], v.shape[0], alpha=True); o.pixels.foreach_set(v.ravel()); o.filepath_raw = os.path.join(OUT, n); o.file_format = 'PNG'; o.save()
    sc.render.film_transparent = False; pose(rig, 'lopen', 4); rig.rotation_euler.z = -.6; c.type = 'PERSP'; c.lens = 95; render('held_3d.png', 600, 720)
elif MODE == 'glb':
    rig, lijf = held(); gebied(); 
    for t in rig.animation_data.nla_tracks: t.mute = False
    rig.animation_data.action = None
    def kies(c): 
        for o in sc.objects: o.select_set(o.users_collection[0].name == c)
    kies('Held'); info['held_glb_KB'] = glb(OUT+'/held.glb', use_selection=True, export_animations=True, export_animation_mode='NLA_TRACKS')
    kies('Gebied'); info['gebied_glb_KB'] = glb(OUT+'/gebied.glb', use_selection=True, export_animations=False)
    try: info['gebied_draco_KB'] = glb(OUT+'/gebied_draco.glb', use_selection=True, export_animations=False, export_draco_mesh_compression_enable=True)
    except Exception as e: info['draco'] = str(e)[:200]
    try: info['gebied_instances_KB'] = glb(OUT+'/gebied_inst.glb', use_selection=True, export_animations=False, export_gpu_instances=True)
    except Exception as e: info['inst'] = str(e)[:200]
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=OUT+'/held.glb')
    info['terug_ingelezen'] = dict(armatures=len(bpy.data.armatures), botten=len(bpy.data.armatures[0].bones), animaties=[a.name for a in bpy.data.actions], gewogen=all(len(v.groups) > 0 for o in bpy.data.objects if o.type == 'MESH' and o.vertex_groups for v in o.data.vertices))
elif MODE == 'bake':
    gebied(); zon(); g = bpy.data.objects['Grond']; bpy.context.view_layer.objects.active = g
    for o in sc.objects: o.select_set(o == g)
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 8; sc.cycles.device = 'CPU'; t = time.time(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.lightmap_pack(PREF_CONTEXT='ALL_FACES', PREF_MARGIN_DIV=.1); bpy.ops.object.mode_set(mode='OBJECT'); info['uv_s'] = round(time.time()-t, 1)
    im = bpy.data.images.new('lightmap', 1024, 1024); nt = g.data.materials[0].node_tree; n = nt.nodes.new('ShaderNodeTexImage'); n.image = im; nt.nodes.active = n; t = time.time(); bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=1); info['bake_s'] = round(time.time()-t, 1)
    a = np.empty(1024*1024*4, np.float32); im.pixels.foreach_get(a); info['lightmap_spreiding'] = float(a.reshape(-1, 4)[:, :3].std())
print('INFO', json.dumps(info))
