"""De hoofdpersoon van Morfjes, gebouwd naar blender/held/held_ontwerp.webp.

blender -b --factory-startup -P blender/held/held.py -- [map voor controlebeelden]
Schrijft game/public/wereld/held.png (1152 x 768, 12 x 8 frames van 96 px) en blender/scenes/held.blend.

Kolom 1-4 stilstaan, 5-12 lopen. Rijen: voor, rechtsvoor, rechts, rechtsachter, achter, linksachter, links, linksvoor.
Maten: 1 eenheid = 100 px in het ontwerp (figuur is 8,65 hoog). Hij kijkt naar -Y; zijn rechterkant is -X.
Elk frame wordt 6 keer zo groot gerenderd als kaart van materiaal, licht en diepte; daarna kiest pixels() per pixel de kleur.
"""
import bpy, bmesh, sys, os, math, numpy as np
from mathutils import Vector as V, Matrix, Quaternion
HIER = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HIER)); A = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
KIJK = A[0] if A else None; TMP = bpy.app.tempdir; F, S = 96, 6; PXU = 7.3; HOEK = math.radians(17); ONDER = 18
hx = lambda s: tuple(int(s[i:i+2], 16)/255 for i in (0, 2, 4))
# materiaal: lijn, donker, midden, licht, hoogste licht (gemeten in het ontwerp)
KLEUR = {k: [hx(c) for c in v.split()] for k, v in dict(
    haar='3a1512 6b2c20 91472e a95131 c4683c', huid='7a3a2c dd8a62 fba978 fdbe91 fdcda2', sjaal='5a1410 a82f1a d23f1f e5532d f4704a', jas='1c1128 382750 4d3869 604676 755a8c',
    shirt='6b4a3a c9a584 e8c9a2 fad9b3 fdebcf', leer='2a1312 5f2f23 7d3d2e 92493a ab6048', zool='1f0f10 3a1b1b 502725 6b332c 7d4034', goud='5a3010 b06d1c dd942a f2b230 fdd76b',
    steen='02483c 017860 199d83 47d8bd c8fff2', broek='170d24 32224a 443059 523a6b 664b80', rol='5e330f b8650f d98a17 f3a621 fdc04a', kern='5e330f 8a4f12 a8620f c0751a d98a17', oogl='1a0d12 1a0d12 1a0d12 1a0d12 1a0d12', oogr='1a0d12 1a0d12 1a0d12 1a0d12 1a0d12', mond='7a3a2c a85a44 a85a44 a85a44 a85a44').items()}
NAAM = list(KLEUR); GEWICHT = dict(goud=2.0, steen=3.2, kern=1.4, shirt=1.25, oogl=0, oogr=0, mond=0)

# ================= vormen =================
class Model:
    def __init__(s): s.v, s.f, s.m, s.w = [], [], [], []
    def erbij(s, vs, fs, mat, bot):                       # bot: naam of functie(v) -> {bot: gewicht}
        n = len(s.v); s.v += [V(p) for p in vs]; s.f += [[n+i for i in f] for f in fs]; s.m += [NAAM.index(mat)]*len(fs); s.w += [bot(V(p)) if callable(bot) else {bot: 1} for p in vs]
    def bol(s, mat, bot, c, r, draai=None, n=16):
        vs, fs = [], []; c = V(c); r = (r,)*3 if isinstance(r, (int, float)) else r; q = draai or Matrix.Identity(3)
        for j in range(n//2+1):
            for i in range(n): a, b = i/n*math.tau, j/(n//2)*math.pi; vs.append(c+q@V((r[0]*math.sin(b)*math.cos(a), r[1]*math.sin(b)*math.sin(a), r[2]*math.cos(b))))
        for j in range(n//2):
            for i in range(n): fs.append([j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n])
        s.erbij(vs, fs, mat, bot)
    def buis(s, mat, bot, ps, rs, n=14, plat=1, dicht=True):   # ps: middelpunten, rs: straal of (rx, ry) per punt
        ps = [V(p) for p in ps]; vs, fs = [], []; u = None
        for k, p in enumerate(ps):
            t = (ps[min(k+1, len(ps)-1)]-ps[max(k-1, 0)]).normalized(); u = (V((1, 0, 0)) if abs(t.x) < .8 else V((0, 0, 1))) if u is None else u; u = (u-t*u.dot(t)).normalized(); w = t.cross(u); r = rs[k]; rx, ry = r if isinstance(r, tuple) else (r, r*plat)
            vs += [p+u*math.cos(i/n*math.tau)*rx+w*math.sin(i/n*math.tau)*ry for i in range(n)]
        for k in range(len(ps)-1):
            for i in range(n): fs.append([k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i])
        if dicht: fs += [list(range(n))[::-1], [(len(ps)-1)*n+i for i in range(n)]]
        s.erbij(vs, fs, mat, bot)
    def lok(s, bot, a, b, c, r):                          # haarlok: gebogen en spits, van a via b naar c
        a, b, c = V(a), V(b), V(c); T = [i/7 for i in range(8)]; s.buis('haar', bot, [a*(1-t)**2+b*2*t*(1-t)+c*t*t for t in T], [max(.015, r*(1-t**1.7)) for t in T], 8, .8)
    def doos(s, mat, bot, c, m, rond=.12, draai=None):
        b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=m, verts=b.verts); bmesh.ops.bevel(b, geom=b.edges[:]+b.verts[:], offset=min(rond, min(m)*.49), segments=3, profile=.5, affect='EDGES'); q = draai or Matrix.Identity(3)
        b.verts.index_update(); s.erbij([V(c)+q@v.co for v in b.verts], [[v.index for v in f.verts] for f in b.faces], mat, bot); b.free()
    def object(s, rig):
        me = bpy.data.meshes.new('Held'); me.from_pydata(s.v, [], s.f)
        for n in NAAM: me.materials.append(materiaal(n))
        me.polygons.foreach_set('material_index', s.m); me.polygons.foreach_set('use_smooth', [True]*len(s.f)); b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
        o = bpy.data.objects.new('Held', me); bpy.context.scene.collection.objects.link(o); G = {}
        for i, w in enumerate(s.w):
            for k, g in w.items(): (G.get(k) or G.setdefault(k, o.vertex_groups.new(name=k))).add([i], g, 'REPLACE')
        o.parent = rig; o.modifiers.new('Skelet', 'ARMATURE').object = rig; return o

LICHT = V((-.5, -.62, .68)).normalized()                  # linksboven, staat vast ten opzichte van de camera
def materiaal(n):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; N, L = t.nodes, t.links; N.clear(); K = KLEUR[n]; m.diffuse_color = (*K[3], 1)
    g = N.new('ShaderNodeNewGeometry'); d = N.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; d.inputs[1].default_value = LICHT; L.new(g.outputs['Normal'], d.inputs[0]); r = N.new('ShaderNodeMapRange'); r.inputs[1].default_value = -1; L.new(d.outputs['Value'], r.inputs[0])
    ramp = N.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'; E = ramp.color_ramp.elements; E[0].color = (*[c**2.2 for c in K[1]], 1); E[1].position = TOON[0]; E[1].color = (*[c**2.2 for c in K[2]], 1)
    for p, c in zip(TOON[1:], K[3:]): e = E.new(p); e.color = (*[q**2.2 for q in c], 1)
    L.new(r.outputs[0], ramp.inputs[0]); a = N.new('ShaderNodeEmission'); a.name = 'mooi'; L.new(ramp.outputs[0], a.inputs[0])
    cam = N.new('ShaderNodeCameraData'); cc = N.new('ShaderNodeCombineColor'); cc.inputs[0].default_value = NAAM.index(n)+1; L.new(r.outputs[0], cc.inputs[1]); L.new(cam.outputs['View Z Depth'], cc.inputs[2]); b = N.new('ShaderNodeEmission'); b.name = 'kaart'; L.new(cc.outputs[0], b.inputs[0]); o = N.new('ShaderNodeOutputMaterial'); o.name = 'uit'; L.new(a.outputs[0], o.inputs[0]); return m
TOON = (.36, .6, .9)
def stand(welke):
    for n in NAAM: t = bpy.data.materials[n].node_tree; t.links.new(t.nodes[welke].outputs[0], t.nodes['uit'].inputs[0])

# ================= skelet =================
BOT = {'wortel': ((0, 0, 0), (0, 0, .6), None), 'bekken': ((0, 0, 3.5), (0, 0, 4), 'wortel'), 'romp': ((0, 0, 4), (0, 0, 5.9), 'bekken'), 'hoofd': ((0, 0, 6.1), (0, 0, 7.4), 'romp'), 'haar': ((0, .2, 7.5), (0, .2, 8.4), 'hoofd'), 'tas': ((0, .6, 5.6), (0, .75, 3.9), 'romp')}
for z, n in ((1, '.L'), (-1, '.R')):
    BOT |= {'been'+n: ((z*.5, 0, 3.45), (z*.68, -.04, 2.1), 'bekken'), 'scheen'+n: ((z*.68, -.04, 2.1), (z*.76, .02, .7), 'been'+n), 'voet'+n: ((z*.76, .02, .7), (z*.85, -.6, .3), 'scheen'+n),
            'arm'+n: ((z*.88, 0, 5.4), (z*1.07, .02, 4.4), 'romp'), 'onderarm'+n: ((z*1.07, .02, 4.4), (z*1.24, -.04, 3.0), 'arm'+n)}
SLIP = [V(p) for p in ((-.55, .95, 5.35), (-.85, 1.05, 4.45), (-1.18, 1.12, 3.7), (-1.5, 1.16, 2.95), (-1.78, 1.2, 2.25), (-1.98, 1.24, 1.6))]
for i in range(5): BOT[f'slip{i}'] = (SLIP[i], SLIP[i+1], f'slip{i-1}' if i else 'romp')
def skelet():
    ar = bpy.data.armatures.new('Skelet'); rig = bpy.data.objects.new('Skelet', ar); bpy.context.scene.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
    for n, (a, b, p) in BOT.items():
        e = ar.edit_bones.new(n); e.head, e.tail = a, b
        if p: e.parent = ar.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT'); [setattr(p, 'rotation_mode', 'QUATERNION') for p in rig.pose.bones]; return rig

# ================= de held =================
def bouw(rig):
    m = Model()
    for z, n in ((1, '.L'), (-1, '.R')):
        X = lambda x: z*x
        # laars: zool, neus, schacht, omslag met gesp
        Q = Matrix.Rotation(z*.16, 3, 'Z'); m.doos('zool', 'voet'+n, (X(.8), -.3, .14), (1.12, 1.66, .3), .13, Q); m.bol('leer', 'voet'+n, (X(.84), -.55, .4), (.54, .62, .44), Q); m.bol('leer', 'voet'+n, (X(.78), .08, .48), (.47, .5, .48), Q)
        m.buis('leer', lambda v, n=n: {'scheen'+n: 1} if v.z > .75 else {'voet'+n: .6, 'scheen'+n: .4}, [(X(.77), .04, .45), (X(.76), .03, .85), (X(.75), .02, 1.2)], [.43, .41, .43]); m.buis('leer', 'scheen'+n, [(X(.75), .02, 1.12), (X(.75), .02, 1.17), (X(.74), .02, 1.5), (X(.74), .02, 1.55)], [.46, .51, .53, .47]); m.doos('goud', 'scheen'+n, (X(.8), -.5, 1.34), (.34, .14, .36), .05)
        # broek: sok, pof, dij
        m.buis('broek', 'scheen'+n, [(X(.74), .02, 1.45), (X(.72), .02, 1.95)], [.37, .42]); pof = lambda v, n=n: (lambda t: {'been'+n: t, 'scheen'+n: 1-t})(min(1, max(0, (v.z-1.85)/.55)))
        m.buis('broek', pof, [(X(.73), .02, 1.78), (X(.73), .02, 1.86), (X(.72), .02, 2.05), (X(.69), .02, 2.35), (X(.63), .02, 2.75), (X(.55), .02, 3.2), (X(.48), .02, 3.6), (X(.45), .02, 3.75)], [.36, .54, .68, .7, .63, .54, .46, .3], 16)
        # arm: schouder, mouw met omslag, onderarm, handschoen
        m.bol('jas', 'arm'+n, (X(.86), 0, 5.35), (.38, .42, .4)); m.buis('jas', 'arm'+n, [(X(.88), 0, 5.4), (X(.97), .01, 4.95), (X(1.05), .02, 4.55)], [.38, .39, .39]); m.buis('jas', 'arm'+n, [(X(1.03), .02, 4.72), (X(1.04), .02, 4.68), (X(1.07), .02, 4.42), (X(1.075), .02, 4.38)], [.38, .45, .46, .36])
        m.buis('huid', 'onderarm'+n, [(X(1.06), .02, 4.5), (X(1.16), 0, 3.75)], [.25, .23]); m.buis('leer', 'onderarm'+n, [(X(1.15), 0, 3.9), (X(1.16), 0, 3.85), (X(1.18), 0, 3.6), (X(1.19), 0, 3.56)], [.24, .33, .34, .26]); m.bol('leer', 'onderarm'+n, (X(1.23), -.05, 3.24), (.32, .36, .4)); m.bol('leer', 'onderarm'+n, (X(1.03), -.24, 3.3), (.14, .15, .24))
        # draagriem en gesp op de borst
        m.buis('leer', 'romp', [(X(.52), .5, 5.75), (X(.55), .1, 5.86), (X(.56), -.45, 5.6), (X(.6), -.63, 5.1), (X(.66), -.56, 4.5)], [(.15, .09)]*5, 8); m.doos('goud', 'romp', (X(.6), -.7, 4.87), (.36, .14, .36), .05)
        # oor
        m.bol('huid', 'hoofd', (X(.72), .02, 6.75), (.16, .15, .22))
    # romp: heupen, jas, hemd, riem met steen
    m.bol('broek', 'bekken', (0, .02, 3.6), (.8, .58, .5)); m.buis('jas', 'romp', [(0, .02, 4.0), (0, .02, 4.05), (0, .02, 4.7), (0, .02, 5.3), (0, .02, 5.7), (0, .02, 5.85)], [(.74, .52), (.8, .57), (.84, .6), (.88, .58), (.74, .5), (.4, .35)], 20)
    m.doos('shirt', 'romp', (0, -.38, 4.72), (.62, .52, 1.6), .16); m.buis('leer', 'romp', [(0, -.65, 5.25), (0, -.66, 4.95)], [.05, .05], 6)
    m.buis('leer', 'bekken', [(0, .02, 3.76), (0, .02, 3.8), (0, .02, 4.14), (0, .02, 4.18)], [(.76, .54), (.85, .62), (.85, .62), (.76, .54)], 20); m.doos('goud', 'bekken', (0, -.63, 3.97), (.6, .16, .5), .07); m.bol('steen', 'bekken', (0, -.72, 3.97), (.19, .1, .19))
    # sjaal om de hals: twee dikke lagen
    for c, r, d, k in (((0, -.04, 5.68), .62, .3, .1), ((0, -.02, 6.0), .54, .26, -.1)):
        ps = [V(c)+V((math.cos(a)*r*1.12, math.sin(a)*r, math.sin(a)*k*1.8-.1*math.cos(a)*k)) for a in [i/20*math.tau for i in range(21)]]; vs, fs = [], []
        for i, p in enumerate(ps[:20]): u = (p-V(c)); u.z = 0; u.normalize(); vs += [p+u*math.cos(j/10*math.tau)*d+V((0, 0, 1))*math.sin(j/10*math.tau)*d*.86 for j in range(10)]
        for i in range(20):
            for j in range(10): fs.append([i*10+j, ((i+1) % 20)*10+j, ((i+1) % 20)*10+(j+1) % 10, i*10+(j+1) % 10])
        m.erbij(vs, fs, 'sjaal', 'romp')
    m.bol('sjaal', 'romp', (0, -.03, 5.86), (.66, .6, .34))
    # losse slip van de sjaal, met rafels
    L = 24; breed = lambda t: .22+.4*min(1, t*2.2); dw = V((.87, -.5, .05)).normalized()
    def as_(t): i = min(4, int(t*5)); return SLIP[i].lerp(SLIP[i+1], t*5-i)
    def slipw(t): q = t*5-.5; i = min(4, max(0, int(math.floor(q)))); j = min(4, i+1); a = min(1, max(0, q-i)); return {f'slip{i}': 1-a, f'slip{j}': a} if j != i and 0 < a < 1 else {f'slip{j if a >= 1 else i}': 1}
    for a0, a1, eind in ((-1, -.3, .84), (-.34, .36, 1.0), (.3, 1, .76)):
        vs, fs, ws = [], [], []
        for k in range(L+1):
            t = k/L*eind; sm = 1 if t < eind-.27 else max(.04, (eind-t)/.27); mid = (a0+a1)/2; p = as_(t)
            for a in (a0, a1): q = mid+(a-mid)*sm; vs += [p+dw*q*breed(t)+V((dw.y, -dw.x, 0))*(s+.42*q*q*breed(t)) for s in (.07, -.07)]; ws += [slipw(t)]*2
            if k: o = len(vs)-8; fs += [[o, o+2, o+6, o+4], [o+1, o+5, o+7, o+3], [o, o+4, o+5, o+1], [o+2, o+3, o+7, o+6]]
        n = len(m.v); m.erbij(vs, fs, 'sjaal', 'romp'); m.w[n:] = ws
    # hoofd, neus, ogen, mond
    m.bol('huid', 'romp', (0, .02, 6.15), (.3, .3, .4)); m.bol('huid', 'hoofd', (0, -.08, 6.98), (.69, .74, .78), n=24); m.bol('huid', 'hoofd', (0, -.8, 6.72), (.09, .1, .08))
    for z, o in ((1, 'oogl'), (-1, 'oogr')): m.bol(o, 'hoofd', (z*.31, -.72, 6.9), (.17, .12, .22))
    m.bol('mond', 'hoofd', (0, -.73, 6.47), (.16, .09, .05))
    # haar: volle bos, plukken rondom, twee grote krullen bovenop en een pony
    m.bol('haar', 'hoofd', (0, .26, 7.38), (1.0, 1.02, .74), n=24); m.bol('haar', 'hoofd', (0, .5, 6.95), (.82, .72, .6)); H = m.lok
    for a, b, c, r in (((-.75, .1, 7.3), (-1.25, .0, 7.1), (-1.5, .0, 7.42), .3), ((-.7, .2, 7.7), (-1.25, .1, 7.55), (-1.35, .1, 7.98), .3), ((-.7, .1, 7.0), (-1.1, -.05, 6.7), (-1.38, 0, 6.92), .27), ((-.65, .3, 7.9), (-1.0, .2, 7.95), (-.98, .2, 8.3), .24),
                       ((.75, .1, 7.35), (1.2, .0, 7.2), (1.4, .0, 7.55), .3), ((.7, .1, 7.05), (1.1, .0, 6.75), (1.36, .0, 7.02), .28), ((.6, .25, 7.85), (1.0, .2, 7.9), (.95, .2, 8.25), .25), ((.72, .1, 6.95), (.98, .1, 6.5), (1.08, .1, 6.6), .22), ((-.72, .1, 6.9), (-.95, .1, 6.45), (-1.1, .1, 6.6), .2),
                       ((-.3, .9, 7.4), (-.4, 1.4, 7.25), (-.4, 1.62, 7.62), .32), ((.35, .9, 7.35), (.4, 1.4, 7.15), (.45, 1.62, 7.45), .32), ((0, .9, 6.95), (0, 1.35, 6.65), (.05, 1.62, 6.9), .34), ((-.55, .8, 6.9), (-.8, 1.15, 6.5), (-.95, 1.3, 6.68), .28), ((.55, .8, 6.9), (.8, 1.15, 6.5), (.95, 1.3, 6.68), .28), ((.1, .8, 7.8), (.1, 1.25, 7.9), (.1, 1.3, 8.25), .27), ((-.2, .85, 6.65), (-.2, 1.1, 6.25), (-.25, 1.25, 6.3), .24), ((.3, .85, 6.65), (.3, 1.1, 6.25), (.35, 1.2, 6.3), .24)): H('haar' if c[2] > 7.7 else 'hoofd', a, b, c, r)
    H('haar', (-.5, .15, 7.75), (-1.05, .1, 8.4), (-.05, .05, 8.95), .46); H('haar', (.35, .15, 7.8), (.8, .1, 8.45), (.12, .1, 8.38), .24)
    for a, b, c, r in (((-.15, -.45, 7.85), (-.6, -.95, 7.6), (-.62, -.76, 7.14), .3), ((.05, -.5, 7.85), (-.15, -1.05, 7.55), (-.2, -.88, 7.24), .28), ((.15, -.45, 7.85), (.45, -1.0, 7.6), (.36, -.86, 7.26), .28), ((.35, -.35, 7.8), (.8, -.7, 7.5), (.72, -.58, 6.95), .28), ((-.4, -.3, 7.8), (-.85, -.6, 7.4), (-.76, -.4, 6.85), .26)): H('hoofd', a, b, c, r)
    # rugzak met klep, voorvak, zijvakken en gespen; matrasrol erbovenop
    m.doos('leer', 'tas', (0, 1.08, 4.6), (1.8, .86, 1.72), .26); m.doos('leer', 'tas', (0, 1.52, 4.3), (1.25, .3, 1.0), .12); m.doos('leer', 'tas', (0, 1.5, 5.05), (1.36, .4, .68), .16)
    for x in (-1, 1): m.doos('leer', 'tas', (x*.98, 1.05, 4.45), (.3, .6, .95), .12); m.doos('goud', 'tas', (x*1.12, 1.12, 4.8), (.1, .32, .34), .04); m.buis('leer', 'tas', [(x*.62, 1.08+math.sin(h)*.47, 5.86+math.cos(h)*.47) for h in [i/16*math.tau for i in range(17)]], [(.13, .06)]*17, 8); m.doos('goud', 'tas', (x*.62, 1.58, 5.62), (.36, .14, .36), .05)
    m.doos('goud', 'tas', (0, 1.74, 4.72), (.42, .12, .38), .05); m.buis('rol', 'tas', [(x, 1.08, 5.86) for x in (-1.36, -1.3, 1.3, 1.36)], [.34, .43, .43, .34], 18)
    for x in (-1, 1): m.buis('kern', 'tas', [(x*1.38, 1.08+math.cos(h)*(.05+h*.021), 5.86+math.sin(h)*(.05+h*.021)) for h in [i*.5 for i in range(24)]], [.035]*24, 5)
    return m.object(rig)

# ================= beweging =================
def draai(rig, n, x=0, y=0, z=0, op=(0, 0, 0)):            # graden om de wereldassen, ten opzichte van de ouder
    p = rig.pose.bones[n]; R = p.bone.matrix_local.to_3x3(); Q = Matrix.Rotation(math.radians(z), 3, 'Z') @ Matrix.Rotation(math.radians(y), 3, 'Y') @ Matrix.Rotation(math.radians(x), 3, 'X'); p.rotation_quaternion = (R.inverted() @ Q @ R).to_quaternion(); p.location = R.inverted() @ V(op)
def houding(rig, naam, k, n):
    f = k/n*math.tau; s, c = math.sin, math.cos
    for b in BOT: draai(rig, b)
    if naam == 'lopen':
        draai(rig, 'bekken', z=6*c(f)); draai(rig, 'romp', x=6, z=-13*c(f)); draai(rig, 'hoofd', x=-13+1.5*s(2*f), z=6*c(f)); draai(rig, 'haar', x=-5+7*s(2*f-1.1), y=3*s(f-.8))
        for zij, h in (('.L', f), ('.R', f+math.pi)):
            dij = -3-26*c(h); knie = 9+54*max(0, -s(h-.15)); voet = 7-19*c(h)+14*max(0, -s(h+.4)); draai(rig, 'been'+zij, x=dij); draai(rig, 'scheen'+zij, x=knie); draai(rig, 'voet'+zij, x=voet-dij-knie)
            draai(rig, 'arm'+zij, x=30*c(h)-4, y=4 if zij == '.R' else -4); draai(rig, 'onderarm'+zij, x=-24+12*c(h))
        # secundair: de rugzak veert na op elke stap, de slip golft er vertraagd achteraan
        draai(rig, 'tas', x=2+4.5*s(2*f-1.3), y=3*s(f-.9), op=(0, .03, .1*s(2*f-1.5)))
        for i in range(5): draai(rig, f'slip{i}', x=[12, 9, 6, 4, 2][i]+(3+2.2*i)*s(2*f-1-.85*i), y=(2+1.6*i)*s(f-.8-.7*i))
    else:
        a = (1-c(f))/2; draai(rig, 'romp', x=1.2*a, op=(0, 0, -.1*a)); draai(rig, 'hoofd', x=-8-1.2*a, op=(0, 0, -.03*a)); draai(rig, 'haar', x=2*s(f-.6)); draai(rig, 'tas', x=1.2*s(f-.7), op=(0, 0, -.03*a))
        for zij, z in (('.L', 1), ('.R', -1)): draai(rig, 'arm'+zij, y=-1.5*z*a, op=(0, 0, -.02*a))
        for i in range(5): draai(rig, f'slip{i}', x=2+1.5*i*s(f-.6*i), y=(1+1.3*i)*s(f-.7*i))
def animaties(rig, lijf):
    sc = bpy.context.scene; rig.animation_data_create()
    for naam, n in (('lopen', 8), ('rust', 4)):
        act = bpy.data.actions.new(naam); act.use_fake_user = True; rig.animation_data.action = act
        for k in range(n+1):
            houding(rig, naam, k % n, n); bpy.context.view_layer.update(); e = lijf.evaluated_get(bpy.context.evaluated_depsgraph_get()); z = min((e.matrix_world @ v.co).z for v in e.data.vertices)
            draai(rig, 'wortel', op=(0, 0, -z/DRAAIER.scale.z))    # de laagste zool staat altijd op de grond
            for p in rig.pose.bones: p.keyframe_insert('rotation_quaternion', frame=k*3); p.keyframe_insert('location', frame=k*3)
def pose(rig, naam, k): a = bpy.data.actions[naam]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; bpy.context.scene.frame_set(k*3)

# ================= van kaart naar pixels =================
RUW = {}
def pixels(R):                                            # R: (F*S, F*S, 4), rij 0 = boven: materiaal, licht, diepte, dekking
    B = R.reshape(F, S, F, S, 4).transpose(0, 2, 1, 3, 4).reshape(F, F, S*S, 4); vol = B[..., 3] > .5; idk = np.where(vol, np.rint(B[..., 0]), 0).astype(int); tel = np.stack([(idk == i+1).sum(-1)*GEWICHT.get(n, 1) for i, n in enumerate(NAAM)], -1).astype(np.float32); m = tel.argmax(-1)
    for a, b in (('oogl', 'huid'), ('oogr', 'huid'), ('mond', 'huid')): tel[..., NAAM.index(b)] += (idk == NAAM.index(a)+1).sum(-1)
    m = tel.argmax(-1); masker = vol.mean(-1) > .42; eigen = (idk == (m+1)[..., None]); q = np.maximum(eigen.sum(-1), 1); licht = np.where(eigen, B[..., 1], 0).sum(-1)/q; diep = np.where(masker, np.where(vol, B[..., 2], 0).sum(-1)/np.maximum(vol.sum(-1), 1), 99.)
    toon = 1+sum((licht > t).astype(int) for t in TOON); toon[(m == NAAM.index('huid')) & (toon == 1)] = 2
    # binnenlijn: een pixel die net achter een ander deel ligt
    rand = np.zeros((F, F), bool); half = np.zeros((F, F), bool)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        bd = np.roll(diep, (dy, dx), (0, 1)); bm = np.roll(m, (dy, dx), (0, 1)); bk = np.roll(masker, (dy, dx), (0, 1)); v = masker & bk & (diep-bd > .32); rand |= v & (bm != m) & (diep-bd > .4); half |= v
    toon[half & (toon > 1)] -= 1; toon[rand] = np.where(m[rand] == NAAM.index('huid'), 1, 0)
    P = np.array([KLEUR[n] for n in NAAM]); a = np.zeros((F, F, 4), np.float32); a[masker, :3] = P[m, toon][masker]; a[masker, 3] = 1
    # ogen en mond als vaste pixelpatronen, zodat ze niet flikkeren
    hoog = np.where(R[..., 3] > .5, np.rint(R[..., 0]), 0).astype(int); wit, zw, br = (1, .97, .92), hx('1a0d12'), hx('4a251d')
    def zit(n): y, x = np.nonzero(hoog == NAAM.index(n)+1); return (x.mean()/S, y.mean()/S, len(x)/S/S, (x.max()-x.min()+1)/S) if len(x) else None
    def zetp(x, y, c):
        if 0 <= x < F and 0 <= y < F and masker[y, x]: a[y, x, :3] = c
    for n, buiten in (('oogl', 1), ('oogr', -1)):
        o = zit(n)
        if not o or o[2] < 1.1: continue
        x, y = o[0], int(round(o[1]-1.5))
        if o[3] > 1.75:
            x0 = int(round(x-1))
            for j, rij in enumerate(((zw, zw), (wit, br) if buiten < 0 else (br, wit), (wit, zw) if buiten < 0 else (zw, wit))): [zetp(x0+i, y+j, k) for i, k in enumerate(rij)]
        else:
            hy, hx_ = np.nonzero(masker & (m == NAAM.index('huid')) & (np.abs(np.arange(F)[:, None]-y) < 4)); x = int(x)-int(np.sign(x-hx_.mean())) if len(hx_) else int(x)      # van opzij: net binnen de rand van het gezicht
            [zetp(x, y+j, k) for j, k in enumerate((zw, br, zw))]
    o = zit('mond')
    if o and o[2] > .5: w = 2 if o[3] > 1.6 else 1; x0 = int(round(o[0]-w/2)); [zetp(x0+i, int(o[1]), hx('b5644a')) for i in range(w)]
    # buitenlijn: donkere tint van het aangrenzende materiaal
    lijn = np.zeros((F, F), bool); kl = np.zeros((F, F, 3), np.float32)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): bk = np.roll(masker, (dy, dx), (0, 1)); n = bk & ~masker & ~lijn; kl[n] = P[np.roll(m, (dy, dx), (0, 1)), 0][n]; lijn |= n
    a[lijn, :3] = kl[lijn]*.8; a[lijn, 3] = 1; return a

def bewaar(pad, a):                                       # a: rij 0 = boven
    h, w = a.shape[:2]; im = bpy.data.images.new('uit', w, h, alpha=True); im.alpha_mode = 'STRAIGHT'; im.pixels.foreach_set(np.ascontiguousarray(a[::-1], np.float32).ravel()); im.filepath_raw = pad; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)

bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; rig = skelet(); DRAAIER = bpy.data.objects.new('Draaier', None); sc.collection.objects.link(DRAAIER); rig.parent = DRAAIER; DRAAIER.scale.z = 1/math.cos(HOEK)
lijf = bouw(rig); animaties(rig, lijf); print('punten', len(lijf.data.vertices), 'vlakken', len(lijf.data.polygons))
cd = bpy.data.cameras.new('Camera'); cd.type = 'ORTHO'; cd.ortho_scale = F/PXU; cam = bpy.data.objects.new('Camera', cd); sc.collection.objects.link(cam); sc.camera = cam; cam.rotation_euler = (math.pi/2-HOEK, 0, 0); cam.location = V((0, -math.cos(HOEK), math.sin(HOEK)))*30+V((0, math.sin(HOEK), math.cos(HOEK)))*((F/2-ONDER)/PXU)
r = sc.render; r.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 1; r.filter_size = 0; r.film_transparent = True; r.resolution_x = r.resolution_y = F*S; r.resolution_percentage = 100; sc.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '32'; stand('kaart')
vel = np.zeros((8*F, 12*F, 4), np.float32); im = None
for rij in range(8):
    DRAAIER.rotation_euler.z = rij*math.pi/4
    for kol in range(12):
        pose(rig, *(('rust', kol) if kol < 4 else ('lopen', kol-4))); r.filepath = os.path.join(TMP, 'f.exr'); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(r.filepath); im.colorspace_settings.name = 'Non-Color'; q = np.empty((F*S)**2*4, np.float32); im.pixels.foreach_get(q); bpy.data.images.remove(im)
        vel[rij*F:(rij+1)*F, kol*F:(kol+1)*F] = pixels(q.reshape(F*S, F*S, 4)[::-1])
C = vel.reshape(8, F, 12, F, 4)[..., 3]; anders = [int((np.abs(C[a, :, 4]-C[a, :, 4+b]) > .5).sum()) for a in range(8) for b in (2, 4, 6)]; assert min(anders) > 25, ('held beweegt niet', anders)
marge = min(int(np.argwhere(C[a, :, b] > 0).min()) for a in range(8) for b in range(12)), min(F-1-int(np.argwhere(C[a, :, b] > 0).max()) for a in range(8) for b in range(12)); ys = np.nonzero(C[0, :, 0].any(1))[0]; print('marge', marge, 'hoogte', len(ys), 'voet', F-1-ys.max(), 'bewegende pixels', min(anders)); assert min(marge) >= 2
bewaar(os.path.join(ROOT, 'game', 'public', 'wereld', 'held.png'), vel)
stand('mooi'); DRAAIER.rotation_euler.z = 0; pose(rig, 'rust', 0); r.image_settings.file_format = 'PNG'; r.filter_size = 1.5; sc.eevee.taa_render_samples = 16; bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'blender', 'scenes', 'held.blend'), compress=True)
if KIJK:
    G = np.ones((768*2, 96*8*3, 4), np.float32); G[..., :3] = (.42, .58, .3); Z = lambda t, n: t.repeat(n, 0).repeat(n, 1)
    for rij in range(8):                                  # rust groot, en een loopframe eronder
        for y, kol in ((0, 0), (1, 5)): t = Z(vel[rij*F:(rij+1)*F, kol*F:(kol+1)*F], 5)[24:-24, 96:-96]; h, w = t.shape[:2]; o = G[y*768+150:y*768+150+h, rij*288:rij*288+w]; al = t[:, :, 3:]; o[...] = o*(1-al)+t*al
    bewaar(os.path.join(KIJK, 'held_groot.png'), G); r.resolution_x = r.resolution_y = 900; HO = cam.matrix_world.copy()
    for i, h in enumerate((0, 90, 180, 45)): DRAAIER.rotation_euler.z = math.radians(h); DRAAIER.scale.z = 1; cam.rotation_euler = (math.pi/2, 0, 0); cam.location = (0, -30, 4.3); cd.ortho_scale = 9.6; r.film_transparent = False; r.filepath = os.path.join(KIJK, f'held_m{i}.png'); w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.color = (.9, .9, .9); bpy.ops.render.render(write_still=True)
print('HELD KLAAR')
