"""Werkplaats voor alle Morfjes: van een klein beschrijvingsbestand naar model, animaties, sprite-vel en previews.
Per Morfje is er een bestand (zoals drupsel.py) met kleuren, botten, vormen en houdingen. Zie README.md in deze map.

Assen: het Morfje kijkt naar -Y, links van het Morfje is +X, omhoog is +Z. 1 eenheid = 100 px in het ontwerp.
Elk frame wordt SS keer te groot gerenderd als kaart (materiaal, licht, diepte); pixels() kiest daarna per pixel de kleur.
"""
import bpy, bmesh, os, sys, math, json, struct, zlib, time, hashlib, inspect, re, numpy as np
from concurrent.futures import ThreadPoolExecutor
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
        if isinstance(extra, list): extra = [e for e in extra for _ in range(n)]   # per middelpunt een waarde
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
        s.kant = 1; s.ogen = 'open'; s.snuit = 'open'; s.zweef = 0; s.vast = False   # vast: zweef telt vanaf de gemodelleerde hoogte, zodat klappende vleugels het lijf niet op en neer duwen
        for p in s.rig.pose.bones: p.rotation_quaternion = (1, 0, 0, 0); p.location = (0, 0, 0); p.scale = (1, 1, 1)
    def draai(s, n, x=0, y=0, z=0):
        p = s.rig.pose.bones[n]; R = p.bone.matrix_local.to_3x3(); Q = Matrix.Rotation(math.radians(z), 3, 'Z') @ Matrix.Rotation(math.radians(y), 3, 'Y') @ Matrix.Rotation(math.radians(x), 3, 'X'); p.rotation_quaternion = (R.inverted() @ Q @ R).to_quaternion()
    def bij(s, n, x=0, y=0, z=0):
        """Draait verder bovenop wat er al staat; voor eigen accenten na een gedeelde beweging."""
        p = s.rig.pose.bones[n]; q = p.rotation_quaternion.copy(); s.draai(n, x, y, z); p.rotation_quaternion = p.rotation_quaternion @ q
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
def pixels(spec, R, ogen='open', draden=(), snuit=None, keer=False):
    """R: (H*SS, W*SS, 4), rij 0 = boven. Rekent alleen het gevulde deel uit; de uitsnede ligt op even pixels zodat afronden hetzelfde blijft."""
    W, H = spec.FRAME; uit = np.zeros((H, W, 4), np.float32); vol = R[..., 3] > .5; r, c = np.nonzero(vol.any(1))[0], np.nonzero(vol.any(0))[0]
    if not len(r): return uit
    y0, x0 = max(0, r[0]//SS-3)//2*2, max(0, c[0]//SS-3)//2*2; y1, x1 = min(H, r[-1]//SS+4), min(W, c[-1]//SS+4)
    if draden: xs = [p[0] for d in draden for p in d]; ys = [p[1] for d in draden for p in d]; x0, y0 = min(x0, max(0, int(min(xs))-2)//2*2), min(y0, max(0, int(min(ys))-2)//2*2); x1, y1 = max(x1, min(W, int(max(xs))+3)), max(y1, min(H, int(max(ys))+3))
    if snuit: snuit = (snuit[0]-x0, snuit[1]-y0, *snuit[2:])
    uit[y0:y1, x0:x1] = _pixels(spec, R[y0*SS:y1*SS, x0*SS:x1*SS], ogen, [tuple((x-x0, y-y0, d) for x, y, d in q) for q in draden], snuit, keer); return uit
def _pixels(spec, R, ogen, draden, snuit, keer):
    H, W = R.shape[0]//SS, R.shape[1]//SS; NM = list(spec.KLEUR); P = np.array([[hx(c) for c in k.split()] for k in spec.KLEUR.values()]); B = R.reshape(H, SS, W, SS, 4).transpose(0, 2, 1, 3, 4).reshape(H, W, SS*SS, 4); ruw = np.where(R[..., 3] > .5, np.rint(R[..., 0]), 0).astype(int)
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
WERK = os.environ.get('MORFJES_WERK') or os.path.join(ROOT, '.werk', 'morfjes')      # tussenresultaten, per Morfje een eigen map; staat niet in git
ALLE = ('rust', 'loop', 'aanval', 'geraakt', 'winst', 'slaap')
u8 = lambda f: (np.clip(f, 0, 1)*255+.5).astype(np.uint8)
def oud(id):
    """Maat van de oude sprite: (breedte in sprite-pixels van de game, framebreedte, framehoogte) en zijn gevulde vlak in sprite-pixels."""
    t = open(os.path.join(ROOT, 'game', 'src', 'data', 'morfjes.ts'), encoding='utf-8').read(); z, w, h = map(int, re.search(r'\b'+id+r': \[(\d+), (\d+), (\d+)\]', t).groups()); a = laad(os.path.join(ROOT, 'px', id+'.png'))[:h, :w, 3] > .5; r, c = np.nonzero(a.any(1))[0], np.nonzero(a.any(0))[0]; return z, w, h, (c[-1]-c[0]+1)*z/w, (r[-1]-r[0]+1)*z/w

class Baan:
    """Eén Morfje in Blender: bouwt model en skelet, legt de animaties vast en rendert stroken."""
    def __init__(s, spec, anims=ALLE):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.spec = spec; s.sc = sc = bpy.context.scene; W, H = spec.FRAME; s.hoek = hoek = math.radians(spec.HOEK); s.rig = rig = skelet(spec); s.draaier = bpy.data.objects.new('Draaier', None); sc.collection.objects.link(s.draaier); rig.parent = s.draaier; s.draaier.scale.z = 1/math.cos(hoek)
        s.mod = Model(spec); spec.bouw(s.mod); s.lijf = lijf = s.mod.object(rig); ho = Houding(rig); s.info = {}; s.voetz = {}; s.voety = {}; s.zweef = {}; voet = {b: np.array([i for i, w in enumerate(s.mod.w) if w.get(b, 0) > .6]) for b in getattr(spec, 'VOETEN', ())}
        # animaties vastleggen als echte Blender-acties; de laagste punt staat op de grond, tenzij het Morfje zweeft
        rig.animation_data_create(); s.schuin = getattr(spec, 'LOOPDRAAI', 0)   # LOOPDRAAI: een krab loopt zoveel graden schuin; 'loop~' is dezelfde pas naar de andere kant
        for naam in (*anims, *(['loop~'] if s.schuin and 'loop' in anims else [])):
            an = spec.ANIM[naam.strip('~')]; act = bpy.data.actions.new(naam); act.use_fake_user = True; rig.animation_data.action = act; s.info[naam] = []; s.voetz[naam] = []; s.voety[naam] = []; s.zweef[naam] = []
            for k in range(an['n']+(0 if an.get('eenmalig') else 1)):
                lijf.hide_viewport = True; ho.nul(); ho.kant = -1 if '~' in naam else 1; spec.houding(ho, naam.strip('~'), k % an['n'], an['n']); lijf.hide_viewport = False; bpy.context.view_layer.update(); e = lijf.evaluated_get(bpy.context.evaluated_depsgraph_get()); co = np.empty(len(e.data.vertices)*3, np.float32); e.data.vertices.foreach_get('co', co); yy = co.reshape(-1, 3)[:, :2]; co = co.reshape(-1, 3)[:, 2]; z = co.min(); w = rig.pose.bones['wortel']; op = max(ho.zweef, -z) if ho.vast else ho.zweef-z; w.location += w.bone.matrix_local.to_3x3().inverted() @ V((0, 0, op))
                for p in rig.pose.bones: [p.keyframe_insert(q, frame=k*4) for q in ('rotation_quaternion', 'location', 'scale')]
                s.info[naam].append((ho.ogen, ho.snuit)); s.zweef[naam].append(max(0, float(z+op)) if ho.vast else ho.zweef); s.voetz[naam].append({b: float(co[i].min()+op) for b, i in voet.items() if len(i)}); s.voety[naam].append({b: yy[i].mean(0) for b, i in voet.items() if len(i)})
            if getattr(spec, 'NAVEER', None): lijf.hide_viewport = True; naveer(rig, spec, an['n'], an['fps'], not an.get('eenmalig')); lijf.hide_viewport = False
        # camera en instellingen
        s.pitch = W*5//4; s.cd = bpy.data.cameras.new('Camera'); s.cd.type = 'ORTHO'; s.cam = cam = bpy.data.objects.new('Camera', s.cd); sc.collection.objects.link(cam); sc.camera = cam; s.achter = V((0, -math.cos(hoek), math.sin(hoek))); s.boven = V((0, math.sin(hoek), math.cos(hoek))); s.r = r = sc.render; r.engine = 'BLENDER_EEVEE'; r.film_transparent = True; r.resolution_percentage = 100; sc.view_settings.view_transform = 'Standard'; s.tmp = os.path.join(bpy.app.tempdir, 'f'); s.modus = None
    def gang(s):
        """Hoe de loop bij de grond past, voor de game. pas: meters die hij per lus aflegt als de steunvoet stilstaat op de grond; lucht: deel van de lus waarin hij los is (sprong); steun: frames waarop hij het stevigst staat."""
        spec = s.spec; n = spec.ANIM['loop']['n']; m = spec.PXU/DICHTHEID; Z, Y, W = s.voetz['loop'], s.voety['loop'], s.zweef['loop']; vliegt = min(W[:n]) > .03; los = [k for k in range(n) if W[k] > .03]; D = {}
        if vliegt or getattr(spec, 'GANG', '') == 'tijd': return D                       # vleugels en zweven lopen op de klok
        v = [float(np.hypot(*(Y[k+1][b]-Y[k][b]))) for k in range(n) for b in Y[k] if Z[k][b] < .1 and Z[k+1][b] < .1 and W[k] <= .03 and W[k+1] <= .03]; v = [q for q in v if q > .01]
        g = float(np.median(v))*n*m if v else 0
        if len(los) > n*.2 and los[-1]-los[0] == len(los)-1:                                # sprong: op de grond schuift hij niet, de afstand maakt hij in de lucht. PAS: sprongafstand in meters
            D['lucht'] = [round(max(0, los[0]-.5)/n, 3), round(min(n, los[-1]+1.5)/n, 3)]; D['grond'] = round(g, 3); D['pas'] = round(getattr(spec, 'PAS', max(g*1.1, .5*spec.BREEDTE*m)), 3)
        elif g or hasattr(spec, 'PAS'): D['pas'] = round(getattr(spec, 'PAS', g), 3)
        c = [sum(z < .1 for z in q.values()) if W[k] <= .03 else -1 for k, q in enumerate(Z[:n])]; D['steun'] = [k for k in range(n) if c[k] == max(c)]
        return D
    def stand(s, q):
        if s.modus == q: return
        s.modus = q; r = s.r; [m.node_tree.links.new(m.node_tree.nodes[q].outputs[0], m.node_tree.nodes['uit'].inputs[0]) for m in s.lijf.data.materials]; kaart = q == 'kaart'; s.lijf.hide_render = kaart; s.sc.eevee.taa_render_samples = 1 if kaart else 12; r.filter_size = 0 if kaart else 1.5; r.image_settings.file_format = 'OPEN_EXR' if kaart else 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '32' if kaart else '8'
        if kaart: s.cam.rotation_euler = (math.pi/2-s.hoek, 0, 0); s.cam.location = s.achter*30+s.boven*((s.spec.FRAME[1]/2-s.spec.VOET)/s.spec.PXU); s.draaier.scale.z = 1/math.cos(s.hoek)
        else: s.draaier.scale = (1, 1, 1)
    def pose(s, naam, k): a = bpy.data.actions[naam]; s.rig.animation_data.action = a; s.rig.animation_data.action_slot = a.slots[0]; s.sc.frame_set(k*4)
    def meedraaien(s, ri):
        """DRAAIMEE {bot: acht hoeken, (hoek, kantel), (hoek, kantel, maat) of (hoek, kantel, maat, (x, y, z) verschuiving)}: draait een bot per kijkrichting om de staande as, en kantelt hem in het voorvlak, zodat een platte vlam of vin altijd zijn mooiste kant toont."""
        for b, hoeken in getattr(s.spec, 'DRAAIMEE', {}).items(): p = s.rig.pose.bones[b]; R = p.bone.matrix_local.to_3x3(); q = hoeken[ri] if isinstance(hoeken[ri], tuple) else (hoeken[ri], 0); z, y = q[:2]; p.scale = p.scale*(q[2] if len(q) > 2 else 1); p.location = p.location+R.inverted() @ V(q[3]) if len(q) > 3 else p.location; p.rotation_quaternion = p.rotation_quaternion @ (R.inverted() @ Matrix.Rotation(math.radians(z), 3, 'Z') @ Matrix.Rotation(math.radians(y), 3, 'Y') @ R).to_quaternion()
    def beeld(s): p = s.tmp+('.exr' if s.modus == 'kaart' else '.png'); s.r.filepath = p; bpy.ops.render.render(write_still=True); return laad(p)
    def strook(s, naam, ri, ks=None):                     # frames van een animatie in één render; geeft een lijst functies die de pixels uitrekenen
        spec, rig, W, H, pitch = s.spec, s.rig, *s.spec.FRAME, s.pitch; ks = list(range(spec.ANIM[naam]['n'])) if ks is None else ks; n = len(ks)
        if n*pitch*SS > 16000: return s.strook(naam, ri, ks[:n//2])+s.strook(naam, ri, ks[n//2:])   # breder dan 16384 kan de videokaart niet
        kant = 0 if naam != 'loop' or not s.schuin else -1 if ri in (1, 2, 3) else 1; s.stand('kaart'); s.draaier.rotation_euler.z = math.radians(getattr(spec, 'HOEKEN', HOEKEN)[ri]+kant*s.schuin); keer = ri in getattr(spec, 'KEER', ()); s.draaier.scale.x = -1 if keer else 1; los = []; dr = []   # KEER: in deze richtingen staat het Morfje gespiegeld, zodat een vlam of staart zichtbaar blijft
        for i, k in enumerate(ks):
            s.pose(naam+('~' if kant < 0 else ''), k); s.meedraaien(ri); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); e = s.lijf.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e, depsgraph=dg); o = bpy.data.objects.new('p', me); o.matrix_world = e.matrix_world.copy(); o.location.x += (i-(n-1)/2)*pitch/spec.PXU; s.sc.collection.objects.link(o); los.append(o); d = []
            for bot, a, b in spec.DRADEN:
                M = rig.matrix_world @ rig.pose.bones[bot].matrix @ rig.data.bones[bot].matrix_local.inverted(); d.append([(p.x*spec.PXU+W/2-.5, H-spec.VOET-p.dot(s.boven)*spec.PXU-.5, 30-p.dot(s.achter)) for p in (M @ V(a), M @ V(b))])
            sn = None
            if getattr(spec, 'SNUIT', None):              # hoe ver kijkt de kop naar de camera? 1 = recht, onder .6 zie je hem van opzij
                M = rig.matrix_world @ rig.pose.bones['kop'].matrix @ rig.data.bones['kop'].matrix_local.inverted(); q = (M.to_3x3() @ V((0, -1, 0))).normalized(); z = q.dot(s.achter); p = M @ s.mod.ankers['snuit']
                if z > .6: sn = (p.x*spec.PXU+W/2-.5, H-spec.VOET-p.dot(s.boven)*spec.PXU-.5, max(5, round(spec.SNUIT.get('breed', 7)*min(1, z+.1))), s.info[naam][k][1])
            dr.append((d, sn))
        s.r.resolution_x, s.r.resolution_y = n*pitch*SS, H*SS; s.cd.ortho_scale = max(n*pitch, H)/spec.PXU; q = s.beeld()
        for o in los: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        def maak1(i, k):
            x0 = (i*pitch+(pitch-W)//2)*SS; buiten = q[:, i*pitch*SS:x0, 3].max(initial=0)+q[:, x0+W*SS:(i+1)*pitch*SS, 3].max(initial=0); f = pixels(spec, q[:, x0:x0+W*SS], s.info[naam][k][0], *dr[i], keer); return u8(f), bool(buiten or f[0, :, 3].any() or f[-1, :, 3].any() or f[:, 0, 3].any() or f[:, -1, 3].any())
        return [(maak1, i, k) for i, k in enumerate(ks)]
    def aanzichten(s, maat=60, breed=7.4, hoog=6.4):      # voor, opzij (naar links), achter, schuin: zoals het ontwerpblad, zelfde schaal
        s.stand('mooi'); s.pose('rust', 0); s.r.resolution_x, s.r.resolution_y = int(breed*maat), int(hoog*maat); s.cd.ortho_scale = max(breed, hoog); s.cam.rotation_euler = (math.pi/2-.1, 0, 0); s.cam.location = V((0, -math.cos(.1), math.sin(.1)))*30+V((0, 0, hoog/2-.5)); B = []
        for g, ri in ((0, 0), (270, 6), (180, 4), (315, 7)): s.pose('rust', 0); s.rig.animation_data.action = None; s.meedraaien(ri); s.draaier.rotation_euler.z = math.radians(g); B.append(s.beeld())
        s.draaier.rotation_euler.z = 0; return B
    def sleutel(s, naam):                                 # vingerafdruk: zelfde model, houdingen en instellingen = zelfde pixels, dus niet opnieuw renderen
        spec, m = s.spec, s.mod; h = hashlib.sha1(); up = lambda x: h.update(x if isinstance(x, bytes) else repr(x).encode())
        for f in (pixels, _pixels, stempel, materiaal, Baan.strook, OOG, SNUIT, LICHT, SS, HOEKEN): up(inspect.getsource(f) if callable(f) else f)
        up(np.array([tuple(p) for p in m.v], np.float32).tobytes()); up(np.array(m.m).tobytes()); up(np.array(m.x, np.float32).round(5).tobytes()); up([sorted((k, round(g, 5)) for k, g in w.items()) for w in m.w]); up({k: tuple(v) for k, v in m.ankers.items()})
        for k in sorted(vars(spec)):
            if k.isupper() and k not in ('ANIM', 'PRENT', 'PRENTMAAT', 'OPZIJ', 'NAVEER', 'HOOGTE', 'BREEDTE') and isinstance(v := getattr(spec, k), (str, int, float, tuple, list, dict)): up((k, v))
        up((spec.ANIM[naam].get('richtingen', 2), spec.ANIM[naam].get('gespiegeld'))); up(s.info[naam]); up(s.schuin if naam == 'loop' else 0)
        for q, k in [(q, k) for q in ((naam, 'loop~') if naam == 'loop' and s.schuin else (naam,)) for k in range(spec.ANIM[naam]['n'])]: s.pose(q, k); up(np.array([[c for r in p.matrix for c in r] for p in s.rig.pose.bones], np.float32).round(4).tobytes())
        return h.hexdigest()

def frames(baan, namen):
    """Alle frames van deze animaties: uit de cache als er niets veranderd is, anders renderen. Pixels rekenen gebeurt naast het renderen."""
    spec = baan.spec; map_ = os.path.join(WERK, spec.ID); os.makedirs(map_, exist_ok=True); vel, buiten, nieuw = {}, {}, []
    with ThreadPoolExecutor(4) as pool:
        wacht = {}
        for n in namen:
            pad = os.path.join(map_, n+'.npz'); sl = baan.sleutel(n)
            if os.path.exists(pad):
                try:
                    with np.load(pad) as q:
                        if str(q['sleutel']) == sl: vel[n] = q['f']; buiten[n] = q['buiten']; continue
                except Exception: pass
            nieuw.append(n); an = spec.ANIM[n]; wacht[n] = (pad, sl, [[pool.submit(*t) for t in baan.strook(n, ri)] for ri in ((1,) if an.get('gespiegeld') else range(8) if an.get('richtingen', 2) == 8 else GEVECHT)])
        for n, (pad, sl, S) in wacht.items():
            F = np.array([[t.result()[0] for t in rr] for rr in S]); b = np.array([[t.result()[1] for t in rr] for rr in S])
            if spec.ANIM[n].get('gespiegeld'): F = np.concatenate([F[:, :, :, ::-1], F]); b = np.concatenate([b, b])   # scheve houding: beide kanten tonen de mooiste zijde
            vel[n], buiten[n] = F, b; np.savez(pad+'.tmp.npz', f=F, buiten=b, sleutel=sl); os.replace(pad+'.tmp.npz', pad)
    return {n: vel[n] for n in namen}, {n: buiten[n] for n in namen}, nieuw

def ontwerp(id):
    """De vier aanzichten uit het ontwerpblad als RGBA, met de witte achtergrond eraf; 100 px = 1 eenheid."""
    import glob
    f = glob.glob(os.path.join(ROOT, 'blender', 'creatures', id, '*_ontwerp.png'))[0]; a = laad(f)[..., :3]; st = max(1, round(a.shape[1]/627)); a = a[::st, ::st]; wit = a.min(-1) > .9; h, w = wit.shape; bg = np.zeros_like(wit); bg[0] = bg[-1] = True; bg[:, 0] = bg[:, -1] = True; bg &= wit; aantal = -1
    while bg.sum() != aantal:                             # achtergrond loopt vanaf de rand naar binnen
        aantal = bg.sum()
        for _ in range(12): bg[1:] |= bg[:-1] & wit[1:]; bg[:-1] |= bg[1:] & wit[:-1]; bg[:, 1:] |= bg[:, :-1] & wit[:, 1:]; bg[:, :-1] |= bg[:, 1:] & wit[:, :-1]
    # een vin of staart mag over het midden van het blad steken: elk los stuk hoort bij het kwart waar het meeste ervan zit
    vol = (~bg).tolist(); L = np.zeros((h, w), np.int8); zien = [[False]*w for _ in range(h)]
    for y0 in range(h):
        for x0 in range(w):
            if not vol[y0][x0] or zien[y0][x0]: continue
            st = [(y0, x0)]; zien[y0][x0] = True; n = []
            while st:
                y, x = st.pop(); n.append((y, x))
                for Y, X in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
                    if 0 <= Y < h and 0 <= X < w and vol[Y][X] and not zien[Y][X]: zien[Y][X] = True; st.append((Y, X))
            n = np.array(n); k = (n[:, 0] >= h//2)*2+(n[:, 1] >= w//2); t = np.bincount(k, minlength=4); L[n[:, 0], n[:, 1]] = (t.argmax() if t.max() > .75*len(n) else k)+1     # zitten twee aanzichten aan elkaar vast, dan toch in het midden knippen
    return [np.dstack([a, (L == i+1).astype(np.float32)]) for i in range(4)], 1254/w/100     # beelden, eenheden per pixel
def kader(m): r, c = np.nonzero(m.sum(1) > 1)[0], np.nonzero(m.sum(0) > 1)[0]; return r[0], r[-1]+1, c[0], c[-1]+1
def vergelijk(id, beelden, maat=60):
    """Zet ontwerp en model op dezelfde schaal onder elkaar. Geeft het plaatje en per aanzicht: overlap van het silhouet, breedte- en hoogteverschil, kleurgelijkenis."""
    O, e = ontwerp(id); BH, BW = beelden[0].shape[:2]; rij, uit = [], []
    for o, b in zip(O, beelden):
        n = (int(o.shape[0]*e*maat), int(o.shape[1]*e*maat)); yy = (np.arange(n[0])/(e*maat)).astype(int).clip(0, o.shape[0]-1); xx = (np.arange(n[1])/(e*maat)).astype(int).clip(0, o.shape[1]-1); o = o[yy][:, xx]; B = b[..., 3] > .5; M = o[..., 3] > .5; r0, r1, c0, c1 = kader(M); R0, R1, C0, C1 = kader(B); T = np.zeros_like(b); y0, x0 = R1-(r1-r0), (C0+C1)//2-(c1-c0)//2; s = o[r0:r1, c0:c1]; a0, d0 = max(0, -y0), max(0, -x0); s = s[a0:, d0:][:BH-max(0, y0), :BW-max(0, x0)]; T[max(0, y0):max(0, y0)+s.shape[0], max(0, x0):max(0, x0)+s.shape[1]] = s; t = T[..., 3] > .5
        hist = lambda q, m: np.bincount((np.clip(q[m][:, :3]*4, 0, 3).astype(int) @ [16, 4, 1]), minlength=64)/max(1, m.sum()); uit.append(dict(overlap=round(float((t & B).sum()/(t | B).sum()), 2), breedte=round(float((C1-C0)/(c1-c0)), 2), hoogte=round(float((R1-R0)/(r1-r0)), 2), kleur=round(float(np.minimum(hist(T, t), hist(b, B)).sum()), 2)))
        g = np.array((.95, .96, .97), np.float32); rij.append(np.concatenate([q[..., :3]*q[..., 3:]+g*(1-q[..., 3:]) for q in (T, b)], 0))
    return np.concatenate(rij, 1), uit

def los_van_lijf(m):
    """Aantal pixels dat niet (ook niet schuin) vastzit aan het grootste stuk."""
    y, x = np.nonzero(m); best = 0; rest = m.copy()
    while rest.any() and rest.sum() > best:
        z = np.zeros_like(m); p = np.argwhere(rest)[len(np.argwhere(rest))//2]; z[tuple(p)] = True; n = 0
        while z.sum() != n:
            n = z.sum()
            for _ in range(6): q = z.copy(); q[1:] |= z[:-1]; q[:-1] |= z[1:]; h = q.copy(); h[:, 1:] |= q[:, :-1]; h[:, :-1] |= q[:, 1:]; z = h & m
        best = max(best, int(n)); rest &= ~z
    return int(m.sum())-best
def keur(baan, vel, buiten, lijkt=None):
    """Automatische controle. Geeft (fouten, waarschuwingen)."""
    spec = baan.spec; W, H = spec.FRAME; F, L = [], []; grond = H-spec.VOET+spec.GROND-1; losok = getattr(spec, 'LOS', 0)
    for n in ALLE:
        if n not in spec.ANIM or n not in vel: F.append(f'animatie {n} ontbreekt'); continue
        f = vel[n]; an = spec.ANIM[n]; r = 8 if n in ('rust', 'loop') else 2; a = f[..., 3]
        if f.shape[:2] != (r, an['n']): F.append(f'{n}: {f.shape[:2]} in plaats van {(r, an["n"])} richtingen en frames')
        if buiten[n].any(): F.append(f'{n}: afgesneden in '+', '.join(f'{RICHTING[(range(8) if r == 8 else GEVECHT)[i]]} {k}' for i, k in np.argwhere(buiten[n])[:6]))
        if not np.isin(a, (0, 255)).all(): F.append(f'{n}: halfdoorzichtige pixels')
        if (a.sum((2, 3)) < 255*60).any(): F.append(f'{n}: (bijna) leeg frame'); continue
        if (np.abs(np.diff(f.astype(int), axis=1)).sum((2, 3, 4)) == 0).all(): F.append(f'{n}: staat stil')
        laag = H-1-np.argmax((a > 0).any(3)[:, :, ::-1], 2); zw = np.array(baan.zweef[n][:an['n']])
        if n == 'rust' and not zw.any() and (np.ptp(laag, 1) > 2).any(): F.append(f'{n}: grondhoogte wisselt tot {np.ptp(laag, 1).max()} pixels')
        if n == 'loop' and (np.ptp(laag, 1) > H/16).any(): L.append(f'{n}: grondhoogte wisselt tot {np.ptp(laag, 1).max()} pixels')
        if (zw == 0).any() and (laag[:, zw == 0].min() < grond-6): L.append(f'{n}: staat {grond-laag[:, zw == 0].min()} pixels boven de grondlijn')
        los, gat = 0, 0
        for i in range(f.shape[0]):
            for k in range(i % 3, an['n'], 3): los = max(los, los_van_lijf(a[i, k] > 0)); gat = max(gat, blobs_leeg(a[i, k] > 0))
        if los > losok: L.append(f'{n}: {los} losse pixels naast het lijf')
        if gat > 6: L.append(f'{n}: {gat} losse gaatjes van een of twee pixels')
        vz = [q for q in baan.voetz[n] if q]
        if vz and n == 'rust' and (m := max((z, b) for q in vz for b, z in q.items()))[0] > .15: F.append(f'rust: {m[1]} zweeft {m[0]:.2f}')
        if vz and n == 'loop' and min([sum(z < .12 for z in q.values()) for q, w in zip(baan.voetz[n], zw) if q and w < .03], default=1) < 1: F.append('loop: een frame zonder poot op de grond')
    if 'rust' in vel:
        nat = lambda f: (f[..., 3] > 0); f0 = nat(vel['rust'][7][0]); r0, r1, c0, c1 = kader(f0); z, w, h, ob, oh = oud(spec.ID); q = (r1-r0)/oh; q2 = (c1-c0)/ob; m = (q*q2)**.5
        (F if not .75 < m < 1.33 else L if not .87 < m < 1.17 else []).append(f'schaal {m:.2f} keer de oude sprite (hoogte {q:.2f}, breedte {q2:.2f})')
        baan.stand('kaart'); s = baan.rig; baan.draaier.rotation_euler.z = 0; baan.draaier.scale.x = 1; baan.pose('rust', 0); bpy.context.view_layer.update(); k = s.matrix_world @ s.pose.bones['kop'].tail
        if s.pose.bones['kop'].head.y > .3: F.append('orientatie: de kop zit achteraan, een Morfje kijkt naar -Y')
        if spec.BOT['kop'][0][1] > min(b[0][1] for n, b in spec.BOT.items() if n != 'kop')+3.5: L.append('orientatie: is de kop wel voor?')
        for a, b in ((2, 6), (1, 7), (3, 5)):
            d = abs(int(nat(vel['rust'][a][0]).sum())-int(nat(vel['rust'][b][0]).sum()))/max(1, int(nat(vel['rust'][b][0]).sum()))
            if d > .25: L.append(f'{RICHTING[a]} en {RICHTING[b]} verschillen {d:.0%} in oppervlak')
    if lijkt:
        for n, q in zip(('voor', 'opzij', 'achter', 'schuin'), lijkt):
            if q['overlap'] < .6 or not .85 < q['breedte'] < 1.18 or not .85 < q['hoogte'] < 1.18: L.append(f'ontwerp {n}: overlap {q["overlap"]}, breedte {q["breedte"]}, hoogte {q["hoogte"]}')
            if q['kleur'] < .4: L.append(f'ontwerp {n}: kleuren lijken maar {q["kleur"]:.0%}')
    return F, L
def blobs_leeg(m):                                        # gaatjes: een lege pixel met aan alle vier de kanten lijf
    q = ~m; b = np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1); return int((q & b).sum())

G = (.42, .58, .3)
f1 = lambda f: f.astype(np.float32)/255
plak = lambda fs, z: np.concatenate([op_kleur(f1(f), z, G) for f in fs], 1)
def onder(L): W = max(x.shape[1] for x in L); return np.concatenate([np.pad(x, ((0, 5), (0, W-x.shape[1]), (0, 0)), constant_values=.12) for x in L], 0)
def snel(spec, klok):
    """Snelle blik: ontwerp en model onder elkaar, daaronder per animatie de sleutelframes schuin van voren."""
    b = Baan(spec); klok('model'); im, q = vergelijk(spec.ID, b.aanzichten()); klok('aanzichten'); map_ = os.path.join(WERK, spec.ID); os.makedirs(map_, exist_ok=True); bewaar(os.path.join(map_, 'ontwerp.png'), im); S = []; kapot = []
    with ThreadPoolExecutor(4) as pool:
        for ns in (('rust', 7), ('loop', 7), ('loop', 6), ('aanval', 1), ('geraakt', 7), ('winst', 7), ('slaap', 7)):
            n, ri = ns; N = spec.ANIM[n]['n']; ks = [0, N//4, N//2, 3*N//4] if n in ('rust', 'loop') else [N//3] if n == 'slaap' else [1, N//3, N//2, 2*N//3]; S.append((n, ks, [pool.submit(*t) for t in b.strook(n, ri, ks)]))
        S.append(('rust', [0], [pool.submit(*t) for ri in (0, 6, 3, 4) for t in b.strook('rust', ri, [0])])); R = [(n, ks, [t.result() for t in q]) for n, ks, q in S]
    z = 3 if spec.FRAME[0] < 110 else 2; rijen = [np.concatenate([plak([f for f, _ in R[i][2]], z) for i in p if i < len(R)], 1) for p in ((0, 7), (1, 2), (3, 4), (5, 6))]
    for n, ks, fr in R: kapot += [f'{n} {k}' for k, (_, u) in zip(ks*len(fr), fr) if u]
    bewaar(os.path.join(map_, 'snel.png'), onder(rijen)); klok('sleutelframes'); print('ONTWERP', json.dumps(q)); print('punten', len(b.mod.v), 'botten', len(spec.BOT)); z, w, h, ob, oh = oud(spec.ID); r0, r1, c0, c1 = kader(R[0][2][0][0][..., 3] > 0); print(f'MAAT {c1-c0}x{r1-r0} pixels, oude sprite {ob:.0f}x{oh:.0f}'); print('AFGESNEDEN', ', '.join(sorted(set(kapot))) if kapot else 'nee')
    vz = [m for q in b.voetz['rust'] for m in q.items() if m[1] > .15]; print('VOETEN', f'zweven: {vz[:4]}' if vz else 'op de grond')
def proef(spec, namen, klok):
    b = Baan(spec, tuple(dict.fromkeys(['rust', *namen]))); klok('model'); vel, buiten, nieuw = frames(b, namen); klok('frames'); z = 3 if spec.FRAME[0] < 110 else 2
    for n in namen: rr = vel[n]; bewaar(os.path.join(WERK, spec.ID, f'strook_{n}.png'), np.concatenate([plak(q[::2] if len(q) > 8 else q, z) for q in rr], 0)); print(n, 'opnieuw' if n in nieuw else 'uit cache', 'AFGESNEDEN' if buiten[n].any() else 'past')
def vol(spec, klok):
    """Alles renderen wat veranderd is, keuren, en klaarzetten in de werkmap. Schrijft niets naar de game; dat doet 'samen'."""
    b = Baan(spec); klok('model'); vel, buiten, nieuw = frames(b, [n for n in ALLE if n in spec.ANIM]); klok('frames'); map_ = os.path.join(WERK, spec.ID); schrijf(spec, vel, map_, b.gang()); im, q = vergelijk(spec.ID, b.aanzichten()); bewaar(os.path.join(map_, 'ontwerp.png'), im); F, L = keur(b, vel, buiten, q); klok('keuring')
    z = 3 if spec.FRAME[0] < 110 else 2; bewaar(os.path.join(map_, 'overzicht.png'), onder([plak([vel['rust'][i][0] for i in range(8)], z)]+[plak(vel[n][0][::max(1, len(vel[n][0])//8)][:8], z) for n in ALLE if n in vel]))
    b.stand('mooi'); b.pose('rust', 0); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(map_, 'model.blend'), compress=True); json.dump(dict(fouten=F, letop=L, ontwerp=q, nieuw=nieuw), open(os.path.join(map_, 'keuring.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('GERENDERD', ', '.join(nieuw) or 'niets, alles uit cache'); [print('FOUT', x) for x in F]; [print('LET OP', x) for x in L]; print('GOEDGEKEURD' if not F else 'AFGEKEURD'); return not F

def schrijf(spec, vel, map_, gang=None):
    """Sprite-vel, portretje en de beschrijving die de game leest (wordt later een regel in vellen.json)."""
    W, H = spec.FRAME; plek = {}; rij = kol = 0; ruim = 4096//W; breed = sum(spec.ANIM[n]['n'] for n in vel if spec.ANIM[n].get('richtingen', 2) == 8); breed = breed if breed <= ruim else max(spec.ANIM[n]['n'] for n in vel); assert breed <= ruim, 'te veel frames naast elkaar'
    for n in sorted(vel, key=lambda n: -len(vel[n])):
        R, N = len(vel[n]), spec.ANIM[n]['n']
        if kol and (R != hoog or kol+N > breed): rij += hoog; kol = 0
        hoog = R; plek[n] = (rij, kol); kol += N; breed = max(breed, kol)
    rijen = rij+hoog; a = np.zeros((rijen*H, breed*W, 4), np.uint8)
    for n, (y, x) in plek.items():
        for i, rr in enumerate(vel[n]):
            for k, f in enumerate(rr): a[(y+i)*H:(y+i+1)*H, (x+k)*W:(x+k+1)*W] = f
    assert max(a.shape) <= 4096, a.shape; bewaar(os.path.join(map_, 'vel.png'), f1(a)); D = dict(bestand=f'figuren/{spec.ID}.png', kolommen=breed, rijen=rijen, breedte=round(W/DICHTHEID, 4), hoogte=round(H/DICHTHEID, 4), voet=round((spec.VOET-spec.GROND)/H, 4), anim={n: dict(rij=plek[n][0], kolom=plek[n][1], n=spec.ANIM[n]['n'], fps=spec.ANIM[n]['fps'], richtingen=len(vel[n])) for n in vel})
    top = min(np.nonzero(f[..., 3].any(1))[0][0] for f in vel['rust'][0]); D['lijf'] = round((H-spec.VOET-int(top))/DICHTHEID, 4)
    D['anim']['loop'] |= gang or {}
    if getattr(spec, 'OPZIJ', 0): D['opzij'] = spec.OPZIJ   # in een gevecht zoveel meter naar het midden, zodat een vlam of lange staart in beeld blijft
    # portretje: zelfde indeling en verhouding als de oude px/<id>.png (6 x 2 frames), dus overal in te wisselen
    z, w, h, *_ = oud(spec.ID); pw, ph = getattr(spec, 'PRENTMAAT', (z, round(z*h/w))); N = spec.ANIM['rust']['n']; prent = getattr(spec, 'PRENT', [0, 1, N//3, N//2, 2*N//3, N-1]); rr = [[vel[n][7][k] for k in ks] for n, ks in (('rust', prent), ('loop', [round(i*spec.ANIM['loop']['n']/6) for i in range(6)]))]; v = np.nonzero(np.concatenate([f[..., 3].any(0)[None] for f in rr[0]]).any(0))[0]; r = 200; x0 = int((v[0]+v[-1]+1)//2-pw//2)+r; y0 = max(np.nonzero(f[..., 3].any(1))[0][-1] for f in rr[0]+rr[1])+2-ph+r
    bewaar(os.path.join(map_, 'prent.png'), f1(np.concatenate([np.concatenate([np.pad(f, ((r, r), (r, r), (0, 0)))[y0:y0+ph, x0:x0+pw] for f in q], 1) for q in rr], 0))); json.dump(D, open(os.path.join(map_, 'vel.json'), 'w', encoding='utf-8'), indent=1, sort_keys=True)

def meet(id):
    """Alles wat je van een ontwerp wilt weten voor je begint: maten, schaal en kleuren per aanzicht."""
    O, e = ontwerp(id); z, w, h, ob, oh = oud(id); D = []
    for n, o in zip(('voor', 'opzij', 'achter', 'schuin'), O): r0, r1, c0, c1 = kader(o[..., 3] > .5); D.append((n, (c1-c0)*e, (r1-r0)*e)); print(f'{n}: breed {D[-1][1]:.2f}, hoog {D[-1][2]:.2f} eenheden; in het blad x {c0*e*100:.0f}..{c1*e*100:.0f}, y {r0*e*100:.0f}..{r1*e*100:.0f}')
    px = ((oh/D[3][2])*(ob/D[3][1]))**.5; print(f'oude sprite {ob:.0f} x {oh:.0f} sprite-pixels -> PXU ongeveer {px:.1f}, FRAME minstens ({round(max(d[1] for d in D)*px*1.35/8)*8}, {round(D[0][2]*px*1.4/8)*8})')
    q = np.concatenate([o[o[..., 3] > .5][:, :3] for o in O]); k = np.random.default_rng(1).choice(len(q), 6000); q = q[k]; C = q[np.random.default_rng(2).choice(len(q), 26, False)]
    for _ in range(14): i = ((q[:, None]-C[None])**2).sum(-1).argmin(1); C = np.array([q[i == j].mean(0) if (i == j).any() else C[j] for j in range(len(C))])
    n = np.bincount(i, minlength=len(C)); print('kleuren:', ' '.join('%02x%02x%02x:%d%%' % (*np.round(C[j]*255).astype(int), round(100*n[j]/len(q))) for j in np.argsort(-n)))
def gifs(spec):
    os.makedirs(os.path.join(ROOT, 'docs', 'morfjes', spec.ID), exist_ok=True)
    for n in ALLE:
        F = f1(np.load(os.path.join(WERK, spec.ID, n+'.npz'))['f']); ms = [1000/spec.ANIM[n]['fps']]*spec.ANIM[n]['n']; ms[-1] = 700 if spec.ANIM[n].get('eenmalig') else ms[-1]; rr = F if len(F) == 2 else F[[7, 0, 1, 3]]; gif(os.path.join(ROOT, 'docs', 'morfjes', spec.ID, n+'.gif'), [np.concatenate([op_kleur(r[k], 2, G) for r in rr], 1) for k in range(len(ms))], ms)
