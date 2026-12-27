"""Werkplaats voor alle Morfjes: van een klein beschrijvingsbestand naar model, animaties, sprite-vel en previews.
Per Morfje is er een bestand (zoals drupsel.py) met kleuren, botten, vormen en houdingen. Zie README.md in deze map.

Assen: het Morfje kijkt naar -Y, links van het Morfje is +X, omhoog is +Z. 1 eenheid = 100 px in het ontwerp.
Elk frame wordt SS keer te groot gerenderd als kaart (materiaal, licht, diepte); pixels() kiest daarna per pixel de kleur.
"""
import bpy, bmesh, os, math, json, struct, zlib, numpy as np
from mathutils import Vector as V, Matrix, noise
from mathutils.bvhtree import BVHTree
HIER = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HIER)); SS = 6; DICHTHEID = 58  # sprite-pixels per meter in de game
LICHT = V((-.5, -.62, .68)).normalized()                  # linksboven, vast ten opzichte van de camera
hx = lambda s: tuple(int(s[i:i+2], 16)/255 for i in (0, 2, 4))
ruis = lambda p, s=1.6: noise.noise(V(p)*s)               # -1..1, vast aan het lijf
RICHTING = ('voor', 'rechtsvoor', 'rechts', 'rechtsachter', 'achter', 'linksachter', 'links', 'linksvoor'); HOEKEN = (0, 32, 80, 138, 180, 222, 280, 328)  # schuin voor staat iets naar de speler toe, zodat het gezicht leesbaar blijft
GEVECHT = (7, 1)  # links = tegenstander, rechts = eigen team

# ================= vormen =================
class Model:
    """Verzamelt vormen. mat, bot en extra mogen een vaste waarde zijn of een functie van het punt in rust.
    bot: naam, {naam: gewicht} of lijst namen (gewicht naar afstand, voor soepele delen); extra: lichter of donkerder (-.3 .. .5)."""
    def __init__(s, spec): s.spec, s.v, s.f, s.m, s.w, s.x = spec, [], [], [], [], []; s.naam = list(spec.KLEUR); s.ankers = {}
    def erbij(s, vs, fs, mat, bot, extra=0):
        n = len(s.v); vs = [V(p) for p in vs]; s.v += vs; s.f += [[n+i for i in f] for f in fs]
        s.m += [s.naam.index(mat[j] if isinstance(mat, list) else mat(sum((vs[i] for i in f), V())/len(f)) if callable(mat) else mat) for j, f in enumerate(fs)]; s.x += extra if isinstance(extra, list) else [extra(p) if callable(extra) else extra for p in vs]
        for p in vs: b = bot(p) if callable(bot) else bot; s.w.append({b: 1} if isinstance(b, str) else b if isinstance(b, dict) else s.zacht(p, b))
    def zacht(s, p, botten, macht=4):
        g = {}
        for n in botten: a, b = V(s.spec.BOT[n][0]), V(s.spec.BOT[n][1]); t = max(0, min(1, (p-a).dot(b-a)/(b-a).length_squared)); g[n] = 1/((p-a.lerp(b, t)).length+.06)**macht
        g = dict(sorted(g.items(), key=lambda q: -q[1])[:3]); t = sum(g.values()); return {k: v/t for k, v in g.items()}
    def bol(s, mat, bot, c, r, draai=None, n=20, extra=0):
        c = V(c); r = (r,)*3 if isinstance(r, (int, float)) else r; q = draai or Matrix.Identity(3); m = n//2
        vs = [c+q@V((r[0]*math.sin(j/m*math.pi)*math.cos(i/n*math.tau), r[1]*math.sin(j/m*math.pi)*math.sin(i/n*math.tau), r[2]*math.cos(j/m*math.pi))) for j in range(m+1) for i in range(n)]
        s.erbij(vs, [[j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n] for j in range(m) for i in range(n)], mat, bot, extra)
    def buis(s, mat, bot, ps, rs, n=14, plat=1, op=(0, 0, 1), extra=0):
        """ps: middelpunten, rs: straal of (breed, dik) per punt; op: richting van 'dik'"""
        ps = [V(p) for p in ps]; vs = []; w = V(op)
        for k, p in enumerate(ps):
            t = (ps[min(k+1, len(ps)-1)]-ps[max(k-1, 0)]).normalized(); w = V(op)-t*V(op).dot(t); w = (w if w.length > .05 else V((1, 0, 0))-t*t.x).normalized(); u = w.cross(t); r = rs[k]; rx, ry = r if isinstance(r, tuple) else (r, r*plat)
            vs += [p+u*math.cos(i/n*math.tau)*rx+w*math.sin(i/n*math.tau)*ry for i in range(n)]
        L = len(ps); s.erbij(vs, [[k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i] for k in range(L-1) for i in range(n)]+[list(range(n))[::-1], [(L-1)*n+i for i in range(n)]], mat, bot, extra)
    def lijf(s, bollen, mat, bot, extra=0, voxel=.06, glad=14):
        """Smelt losse bollen (midden, straal[, draai]) samen tot één gladde huid."""
        t = Model(s.spec); [t.bol(s.naam[0], 'x', *b, n=28) for b in bollen]; me = bpy.data.meshes.new('t'); me.from_pydata(t.v, [], t.f); o = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(o)
        r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel; g = o.modifiers.new('g', 'SMOOTH'); g.iterations = glad; g.factor = .6; bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        s.boom = BVHTree.FromPolygons([v.co.copy() for v in e.vertices], [list(p.vertices) for p in e.polygons])
        s.erbij([v.co.copy() for v in e.vertices], [list(p.vertices) for p in e.polygons], mat, bot, extra); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    def voor(s, x, z, uit=0):
        """Punt op de voorkant van de huid bij (x, z), 'uit' ervoor. Zo zitten neus, mond en ogen altijd precies op het gezicht."""
        p = s.boom.ray_cast(V((x, -20, z)), V((0, 1, 0)))[0]; assert p, ('geen huid bij', x, z); return p-V((0, uit, 0))
    def object(s, rig):
        me = bpy.data.meshes.new(s.spec.NAAM); me.from_pydata(s.v, [], s.f); [me.materials.append(materiaal(s.spec, n, i)) for i, n in enumerate(s.naam)]
        me.polygons.foreach_set('material_index', s.m); me.polygons.foreach_set('use_smooth', [True]*len(s.f)); me.attributes.new('extra', 'FLOAT', 'POINT').data.foreach_set('value', s.x); b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
        o = bpy.data.objects.new(s.spec.NAAM, me); bpy.context.scene.collection.objects.link(o); G = {}
        for i, w in enumerate(s.w):
            for k, g in w.items(): (G.get(k) or G.setdefault(k, o.vertex_groups.new(name=k))).add([i], g, 'REPLACE')
        o.parent = rig; o.modifiers.new('Skelet', 'ARMATURE').object = rig; return o

def materiaal(spec, n, i):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; N, L = t.nodes, t.links; N.clear(); K = [hx(c) for c in spec.KLEUR[n].split()]; m.diffuse_color = (*K[3], 1)
    g = N.new('ShaderNodeNewGeometry'); d = N.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; d.inputs[1].default_value = LICHT; L.new(g.outputs['Normal'], d.inputs[0]); r = N.new('ShaderNodeMath'); r.operation = 'MULTIPLY_ADD'; r.inputs[1].default_value = .5; L.new(d.outputs['Value'], r.inputs[0])
    if n in getattr(spec, 'GLOED', ()): L.new(g.outputs['Incoming'], d.inputs[1]); r.inputs[1].default_value = 1.3   # vuur en licht: het hart is altijd het felst, van welke kant je ook kijkt
    a = N.new('ShaderNodeAttribute'); a.attribute_name = 'extra'; p = N.new('ShaderNodeMath'); p.inputs[1].default_value = .5; L.new(a.outputs['Fac'], p.inputs[0]); L.new(p.outputs[0], r.inputs[2])
    ramp = N.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'; E = ramp.color_ramp.elements; lin = lambda c: (*[q**2.2 for q in c], 1); E[0].color = lin(K[1]); E[1].position = spec.TOON[0]; E[1].color = lin(K[2])
    for q, c in zip(spec.TOON[1:], K[3:]): e = E.new(q); e.color = lin(c)
    L.new(r.outputs[0], ramp.inputs[0]); mooi = N.new('ShaderNodeEmission'); mooi.name = 'mooi'; L.new(ramp.outputs[0], mooi.inputs[0]); cam = N.new('ShaderNodeCameraData'); cc = N.new('ShaderNodeCombineColor'); cc.inputs[0].default_value = i+1; L.new(r.outputs[0], cc.inputs[1]); L.new(cam.outputs['View Z Depth'], cc.inputs[2])
    k = N.new('ShaderNodeEmission'); k.name = 'kaart'; L.new(cc.outputs[0], k.inputs[0]); o = N.new('ShaderNodeOutputMaterial'); o.name = 'uit'; L.new(mooi.outputs[0], o.inputs[0]); return m

# ================= skelet en houdingen =================
class Houding:
    """Wordt aan spec.houding gegeven. draai/schuif/maat werken in wereldassen, ten opzichte van het bot erboven."""
    def __init__(s, rig): s.rig = rig; s.nul()
    def nul(s):
        s.ogen = 'open'; s.snuit = 'open'; s.zweef = 0
        for p in s.rig.pose.bones: p.rotation_quaternion = (1, 0, 0, 0); p.location = (0, 0, 0); p.scale = (1, 1, 1)
    def draai(s, n, x=0, y=0, z=0):
        p = s.rig.pose.bones[n]; R = p.bone.matrix_local.to_3x3(); Q = Matrix.Rotation(math.radians(z), 3, 'Z') @ Matrix.Rotation(math.radians(y), 3, 'Y') @ Matrix.Rotation(math.radians(x), 3, 'X'); p.rotation_quaternion = (R.inverted() @ Q @ R).to_quaternion()
    def schuif(s, n, x=0, y=0, z=0): p = s.rig.pose.bones[n]; p.location = p.bone.matrix_local.to_3x3().inverted() @ V((x, y, z))
    def maat(s, n, x=1, y=1, z=1): p = s.rig.pose.bones[n]; R = p.bone.matrix_local.to_3x3(); p.scale = [abs(sum(R[i][j]**2*q for i, q in enumerate((x, y, z)))) for j in range(3)]
    def _w(s): bpy.context.view_layer.update(); w = s.rig.pose.bones['wortel']; return w.matrix @ w.bone.matrix_local.inverted()
    def wereld(s, n, x=0, y=0, z=0):
        """Als draai, maar ten opzichte van de grond: de stand van de botten erboven telt niet mee (kop waterpas, staart omhoog)."""
        W = s._w().to_quaternion().to_matrix(); p = s.rig.pose.bones[n]; Q = Matrix.Rotation(math.radians(z), 3, 'Z') @ Matrix.Rotation(math.radians(y), 3, 'Y') @ Matrix.Rotation(math.radians(x), 3, 'X'); p.matrix = Matrix.Translation(p.matrix.translation) @ (W @ Q @ p.bone.matrix_local.to_3x3()).to_4x4()
    def been(s, boven, onder, voet, doel, pool, plat=0):
        """Zet de enkel (kop van bot 'voet') op 'doel' en buigt de knie naar 'pool'. Zo blijft een poot staan terwijl het lijf beweegt."""
        W = s._w(); P = s.rig.pose.bones; b, o, v = P[boven], P[onder], P[voet]; A = b.matrix.translation.copy(); T = W @ V(doel); R = W.to_quaternion().to_matrix(); l1, l2 = b.bone.length, o.bone.length; d = T-A; D = min(d.length, (l1+l2)*.998); u = d.normalized(); T = A+u*D
        a = (l1*l1-l2*l2+D*D)/(2*D); q = R @ V(pool); q = (q-u*q.dot(u)).normalized(); K = A+u*a+q*math.sqrt(max(0, l1*l1-a*a))
        for p, x, y in ((b, A, K), (o, K, T)): M = p.bone.matrix_local.to_3x3(); p.matrix = Matrix.Translation(x) @ ((R @ (M @ V((0, 1, 0)))).rotation_difference(y-x).to_matrix() @ R @ M).to_4x4(); bpy.context.view_layer.update()
        v.matrix = Matrix.Translation(T) @ (R @ Matrix.Rotation(math.radians(plat), 3, 'X') @ v.bone.matrix_local.to_3x3()).to_4x4()
    def paar(s, n, x=0, y=0, z=0): s.draai(n+'.L', x, y, z); s.draai(n+'.R', x, -y, -z)      # gespiegeld links en rechts
def skelet(spec):
    ar = bpy.data.armatures.new('Skelet'); rig = bpy.data.objects.new('Skelet', ar); bpy.context.scene.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
    for n, (a, b, p) in spec.BOT.items():
        e = ar.edit_bones.new(n); e.head, e.tail = a, b
        if p: e.parent = ar.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT'); [setattr(p, 'rotation_mode', 'QUATERNION') for p in rig.pose.bones]; return rig
def naveer(rig, spec, n, fps, rond):
    """Laat losse delen vanzelf nadeinen: elk bot in spec.NAVEER is een veer (slagen per seconde, demping, hoogste uitslag in graden) die zijn houding achterna loopt."""
    sc = bpy.context.scene; P = rig.pose.bones; N = [p.name for p in P]; rel = {p.name: (p.bone.parent.matrix_local.inverted() if p.parent else Matrix()) @ p.bone.matrix_local for p in P}; B = []
    for k in range(n): sc.frame_set(k*4); B.append({p.name: p.matrix_basis.copy() for p in P})
    def alles():
        U = []
        for k in range(n):
            g = {}
            for p in P: g[p.name] = (g[p.parent.name] if p.parent else Matrix()) @ rel[p.name] @ B[k][p.name]
            U.append(g)
        return U
    for b, (hz, demp, hoogst) in spec.NAVEER.items():
        G = alles(); par = P[b].parent.name; L = P[b].bone.length; tip = [G[k][b] @ V((0, L, 0)) for k in range(n)]; x, v = tip[0].copy(), V(); X = {0: x.copy()}; w = hz*math.tau; dt = 1/fps/12
        for ronde in range(5 if rond else 1):
            for k in range(n if rond else n-1):
                for s in range(12): v += ((tip[k].lerp(tip[(k+1) % n], (s+1)/12)-x)*w*w-v*2*demp*w)*dt; x += v*dt
                X[(k+1) % n] = x.copy()
        for k in range(n):
            h = G[k][b].translation; q = (tip[k]-h).rotation_difference(X[k]-h); hoek = min(q.angle, math.radians(hoogst)); q = Matrix.Rotation(hoek, 4, q.axis) if q.angle > 1e-4 else Matrix()
            B[k][b] = (G[k][par] @ rel[b]).inverted() @ Matrix.Translation(h) @ q @ Matrix.Translation(-h) @ G[k][b]
    for k in range(n+(1 if rond else 0)):
        for b in spec.NAVEER: P[b].matrix_basis = B[k % n][b]; [P[b].keyframe_insert(q, frame=k*4) for q in ('rotation_quaternion', 'location', 'scale')]
def spiegel(bot):                                         # vult .R aan vanuit .L
    for n, (a, b, p) in list(bot.items()):
        if n.endswith('.L'): bot[n[:-2]+'.R'] = ((-a[0], *a[1:]), (-b[0], *b[1:]), p[:-2]+'.R' if p and p.endswith('.L') else p)
    return bot

# ================= van kaart naar pixels =================
# oogpatronen: N lijn, W wit, D donker, B midden, C licht, . niets. Worden op de zichtbare breedte geschaald.
OOG = {'open': ['..NNN..', '.NWWDN.', 'NWWWDDN', 'NWWDDDN', 'NDDDDDN', 'NBBCCBN', 'NBCCWCN', '.NCCCN.'], 'half': ['.......', '.......', '.......', '.NNNNN.', 'NWDDDDN', 'NBBCCBN', '.NCCCN.', '.......'],
       'dicht': ['.......', '.......', '.......', '.......', 'N.....N', 'NN...NN', '.NNNNN.', '.......'], 'blij': ['.......', '.......', '.NNNNN.', 'NN...NN', 'N.....N', '.......', '.......', '.......'],
       'knijp': ['.......', 'NN.....', '..NN...', '....NN.', '....NN.', '..NN...', 'NN.....', '.......']}
# snuitpatronen: H glans, N lijn, R donkerroze, P roze. Gestempeld op het anker 'snuit' zolang het gezicht naar de camera kijkt.
SNUIT = {'open': ['..HNN..', '..NNN..', 'N..N..N', '.NNNNN.', '.NRRRN.', '.NPPPN.', '..PPP..'], 'groot': ['..HNN..', '..NNN..', 'N..N..N', '.NNNNN.', '.NRRRN.', '.NRRRN.', '.NPPPN.', '..NNN..'], 'dicht': ['..HNN..', '..NNN..', '...N...', '.NN.NN.']}
def stempel(a, T, kleur, x0, y0, w, masker):
    H, W = masker.shape
    for j, r in enumerate(T):
        for i in range(w):
            c = r[(int(round(i*(len(r)-1)/max(1, w-1))))]; X, Y = x0+i, y0+j
            if c != '.' and 0 <= X < W and 0 <= Y < H and masker[Y, X]: a[Y, X, :3] = hx(kleur[c])
def pixels(spec, R, ogen='open', draden=(), snuit=None, keer=False):              # R: (H*SS, W*SS, 4), rij 0 = boven
    W, H = spec.FRAME; NM = list(spec.KLEUR); P = np.array([[hx(c) for c in k.split()] for k in spec.KLEUR.values()]); B = R.reshape(H, SS, W, SS, 4).transpose(0, 2, 1, 3, 4).reshape(H, W, SS*SS, 4); ruw = np.where(R[..., 3] > .5, np.rint(R[..., 0]), 0).astype(int)
    idk = np.where(B[..., 3] > .5, np.rint(B[..., 0]), 0).astype(int); draad = [NM.index(n)+1 for n in spec.DRAAD]; vol = (idk > 0) & ~np.isin(idk, draad); oog = {k: [NM.index(n)+1 for n in v] for k, v in spec.OOGDELEN.items()}; alle = sum(oog.values(), [])
    tel = np.stack([(idk == i+1).sum(-1)*(0 if i+1 in alle+draad else spec.GEWICHT.get(n, 1)) for i, n in enumerate(NM)], -1).astype(np.float32); tel[..., NM.index(spec.HUID)] += np.isin(idk, alle).sum(-1)*.9
    if snuit:                                             # de gemodelleerde neus en mond maken plaats voor het patroon
        for n in spec.SNUIT['delen']: i = NM.index(n); tel[..., NM.index(spec.SNUIT['onder'])] += (idk == i+1).sum(-1); tel[..., i] = 0
    m = tel.argmax(-1); masker = vol.mean(-1) > .42
    eigen = idk == (m+1)[..., None]; licht = np.where(eigen, B[..., 1], 0).sum(-1)/np.maximum(eigen.sum(-1), 1); licht[eigen.sum(-1) == 0] = .7; diep = np.where(masker, np.where(vol, B[..., 2], 0).sum(-1)/np.maximum(vol.sum(-1), 1), 99.); toon = 1+sum((licht > t).astype(int) for t in spec.TOON)
    zacht = np.isin(m, [NM.index(n) for n in spec.ZACHT]); rand = np.zeros((H, W), bool); half = rand.copy()
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): bd = np.roll(diep, (dy, dx), (0, 1)); v = masker & np.roll(masker, (dy, dx), (0, 1)); half |= v & (diep-bd > spec.PLOOI); rand |= v & (diep-bd > spec.PLOOI*1.7)
    for los, vast in spec.NAAD:                           # losse delen krijgen een lijn op het lijf en een lichte bovenrand
        L, B2 = m == NM.index(los), np.isin(m, [NM.index(n) for n in vast])
        for dy, dx in ((1, 0), (0, 1), (0, -1)): rand |= masker & B2 & np.roll(L & masker & (diep < 90), (-dy, -dx), (0, 1)) & (np.roll(diep, (-dy, -dx), (0, 1)) < diep+.05)
        toon[L & np.roll(~L, 1, 0) & (toon > 1)] = 4
    toon[half & (toon > 1) & (toon < 4)] -= 1; toon[rand] = np.where(zacht[rand], 1, 0); a = np.zeros((H, W, 4), np.float32); a[masker, :3] = P[m, toon][masker]; a[masker, 3] = 1; lijn, op_lijf = hx(spec.LIJN), hx(spec.DRAADKLEUR)
    k = dict(zip('NWDBCL', [hx(c) for c in spec.OOGKLEUR.split()]))
    for kant, ids in oog.items():
        y, x = np.nonzero(np.isin(ruw, ids))
        if len(x) < SS*SS*1.2: continue
        T = getattr(spec, 'OOGPATROON', {}).get(ogen, OOG[ogen]); bw, bh = spec.OOGMAAT; w = max(1, min(bw, int(round((x.max()-x.min()+1)/SS+.2)))); x0 = int(round((x.max()+x.min()+1)/2/SS-w/2)); y0 = int(round((y.max()+y.min()+1)/2/SS-bh/2))
        if ogen == 'knijp' and w < 3: T = OOG['dicht']
        if w < (3 if ogen in ('open', 'half') else 2): continue
        for j in range(bh):
            for i in range(w):
                q = i if w == bw else int(round(i*(bw-1)/max(1, w-1))); q = q*len(T[0])//bw; r = T[j*len(T)//bh]; c = (r[::-1] if (ogen == 'knijp' or getattr(spec, 'OOGSPIEGEL', False)) and (kant == 'L') != keer else r)[q]; X, Y = x0+i, y0+j
                if c != '.' and 0 <= X < W and 0 <= Y < H and masker[Y, X]: a[Y, X, :3] = k[c]
    if snuit: x, y, w, T = snuit; T = getattr(spec, 'SNUITPATROON', SNUIT)[T]; stempel(a, T, spec.SNUIT['kleur'], int(round(x-(w-1)/2)), int(round(y)), w, masker)
    rl = np.zeros((H, W), bool); kl = np.zeros((H, W, 3), np.float32)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): n = np.roll(masker, (dy, dx), (0, 1)) & ~masker & ~rl; kl[n] = P[np.roll(m, (dy, dx), (0, 1)), 0][n]; rl |= n
    a[rl, :3] = kl[rl]; a[rl, 3] = 1
    for (x0, y0, d0), (x1, y1, d1) in draden:             # snorharen, voelsprieten: lijn van precies één pixel, alleen waar hij vóór het lijf ligt
        if abs(x1-x0) < 2.5: continue                      # wijst naar de camera: dan is het alleen een los streepje
        n = int(max(abs(x1-x0), abs(y1-y0)))+1
        for i in range(n+1):
            t = i/n; x, y, d = int(round(x0+(x1-x0)*t)), int(round(y0+(y1-y0)*t)), d0+(d1-d0)*t
            if 1 <= x < W-1 and 1 <= y < H-1 and d < diep[y, x]+.12: a[y, x] = (*(a[y, x, :3]*.5+np.array(op_lijf)*.5 if masker[y, x] else lijn), 1)
    return a

# ================= plaatjes en gifjes =================
def bewaar(pad, a):                                       # a: rij 0 = boven
    a = np.ascontiguousarray((np.clip(a, 0, 1)*255+.5).astype(np.uint8)); h, w, k = a.shape; d = np.concatenate([np.zeros((h, 1), np.uint8), a.reshape(h, w*k)], 1).tobytes(); c = lambda n, b: struct.pack('>I', len(b))+n+b+struct.pack('>I', zlib.crc32(n+b)); os.makedirs(os.path.dirname(pad), exist_ok=True)
    open(pad, 'wb').write(b'\x89PNG\r\n\x1a\n'+c(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6 if k == 4 else 2, 0, 0, 0))+c(b'IDAT', zlib.compress(d, 9))+c(b'IEND', b''))
def laad(pad): im = bpy.data.images.load(pad); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; q = np.empty(w*h*4, np.float32); im.pixels.foreach_get(q); bpy.data.images.remove(im); return q.reshape(h, w, 4)[::-1]
def op_kleur(t, z=1, kleur=(.42, .58, .3)): t = t.repeat(z, 0).repeat(z, 1); return t[..., :3]*t[..., 3:]+np.array(kleur)*(1-t[..., 3:])
def gif(pad, frames, ms):                                 # frames: lijst (h, w, 3)
    F = [(np.clip(f, 0, 1)*255+.5).astype(np.int64) for f in frames]; A = np.stack(F); code = A[..., 0]*65536+A[..., 1]*256+A[..., 2]; u, inv = np.unique(code, return_inverse=True); inv = inv.reshape(code.shape); assert len(u) <= 256, len(u); h, w = code.shape[1:]
    pal = b''.join(bytes((c >> 16 & 255, c >> 8 & 255, c & 255)) for c in map(int, u)).ljust(768, b'\0'); o = [b'GIF89a'+struct.pack('<HHBBB', w, h, 0xF7, 0, 0)+pal+b'\x21\xFF\x0BNETSCAPE2.0\x03\x01\0\0\0']
    for i, fr in enumerate(inv):
        bits, nb, uit, T, br, vorig = 0, 0, bytearray(), {(j,): j for j in range(256)}, 9, (); 
        def schrijf(c):
            nonlocal bits, nb
            bits |= c << nb; nb += br
            while nb >= 8: uit.append(bits & 255); bits >>= 8; nb -= 8
        schrijf(256); D, nxt, p = {}, 258, -1
        for c in fr.ravel().tolist():
            if p < 0: p = c; continue
            q = D.get((p, c))
            if q is not None: p = q; continue
            schrijf(p); D[(p, c)] = nxt; nxt += 1
            if nxt-1 == 1 << br and br < 12: br += 1
            if nxt == 4096: schrijf(256); D, nxt, br = {}, 258, 9
            p = c
        schrijf(p); schrijf(257)
        if nb: uit.append(bits & 255)
        t = ms[i] if isinstance(ms, list) else ms; o.append(b'\x21\xF9\x04\x04'+struct.pack('<H', round(t/10))+b'\0\0\x2C'+struct.pack('<HHHHB', 0, 0, w, h, 0)+b'\x08'+b''.join(bytes([len(uit[k:k+255])])+bytes(uit[k:k+255]) for k in range(0, len(uit), 255))+b'\0')
    open(pad, 'wb').write(b''.join(o)+b';')

# ================= de productielijn =================
def maak(spec, kijk=None, alleen=None):
    """Bouwt, animeert, rendert en schrijft alles. alleen: lijst animaties voor een snelle proef (schrijft dan niets naar de game)."""
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; W, H = spec.FRAME; hoek = math.radians(spec.HOEK); rig = skelet(spec); draaier = bpy.data.objects.new('Draaier', None); sc.collection.objects.link(draaier); rig.parent = draaier; draaier.scale.z = 1/math.cos(hoek); mod = Model(spec); spec.bouw(mod); lijf = mod.object(rig); print('punten', len(lijf.data.vertices)); ho = Houding(rig)
    # animaties vastleggen als echte Blender-acties; de laagste punt staat op de grond, tenzij het Morfje zweeft
    rig.animation_data_create(); info = {}
    for naam, an in spec.ANIM.items():
        if alleen and naam not in ['rust', *alleen]: continue   # proef: alleen wat nodig is
        act = bpy.data.actions.new(naam); act.use_fake_user = True; rig.animation_data.action = act; info[naam] = []
        for k in range(an['n']+(0 if an.get('eenmalig') else 1)):
            lijf.hide_viewport = True; ho.nul(); spec.houding(ho, naam, k % an['n'], an['n']); lijf.hide_viewport = False; bpy.context.view_layer.update(); e = lijf.evaluated_get(bpy.context.evaluated_depsgraph_get()); co = np.empty(len(e.data.vertices)*3, np.float32); e.data.vertices.foreach_get('co', co); z = co.reshape(-1, 3)[:, 2].min(); w = rig.pose.bones['wortel']; w.location += w.bone.matrix_local.to_3x3().inverted() @ V((0, 0, ho.zweef-z))
            for p in rig.pose.bones: [p.keyframe_insert(q, frame=k*4) for q in ('rotation_quaternion', 'location', 'scale')]
            info[naam].append((ho.ogen, ho.snuit))
        if getattr(spec, 'NAVEER', None): lijf.hide_viewport = True; naveer(rig, spec, an['n'], an['fps'], not an.get('eenmalig')); lijf.hide_viewport = False
    def pose(naam, k): a = bpy.data.actions[naam]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; sc.frame_set(k*4)
    # camera en instellingen
    pitch = W*5//4; cd = bpy.data.cameras.new('Camera'); cd.type = 'ORTHO'; cam = bpy.data.objects.new('Camera', cd); sc.collection.objects.link(cam); sc.camera = cam; cam.rotation_euler = (math.pi/2-hoek, 0, 0); achter = V((0, -math.cos(hoek), math.sin(hoek))); boven = V((0, math.sin(hoek), math.cos(hoek))); cam.location = achter*30+boven*((H/2-spec.VOET)/spec.PXU)
    r = sc.render; r.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 1; r.filter_size = 0; r.film_transparent = True; r.resolution_percentage = 100; sc.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '32'
    def stand(q): [m.node_tree.links.new(m.node_tree.nodes[q].outputs[0], m.node_tree.nodes['uit'].inputs[0]) for m in lijf.data.materials]
    stand('kaart'); lijf.hide_render = True; tmp = os.path.join(bpy.app.tempdir, 'f.exr')
    def strook(naam, ri):                                 # alle frames van een animatie in één render
        n = spec.ANIM[naam]['n']; draaier.rotation_euler.z = math.radians(getattr(spec, 'HOEKEN', HOEKEN)[ri]); keer = ri in getattr(spec, 'KEER', ()); draaier.scale.x = -1 if keer else 1; los = []; dr = []   # KEER: in deze richtingen staat het Morfje gespiegeld, zodat een vlam of staart zichtbaar blijft
        for k in range(n):
            pose(naam, k); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); e = lijf.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e, depsgraph=dg); o = bpy.data.objects.new('p', me); o.matrix_world = e.matrix_world.copy(); o.location.x += (k-(n-1)/2)*pitch/spec.PXU; sc.collection.objects.link(o); los.append(o); d = []
            for bot, a, b in spec.DRADEN:
                M = rig.matrix_world @ rig.pose.bones[bot].matrix @ rig.data.bones[bot].matrix_local.inverted(); d.append([(p.x*spec.PXU+W/2-.5, H-spec.VOET-p.dot(boven)*spec.PXU-.5, 30-p.dot(achter)) for p in (M @ V(a), M @ V(b))])
            sn = None
            if getattr(spec, 'SNUIT', None):              # hoe ver kijkt de kop naar de camera? 1 = recht, onder .6 zie je hem van opzij
                M = rig.matrix_world @ rig.pose.bones['kop'].matrix @ rig.data.bones['kop'].matrix_local.inverted(); q = (M.to_3x3() @ V((0, -1, 0))).normalized(); z = q.dot(achter); p = M @ mod.ankers['snuit']
                if z > .6: sn = (p.x*spec.PXU+W/2-.5, H-spec.VOET-p.dot(boven)*spec.PXU-.5, max(5, round(spec.SNUIT.get('breed', 7)*min(1, z+.1))), info[naam][k][1])
            dr.append((d, sn))
        r.resolution_x, r.resolution_y = n*pitch*SS, H*SS; cd.ortho_scale = max(n*pitch, H)/spec.PXU; r.filepath = tmp; bpy.ops.render.render(write_still=True); q = laad(tmp); uit = []
        for o in los: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        for k in range(n):
            x0 = (k*pitch+(pitch-W)//2)*SS; buiten = q[:, k*pitch*SS:x0, 3].max(initial=0)+q[:, x0+W*SS:(k+1)*pitch*SS, 3].max(initial=0); f = pixels(spec, q[:, x0:x0+W*SS], info[naam][k][0], *dr[k], keer); z = np.nonzero(f[..., 3].any(1))[0]
            if buiten or f[0, :, 3].any() or f[-1, :, 3].any(): print('LET OP past niet in het frame:', naam, RICHTING[ri], k, 'rijen', z.min(), z.max())
            uit.append(f)
        return uit
    vel = {}; namen = [n for n in spec.ANIM if not alleen or n in alleen]
    for n in namen:
        an = spec.ANIM[n]
        if an.get('gespiegeld'): q = strook(n, 1); vel[n] = [[f[:, ::-1] for f in q], q]   # scheve houding: beide kanten tonen de mooiste zijde
        else: vel[n] = [strook(n, ri) for ri in (range(8) if an.get('richtingen', 2) == 8 else GEVECHT)]
    if not alleen: schrijf(spec, vel)
    # nette materialen terug, .blend en controlebeelden
    lijf.hide_render = False; stand('mooi'); draaier.rotation_euler.z = 0; draaier.scale.x = 1; pose('rust', 0); r.image_settings.file_format = 'PNG'; r.filter_size = 1.5; sc.eevee.taa_render_samples = 16; bpy.context.preferences.filepaths.save_version = 0
    if not alleen: os.makedirs(os.path.join(ROOT, 'blender', 'scenes', 'morfjes'), exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'blender', 'scenes', 'morfjes', spec.ID+'.blend'), compress=True)
    if kijk: voorbeelden(spec, vel, kijk, (sc, cam, cd, draaier, pose, r)); 
    print('KLAAR', spec.ID)

def schrijf(spec, vel):
    """Sprite-vel plus de beschrijving die de game leest (game/src/data/vellen.json)."""
    W, H = spec.FRAME; plek = {}; rij = kol = 0; breed = sum(spec.ANIM[n]['n'] for n in vel if spec.ANIM[n].get('richtingen', 2) == 8)
    for n in sorted(vel, key=lambda n: -len(vel[n])):
        R, N = len(vel[n]), spec.ANIM[n]['n']
        if kol and (R != hoog or kol+N > breed): rij += hoog; kol = 0
        hoog = R; plek[n] = (rij, kol); kol += N; breed = max(breed, kol)
    rijen = rij+hoog; a = np.zeros((rijen*H, breed*W, 4), np.float32)
    for n, (y, x) in plek.items():
        for i, rr in enumerate(vel[n]):
            for k, f in enumerate(rr): a[(y+i)*H:(y+i+1)*H, (x+k)*W:(x+k+1)*W] = f
    assert max(a.shape) <= 4096, a.shape; bewaar(os.path.join(ROOT, 'game', 'public', 'figuren', spec.ID+'.png'), a); pad = os.path.join(ROOT, 'game', 'src', 'data', 'vellen.json'); D = json.load(open(pad, encoding='utf-8')) if os.path.exists(pad) else {}
    D[spec.ID] = dict(bestand=f'figuren/{spec.ID}.png', kolommen=breed, rijen=rijen, breedte=round(W/DICHTHEID, 4), hoogte=round(H/DICHTHEID, 4), voet=round((spec.VOET-spec.GROND)/H, 4), anim={n: dict(rij=plek[n][0], kolom=plek[n][1], n=spec.ANIM[n]['n'], fps=spec.ANIM[n]['fps'], richtingen=len(vel[n])) for n in vel})
    top = min(np.nonzero(f[..., 3].any(1))[0][0] for f in vel['rust'][0]); D[spec.ID]['lijf'] = round((H-spec.VOET-top)/DICHTHEID, 4)
    if getattr(spec, 'OPZIJ', 0): D[spec.ID]['opzij'] = spec.OPZIJ   # in een gevecht zoveel meter naar het midden, zodat een vlam of lange staart in beeld blijft
    # portretje: zelfde indeling als de oude px/<id>.png (6 x 2 frames van PRENTMAAT), dus overal in te wisselen
    pw, ph = getattr(spec, 'PRENTMAAT', (64, 48)); rr = [[vel[n][7][k] for k in ks] for n, ks in (('rust', spec.PRENT), ('loop', [round(i*spec.ANIM['loop']['n']/6) for i in range(6)]))]; vol = np.nonzero(np.concatenate([f[..., 3].any(0)[None] for f in rr[0]]).any(0))[0]; x0 = int((vol[0]+vol[-1]+1)//2-pw//2); y0 = max(np.nonzero(f[..., 3].any(1))[0][-1] for f in rr[0]+rr[1])+2-ph
    bewaar(os.path.join(ROOT, 'game', 'public', 'figuren', spec.ID+'_prent.png'), np.concatenate([np.concatenate([f[y0:y0+ph, x0:x0+pw] for f in q], 1) for q in rr], 0))
    json.dump(D, open(pad, 'w', encoding='utf-8', newline='\n'), indent=1, sort_keys=True); print('vel', a.shape, plek)

def voorbeelden(spec, vel, kijk, S):
    sc, cam, cd, draaier, pose, r = S; W, H = spec.FRAME; Z = 4; os.makedirs(kijk, exist_ok=True); G = (.42, .58, .3); streep = lambda fs, z=Z: np.concatenate([op_kleur(f, z, G) for f in fs], 1)
    for n, rr in vel.items():
        L = [streep(q[::2] if len(q) > 8 else q, 3) for q in rr]; bewaar(os.path.join(kijk, f'{spec.ID}_{n}.png'), np.concatenate(L, 0)); ms = 1000/spec.ANIM[n]['fps']; N = spec.ANIM[n]['n']; pauze = [ms]*N
        if spec.ANIM[n].get('eenmalig'): pauze[-1] = 700
        gif(os.path.join(kijk, f'{spec.ID}_{n}.gif'), [np.concatenate([np.concatenate([op_kleur(rr[j][k], 3, G) for j in range(i, min(i+4, len(rr)))], 1) for i in range(0, len(rr), 4)], 0) for k in range(N)], pauze)
    pose('rust', 0); draaier.scale.z = 1; r.resolution_x = r.resolution_y = 520; r.film_transparent = True; cam.rotation_euler = (math.pi/2-.1, 0, 0); mid = spec.HOOGTE/2; cam.location = V((0, -math.cos(.1), math.sin(.1)))*30+V((0, 0, mid)); cd.ortho_scale = spec.BREEDTE*1.12; B = []
    for g in (0, 270, 180, 315): draaier.rotation_euler.z = math.radians(g); r.filepath = os.path.join(bpy.app.tempdir, 'm.png'); bpy.ops.render.render(write_still=True); q = laad(r.filepath); B.append(q[..., :3]*q[..., 3:]+np.array((.95, .96, .97))*(1-q[..., 3:]))
    bewaar(os.path.join(kijk, f'{spec.ID}_model.png'), np.concatenate(B, 1))
