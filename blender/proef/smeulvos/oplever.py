"""Oplevering van de proef.  blender -b -P oplever.py -- <opdracht> ...
film <map> <beweging|draai> [hoek]   rendert het gedetailleerde model als losse beelden (npz)
vel <pxmap>                          zet de pixelbeelden samen tot één vel met beschrijving in resultaat/
gifs <filmmap>                       maakt de bewegende vergelijkingen in resultaat/
blend                                schrijft smeulvos_proef.blend met alle zes bewegingen op de tijdlijn"""
import sys, os; sys.dont_write_bytecode = True; HIER = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HIER+'/../../..'); sys.path[:0] = [HIER, ROOT+'/blender/morfjes']
import bpy, math, json, time, glob, numpy as np
A = sys.argv[sys.argv.index('--')+1:]; UIT = HIER+'/resultaat'; os.makedirs(UIT, exist_ok=True); GRAS = np.array((.42, .58, .3)); LICHT = np.array((.93, .94, .96))
PLEK = dict(rust=(0, 0), loop=(8, 0), aanval=(16, 0), geraakt=(18, 0), slaap=(18, 11), winst=(20, 0)); KOL, RIJ = 25, 22
def film(uit, naam, hoek=320):
    import beeld, beweging as bw; D = beeld.laad(); os.makedirs(uit, exist_ok=True); n0 = 'rust' if naam == 'draai' else naam; F = bw.bak(D['rig'], n0); t0 = time.time(); P = []; N = 72 if naam == 'draai' else len(F)
    for k in range(N): y = 320+k*360/N if naam == 'draai' else float(hoek); beeld.zet(D, n0, F, int(k*len(F)*2/N) % len(F) if naam == 'draai' else k, y); m = 520 if naam == 'draai' else 380; P.append((beeld.plaat(D, f'{uit}/_{naam}.png', (m, m), 6.3, (0 if naam == 'draai' else .42, 0, 2.2), 10)*255+.5).astype(np.uint8))
    np.savez_compressed(f'{uit}/{naam}.npz', f=np.array(P)); os.remove(f'{uit}/_{naam}.png'); print('film', naam, len(P), round(time.time()-t0, 1), flush=True)
def vel(px):
    import beweging as bw; H, W = 152, 160; S = np.zeros((RIJ*H, KOL*W, 4), np.uint8); d = {}
    for naam, an in bw.ANIM.items():
        r0, k0 = PLEK[naam]; gezien = set()
        for p in glob.glob(f'{px}/{naam}*.npz'):
            q = np.load(p)
            for f, ri in zip(q['f'], q['r']):
                rij = int(ri) if an.get('acht') else {7: 0, 1: 1}[int(ri)]; gezien.add(rij)
                for k, b in enumerate(f): S[(r0+rij)*H:(r0+rij+1)*H, (k0+k)*W:(k0+k+1)*W] = b
        R = 8 if an.get('acht') else 2; assert gezien == set(range(R)), (naam, gezien); d[naam] = dict(fps=an['fps'], kolom=k0, n=an['n'], richtingen=R, rij=r0)
    d['loop'] |= dict(pas=round(bw.PASLENGTE*17/58, 4), steun=[0, 8]); oud = json.load(open(HIER+'/backup/smeulvos_vel.json')); json.dump(oud | dict(anim=d, breedte=round(W/58, 4), kolommen=KOL, rijen=RIJ), open(UIT+'/smeulvos_vel.json', 'w'), indent=1); o = bpy.data.images.new('v', KOL*W, RIJ*H, alpha=True); o.alpha_mode = 'STRAIGHT'; o.pixels.foreach_set((S[::-1]/255).ravel().astype(np.float32)); o.filepath_raw = UIT+'/smeulvos.png'; o.file_format = 'PNG'; o.save(); print('vel', S.shape, os.path.getsize(UIT+'/smeulvos.png'))
def gif(pad, maak, m, ms, n=250):
    """Schrijft een bewegend plaatje; maak(k) geeft beeld k. Alle beelden delen n kleuren (gewogen k-gemiddelden)."""
    import re, struct; code = []; tel = np.zeros(64**3)
    for k in range(m): c = (np.clip(maak(k), 0, 1)*63+.5).astype(np.int32); code.append(c[..., 0]*4096+c[..., 1]*64+c[..., 2]); tel += np.bincount(code[-1].ravel(), minlength=64**3)
    u = np.nonzero(tel)[0]; X = np.stack([u//4096, u//64 % 64, u % 64], 1)/63.; g = tel[u]**.6; C = X[np.argsort(-tel[u])[:n]].copy(); dicht = lambda: np.concatenate([((v[:, None]-C)**2).sum(-1).argmin(1) for v in np.array_split(X, len(X)//4000+1)])
    for _ in range(8 if len(u) > n else 0): lab = dicht(); q = np.bincount(lab, g, len(C)); C = np.where(q[:, None] > 0, np.stack([np.bincount(lab, g*X[:, i], len(C)) for i in range(3)], 1)/np.maximum(q, 1e-9)[:, None], C)
    lut = np.zeros(64**3, np.uint8); lut[u] = dicht(); inv = np.stack([lut[c] for c in code]); K = (C*255+.5).astype(int); bron = open(ROOT+'/blender/morfjes/vergelijking.py', encoding='utf-8').read(); f = re.search(r'^def gif.*?(?=^\S)', bron, re.S | re.M)[0].split('\n'); f[1] = '    u, inv = F; h, W = inv.shape[1:]'; w = dict(np=np, struct=struct); exec('\n'.join(f), w); w['gif'](pad, (K[:, 0]*65536+K[:, 1]*256+K[:, 2], inv), ms); print(os.path.basename(pad), os.path.getsize(pad)//1024, 'kB', inv.shape, len(u), 'kleuren', flush=True)
class Spel:
    """Leest een spelvel en geeft het beeld op een tijdstip."""
    def __init__(s, png, js): import werkplaats as w; s.a = w.laad(png).copy(); s.d = json.load(open(js)); s.H, s.W = s.a.shape[0]//s.d['rijen'], s.a.shape[1]//s.d['kolommen']
    def __call__(s, naam, t, ri, duur=2.5, rond=None):
        q = s.d['anim'][naam]; k = int(t*q['fps'])
        if naam in ('aanval', 'geraakt') and k >= q['n']: return s('rust', t-q['n']/q['fps'], ri)
        r = ri if q['richtingen'] == 8 else (0 if ri == 7 else 1); y, x = (q['rij']+r)*s.H, (q['kolom']+k % q['n'])*s.W; return s.a[y:y+s.H, x:x+s.W]
NAMEN = ('rust', 'loop', 'aanval', 'geraakt', 'winst', 'slaap'); GOED = dict(rust=2, loop=4, winst=4, slaap=2)
def op(b, kleur): return b[..., :3]*b[..., 3:]+kleur*(1-b[..., 3:])
def gifs(fm, welke):
    oud, nieuw = Spel(HIER+'/backup/smeulvos.png', HIER+'/backup/smeulvos_vel.json'), Spel(UIT+'/smeulvos.png', UIT+'/smeulvos_vel.json'); FI = {p: np.load(f'{fm}/{p}.npz')['f'] for p in NAMEN}; import beweging as bw; stap, T = .06, 4.98; n = int(round(T/stap)); t_ = lambda k: k*stap
    # lopen: zelfde tempo voor oud en nieuw, zoals in de game bij gelijke snelheid
    def spelbeeld(S, naam, t, ri): q = S.d['anim'][naam]; rond = 7 if naam == 'loop' else round(T*q['fps']/q['n']) if naam in GOED else 0; return S.a[(q['rij']+(ri if q['richtingen'] == 8 else (0 if ri == 7 else 1)))*S.H:, (q['kolom']+int(t/T*rond*q['n']+1e-6) % q['n'])*S.W:][:S.H, :S.W] if rond else S(naam, t % (T/2), ri)
    def filmbeeld(naam, t):
        F = FI[naam]
        if naam in GOED: return F[int(t/T*GOED[naam]*len(F)+1e-6) % len(F)]/255.
        an = bw.ANIM[naam]; u = t % (T/2); k = int(u*an['fps']*an['sub']); R = FI['rust']; return (F[k] if k < len(F) else R[int((u-len(F)/an['fps']/an['sub'])*24) % len(R)])/255.
    def cel(b, h, w, voet=20):                              # figuur met de grond op vaste hoogte in een vak
        C = np.zeros((h, w, 4)); H, W = b.shape[:2]; y0 = H-h; x0 = (W-w)//2; C[max(0, -y0):, max(0, -x0):max(0, -x0)+min(W, w)] = b[max(0, y0):, max(0, x0):max(0, x0)+min(W, w)]; return C
    rij = lambda S, L, t, h, w: np.concatenate([cel(spelbeeld(S, q, t, ri), h, w) for q, ri in L], 1); gr = lambda b, z: b.repeat(z, 0).repeat(z, 1)
    if welke == '1': gif(UIT+'/1_blendermodel.gif', lambda k: np.concatenate([np.concatenate([op(filmbeeld(q, t_(k)), LICHT) for q in r], 1) for r in (NAMEN[:3], NAMEN[3:])], 0), n, 60)
    if welke == '2': D = np.load(f'{fm}/draai.npz')['f']; gif(UIT+'/2_draaitafel.gif', lambda k: op(D[k]/255., LICHT), len(D), 70)
    if welke == '3':                                        # per drie bewegingen: boven oud, onder nieuw
        def b3(k): T = gr(np.concatenate([rij(S, [(q, 7) for q in NAMEN[i:i+3]], t_(k), 128, 152) for i in (0, 3) for S in (oud, nieuw)], 0), 2); T = op(T, GRAS); T[510:514] = .1; return T
        gif(UIT+'/3_oud_boven_nieuw_onder.gif', b3, n, 60)
    if welke == '4': L = (('rust', 0), ('rust', 7), ('loop', 6), ('loop', 7), ('loop', 4), ('aanval', 7), ('winst', 7), ('slaap', 7)); gif(UIT+'/4_spelgrootte.gif', lambda k: op(np.concatenate([rij(S, L, t_(k), 118, 124) for S in (oud, nieuw)], 0), GRAS), n, 60)
    if welke == '5': gif(UIT+'/5_lopen_acht_richtingen.gif', lambda k: op(gr(np.concatenate([rij(S, [('loop', ri) for ri in range(8)], k/16*T/7, 124, 128) for S in (oud, nieuw)], 0), 2), GRAS), 16, 40)
def blend():
    import beeld, beweging as bw; D = beeld.laad(); sc = D['sc']; rig = D['rig']; f0 = 1; sc.render.fps = 24
    for z in 'LR': D['vlam'][z].shape_key_add(name='Basis')
    for naam, an in bw.ANIM.items():
        F = bw.bak(rig, naam); sc.timeline_markers.new(naam, frame=f0); s = max(1, round(an['fps']*an['sub']/24)); K = range(0, len(F), s)
        for i, k in enumerate(K):
            fr = f0+i; beeld.zet(D, naam, F, k, 320)
            for b in rig.pose.bones: b.rotation_mode = 'QUATERNION'; [b.keyframe_insert(c, frame=fr) for c in ('location', 'rotation_quaternion', 'scale')]
            for q in D['leden'].data.shape_keys.key_blocks[1:]: q.keyframe_insert('value', frame=fr)
            for e in D['ogen']: e.keyframe_insert('["kijk_x"]', frame=fr)
            for z in 'LR':
                e = D['vlam'][z]; e.keyframe_insert('location', frame=fr); e.keyframe_insert('rotation_euler', frame=fr); e.keyframe_insert('scale', frame=fr); e.keyframe_insert('["tijd"]', frame=fr); D['lamp'][z].data.keyframe_insert('energy', frame=fr); co = np.empty(len(e.data.vertices)*3, np.float32); e.data.vertices.foreach_get('co', co); q = e.shape_key_add(name=f'{naam}{i:02d}', from_mix=False); q.data.foreach_set('co', co); [(setattr(q, 'value', v), q.keyframe_insert('value', frame=x)) for x, v in ((fr-1, 0), (fr, 1), (fr+1, 0))]
        f0 += len(K)+4
    sc.frame_start, sc.frame_end = 1, f0; sc.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=HIER+'/smeulvos_proef.blend', compress=True); print('blend', os.path.getsize(HIER+'/smeulvos_proef.blend')//1024, 'kB', [(m.name, m.frame) for m in sc.timeline_markers])
if __name__ == '__main__': globals()[A[0]](*A[1:]); sys.stdout.flush(); os._exit(0)
