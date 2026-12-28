"""Vergelijking van tekening, oud en nieuw. Draait in Blender (voor numpy en png lezen):
blender -b --factory-startup -P blender/morfjes/vergelijking.py -- <map met oude vellen + vellen.json> <uitmap> [--gif] [--spel] <id>...
<id>.png: voor, links, achter, schuin links; tekening, oud en nieuw op dezelfde schaal en grondlijn. <id>.gif: links lopen, schuin lopen en aanval op ware snelheid, met --spel ook draaien door alle acht richtingen en op de grootte van het spel; boven oud en onder nieuw; de stippen zijn de grond."""
import sys, os, json, importlib, math, struct
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, werkplaats as w
A = sys.argv[sys.argv.index('--')+1:]; oud, uit = map(os.path.abspath, A[:2]); wil_gif = '--gif' in A; ids = [a for a in A[2:] if a[:2] != '--']; G = np.array((.42, .58, .3)); LICHT = np.array((.95, .96, .97)); V = 1.6; DT = .05; Z = 1 if '--spel' in A else 2; KOL = 4 if '--spel' in A else 3
lees = lambda map_: json.load(open(os.path.join(map_, 'vellen.json'), encoding='utf-8'))
nieuw_v, oud_v = lees(os.path.join(w.ROOT, 'game', 'src', 'data')), lees(oud)
class Vel:
    def __init__(s, map_, d): s.a = w.laad(os.path.join(map_, d['bestand'].split('/')[-1])); s.d = d; s.H, s.W = s.a.shape[0]//d['rijen'], s.a.shape[1]//d['kolommen']; s.grond = round(s.H*(1-d['voet']))
    def f(s, n, ri, k): q = s.d['anim'][n]; r = q['rij']+(ri if q['richtingen'] == 8 else int(1 <= ri <= 3)); c = q['kolom']+k % q['n']; return s.a[r*s.H:(r+1)*s.H, c*s.W:(c+1)*s.W]
def leg(T, b, x, y):                                       # b met alfa op T, midden onder op (x, y)
    h, W = b.shape[:2]; x0 = int(x-W//2); a0, b0 = max(0, -x0), max(0, -y); b = b[b0:, a0:]; x0 += a0; y += b0; b = b[:T.shape[0]-y, :T.shape[1]-x0]; m = b[..., 3:] > .5; q = T[y:y+b.shape[0], x0:x0+b.shape[1]]; q[:] = np.where(m, b[..., :3], q)
def gif(pad, F, ms):                                       # alleen wat verandert wordt opgeslagen; kleur 255 = doorzichtig
    A = np.stack([(np.clip(f, 0, 1)*255+.5).astype(np.int64) for f in F]); code = A[..., 0]*65536+A[..., 1]*256+A[..., 2]; u, inv = np.unique(code, return_inverse=True); inv = inv.reshape(code.shape); assert len(u) < 256, len(u); h, W = inv.shape[1:]
    o = [b'GIF89a'+struct.pack('<HHBBB', W, h, 0xF7, 0, 0)+b''.join(bytes((c >> 16 & 255, c >> 8 & 255, c & 255)) for c in map(int, u)).ljust(768, b'\0')+b'\x21\xFF\x0BNETSCAPE2.0\x03\x01\0\0\0']
    for i in range(len(inv)):
        fr = inv[i].copy(); y0, y1 = 0, h
        if i: d = inv[i] != inv[i-1]; fr[~d] = 255; r = np.nonzero(d.any(1))[0]; y0, y1 = (r[0], r[-1]+1) if len(r) else (0, 1)
        bits, nb, br, D, nxt, p, out = 256, 9, 9, {}, 258, -1, bytearray()
        for c in fr[y0:y1].ravel().tolist():
            if p < 0: p = c; continue
            q = D.get(p*256+c)
            if q is not None: p = q; continue
            bits |= p << nb; nb += br; D[p*256+c] = nxt; nxt += 1
            if nxt-1 == 1 << br and br < 12: br += 1
            if nxt == 4096: bits |= 256 << nb; nb += br; D, nxt, br = {}, 258, 9
            if nb > 64: k = nb >> 3; out += (bits & ((1 << k*8)-1)).to_bytes(k, 'little'); bits >>= k*8; nb -= k*8
            p = c
        bits |= p << nb; nb += br; bits |= 257 << nb; nb += br; out += bits.to_bytes((nb+7)//8, 'little')
        o.append(b'\x21\xF9\x04'+struct.pack('<BHB', 5, round(ms/10), 255)+b'\0'+b','+struct.pack('<HHHHB', 0, int(y0), W, int(y1-y0), 0)+b'\x08'+b''.join(bytes((len(out[j:j+255]),))+bytes(out[j:j+255]) for j in range(0, len(out), 255))+b'\0')
    open(pad, 'wb').write(b''.join(o)+b';')
gr = lambda b, z: b.repeat(z, 0).repeat(z, 1)
for id in ids:
    spec = importlib.import_module(id); O, e = w.ontwerp(id); S = [Vel(oud, oud_v[id]), Vel(os.path.join(w.ROOT, 'game', 'public', 'figuren'), nieuw_v[id])]; z = 3; m = spec.PXU*z; R = []; B = max(int(max(o.shape[1] for o in O)*e*m*.9), max(s.W for s in S)*z); boven = max(max(s.grond for s in S)*z, 0)
    for o in O: r0, r1, c0, c1 = w.kader(o[..., 3] > .5); q = o[r0:r1, c0:c1]; n = (max(1, int(q.shape[0]*e*m)), max(1, int(q.shape[1]*e*m))); R.append(q[(np.arange(n[0])/(e*m)).astype(int).clip(0, q.shape[0]-1)][:, (np.arange(n[1])/(e*m)).astype(int).clip(0, q.shape[1]-1)])
    boven = max(boven, max(r.shape[0] for r in R))+8; rij = boven+max((s.H-s.grond) for s in S)*z+8; T = np.tile(LICHT, (rij*3, B*4, 1)).astype(np.float32)
    for r in range(3): T[r*rij+boven] = .75
    for i, ri in enumerate((0, 6, 4, 7)):
        leg(T, R[i], B*i+B//2, boven-R[i].shape[0])
        for j, s in enumerate(S): f = gr(s.f('rust', ri, 0), z); leg(T, f, B*i+B//2, rij*(j+1)+boven-s.grond*z)
    w.bewaar(os.path.join(uit, id+'.png'), T)
    if not wil_gif: print('KLAAR', id, flush=True); continue
    BW, BH = max(s.W for s in S)+16, max(s.H for s in S)+4; fr = []; N = 45; fase = [0., 0.]
    for k in range(N):
        T = np.tile(G, (BH*2, BW*KOL, 1)); t = k*DT
        for j, s in enumerate(S):
            L = s.d['anim']['loop']; pas = L.get('pas'); op = min(5, V/(pas*.9)) if pas and (j or 'lijf' in s.d and Z == 1) else L['fps']/L['n']*(.8+.1*V if not j else 1); u = t*op; y = BH*j+max(q.grond for q in S)+2
            for c, (dx, dy) in ((0, (1, 0)), (1, (.71, -.42))):       # de grond schuift onder hem door met de snelheid waarmee hij loopt
                for a in range(-3, 6):
                    for b in range(-2, 3): X = a*24+b*12+dx*V*58*t; Y = b*6; X = X % (BW+24)-12; X0, Y0 = int(BW*c+X), y+Y; (BW*c <= X0 < BW*(c+1)-1 and BH*j <= Y0 < BH*(j+1)) and T.__setitem__((Y0, slice(X0, X0+2)), G*.72)
            leg(T, s.f('loop', 6, int(u*L['n']+1e-6)), BW//2, y-s.grond); leg(T, s.f('loop', 7, int(u*L['n']+1e-6)), BW+BW//2, y-s.grond); q = s.d['anim']['aanval']; i = int((t % 1.5)*q['fps']); leg(T, s.f('aanval', 7, i) if i < q['n'] else s.f('rust', 7, i-q['n']), BW*2+BW//2, y-s.grond)
            if KOL == 4: leg(T, s.f('rust', (-int(t/.28)) % 8, 0), BW*3+BW//2, y-s.grond)
        T[BH] = .15; fr.append(gr(T, Z))
    K = np.unique(np.round(np.concatenate([f.reshape(-1, 3) for f in fr[::6]])*255).astype(np.uint8), axis=0)
    if len(K) > 250: fr = [np.round(f*15)/15 for f in fr]
    gif(os.path.join(uit, id+'.gif'), fr, DT*1000); print('KLAAR', id, len(K), flush=True)
os._exit(0)
