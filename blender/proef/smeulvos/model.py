"""Zet vorm, skelet, materialen en lampen in een Blender-scène."""
import bpy, math, numpy as np, os, sys, time
from mathutils import Vector as V, Matrix
import vorm, vlam, materiaal
def _object(naam, v, f, mat, coll, attrs={}, normalen=None):
    me = bpy.data.meshes.new(naam); me.from_pydata([tuple(p) for p in np.asarray(v).tolist()], [], f); me.polygons.foreach_set('use_smooth', [True]*len(f)); me.materials.append(mat)
    for n, a in attrs.items(): a = np.asarray(a, np.float32); q = me.attributes.new(n, 'FLOAT_VECTOR' if a.ndim == 2 else 'FLOAT', 'POINT'); q.data.foreach_set('vector' if a.ndim == 2 else 'value', a.ravel())
    if normalen is not None: me.normals_split_custom_set_from_vertices([tuple(p) for p in np.asarray(normalen).tolist()])
    me.update(); o = bpy.data.objects.new(naam, me); coll.objects.link(o); return o
def groepen(o, W):
    G = {}
    for i, w in enumerate(W):
        for k, g in w.items():
            if g > .004: G.setdefault(k, {}).setdefault(round(g, 2), []).append(i)
    for k, d in G.items(): q = o.vertex_groups.new(name=k); [q.add(ii, g, 'REPLACE') for g, ii in d.items()]
def skelet(coll):
    ar = bpy.data.armatures.new('Skelet'); rig = bpy.data.objects.new('Skelet', ar); coll.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
    for n, (a, b, p) in vorm.BOT.items(): e = ar.edit_bones.new(n); e.head, e.tail = a, b; e.roll = 0; e.parent = ar.edit_bones[p] if p else None; e.inherit_scale = 'NONE'; e.use_deform = not any(q in n for q in ('ik.', 'pool.', 'wortel'))
    bpy.ops.object.mode_set(mode='OBJECT')
    for p in rig.pose.bones: p.rotation_mode = 'QUATERNION'
    for z in 'LR':
        for q in 'VA':                                     # inverse kinematica: twee botten, met een richtpunt voor de knie
            c = rig.pose.bones[f'{q}2.{z}'].constraints.new('IK'); c.target = rig; c.subtarget = f'{q}ik.{z}'; c.pole_target = rig; c.pole_subtarget = f'{q}pool.{z}'; c.chain_count = 2; c.use_stretch = False; c.pole_angle = poolhoek(rig, f'{q}1.{z}', f'{q}2.{z}', f'{q}pool.{z}')
    return rig
def poolhoek(rig, a, b, pool):
    A, B, P = rig.data.bones[a], rig.data.bones[b], rig.data.bones[pool]; as_ = B.tail_local-A.head_local; n = as_.cross(P.head_local-A.head_local); pr = n.cross(A.tail_local-A.head_local); x = A.matrix_local.to_3x3().col[0]; h = x.angle(pr); return -h if x.cross(pr).angle(A.tail_local-A.head_local) < 1 else h
def maak(h=.028, contour=True):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; coll = sc.collection; m = vorm.bouw(h); D = dict(sc=sc, vorm=m); D['draaier'] = dr = bpy.data.objects.new('Draaier', None); coll.objects.link(dr); D['rig'] = rig = skelet(coll); rig.parent = dr; vm = materiaal.vacht(); rust = np.concatenate(m.v); Z = np.concatenate(m.zone)
    D['lijf'] = o = _object('Smeulvos', rust, m.f, vm, coll, dict(rust=rust, zone=Z[:, :3], lijn=Z[:, 3], tint=np.concatenate(m.tint), soort=np.concatenate(m.soort)), np.concatenate(m.n)); groepen(o, m.w); d = np.array(m.lijndik+[1.]*(m.aantal-len(m.lijndik))); q = o.vertex_groups.new(name='contour'); [q.add(np.nonzero(d == u)[0].tolist(), float(u), 'REPLACE') for u in np.unique(d)]; o['gloed'] = 1.
    L, F, zo, ti, No, bol = vorm.gezicht(); g = np.array([tuple(p) for p in L['open']], np.float32); zo = np.array(zo, np.float32); D['leden'] = q = _object('Oogleden', g, F, vm, coll, dict(rust=g, zone=zo[:, :3], lijn=zo[:, 3], tint=ti, soort=np.zeros(len(g))), No); groepen(q, [{'kop': 1}]*len(g)); q['gloed'] = 1.; q.shape_key_add(name='open')
    for s in vorm.STANDEN[1:]: k = q.shape_key_add(name=s); k.value = 0; k.data.foreach_set('co', np.array([tuple(p) for p in L[s]], np.float32).ravel())
    om = materiaal.oog(); D['ogen'] = []
    for bv, bf, z in bol: e = _object('Oog.'+z, [tuple(p) for p, _ in bv], bf, om, coll, dict(oog=[a for _, a in bv])); groepen(e, [{'kop': 1}]*len(bv)); e['kijk_x'] = 0.; e['kijk_z'] = 0.; D['ogen'].append(e)
    lagen = [D['lijf'], D['leden'], *D['ogen']]
    for e in lagen: e.parent = rig; a = e.modifiers.new('Skelet', 'ARMATURE'); a.object = rig
    vl = materiaal.vlam(); F, S, E = vlam.vlam_vlakken(); D['vlam'], D['lamp'] = {}, {}
    for z, zaad in (('L', .0), ('R', 1.7)):
        e = _object('Vlam.'+z, vlam.vlam(0, 2, zaad), F, vl, coll, dict(s=S, e=E, a=vlam.dwars())); e['tijd'] = 0.; e.parent = dr; e.visible_shadow = False; D['vlam'][z] = e; la = bpy.data.lights.new('Vlamlicht.'+z, 'POINT'); la.color = (1, 0, 0); la.energy = 95; la.shadow_soft_size = .35; l = bpy.data.objects.new('Vlamlicht.'+z, la); coll.objects.link(l); l.parent = e; l.location = (.12, -.15, .85); D['lamp'][z] = l
    zon = bpy.data.lights.new('Zon', 'SUN'); zon.color = (0, 1, 0); zon.energy = math.pi; zon.angle = .12; z = bpy.data.objects.new('Zon', zon); coll.objects.link(z); z.rotation_euler = V(materiaal.LICHT).to_track_quat('Z', 'Y').to_euler(); w = bpy.data.worlds.new('Leeg'); sc.world = w; w.use_nodes = True; [setattr(n.inputs[0], 'default_value', (0, 0, 0, 1)) for n in w.node_tree.nodes if n.type == 'BACKGROUND']
    D['schil'] = []
    if contour:
        cm = materiaal.contour()
        for e, d in ((D['lijf'], .017), (D['leden'], .012)): e.data.materials.append(cm); s = e.modifiers.new('Contour', 'SOLIDIFY'); s.thickness = d; s.offset = 1; s.use_flip_normals = True; s.material_offset = 1; s.use_rim = False; s.use_quality_normals = False; s.vertex_group = 'contour' if e is D['lijf'] else ''; s.thickness_vertex_group = .02; D['schil'].append(s)
    r = sc.render; r.engine = 'BLENDER_EEVEE'; r.film_transparent = True; sc.view_settings.view_transform = 'Standard'; sc.eevee.taa_render_samples = 16; vl_ = bpy.context.view_layer
    for n in ('kaart', 'licht'): a = vl_.aovs.add(); a.name = n; a.type = 'COLOR'
    cd = bpy.data.cameras.new('Camera'); cd.type = 'ORTHO'; D['cam'] = c = bpy.data.objects.new('Camera', cd); coll.objects.link(c); sc.camera = c; return D
def vlam_vast(D, richting=None, helling={}):
    """Zet de vlammen op de staartpunten, met hun vlak naar de camera. richting: teken per vlam (welke kant de krul op waait)."""
    bpy.context.view_layer.update(); rig, dr = D['rig'], D['draaier']; sp = dr.scale.x < 0; Ri = Matrix.Rotation(dr.rotation_euler.z*(1 if sp else -1), 3, 'Z')
    for z, e in D['vlam'].items():
        p = rig.pose.bones[f'staart4.{z}'].tail; k = (richting or {'L': -1, 'R': 1})[z]; e.rotation_mode = 'QUATERNION'; e.location = p; hoek = helling.get(z, 0); M = Ri @ Matrix.Rotation(math.radians(hoek), 3, 'Y'); e.rotation_quaternion = M.to_quaternion(); g = D.get('vlammaat', {}).get(z, 1); e.scale = (k*g, g, g)
