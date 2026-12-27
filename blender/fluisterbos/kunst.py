"""Pixelart-atlas en modellen voor het Fluisterbos. Wordt gebruikt door wereld.py."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix

def lin(c): c = np.asarray(c, np.float32); return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
H = lambda s: np.array([int(s[i:i+2], 16) for i in (0, 2, 4)])/255
# palet uit bg/0.webp: diepe blauwgroene schaduw naar warm geelgroen licht
GROEN = [H(x) for x in ('12302f', '1b4636', '2a5f38', '43803a', '6a9f3d', '9dbd48', 'd3d766')]
TEAL = [H(x) for x in ('102b33', '16404a', '1f5a55', '2f775c', '4d9762', '7db86d', 'b4d582')]
GOUD = [H(x) for x in ('2b3a22', '4b5a26', '75802c', 'a39c35', 'cdb843', 'ecd564', 'fbeea0')]
SCHORS = [H(x) for x in ('1f1720', '33232a', '4b3231', '684638', '876045', 'a88157')]
BERK = [H(x) for x in ('3a3540', '6d6a6c', '9b978f', 'c4bfae', 'e0dcc8', 'f3f0de')]
STEEN = [H(x) for x in ('232a35', '38424b', '525d60', '707b76', '929a8c', 'b5b9a4')]
HOUT = [H(x) for x in ('2e1f22', '4a3029', '6d4732', '91633f', 'b58552', 'd3a86c')]

S = 512; atlas = np.zeros((S, S, 4), np.float32); CEL = {}; _c = [0, 0, 0]
def plek(naam, w, h):
    if _c[0]+w+4 > S: _c[0] = 0; _c[1] += _c[2]+4; _c[2] = 0
    x, y = _c[0], _c[1]; assert y+h <= S, naam; _c[0] += w+4; _c[2] = max(_c[2], h); CEL[naam] = (x, y, w, h); return atlas[y:y+h, x:x+w]
def zet(naam, img):                        # img: rij 0 = boven
    t = plek(naam, img.shape[1], img.shape[0]); t[:] = img[::-1]
def ruis(r, w, h, f):
    g = r.random((h//f+3, w//f+3)); y, x = np.mgrid[0:h, 0:w]/f; i, j = y.astype(int), x.astype(int); a, b = y-i, x-j
    return (g[i, j]*(1-a)+g[i+1, j]*a)*(1-b)+(g[i, j+1]*(1-a)+g[i+1, j+1]*a)*b
def tint(pal, v): return np.array(pal)[np.clip((np.asarray(v)*len(pal)).astype(int), 0, len(pal)-1)]

def blad_pluk(naam, pal, w, h, n, seed, lang=5., dik=2.5, vorm=1.):
    r = np.random.default_rng(seed); im = np.zeros((h, w, 4), np.float32); yy, xx = np.mgrid[0:h, 0:w]; L = []
    for _ in range(n):
        a = r.uniform(0, 6.28); q = math.sqrt(r.random()); lob = .8+.2*math.sin(a*5+seed); x, y = w/2+math.cos(a)*q*w*.43*lob, h/2+math.sin(a)*q*h*.42*lob*vorm
        diep = r.random(); L.append((diep, x, y, a))
    for diep, x, y, a in sorted(L):
        v = .16+.34*(1-y/h)+.17*(1-x/w)+.34*diep*(.55+.45*(1-y/h))+r.uniform(-.05, .05); hoek = r.uniform(-.7, .7)+(.5 if x > w/2 else math.pi-.5); c, s = math.cos(hoek), math.sin(hoek); l = lang*r.uniform(.75, 1.25)
        dx, dy = xx-x, yy-y; p, q = dx*c+dy*s, -dx*s+dy*c; m = (p/l)**2+(q/(dik*(1-.35*np.clip(p/l, -1, 1))))**2 < 1; rand = m & (q > dik*.35)
        im[m] = (*tint(pal, v), 1); im[rand] = (*tint(pal, v-.15), 1); im[m & (np.abs(q) < .5) & (p > 0)] = (*tint(pal, v+.1), 1)
    zet(naam, im)
def dennentak(naam, seed):
    r = np.random.default_rng(seed); w, h = 96, 60; im = np.zeros((h, w, 4), np.float32)
    for rij in range(5):
        for x in range(4, w-4):
            u = (x-w/2)/(w/2); top = 6+rij*9+u*u*13; l = 13*(1-abs(u)**2.2)*(.7+.5*r.random())+3
            if abs(u) > .97-rij*.04: continue
            for k in range(int(l)):
                y = int(top+k)
                if 0 <= y < h: im[y, x] = (*tint(TEAL, .72-.5*k/l-.18*rij/5*.3-.12*max(0, u)+r.uniform(-.06, .06)), 1)
    zet(naam, im)
def sprieten(naam, w, h, n, seed, pal=GROEN, breed=1.6, bocht=.3, top=.95):
    r = np.random.default_rng(seed); im = np.zeros((h, w, 4), np.float32)
    for i in range(n):
        x0 = w*(.22+.56*i/max(1, n-1))+r.uniform(-1.5, 1.5); l = h*r.uniform(.55, .97); b = (x0/w-.5)*w*r.uniform(.4, 1)*bocht*3+r.uniform(-2, 2); t = r.uniform(-.08, .1)
        for k in np.linspace(0, 1, h*2):
            x, y = x0+b*k*k, h-1-l*k; d = breed*(1-k*.8)
            for xx in range(int(round(x-d/2)), int(round(x+d/2))+1):
                if 0 <= xx < w and 0 <= y < h: im[int(y), xx] = (*tint(pal, .2+(top-.25)*k+t+(.08 if xx < x else -.04)), 1)
    zet(naam, im)
def varen(naam, seed):
    r = np.random.default_rng(seed); w, h = 80, 56; im = np.zeros((h, w, 4), np.float32)
    for t in range(9):
        a = -2.75+2.36*t/8; l = r.uniform(34, 42)
        for k in np.linspace(0, 1, 60):
            x, y = w/2+math.cos(a)*l*k, h-3+math.sin(a)*l*k*1.15+k*k*16; bl = 7*math.sin(min(1, k*1.15)*math.pi)**.7*(1-.5*k)+1
            for s in (-1, 1):
                for q in np.linspace(0, bl, 10):
                    if int(k*60) % 3 == 0 or q < 1.3:
                        xx, yy = int(x-math.sin(a)*s*q+math.cos(a)*q*.5), int(y+math.cos(a)*s*q+math.sin(a)*q*.5)
                        if 0 <= xx < w and 0 <= yy < h: im[yy, xx] = (*tint(GROEN, .28+.5*k+(.1 if s < 0 else 0)+(-.12 if q < 1 else 0)), 1)
    zet(naam, im)
def bloem(naam, kl, hart, seed, aar=False):
    r = np.random.default_rng(seed); w, h = 24, 32; im = np.zeros((h, w, 4), np.float32)
    for i in range(3 if aar else 4):
        x = int(w*(.25+.5*i/(2 if aar else 3))+r.uniform(-1, 1)); y = int(r.uniform(5, 13))
        for yy in range(y, h): im[yy, x] = (*tint(GROEN, .35+.2*(yy % 2)), 1)
        im[h-8:h-5, max(0, x-2):x+3] = (*GROEN[3], 1)
        if aar:
            for k in range(13):
                b = 2 if k > 2 else 1
                for dx in range(-b, b+1):
                    if (k+dx) % 3 and 0 <= x+dx < w: im[min(h-1, y+k), x+dx] = (*(np.array(kl)*(1.1-.035*k-.06*dx)).clip(0, 1), 1)
        else:
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    if abs(dx)+abs(dy) in (1, 2) or (abs(dx)+abs(dy) == 3 and r.random() < .2):
                        if 0 <= x+dx < w: im[y+dy, x+dx] = (*(np.array(kl)*(1-.1*dy-.05*dx)).clip(0, 1), 1)
            im[y, x] = (*hart, 1)
    zet(naam, im)
def vlak(naam, pal, seed, soort, w=64, h=64):
    r = np.random.default_rng(seed); y, x = np.mgrid[0:h, 0:w]; n = ruis(r, w, h, 8)*.6+ruis(r, w, h, 3)*.4
    if soort == 'schors': g = np.abs(((x+4*np.sin(y/11+seed)+3*n*4) % 9)/9-.5)*2; v = .2+.55*g*(.6+.6*n)+.1*(ruis(r, w, h, 2)-.5)
    elif soort == 'berk': v = .62+.3*n; s = (ruis(r, w, h, 7) > .66) & ((y+(ruis(r, w, h, 12)*6).astype(int)) % 6 < 2); v = np.where(s, .12, v)
    elif soort == 'steen': v = .28+.5*n+.14*(ruis(r, w, h, 2)-.5); k = np.abs(ruis(r, w, h, 14)-.5) < .025; v = np.where(k, .1, v)
    elif soort == 'hout': v = .42+.25*np.sin((y+3*n)/1.7)*.5+.3*(n-.4); v = np.where(y % 16 < 1, .05, v)
    elif soort == 'mos': v = .3+.6*n
    elif soort == 'ringen': d = np.hypot(x-w/2, y-h/2)+2*n; v = np.where(d > w*.46, .15, .5+.25*np.sin(d*1.5)+.15*(n-.5))
    im = np.ones((h, w, 4), np.float32); im[..., :3] = tint(pal, np.clip(v, 0, .999)); zet(naam, im)
def hoed(naam, pal, stip):
    r = np.random.default_rng(3); im = np.ones((32, 32, 4), np.float32); y, x = np.mgrid[0:32, 0:32]; im[..., :3] = tint(pal, np.clip(.95-y/36+.12*(ruis(r, 32, 32, 4)-.5), 0, .99))
    for a, b, q in ((8, 9, 2.6), (21, 7, 2), (15, 17, 2.8), (27, 18, 2), (4, 21, 1.8), (22, 26, 2)): im[(x-a)**2+(y-b)**2 < q*q] = (*stip, 1)
    zet(naam, im)

def maak_atlas(pad):
    blad_pluk('blad1', GROEN, 104, 84, 210, 1); blad_pluk('blad2', TEAL, 104, 84, 200, 2); blad_pluk('blad3', GOUD, 96, 76, 180, 3, 4.5, 2.2); dennentak('den', 4)
    blad_pluk('struik', GROEN, 80, 60, 130, 7, 4.5, 2.4); varen('varen', 1); blad_pluk('mosbol', GROEN, 48, 40, 90, 9, 3, 1.8)
    sprieten('gras1', 44, 30, 11, 1); sprieten('gras2', 44, 24, 9, 2, GROEN, 1.5, .4, .85); sprieten('gras3', 36, 34, 8, 3, TEAL, 1.4, .25, .95); sprieten('riet', 34, 62, 9, 5, GROEN, 1.8, .1, .8)
    bloem('blP', H('b98af0'), H('ffe27a'), 1, True); bloem('blW', H('f6f1e4'), H('ffc84a'), 2); bloem('blG', H('ffd451'), H('e8862f'), 3); bloem('blR', H('f0708a'), H('fff0b0'), 4); bloem('blB', H('6fc4f2'), H('fff0b0'), 6)
    vlak('schors', SCHORS, 1, 'schors'); vlak('berk', BERK, 2, 'berk'); vlak('steen', STEEN, 3, 'steen'); vlak('hout', HOUT, 4, 'hout'); vlak('mos', GROEN[1:6], 5, 'mos'); vlak('ringen', HOUT[1:], 6, 'ringen', 32, 32)
    hoed('hoedO', [H(x) for x in ('7a2c20', 'a8412a', 'd4632e', 'f0913f', 'ffc26b')], H('fff0cf')); hoed('hoedT', [H(x) for x in ('155a63', '1f8b8a', '3fc4ac', '8af0c8', 'd8ffe6')], H('f4fff4'))
    wit = np.ones((8, 8, 4), np.float32); zet('wit', wit); lel = np.zeros((32, 32, 4), np.float32); y, x = np.mgrid[0:32, 0:32]; d = np.hypot(x-15.5, y-15.5); m = (d < 15) & ~((np.abs(x-15.5) < (y-15.5)*.35)); lel[m] = np.concatenate([tint(TEAL, np.clip(.75-d/40-.1*((np.arctan2(y-15.5, x-15.5)*4 % 3.14) < .5), 0, .99))[m], np.ones((m.sum(), 1))], 1); zet('lelie', lel)
    a = atlas; leeg = a[..., 3] < .5
    kleur = a[..., :3].copy(); w = (~leeg).astype(np.float32)               # randkleur uitvloeien tegen halo's
    for _ in range(6):
        ks, ws = kleur*w[..., None], w.copy()
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): ks = ks+np.roll(kleur*w[..., None], (dy, dx), (0, 1)); ws = ws+np.roll(w, (dy, dx), (0, 1))
        nw = (w == 0) & (ws > 0); kleur[nw] = (ks/np.maximum(ws, 1)[..., None])[nw]; w[nw] = 1
    a[..., :3] = np.where(w[..., None] > 0, kleur, GROEN[1])
    im = bpy.data.images.new('atlas', S, S, alpha=True); im.pixels.foreach_set(a.ravel()); im.filepath_raw = pad; im.file_format = 'PNG'; im.save(); im.alpha_mode = 'CHANNEL_PACKED'; return im

# ---------- modelbouwer: hoekpunt = positie, uv, kleur (rgb = tint, a = hoe hard het meewaait), normaal ----------
class Bouw:
    def __init__(s): s.v, s.uv, s.k, s.n, s.f = [], [], [], [], []
    def vlak(s, ps, uvs, ks, ns):
        i = len(s.v); s.v += [tuple(p) for p in ps]; s.uv += uvs; s.k += ks; s.n += [tuple(n) for n in ns]; s.f.append(tuple(range(i, i+len(ps))))
    def uvq(s, cel, a=0, b=0, c=1, d=1):
        x, y, w, h = CEL[cel]; e = .5; f = lambda u, v: ((x+e+u*(w-2*e))/S, (y+e+v*(h-2*e))/S); return [f(a, b), f(c, b), f(c, d), f(a, d)]
    def kaart(s, c, w, h, cel, kl=(1, 1, 1), waai=(0, 0), norm=(0, -1, 0), rol=0, normaal=None, spiegel=False, voet=False):
        n = Vector(norm).normalized(); r = Vector((0, 0, 1)).cross(n); r = Vector((1, 0, 0)) if r.length < .01 else r.normalized(); u = n.cross(r); R = Matrix.Rotation(rol, 3, n); r, u = R@r, R@u; c = Vector(c)
        if voet: c = c+u*(h/2)
        ps = [c-r*w/2-u*h/2, c+r*w/2-u*h/2, c+r*w/2+u*h/2, c-r*w/2+u*h/2]; q = s.uvq(cel); q = [q[1], q[0], q[3], q[2]] if spiegel else q
        kb, kt = (*[k*.78 for k in kl], waai[0]), (*kl, waai[1]); s.vlak(ps, q, [kb, kb, kt, kt], [normaal(p) if normaal else n for p in ps])
    def buis(s, pts, rs, cel, zijden=7, kl=(1, 1, 1), waai=lambda t: 0, bobbel=0, r=None, dicht=None, schaal=1.3):
        pts = [Vector(p) for p in pts]; ringen = []; L = 0
        for i, p in enumerate(pts):
            d = (pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]).normalized(); a = d.cross(Vector((0, 1, .01))).normalized(); b = d.cross(a); g = []
            for j in range(zijden):
                h = j/zijden*2*math.pi; R = rs[i]*(1+(bobbel*(r.random()-.5) if r is not None else 0)); n = a*math.cos(h)+b*math.sin(h); g.append((p+n*R, n))
            ringen.append(g)
        for i in range(len(pts)-1):
            l = (pts[i+1]-pts[i]).length/schaal; v0 = L % 1; v1 = min(1, v0+l); L += l
            if v1-v0 < .15: v0, v1 = 0, max(.2, l % 1)
            for j in range(zijden):
                k = (j+1) % zijden; q = s.uvq(cel, (j % 3)/3, v0, (j % 3+1)/3, v1); P = [ringen[i][j], ringen[i][k], ringen[i+1][k], ringen[i+1][j]]; t0, t1 = i/(len(pts)-1), (i+1)/(len(pts)-1)
                f = lambda t: [min(1, .55+.6*t)*c for c in kl]; s.vlak([p for p, _ in P], q, [(*f(t0), waai(t0))]*2+[(*f(t1), waai(t1))]*2, [n for _, n in P])
        if dicht:
            g = ringen[-1]; m = pts[-1]; d = (pts[-1]-pts[-2]).normalized(); x, y, w, h = CEL[dicht]; hoek = lambda j: ((x+w/2+math.cos(j/zijden*2*math.pi)*w*.46)/S, (y+h/2+math.sin(j/zijden*2*math.pi)*h*.46)/S)
            for j in range(zijden): k = (j+1) % zijden; s.vlak([m, g[j][0], g[k][0]], [((x+w/2)/S, (y+h/2)/S), hoek(j), hoek(k)], [(*kl, 0)]*3, [d]*3)
    def rots(s, c, maat, seed, cel='steen', mos=True, nz=9, nh=6, kl=(1, 1, 1)):
        r = np.random.default_rng(seed); G = r.random((nh+1, nz)); P = []
        for i in range(nh+1):
            t = i/nh*math.pi*.5*1.25; rij = []
            for j in range(nz):
                h = j/nz*2*math.pi+(i % 2)*.2; q = .82+.36*G[i, j]; rij.append(Vector((c[0]+math.cos(h)*math.cos(math.pi/2-t)*maat[0]*q if i else c[0], c[1]+math.sin(h)*math.sin(t)*maat[1]*q if i else c[1], c[2]+math.cos(t)*maat[2]*(.9+.2*G[i, j]))))
            P.append(rij)
        for i in range(nh):
            for j in range(nz):
                k = (j+1) % nz; ps = [P[i+1][j], P[i+1][k], P[i][k], P[i][j]]; ps = ps[:3] if i == 0 else ps; n = (ps[1]-ps[0]).cross(ps[2]-ps[0]); n = n.normalized() if n.length > 1e-6 else Vector((0, 0, 1))
                boven = mos and n.z > .55+.25*(G[i, j]-.5); cc = 'mos' if boven else cel; a, b = (j*.31) % .6, (i*.27) % .6; li = (.75+.35*max(0, n.z))*(.9+.2*G[i, j]); li *= .7+.3*(1-i/nh); s.vlak(ps, s.uvq(cc, a, b, a+.4, b+.4)[:len(ps)], [(*[li*q for q in kl], 0)]*len(ps), [n]*len(ps))
    def doos(s, c, m, cel, kl=(1, 1, 1), rot=None, uv=1.):
        R = rot or Matrix.Identity(3); c = Vector(c); m = Vector(m)/2
        for ax in range(3):
            for sg in (-1, 1):
                n = [0, 0, 0]; n[ax] = sg; n = Vector(n); a = Vector((0, 0, 1)) if ax < 2 else Vector((0, 1, 0)); r = a.cross(n); ps = [c+R@Vector([(n+r*x+a*y)[i]*m[i] for i in range(3)]) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                w, h = abs(r.dot(m))*2, abs(a.dot(m))*2; li = 1 if ax == 2 and sg > 0 else .8; s.vlak(ps, s.uvq(cel, 0, 0, min(1, w*uv), min(1, h*uv)), [(*[li*q for q in kl], 0)]*4, [R@n]*4)
    def mesh(s, naam, mat):
        me = bpy.data.meshes.new(naam); me.from_pydata(s.v, [], s.f); me.materials.append(mat); lus = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lus)
        u = me.uv_layers.new(name='UV'); u.data.foreach_set('uv', np.array(s.uv, np.float32)[lus].ravel()); a = me.color_attributes.new('Kleur', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', np.array(s.k, np.float32)[lus].ravel()); me.color_attributes.active_color = a
        me.normals_split_custom_set_from_vertices([Vector(n).normalized() for n in s.n]); return me

def kroon(b, r, midden, R, n, cel, maat, waai=.6, licht=1., pit=True):
    """bol van bladkaarten, met bolnormalen zodat het zacht en rond belicht wordt"""
    m = Vector(midden); N = lambda p: ((p-m)/max(R)+Vector((0, -.15, .25)))
    P = []
    for i in range(n):
        z = 1-2*(i+.5)/n; h = i*2.39996; q = math.sqrt(1-z*z); d = Vector((math.cos(h)*q, math.sin(h)*q, z))
        if d.y > .55: continue                                               # achterkant ziet niemand
        P.append((d.y*-1+d.z*.3, d))
    for _, d in sorted(P, key=lambda x: x[0]):
        s = r.uniform(.8, 1.2); p = m+Vector((d.x*R[0], d.y*R[1], d.z*R[2]))*r.uniform(.72, 1.02); li = licht*(.6+.34*(d.z*.5+.5)+.16*max(0, -d.x))*r.uniform(.92, 1.06); no = Vector((d.x*.5, -1+d.y*.2, .55+d.z*.4))
        b.kaart(p, maat[0]*s, maat[1]*s, cel, (li, li, li*.98), (waai*.7, waai), no, r.uniform(-.5, .5), N, r.random() < .5)

def eik(seed, cel='blad1', hoog=5.4, dik=.34, breed=2.3):
    r = np.random.default_rng(seed); b = Bouw(); lx, ly = r.uniform(-.5, .5), r.uniform(-.3, .3); pts = [(lx*t*t+.12*math.sin(t*7+seed), ly*t*t, hoog*.72*t-.25) for t in np.linspace(0, 1, 7)]
    b.buis(pts, [dik*(1.75 if i == 0 else 1.15-.75*i/6) for i in range(7)], 'schors', 8, bobbel=.18, r=r)
    for i in range(5): h = i/5*6.28+r.uniform(-.3, .3); l = dik*r.uniform(2.6, 3.8); b.buis([(math.cos(h)*dik*.7, math.sin(h)*dik*.7, .42), (math.cos(h)*l*.6, math.sin(h)*l*.6, .13), (math.cos(h)*l, math.sin(h)*l, -.12)], [dik*.5, dik*.33, dik*.1], 'schors', 5)
    top = Vector(pts[-1]); tak = []
    for i in range(4): h = i/4*6.28+r.uniform(-.4, .4); e = Vector((lx*.6+math.cos(h)*breed*.62, math.sin(h)*breed*.42, hoog*r.uniform(.66, .84))); b.buis([Vector(pts[4]), Vector(pts[4]).lerp(e, .55)+Vector((0, 0, .1)), e], [dik*.45, dik*.3, dik*.12], 'schors', 5, waai=lambda t: .3*t); tak.append(e)
    for e in tak: kroon(b, r, e, (breed*.6, breed*.52, breed*.44), 15, cel, (1.75, 1.4), licht=.92)
    kroon(b, r, top+Vector((0, -.15, .55)), (breed*.78, breed*.66, breed*.58), 22, cel, (1.95, 1.55), licht=1.05); return b
def den(seed, hoog=6.8):
    r = np.random.default_rng(seed); b = Bouw(); b.buis([(0, 0, -.2), (.03, 0, hoog*.45), (0, 0, hoog*.95)], [.3, .19, .04], 'schors', 7, bobbel=.1, r=r); n = 8
    for i in range(n):
        t = i/(n-1); z = 1.15+(hoog-1.3)*t; R = 1.75*(1-t)**.8+.28
        for j in range(7 if i < 5 else 5):
            h = j/7*6.28+i*.7 if i < 5 else j/5*6.28+i; d = Vector((math.cos(h), math.sin(h), 0))
            if d.y > .75: continue
            li = (.68+.36*t+.12*max(0, -d.x))*r.uniform(.93, 1.06); b.kaart(Vector((0, 0, z))+d*R*.52, R*1.25+.35, R*.8+.42, 'den', (li,)*3, (.35, .2), Vector((d.x*.75, min(d.y, .1)-.35, .75)), r.uniform(-.12, .12), lambda p, z=z: Vector((p.x, p.y, .5)))
    b.kaart((0, -.05, hoog*.97), .62, .85, 'den', (1.08,)*3, (.4, .5), (0, -1, .2)); return b
def berk(seed, hoog=5.8):
    r = np.random.default_rng(seed); b = Bouw(); l = r.uniform(-.7, .7); pts = [(l*t*t+.08*math.sin(t*6+seed), 0, hoog*.86*t-.2) for t in np.linspace(0, 1, 6)]; b.buis(pts, [.19, .15, .135, .115, .08, .04], 'berk', 7, bobbel=.06, r=r)
    for i in range(6):
        t = .42+.1*i; h = i*2.4; p = Vector((l*t*t, 0, hoog*.86*t)); e = p+Vector((math.cos(h)*1.05*(1.2-t), math.sin(h)*.7*(1.2-t), .55)); b.buis([p, e], [.05, .02], 'berk', 4); kroon(b, r, e, (.78, .65, .62), 8, 'blad3', (1.15, .92), .9)
    kroon(b, r, Vector(pts[-1])+Vector((0, 0, .1)), (.85, .7, .85), 11, 'blad3', (1.2, .95), .9); return b
def struik(seed, cel='struik', R=.72, n=13):
    r = np.random.default_rng(seed); b = Bouw(); kroon(b, r, (0, 0, R*.5), (R, R*.75, R*.62), n, cel, (1.02, .78), .3); return b
def plant(cel, w, h, n=2, waai=.5):
    b = Bouw()
    for i in range(n): h_ = -.35+.9*i-(.1 if n == 1 else 0); b.kaart((0, .04*i, -.03), w, h, cel, (1, 1, 1), (0, waai), (math.sin(h_)*.8, -1, .12), 0, lambda p: Vector((0, -.3, 1)), i % 2 == 1, True)
    return b
def paddenstoel(seed, groot, cel, n):
    r = np.random.default_rng(seed); b = Bouw()
    for i in range(n):
        s = groot*(1 if i == 0 else r.uniform(.35, .7)); h = i*2.3+seed; x, y = (0, 0) if i == 0 else (math.cos(h)*groot*.85, math.sin(h)*groot*.6); k = r.uniform(-.12, .12); hh = s*r.uniform(1., 1.35); b.buis([(x, y, -.1), (x+k*s, y, hh*.55), (x+k*2*s, y, hh)], [s*.2, s*.14, s*.13], 'berk', 6, (1.05, 1, .92))
        c = Vector((x+k*2*s, y, hh-.02)); prof = [(0, .52), (.32, .47), (.62, .3), (.8, .04), (.78, -.06), (.2, .02)]; Z = 10
        for a in range(5):
            for j in range(Z):
                g0, g1 = j/Z*2*math.pi, (j+1)/Z*2*math.pi; P = lambda q, g: c+Vector((math.cos(g)*q[0]*s, math.sin(g)*q[0]*s, q[1]*s)); ps = [P(prof[a+1], g0), P(prof[a+1], g1), P(prof[a], g1), P(prof[a], g0)]; u = [((math.cos(g)*q[0]/.8*.48+.5), (math.sin(g)*q[0]/.8*.48+.5)) for q, g in ((prof[a+1], g0), (prof[a+1], g1), (prof[a], g1), (prof[a], g0))]
                x0, y0, w, hh_ = CEL[cel if a < 4 else 'berk']; li = [1.08, 1, .9, .6, .55, .5]; n_ = lambda q, g: Vector((math.cos(g)*q[0], math.sin(g)*q[0], .5 if a < 3 else -.3)); s_ = 0 if a else 1
                t = ps[s_*0:4]; b.vlak(ps[:3] if a == 0 else ps, [((x0+1+p*(w-2))/S, (y0+1+q*(hh_-2))/S) for p, q in (u[:3] if a == 0 else u)], [(li[a+1],)*3+(0,)]*2+[(li[a],)*3+(0,)]*(1 if a == 0 else 2), [n_(prof[a+1], g0), n_(prof[a+1], g1), n_(prof[a], g1)]+([] if a == 0 else [n_(prof[a], g0)]))
    return b
def stam(l=3.2, d=.36, hol=False):
    r = np.random.default_rng(5); b = Bouw(); pts = [(x, .06*math.sin(x*2), d*.75) for x in np.linspace(-l/2, l/2, 6)]; b.buis(pts, [d*1.05, d, d*.97, d, d*.93, d*.9], 'schors', 10, (.95, .95, .95), bobbel=.12, r=r, dicht='ringen'); b.buis(pts[:2][::-1], [d, d*1.05], 'schors', 10, dicht='ringen')
    for x in (-.9, .1, .8): b.kaart((x, -.1, d*1.72), .85, .5, 'mosbol', (1, 1, 1), (0, .05), (0, -.7, 1))
    b.kaart((l*.32, -d*.9, -.02), .7, .45, 'varen', (1, 1, 1), (0, .3), (0, -1, .2), voet=True); return b
def stronk():
    r = np.random.default_rng(8); b = Bouw(); b.buis([(0, 0, -.15), (0, 0, .3), (.03, 0, .62)], [.62, .44, .42], 'schors', 10, bobbel=.12, r=r, dicht='ringen')
    for i in range(5): h = i*1.26+.3; b.buis([(math.cos(h)*.35, math.sin(h)*.35, .25), (math.cos(h)*.95, math.sin(h)*.95, -.1)], [.2, .05], 'schors', 5)
    b.kaart((-.3, -.3, .3), .6, .42, 'mosbol', (1, 1, 1), (0, .05), (0, -1, .4)); return b
def pilaar(hoog, seed, kapot=False):
    r = np.random.default_rng(seed); b = Bouw(); z = -.2; b.doos((0, 0, .12), (1.05, 1.05, .5), 'steen', (.95,)*3, uv=.8); z = .36
    while z < hoog: h = r.uniform(.42, .6); R = Matrix.Rotation(r.uniform(-.09, .09), 3, 'Z')@Matrix.Rotation(r.uniform(-.025, .025), 3, 'X'); b.doos((r.uniform(-.03, .03), 0, z+h/2), (.72, .72, h-.025), 'steen', (r.uniform(.9, 1.08),)*3, R); z += h
    if not kapot: b.doos((0, 0, z+.12), (1, 1, .26), 'steen', (1.08,)*3); z += .25
    b.kaart((0, -.38, z-.08), 1.05, .62, 'mosbol', (1, 1, 1), (.1, 0), (0, -1, .5)); b.kaart((-.25, -.4, .75), .6, .95, 'struik', (.85,)*3, (.05, .05), (0, -1, .05)); return b
def boog():
    b = Bouw()
    for sg in (-1, 1):
        for i in range(5): b.doos((sg*1.55, 0, .2+i*.55), (.78, .78, .53), 'steen', (.92+.05*(i % 2),)*3, Matrix.Rotation(.04*sg*(i % 3-1), 3, 'Z'))
    for i in range(7): h = math.pi*(i+.5)/7; b.doos((math.cos(h)*1.6, 0, 2.75+math.sin(h)*1.25), (.74, .8, .62), 'steen', (1+.05*(i % 2),)*3, Matrix.Rotation(-(h-math.pi/2), 3, 'Y'))
    for x, z, w in ((-1.5, 3.5, 1.3), (-.3, 4.25, 1.5), (1.2, 3.85, 1.1), (1.6, 1.2, .8)): b.kaart((x, -.45, z), w, w*.62, 'struik', (1,)*3, (.1, .25), (0, -1, .35))
    return b
def runesteen(): b = Bouw(); b.doos((0, 0, .42), (.62, .3, 1.1), 'steen', (1, 1, 1), Matrix.Rotation(.05, 3, 'Y')); b.kaart((-.1, -.16, 1.), .6, .34, 'mosbol', (1, 1, 1), (0, 0), (0, -1, .7)); b.rots((.3, -.1, -.05), (.3, .25, .2), 3); return b
def brug(l=5.2, w=2.1):
    r = np.random.default_rng(3); b = Bouw(); n = int(l/.34); boog_ = lambda y: .3*(1-(2*y/l)**2)
    for i in range(n): y = -l/2+(i+.5)*l/n; b.doos((r.uniform(-.05, .05), y, .1+boog_(y)), (w*r.uniform(.95, 1.06), l/n-.035, .11), 'hout', (r.uniform(.88, 1.12),)*3, Matrix.Rotation(r.uniform(-.03, .03), 3, 'Z')@Matrix.Rotation(r.uniform(-.02, .02), 3, 'Y'))
    for sg in (-1, 1):
        ys = np.linspace(-l/2+.15, l/2-.15, 5)
        for y in ys: b.buis([(sg*w*.52, y, -.45), (sg*w*.52, y, .82+boog_(y))], [.085, .075], 'schors', 6, dicht='ringen')
        b.buis([(sg*w*.52, y, .7+boog_(y)-.05*math.sin(i*1.5)) for i, y in enumerate(np.linspace(-l/2+.15, l/2-.15, 9))], [.05]*9, 'schors', 5)
    b.kaart((-w*.53, -l*.4, .5), .5, .75, 'mosbol', (1, 1, 1), (0, .1)); return b
def kist(deel):
    b = Bouw()
    if deel == 0:
        b.doos((0, 0, .26), (.95, .6, .52), 'hout', (1, 1, 1))
        for x in (-.4, 0, .4): b.doos((x, 0, .26), (.09, .64, .55), 'wit', (.95, .68, .25))
    else:                                                                     # scharnier op y = achterkant
        for i in range(4): h = math.pi*(i+.5)/4; b.doos((0, -.3+math.cos(h)*.26, math.sin(h)*.2), (.95, .27, .09), 'hout', (1.08,)*3, Matrix.Rotation(h-math.pi/2, 3, 'X'))
        for x in (-.4, .4): b.doos((x, -.3, .1), (.09, .66, .26), 'wit', (.95, .68, .25))
        b.doos((0, -.63, .0), (.17, .07, .22), 'wit', (1, .85, .4))
    return b
def fluisterboom():
    r = np.random.default_rng(12); b = Bouw(); pts = [(.0, 0, -.4), (.08, 0, .9), (-.12, 0, 2.2), (.1, 0, 3.7), (.35, .1, 5.2), (.1, .2, 6.8)]; b.buis(pts, [2.35, 1.62, 1.38, 1.3, 1.35, .8], 'schors', 16, bobbel=.12, r=r, schaal=1.6)
    for i in range(11):
        h = i/11*6.28+r.uniform(-.15, .15); l = r.uniform(3., 4.7)*(1 if math.sin(h) < .3 else .7); w = r.uniform(-.5, .5); P = lambda t, a=0: Vector((math.cos(h+w*t)*(1.2+(l-1.2)*t), math.sin(h+w*t)*(1.2+(l-1.2)*t), a))
        b.buis([P(0, 1.25), P(.25, .62), P(.55, .3), P(.8, .16), P(1, -.12)], [.62, .46, .32, .2, .06], 'schors', 7, bobbel=.12, r=r)
    ein = []
    for i in range(8): h = i/8*6.28+.2; e = Vector((math.cos(h)*4.4, math.sin(h)*2.9, 7.2+r.uniform(-.6, 1.1))); b.buis([(.1, 0, 4.7), Vector((.1, 0, 5.2)).lerp(e, .5)+Vector((0, 0, .5)), e], [.75, .45, .14], 'schors', 7); ein.append(e)
    # holte: donkere nis met gezichtachtige bast
    for a, (w, h, k) in enumerate(((1.5, 2.0, .035), (1.2, 1.7, .012))):
        c = Vector((-.05, -1.62-.03*a, 1.45)); n = 12; x0, y0, _, _ = CEL['wit']; u = ((x0+4)/S, (y0+4)/S)
        for j in range(n): g0, g1 = j/n*2*math.pi, (j+1)/n*2*math.pi; q = lambda g: c+Vector((math.cos(g)*w/2, -.08*math.sin(g)*0, math.sin(g)*h/2*(1.15 if math.sin(g) > 0 else 1))); b.vlak([c, q(g0), q(g1)], [u]*3, [(k*1.1, k*.8, k*.9, 0)]*3, [Vector((0, -1, 0))]*3)
    b.buis([(-.95, -1.5, .9), (-.98, -1.62, 2.), (-.3, -1.6, 2.72), (.55, -1.55, 2.6), (.85, -1.6, 1.8), (.82, -1.52, .8)], [.26, .2, .18, .18, .2, .26], 'schors', 6)
    for e in ein: kroon(b, r, e, (2.35, 1.9, 1.5), 22, 'blad1' if r.random() < .6 else 'blad3', (2.3, 1.85), .5)
    kroon(b, r, (0, -.3, 9.4), (3.4, 2.6, 2.), 34, 'blad1', (2.6, 2.1), .5, 1.1)
    for x, y, z, w in ((-1.2, -1.35, .55, 1.2), (1.35, -1.2, .8, 1.1), (.4, -1.62, 3.6, 1.4), (-1., -1.2, 3.2, 1.1)): b.kaart((x, y, z), w, w*.7, 'mosbol', (1, 1, 1), (0, .05), (0, -1, .5))
    return b
def wortelpoort(open_):
    r = np.random.default_rng(4); b = Bouw()
    if not open_:
        for i in range(9): x = -1.25+i*.31; b.buis([(x, 0, -.2), (x+r.uniform(-.25, .25), -.15, 1.2), (x+r.uniform(-.4, .4), .05, 2.7)], [.17, .13, .09], 'schors', 6, (.8, .75, .8))
        for z in (.7, 1.5, 2.2): b.buis([(-1.5, -.12, z+.2), (0, -.3, z-.1), (1.5, -.1, z+.25)], [.12, .1, .11], 'schors', 6, (.85, .8, .8))
        return b
    for sg in (-1, 1): b.buis([(sg*2.1, 0, -.3), (sg*1.75, -.1, 1.2), (sg*1.6, 0, 2.4), (sg*.9, 0, 3.3), (0, 0, 3.6)], [.62, .42, .38, .35, .3], 'schors', 9, bobbel=.15, r=r)
    b.rots((-2.5, .4, 0), (1.3, 1, 2.2), 21); b.rots((2.5, .4, 0), (1.2, 1, 2.5), 22); b.rots((0, 1.4, 2.6), (2.6, 1.2, 1.7), 23)
    for x, z in ((-1.7, 2.9), (0, 3.95), (1.5, 3.1)): b.kaart((x, -.4, z), 1.5, .95, 'struik', (1,)*3, (.1, .25), (0, -1, .4))
    return b

def bibliotheek():
    r = lambda s, m, k: (lambda b: (b.rots((0, 0, -.1), m, s), b)[1])(Bouw())
    return dict(eik1=eik(1), eik2=eik(2, 'blad2', 6.1, .38, 2.5), eik3=eik(5, 'blad1', 4.5, .28, 1.9), den1=den(1), den2=den(2, 5.3), berk1=berk(1), berk2=berk(4, 5.0), struik1=struik(1), struik2=struik(2, 'blad2', .85, 12), struik3=struik(3, 'blad3', .6, 10),
        varen=plant('varen', 1.35, .95, 2, .45), riet=plant('riet', .62, 1.15, 2, .5), blP=plant('blP', .46, .62, 1), blW=plant('blW', .44, .58, 1), blG=plant('blG', .42, .55, 1), blR=plant('blR', .44, .58, 1), blB=plant('blB', .42, .55, 1),
        pad1=paddenstoel(1, .32, 'hoedO', 4), pad2=paddenstoel(2, .24, 'hoedO', 3), glim1=paddenstoel(3, .75, 'hoedT', 3), glim2=paddenstoel(5, .45, 'hoedT', 4), steen1=r(1, (.62, .5, .5), 0), steen2=r(2, (1.05, .8, .85), 0), steen3=r(3, (.35, .3, .26), 0), steen4=r(7, (1.7, 1.2, 1.6), 0), stapsteen=r(9, (.72, .6, .24), 0),
        stam=stam(), stronk=stronk(), pilaar1=pilaar(2.6, 1), pilaar2=pilaar(1.3, 2, True), pilaar3=pilaar(1.9, 3, True), boog=boog(), runesteen=runesteen(), brug=brug(), kist=kist(0), deksel=kist(1), fluisterboom=fluisterboom(), poort=wortelpoort(True), wortels=wortelpoort(False),
        lelie=(lambda b: (b.kaart((0, 0, .02), .62, .62, 'lelie', (1, 1, 1), (0, 0), (0, -.01, 1)), b)[1])(Bouw()))
